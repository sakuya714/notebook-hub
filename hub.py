# -*- coding: utf-8 -*-
"""Notebook Hub：notes/ のノートを、全ノート共通の見た目（theme/）で1つのサイト（docs/）にする。

  python3 hub.py build                     notes/ → docs/ を作り直す（docs/index.html を開けば見られる）
  python3 hub.py new  university/統計-期末 整理型   ノートのひな形を作る（型は 整理型・理解型・探索型・図解型）
  python3 hub.py mkdir university/2年後期    フォルダを作る
  python3 hub.py check                     書き間違い・公開してはいけない情報がないか調べる（build でも毎回やる）
  python3 hub.py serve                     作り直して http://127.0.0.1:8765 で開く
"""
import sys, os, json, re, http.server
sys.dont_write_bytecode = True  # ノートの figs.py を読み込むときに __pycache__ を作らない

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "engine"))
import builder  # noqa: E402  engine/builder.py

SAMPLE = """@cover
eyebrow: 科目名 ／ 範囲
lead: このノートで何ができるようになるかを1〜2文で。
@end

@part p1 | パート名 | ひとこと | 短い名前
@ch 01 | 章タイトル | この章を1行で
@map
flow: 入口::最初に知ること > 中身::核になる考え > +出口::大事なところ
この章で取る点を1行で。
@end
## 見出し
( グループ
- 用語 — ふつうの説明（グレー）
+* 用語 — 大事なところ（金）・★よく出る
)
"""

def safe_rel(rel):
    parts = [p for p in rel.strip("/").split("/") if p]
    if not parts or any(p in (".", "..") or p.startswith((".", "_")) or re.search(r'[\\:*?"<>|]', p) for p in parts):
        raise SystemExit("パスが不正です: " + rel)
    return os.path.join(builder.NOTES, *parts)

PAGE_SAMPLE = '''<style>
/* このページだけの形。色と文字は theme の変数（var(--ink) など）だけを使う */
</style>
<nav class="chips" aria-label="目次"><a href="#c-1">1 短い名前</a></nav>
<header class="cover"><h1><span class="t">タイトル</span></h1><p class="lead">何が分かるページか</p></header>
<section class="sheet" id="c-1"><h3>問いの形の見出し</h3><p>答えを1行で。</p><!--fig sample--></section>
'''

FIGS_SAMPLE = '''from figkit import svg, text


def sample():
    return svg(300, 80, text(150, 45, "図", "t-l f-ink", "middle"), "図の説明")
'''

SPEC_SAMPLE = '''# 探索型のページの中身（このノートだけの物）。書き方の見本は notes/development/atlas/spec.py
# ページは python3 tools/explore.py <ノートの場所> <元のリポの場所> で作る

# 載せないファイル（正規表現。元のリポの git ls-files のパスに当てる）
SKIP = r"^docs/|lock|\\.png$|\\.ico$|\\.svg$|^README|^\\.github/"
# フォルダの木：先に出す一番上のフォルダと、同じ階層での順番（名前 → 並べ替えに使う文字）
TOP = []
RANK = {}
# import の書き方 → ファイルの場所（「呼ぶ・呼ばれる」を自動で出すため）。"@/" のように / で終わる物は前置き
IMPORTS = {}
PY_ROOTS = {}
# 図（無ければ None）。箱は幅118・高さ56。{"view", "zones": [[x, y, 幅, 高さ]], "labels": [[x, y, 文字]],
#   "boxes": {名前: [x, y, 名前, 補足]}, "edges": {名前: [path, 文字, 文字の x, y, "start" か "middle"]}}
MAP = None
# コメントを書けないファイル（package.json など）の行の説明：{ファイル: {行に含まれる文字: 説明}}
NOTES = {}
# ファイルの説明（先頭のコメントが無いファイルだけ）・いつ触るか・フォルダの一言
DESC = {}
WHEN = {}
DIRS = {}
# import では分からないつながり（HTTP・コマンド・設定）：[(呼ぶファイル, 呼ばれるファイル)]
EXTRA = []
# 流れで使う短い名前 → ファイルの場所
ALIAS = {}
# 流れ：(名前, 図で通る線, [(ファイル, [色を付ける行に含まれる文字], 図で光る箱, 図で光る線, 見出し, 説明)])
FLOWS = []
'''
OVERVIEW_SAMPLE = '''<div class="blk wide lead">
<h2>これは何か</h2>
<p>（何をする物か・今どこまで出来ているか）</p>
<p><b>このページの使い方</b>：上のバーの番号を押すと、その流れを1手ずつ追えます。左のファイルを押すと、そのファイルの全部の行を説明つきで読めます。</p>
</div>
<div class="blk wide">
<h2>動いているプログラム</h2>
<div class="duo2"><div class="map-wrap"><svg class="map" id="ovmap" role="img" aria-label="全体の図"></svg></div>
<div class="tbw"><table class="tb"><thead><tr><th>名前</th><th>役目</th><th>フォルダ</th><th>道具</th></tr></thead><tbody>
</tbody></table></div></div>
</div>
<div class="blk"><h2>なぜこの形か（設計の判断）</h2><ul></ul></div>
<div class="blk"><h2>よく使うコマンド</h2></div>
<div class="blk"><h2>困ったとき：症状から見る所</h2></div>
<div class="blk"><h2>まだ無いもの・この先</h2><ul></ul></div>
'''

