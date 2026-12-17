"""探索型のページを作る：元のリポのファイルを読み、ノートの spec.py・overview.html と合わせて page.html を書く。

  python3 tools/explore.py <ノートの場所> <元のリポの場所>
  例）python3 tools/explore.py development/atlas ../atlas

ページの形（左＝フォルダ、右＝解説）は engine/explore.html。ノートごとに変わるのは spec.py と overview.html だけ。
元のコードを変えたら、もう一度これを動かして page.html を作り直す（page.html は手で直さない）。
"""
import importlib.util, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load_spec(path):
    s = importlib.util.spec_from_file_location("spec", path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

def marker(p):
    """そのファイルで、行の説明（コメント）を始める記号。コメントを書けない形式なら None"""
    base = os.path.basename(p)
    if p.endswith((".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".prisma", ".jsonc", ".go", ".rs", ".java", ".kt", ".swift", ".php")) or re.match(r"tsconfig.*\.json$", base):
        return "//"
    if p.endswith((".py", ".yaml", ".yml", ".toml", ".sh", ".rb", ".tf", ".conf")) or base in ("Dockerfile", "Makefile") or base.startswith("."):
        return "#"
    if p.endswith(".sql"):
        return "--"
    return None

def split(line, mk):
    """1行を［コード, その行の説明］に分ける。記号は、行頭か空白の後ろにあるときだけ区切りと見る（URL の // などを切らない）"""
    if not mk:
        return line, ""
    m = re.match(r"^(.*?)(?:^|(?<=\s))" + re.escape(mk) + r"\s?(.*)$", line)
    if not m:
        return line, ""
    code, note = m.group(1).rstrip(), m.group(2).strip()
    if note.startswith("type: ignore"):  # 道具への指示はコードの側に残す
        t, _, rest = note.partition("#")
        return f"{code}  # {t.strip()}", rest.strip()
    return code, note

def main(note, src):
    note_dir = os.path.join(ROOT, "notes", *note.split("/"))
    spec = load_spec(os.path.join(note_dir, "spec.py"))
    with open(os.path.join(note_dir, "note.json"), encoding="utf-8") as fh:
        title = json.load(fh)["title"]
    if note.count("/") > 1:  # フォルダの中のノート（development/{まとめ}/{リポ名} のような形）は、上のフォルダの名前を前に付ける
        title = f'{note.split("/")[-2]} {title}'
    skip = re.compile(spec.SKIP)
    paths = [p for p in subprocess.check_output(["git", "ls-files"], cwd=src, text=True).split("\n") if p and not p.startswith('"') and not skip.search(p)]
    notes, descs, whens = getattr(spec, "NOTES", {}), getattr(spec, "DESC", {}), getattr(spec, "WHEN", {})

    files = {}
    for p in paths:
        with open(os.path.join(src, p), encoding="utf-8") as fh:
            lines = fh.read().rstrip("\n").split("\n")
        mk, rows = marker(p), []
        for ln in lines:
            code, note_ = split(ln, mk)
            for k, v in notes.get(p, {}).items():  # コメントを書けないファイルは、spec の NOTES（行に含まれる文字 → 説明）で付ける
                if k in ln:
                    note_ = v
            rows.append([code, note_])
        lead = []
        for code, note_ in rows:  # ファイルの先頭に続くコメントが、そのファイルの説明になる
            if code.strip() or not note_:
                break
            lead.append(note_)
        files[p] = {"rows": rows, "desc": descs.get(p) or " ".join(lead), "when": whens.get(p, ""), "uses": [], "usedBy": [], "raw": lines}
    for k in list(notes) + list(descs) + list(whens):
        if k not in files:
            raise SystemExit(f"spec.py: 「{k}」というファイルは元のリポに無い（NOTES・DESC・WHEN）")

    # 呼ぶ・呼ばれる：import から自動で拾い、HTTP やコマンドのつながりは spec の EXTRA で足す
    imports, py_roots = getattr(spec, "IMPORTS", {}), getattr(spec, "PY_ROOTS", {})
    def resolve(p, name):
        if name in imports:
            return imports[name]
        pre = next((k for k in imports if k.endswith("/") and name.startswith(k)), None)
        if pre:
            base = imports[pre] + name[len(pre):]
        elif name.startswith("."):
            base = os.path.normpath(os.path.join(os.path.dirname(p), name))
        else:
            return None
        return next((c for c in (base, base + ".ts", base + ".tsx", base + ".js", base + "/index.ts") if c in files), None)
    def py_resolve(mod, names):
        root = py_roots.get(mod.split(".")[0])
        if not root:
            return []
        base = root + mod.replace(".", "/")
        return [c for c in [base + ".py"] + [f"{base}/{n.strip()}.py" for n in names] if c in files]
    for p, f in files.items():
        found = []
        for ln in f["raw"]:
            m = re.search(r'from\s+"([^"]+)"', ln) or re.match(r'\s*import\s+"([^"]+)"', ln)
            if m and p.endswith((".ts", ".tsx", ".js", ".jsx", ".mjs")):
                found.append(resolve(p, m.group(1)))
            m = re.match(r"from ([\w.]+) import (.+?)(?:\s+#.*)?$", ln)
            if m and p.endswith(".py"):
                found += py_resolve(m.group(1), m.group(2).split(","))
        for a, b in getattr(spec, "EXTRA", []):
            if a not in files or b not in files:
                raise SystemExit(f"spec.py: EXTRA の「{a} → {b}」のどちらかが元のリポに無い")
            if a == p:
                found.append(b)
        for q in found:
            if q and q != p and q not in f["uses"]:
                f["uses"].append(q); files[q]["usedBy"].append(p)

    # フォルダの木
    top, rank, dirs = getattr(spec, "TOP", []), getattr(spec, "RANK", {}), getattr(spec, "DIRS", {})
    def role(p):
        d = re.sub(r"（[^（）]*）", "", files[p]["desc"])  # かっこの中は、木の一言では省く
        return re.split(r"[。`]", d)[0].strip()[:60]
    def key(p):
        parts = p.split("/")
        return (top.index(parts[0]) if parts[0] in top else len(top) + (len(parts) == 1), [(0 if i < len(parts) - 1 else 1, rank.get(s, s)) for i, s in enumerate(parts)])
    tree, seen = [], set()
    for p in sorted(paths, key=key):
        parts = p.split("/")
        for i in range(1, len(parts)):
            d = "/".join(parts[:i])
            if d not in seen:
                seen.add(d); tree.append([i - 1, parts[i - 1] + "/", "", dirs.get(d, "")])
        tree.append([len(parts) - 1, parts[-1], p, role(p)])

    # 流れ：色を付ける行は「その行に含まれる文字」で指す。元のコードが変わって見つからなくなったら、ここで止まる
    alias, flows = getattr(spec, "ALIAS", {}), []
    boxes, edges_ok = set((getattr(spec, "MAP", None) or {}).get("boxes", {})), set((getattr(spec, "MAP", None) or {}).get("edges", {}))
    for name, edges, steps in spec.FLOWS:
        out = []
        for key_, ats, n, e, t, x in steps:
            p = alias.get(key_, key_)
            if p not in files:
                raise SystemExit(f"{name}: 「{key_}」というファイルが無い（ALIAS か SKIP を見る）")
            idx = []
            for a in ats:
                hit = [i for i, l in enumerate(files[p]["raw"]) if a in l]
                if not hit:
                    raise SystemExit(f"{name} / {p}: 「{a}」を含む行が無い（元のコードが変わった。spec.py の流れを直す）")
                idx.append(hit[0])
            if set(n.split()) - boxes or set(e.split()) - edges_ok or set(edges.split()) - edges_ok:
                raise SystemExit(f"{name} / {t}: MAP に無い箱か線の名前がある")
            out.append({"f": p, "lines": sorted(set(idx)), "n": n.split(), "e": e.split(), "t": t, "x": x})
        flows.append({"name": name, "edges": edges.split(), "steps": out})

    bare = [p for p, f in files.items() if not f["desc"]] + [p for p, f in files.items() if f["desc"] and not any(r[1] for r in f["rows"])]
    for f in files.values():
        del f["raw"]
    data = json.dumps({"title": title, "files": files, "tree": tree, "flows": flows, "map": getattr(spec, "MAP", None)}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    with open(os.path.join(ROOT, "engine", "explore.html"), encoding="utf-8") as fh:
        tpl = fh.read()
    with open(os.path.join(note_dir, "overview.html"), encoding="utf-8") as fh:
        overview = fh.read()
    with open(os.path.join(note_dir, "page.html"), "w", encoding="utf-8") as fh:
        fh.write(tpl.replace("<!--OVERVIEW-->", overview.strip()).replace("/*DATA*/", data))
    in_flow = {s["f"] for f in flows for s in f["steps"]}
    print(f"ok: {len(files)} ファイル・{len(flows)} 本の流れ・{sum(len(f['steps']) for f in flows)} 手 → notes/{note}/page.html")
    if bare:
        print("説明が無い・行の説明が1つも無いファイル（spec.py の DESC・NOTES で足す）：\n  " + "\n  ".join(bare))
    print(f"どの流れにも出てこないファイル：{len(files) - len(in_flow)} 個（ファイルを押せば読める。大事なファイルが入っていたら流れに足す）")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1].strip("/"), sys.argv[2])