def new_note(rel, kind):
    if kind not in builder.TYPES:
        raise SystemExit("型を 整理型・理解型・探索型・図解型 のどれかで指定してください（例：python3 hub.py new university/統計-期末 理解型）")
    d = safe_rel(rel)
    if os.path.exists(d):
        raise SystemExit("もうあります: " + rel)
    if kind == "探索型":  # 本文は書かない。中身の材料（spec.py・overview.html）のひな形を置く
        os.makedirs(d)
        with open(os.path.join(d, "note.json"), "w", encoding="utf-8") as fh:
            json.dump({"title": os.path.basename(d), "type": kind}, fh, ensure_ascii=False)
        for name, text in (("spec.py", SPEC_SAMPLE), ("overview.html", OVERVIEW_SAMPLE)):
            with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
                fh.write(text)
        return d
    if kind == "図解型":  # 本文の記法は使わない。1枚のページ（page.html）と図（figs.py）のひな形を置く
        os.makedirs(d)
        with open(os.path.join(d, "note.json"), "w", encoding="utf-8") as fh:
            json.dump({"title": os.path.basename(d), "type": kind}, fh, ensure_ascii=False)
        for name, text in (("page.html", PAGE_SAMPLE), ("figs.py", FIGS_SAMPLE)):
            with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
                fh.write(text)
        return d
    os.makedirs(os.path.join(d, "content"))
    with open(os.path.join(d, "note.json"), "w", encoding="utf-8") as fh:
        json.dump({"title": os.path.basename(d), "type": kind}, fh, ensure_ascii=False, indent=2)
    with open(os.path.join(d, "content", "c1.txt"), "w", encoding="utf-8") as fh:
        fh.write(SAMPLE)
    return d

def new_folder(rel):
    d = safe_rel(rel)
    os.makedirs(d)
    open(os.path.join(d, ".keep"), "w").close()  # 空フォルダも git に残す
    return d

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=builder.DOCS, **kw)
    def log_message(self, *a):
        pass

def serve(port=8765):
    builder.build()
    # 複数のファイルを同時に配れるようにする（1本ずつだと MathJax などの読み込み中に固まる）
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler) as s:
        print(f"http://127.0.0.1:{port}/  （止めるときは Ctrl+C）")
        s.serve_forever()

if __name__ == "__main__":
    args = sys.argv[1:]
    cmd = args[0] if args else "build"
    if cmd == "build":
        builder.build()
    elif cmd == "check":
        sys.exit(0 if builder.run_check() else 1)
    elif cmd == "new" and len(args) >= 2:
        print("作成:", os.path.relpath(new_note(args[1], args[2] if len(args) > 2 else ""), ROOT))
        if args[2:3] != ["探索型"]:  # 探索型は、tools/explore.py で page.html を作ってから build する
            builder.build()
    elif cmd == "mkdir" and len(args) >= 2:
        print("作成:", os.path.relpath(new_folder(args[1]), ROOT)); builder.build()
    elif cmd == "serve":
        serve()
    else:
        print(__doc__)
