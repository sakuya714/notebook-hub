# -*- coding: utf-8 -*-
"""応用情報 科目B の図。部品は engine/figkit.py（全ノート共通）。ここには中身（文字・数字・並び）だけを書く"""
from figkit import *  # noqa: F401,F403

# ───────────────────────── B0 解き方 ─────────────────────────
def timebox():
    return chain("", [
        ("3分", "設問を先に全部読む", "何を探すか決める"),
        ("2分", "図を見る", "外・FW・区画・通信"),
        ("12分", "本文を読む", "下線の前後を重点的に"),
        ("10分", "解く", "選択・穴埋め → 記述"),
        ("3分", "見直す", "字数・主語・語尾")])

def answertree():
    return tree(("設問の聞き方", "最初に「何を聞かれているか」で型を決める。型が決まれば書く中身は本文にある", 0, [
        ("〜の理由・目的は？", "「〜するため」「〜から」で終える。仕組み＋何を防ぐか", 1, []),
        ("何を懸念した？ 問題点は？", "「〜されるおそれがある」「〜できない」で終える", 1, []),
        ("攻撃者は何ができる？ 何が起きる？", "主語は攻撃者。「〜して、〜する（される）」", 1, []),
        ("なぜこの対策では防げない？", "対策が前提にしている条件が崩れている所を書く", 1, []),
        ("どんな対策をとる？", "具体的な動作で書く。「〜する」「〜を〜にする」", 0, []),
        ("用語・穴埋め・選択", "本文の前後の言葉と選択肢を照らす。知識で取る所", 0, [])]))

# ───────────────────────── S0 ネットワーク図 ─────────────────────────
# 箱の位置（x, y, 幅, 高さ, 名前, 補足）
_N = {
    "br":   (8, 8, 92, 34, "支社・子会社", "VPNでつなぐ"),
    "inet": (134, 8, 120, 34, "インターネット", "客も攻撃者もいる"),
    "cc":   (268, 8, 84, 34, "C&amp;Cサーバ", "攻撃者の指令役"),
    "fw":   (164, 62, 60, 30, "FW", ""),
    "web":  (17, 140, 72, 44, "Webサーバ", "外に公開"),
    "mail": (95, 140, 72, 44, "メール", "外とやりとり"),
    "dns":  (17, 200, 72, 44, "DNSサーバ", "名前→IP"),
    "px":   (95, 200, 72, 44, "プロキシ", "社員の出口"),
    "pc":   (195, 140, 72, 44, "社員のPC", "攻撃の入口"),
    "ap":   (273, 140, 72, 44, "業務サーバ", "社内システム"),
    "db":   (195, 200, 72, 44, "DB・ファイル", "大事なデータ"),
    "log":  (273, 200, 72, 44, "ログ・SIEM", "記録と分析"),
}
_L = {
    "inet": "M194,42 L194,62",
    "br":   "M54,42 L54,77 L164,77",
    "dmz":  "M184,92 L184,102 L92,102 L92,112",
    "in":   "M204,92 L204,102 L270,102 L270,112",
}

def _map(order=(), on=(), bad=(), note=""):
    """order：通る順の箱（同じ箱を2回通ってもよい）／on：通る線／bad：止められる線"""
    hot = set(order)
    b = '<rect x="8" y="112" width="166" height="144" rx="12" class="f-sheet st-line"/>'
    b += '<rect x="186" y="112" width="166" height="144" rx="12" class="f-sheet st-line"/>'
    b += text(16, 128, "DMZ　外に見せる区画", "t-s f-ink hand")
    b += text(194, 128, "内部LAN　社員だけの区画", "t-s f-ink hand")
    b += '<path d="M254,25 L268,25" class="s-dash"/>'
    for k, d in _L.items():
        cls = "s-main" if k in on else ("s-warn" if k in bad else "s-ax")
        b += f'<path d="{d}" class="{cls}"/>'
    if "in" in bad:
        b += text(237, 99, "×", "t-l f-warn", "middle")
    for k, (x, y, w, h, name, sub) in _N.items():
        fill = "f-oubg st-ou" if k in hot else ("f-oubg st-line" if k == "fw" else "f-sheet3 st-line")
        b += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" class="{fill}"/>'
        if sub:
            b += text(x + w / 2, y + h / 2 - 2, name, "t-s f-ink", "middle") + text(x + w / 2, y + h / 2 + 12, sub, "t-s f-ink3", "middle")
        else:
            b += text(x + w / 2, y + h / 2 + 4, name, "t-m f-ink", "middle")
    seen = {}
    for i, k in enumerate(order, 1):
        x, y, w, h = _N[k][:4]
        n = seen.get(k, 0)
        seen[k] = n + 1
        cx, cy = x + w - 4 - n * 16, y + 2
        b += f'<circle cx="{cx}" cy="{cy}" r="7" class="f-ou"/>' + text(cx, cy + 4, str(i), "t-s f-bg", "middle")
    h = 264
    if note:
        b += text(180, 278, note, "t-s f-ou hand", "middle")
        h = 290
    return svg(360, h, b, "会社のネットワーク図")

def netmap():
    return _map()

def flow_web():
    return _map(("inet", "fw", "web"), ("inet", "dmz"), (), "外 → FW → DMZ のWebまで。内部LANには入れない")

def flow_out():
    return _map(("pc", "fw", "px", "fw", "inet"), ("in", "dmz", "inet"), (), "PCは直接外に出ない。必ずプロキシを通る＝全部ログに残る")

def flow_cc():
    return _map(("pc", "fw", "px", "fw", "inet", "cc"), ("in", "dmz", "inet"), (), "感染PCの「指令ちょうだい」もプロキシを通る → ログで見つかる")

def flow_dmz():
    return _map(("web", "fw"), ("dmz",), ("in",), "DMZが乗っ取られても、FWが DMZ→内部 を止める")

def flow_vpn():
    return _map(("br", "fw", "ap"), ("br", "in"), (), "VPNで暗号化して本社の中へ。FWは「VPNからだけ」許可")

# ───────────────────────── S1 鍵 ─────────────────────────
def keys():
    return (chain("暗号化（隠す）＝受信者の鍵", [("送信者", "暗号化する", "受信者の公開鍵"), ("受信者", "復号する", "受信者の秘密鍵")], "link")
            + chain("デジタル署名（本人の証明・改ざん検知）＝送信者の鍵", [("送信者", "ハッシュ値に署名", "送信者の秘密鍵"), ("受信者", "署名を検証", "送信者の公開鍵")])
            + chain("証明書（公開鍵の身分証）＝CAの鍵", [("認証局（CA）", "証明書に署名", "CAの秘密鍵"), ("利用者", "証明書を検証", "CAの公開鍵")]))

def tls():
    return chain("", [
        ("①", "サーバ証明書を確かめる", "偽サーバを防ぐ"),
        ("②", "公開鍵暗号で共通鍵を決める", "鍵の受け渡しだけ"),
        ("③", "共通鍵で暗号化して通信", "速いから本体はこっち")])

# ───────────────────────── S2 認証 ─────────────────────────
def pwattack():
    """ID×パスワードのマス目。どのマスを試すかで攻撃の名前が決まる"""
    c, rows_, cols_ = 14, 4, 5
    def grid(ox, title, cells, l1, l2):
        b = text(ox + cols_ * c / 2, 14, title, "t-s f-ink hand", "middle")
        for r in range(rows_):
            for k in range(cols_):
                on = (r, k) in cells
                b += f'<rect x="{ox + k * c}" y="{24 + r * c}" width="{c - 2}" height="{c - 2}" rx="2" class="{"f-ou" if on else "f-sheet3"} st-line"/>'
        b += text(ox + cols_ * c / 2, 24 + rows_ * c + 16, l1, "t-s f-ink2", "middle")
        b += text(ox + cols_ * c / 2, 24 + rows_ * c + 30, l2, "t-s f-ou", "middle")
        return b
    b = text(6, 34, "ID", "t-s f-ink3") + text(6, 48, "↓", "t-s f-ink3")
    b += grid(30, "総当たり", {(0, k) for k in range(5)}, "1つのIDに何回も", "ロックで止まる")
    b += grid(145, "パスワードスプレー", {(r, 1) for r in range(4)}, "どのIDも1回だけ", "ロックが効かない")
    b += grid(260, "リスト型攻撃", {(0, 3), (1, 0), (2, 4), (3, 2)}, "漏れた正しい組を1回", "ロックも効かない")
    b += text(30, 132, "横＝試すパスワード、縦＝ID。オレンジ＝実際に試すマス", "t-s f-ink3")
    return svg(340, 140, b, "パスワード攻撃の違い")

def hashsalt():
    return chain("", [
        ("登録するとき", "PW＋ソルト（＋ペッパー）", "ハッシュを何万回（ストレッチング）"),
        ("DBに置くもの", "ID・ソルト・ハッシュ値", "PWそのものは置かない"),
        ("ログインのとき", "入力PWで同じ計算", "ハッシュ値が一致すればOK")])

def pepper():
    return columns(
        column("DBの中（盗まれる前提）", [tile("ID"), tile("ソルト", "利用者ごとのランダム値"), tile("ハッシュ値")], note="会員テーブル", center=True),
        column("DBの外（別の場所）", [tile("ペッパー", "全員共通の秘密の値", "oo")], note="設定ファイル・別サーバ", center=True),
        column("盗んだ攻撃者は？", [tile("総当たりで計算したい", tone="s"), tile("ペッパーが無いので計算できない", "", "o")], center=True))

def mfa():
    return columns(
        column("知識", [tile("知っているもの", "パスワード・暗証番号・秘密の質問")], center=True),
        column("所持", [tile("持っているもの", "スマホ・トークン・ICカード")], center=True),
        column("生体", [tile("本人の体", "指紋・顔・静脈")], center=True))

# ───────────────────────── S3 マルウェアとインシデント ─────────────────────────
def killchain():
    return chain("", [
        ("①偵察", "狙う相手を調べる", "SNS・公開情報"),
        ("②侵入", "標的型メールを開かせる", "添付ファイル・URL"),
        ("③C&amp;C通信", "指令を受け取る", "HTTP(S)でプロキシ経由"),
        ("④横展開", "社内で広がる", "pingで動いてる端末を探す"),
        ("⑤目的", "盗む・暗号化する", "情報窃取・ランサム")])

def irflow():
    return chain("", [
        ("見つける", "検知・報告", "SIEM・EDR・利用者"),
        ("止める", "初動・隔離", "LANから外す（電源は切らない）"),
        ("調べる", "調査・証拠保全", "ログ・フォレンジック"),
        ("なくす", "封じ込め・根絶", "駆除・穴をふさぐ"),
        ("戻す", "復旧", "バックアップから"),
        ("次に活かす", "再発防止", "原因の対策・周知")])

def backup():
    return rows([
        ("常につながったバックアップ", "ランサムウェアがバックアップ先まで暗号化する", "全滅", False, False),
        ("1世代を毎日上書き", "暗号化された後のデータでバックアップが上書きされる", "戻せない", False, False),
        ("世代管理＋切り離し", "暗号化より前の世代が残る。攻撃者からも触れない", "戻せる", True, True)])

def tools():
    return columns(
        column("端末を見る", [tile("EDR", "端末の動きを記録・監視・遠隔で隔離", "o"), tile("ウイルス対策ソフト", "既知のマルウェアをパターンで検知")], center=True),
        column("通信を見る", [tile("IDS／IPS", "怪しい通信を検知／遮断"), tile("プロキシのログ", "どの端末がどこへ通信したか", "o")], center=True),
        column("まとめて見る", [tile("SIEM", "全部のログを集めて突き合わせる", "o"), tile("NTP", "全部の機器の時刻をそろえる")], center=True))

# ───────────────────────── S4 ネットワークで守る ─────────────────────────
def layers():
    return stack([
        ("入口：入らせない", "FW・WAF・IPS・メールフィルタ・サンドボックス", False),
        ("内部：広げない", "EDR・セグメント分割・最小権限・パッチ", False),
        ("出口：持ち出させない", "プロキシ（認証）・URLフィルタ・FWの外向き制限", True),
        ("事後：気づく・戻す", "ログ・SIEM・バックアップ・CSIRT", False)])

def zt():
    return columns(
        column("境界防御（これまで）", [tile("中は安全・外は危険", "FWの内側は信用する"), tile("一度入られると広がる", "VPNで入れば中は自由")], note="城壁と堀で守る城", center=True),
        column("ゼロトラスト（これから）", [tile("どこからでも信用しない", "社内からのアクセスも毎回確認", "o"), tile("アクセスのたびに認証・認可", "人・端末の状態・場所を見る", "o")], note="建物の中でも部屋ごとに鍵", center=True))

# ───────────────────────── S5 Web ─────────────────────────
def sqli():
    return mono("入力欄に → <b>' OR '1'='1</b><br>"
                "組み立てたSQL → SELECT * FROM 会員 WHERE id='<b>' OR '1'='1</b>'<br>"
                "→ 条件がいつも真 → <b>全員分</b>が出てくる<br><br>"
                "プレースホルダ → SELECT * FROM 会員 WHERE id=<b>?</b><br>"
                "→ 入力は「値」としてだけ入る。SQLの文法にならない")

def xss_csrf():
    return (chain("XSS（クロスサイトスクリプティング）", [
                ("攻撃者", "掲示板などにスクリプトを書き込む", "&lt;script&gt;…"),
                ("被害者", "そのページを開く", "ブラウザで実行される"),
                ("攻撃者", "Cookieなどを受け取る", "セッション乗っ取り")])
            + chain("CSRF（クロスサイトリクエストフォージェリ）", [
                ("被害者", "サイトAにログイン中", "Cookieを持っている"),
                ("被害者", "罠のページを開く", "攻撃者のサイト"),
                ("サイトA", "勝手にリクエストが届く", "本人の権限で投稿・送金")], "link"))

# ───────────────────────── S6 メールとDNS ─────────────────────────
def mailauth():
    return columns(
        column("SPF", [tile("送ってきたサーバのIP", "確かめるもの"), tile("送信してよいIPの一覧", "DNSに置くもの"), tile("転送されると失敗しやすい", "弱点", "s")], center=True),
        column("DKIM", [tile("メールの電子署名", "確かめるもの", "o"), tile("公開鍵", "DNSに置くもの"), tile("転送されても署名はついてくる", "強み", "s")], center=True),
        column("DMARC", [tile("SPF・DKIMとヘッダFromが一致するか", "確かめるもの"), tile("失敗したときの扱い", "DNSに置くもの（none・quarantine・reject）"), tile("結果のレポートも受け取れる", "おまけ", "s")], center=True))

def dnspoison():
    return (chain("DNSキャッシュポイズニング", [
                ("攻撃者", "偽の応答をキャッシュDNSに送る", "本物より先に届けば勝ち"),
                ("キャッシュDNS", "偽のIPアドレスを覚える", "しばらく使い続ける"),
                ("利用者", "正しいURLを入れたのに", "偽サイトに誘導される")])
            + chain("対策", [
                ("DNSSEC", "応答に署名して検証", "偽の応答を捨てられる"),
                ("ポートランダム化", "問い合わせのポート番号を毎回変える", "偽の応答を当てにくい"),
                ("再帰問合せの制限", "社内からだけ受け付ける", "外から狙われにくい")], "link"))

def ppap():
    return chain("", [
        ("同じ経路", "本文メールとパスワードメールが同じ道を通る", "盗み見されたら両方取られる"),
        ("誤送信", "宛先を間違えると", "パスワードも同じ相手に届く"),
        ("中身を見られない", "暗号化ZIPはメールの検査をすり抜ける", "マルウェアが入っていても通る")])

# ───────────────────────── S7 内部不正 ─────────────────────────
def triangle():
    b = '<path d="M180,30 L64,160 L296,160 Z" class="s-ax"/>'
    b += text(180, 20, "機会（やれる環境）", "t-m f-ou", "middle")
    b += text(40, 180, "動機（お金・不満）", "t-m f-ink", "start")
    b += text(320, 180, "正当化（言い訳）", "t-m f-ink", "end")
    b += text(180, 98, "3つそろうと", "t-s f-ink2", "middle")
    b += text(180, 114, "不正が起きる", "t-s f-ink2", "middle")
    b += text(180, 200, "対策で一番効くのは「機会」をつぶすこと（権限・監視・2人体制）", "t-s f-ou hand", "middle")
    return svg(360, 210, b, "不正のトライアングル")

def antipass():
    return rows([
        ("入室の記録がある人", "もう一度入室しようとした → 拒否", "共連れ（前の人に付いて入る）を防ぐ", True, True),
        ("入室の記録がない人", "退室しようとした → 拒否", "記録のない人がいない状態を保つ", False, False)])

# ───────────────────────── E 組込み ─────────────────────────
def emb3():
    return columns(
        column("① 計算", [tile("データ量・タイマ・電池", "式を立てて単位をそろえる", "o"), tile("毎回1〜2問", tone="s")], center=True),
        column("② 状態とタスク", [tile("状態遷移図・シーケンス図", "表の字句で穴埋め", "o"), tile("毎回1〜2問", tone="s")], center=True),
        column("③ 競合と上書き", [tile("同時に起きる・上書きされる", "不具合の原因を書く", "o"), tile("2回に1回", tone="s")], center=True))

def taskstate():
    b = arrow_defs("ts")
    for x, y, name, hot in ((140, 14, "実行", True), (20, 96, "実行可能", False), (260, 96, "待ち", False)):
        b += f'<rect x="{x}" y="{y}" width="100" height="38" rx="8" class="{"f-oubg st-ou" if hot else "f-sheet3 st-line"}"/>' + text(x + 50, y + 24, name, "t-m f-ink", "middle")
    b += '<path d="M110,96 L168,56" class="s-main" marker-end="url(#tso)"/>' + text(150, 88, "①", "t-s f-ou")
    b += '<path d="M150,54 L92,94" class="s-ax" marker-end="url(#ts)"/>' + text(100, 70, "②", "t-s f-ink2")
    b += '<path d="M230,54 L288,94" class="s-ax" marker-end="url(#ts)"/>' + text(270, 70, "③", "t-s f-ink2")
    b += '<path d="M260,115 L122,115" class="s-ax" marker-end="url(#ts)"/>' + text(190, 109, "④", "t-s f-ink2", "middle")
    return svg(380, 144, b, "タスクの状態") + rows([
        ("① ディスパッチ", "実行可能の中で優先度がいちばん高いタスクが、CPUをもらって動く", "", True, False),
        ("② プリエンプション", "もっと優先度の高いタスクが動けるようになり、CPUを取られる", "", False, False),
        ("③ 待つ", "時間がたつのを待つ・ほかのタスクからの通知を待つ", "", False, False),
        ("④ 起きる", "待っていた時間・通知が来た。すぐ実行ではなく、まず実行可能へ", "", False, False)])

def embmap():
    b = arrow_defs("em")
    def box(x, y, w, h, a, c="", hot=False):
        s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" class="{"f-oubg st-ou" if hot else "f-sheet3 st-line"}"/>'
        if c:
            return s + text(x + w / 2, y + h / 2 - 2, a, "t-s f-ink", "middle") + text(x + w / 2, y + h / 2 + 11, c, "t-s f-ink3", "middle")
        return s + text(x + w / 2, y + h / 2 + 4, a, "t-s f-ink", "middle")
    b += '<rect x="112" y="8" width="176" height="192" rx="10" class="f-sheet st-line"/>'
    b += text(200, 24, "制御部（CPUは1つ）", "t-s f-ink hand", "middle") + text(200, 38, "RTOSがタスクを切り替える", "t-s f-ink3", "middle")
    for i, (name, hot) in enumerate([("メイン：通知を受けて指揮", True), ("入力タスク：センサーを読む", False), ("出力タスク：モーターを動かす", False), ("通信タスク：送る・受け取る", False), ("バッファ：データの一時置き場", False)]):
        b += box(120, 46 + i * 30, 160, 24, name, "", hot)
    b += box(8, 60, 88, 40, "入力", "センサー・ボタン") + box(304, 40, 88, 40, "出力", "モーター・表示・音") + box(304, 110, 88, 40, "通信モジュール", "スマホ・サーバ")
    b += box(8, 212, 88, 32, "電池") + box(120, 212, 76, 32, "タイマ") + box(204, 212, 76, 32, "クロック")
    for d in ("M96,80 L110,80", "M288,60 L302,60", "M158,212 L158,202", "M242,212 L242,202"):
        b += f'<path d="{d}" class="s-ax" marker-end="url(#em)"/>'
    b += '<path d="M290,130 L302,130" class="s-ax" marker-end="url(#em)" marker-start="url(#em)"/>'
    return svg(400, 250, b, "組込みシステムの全体像")

def wmodel():
    b = arrow_defs("wm")
    def box(x, y, a, c, hot=False):
        return (f'<rect x="{x}" y="{y}" width="92" height="36" rx="6" class="{"f-oubg st-ou" if hot else "f-sheet3 st-line"}"/>'
                + text(x + 46, y + 15, a, "t-s f-ink", "middle") + text(x + 46, y + 28, c, "t-s f-ink3", "middle"))
    b += '<rect x="134" y="14" width="132" height="148" rx="10" class="f-oubg st-ou"/>'
    b += text(200, 34, "制御部", "t-m f-ink", "middle") + text(200, 50, "タイマを内蔵", "t-s f-ink3", "middle")
    for i, t in enumerate(["メインタスク", "センサータスク", "ポンプタスク", "カメラタスク", "通信タスク", "アイドルタスク"]):
        b += text(200, 70 + i * 15, t, "t-s f-ink2", "middle")
    b += box(8, 16, "土のセンサー", "乾き・湿り") + box(8, 70, "カメラ", "葉の写真") + box(8, 124, "ボタン", "手動で水やり")
    b += box(300, 16, "ポンプ", "水を出す") + box(300, 70, "通信モジュール", "スマホと無線") + box(300, 124, "電池", "2,000mAh")
    for d in ("M100,34 L132,34", "M100,88 L132,88", "M100,142 L132,142", "M266,34 L298,34"):
        b += f'<path d="{d}" class="s-ax" marker-end="url(#wm)"/>'
    b += '<path d="M268,88 L298,88" class="s-ax" marker-end="url(#wm)" marker-start="url(#wm)"/>'
    return svg(400, 172, b, "W機の構成")

def preempt():
    b = text(8, 34, "センサー（高）", "t-s f-ink") + text(8, 74, "カメラ（低）", "t-s f-ink")
    x0, k = 110, 7
    b += f'<path d="M{x0},92 L{x0 + 40 * k},92" class="s-ax"/>'
    for t in (0, 10, 20, 30, 40):
        b += f'<path d="M{x0 + t * k},92 L{x0 + t * k},96" class="s-ax"/>' + text(x0 + t * k, 108, str(t), "t-s f-ink3", "middle")
        if t < 40:
            b += f'<rect x="{x0 + t * k}" y="20" width="{2 * k}" height="20" rx="3" class="f-ou"/>'
    for t, w in ((2, 8), (12, 8), (22, 8), (32, 6)):
        b += f'<rect x="{x0 + t * k}" y="60" width="{w * k}" height="20" rx="3" class="f-sheet3 st-line"/>'
    b += text(x0 + 40 * k, 120, "ミリ秒", "t-s f-ink3", "end")
    b += text(x0 + 6 * k, 55, "止められる → 続きから", "t-s f-ink3 hand")
    return svg(400, 124, b, "優先度の高いタスクが割り込む")

def utilbar():
    x0, k = 20, 3
    b = f'<path d="M{x0 + 100 * k},14 L{x0 + 100 * k},128" class="s-dash"/>' + text(x0 + 100 * k, 10, "100%", "t-s f-ink3", "middle")
    def bar(y, segs, title, verdict, ok):
        s = text(x0, y - 5, title, "t-s f-ink hand")
        x = x0
        for name, v, hot in segs:
            s += f'<rect x="{x:.1f}" y="{y}" width="{v * k:.1f}" height="20" rx="3" class="{"f-oubg st-ou" if hot else "f-sheet3 st-line"}"/>'
            s += text(x + v * k / 2, y + 14, name, "t-s f-ink", "middle")
            x += v * k
        return s + text(x0, y + 35, verdict, "t-s f-ou" if ok else "t-s f-warn")
    b += bar(30, [("センサー", 20, False), ("ポンプ", 40, False), ("カメラ", 30, False)], "水やり＋ふつうの撮影", "20＋40＋30＝90% → 1倍のままで間に合う", True)
    b += bar(92, [("センサー", 20, False), ("ポンプ", 40, False), ("カメラ", 60, True)], "水やり＋高画質の撮影", "20＋40＋60＝120% → ✕。1.5倍にすると 120÷1.5＝80%", False)
    return svg(400, 134, b, "使用率を足して100%と比べる")

def wstate():
    b = arrow_defs("ws")
    for x, name, hot in ((16, "待機", False), (154, "水やり中", True), (292, "異常停止", False)):
        b += f'<rect x="{x}" y="20" width="92" height="38" rx="8" class="{"f-oubg st-ou" if hot else "f-sheet3 st-line"}"/>' + text(x + 46, 44, name, "t-m f-ink", "middle")
    b += '<path d="M108,32 L152,32" class="s-main" marker-end="url(#wso)"/>' + text(130, 26, "①", "t-s f-ou", "middle")
    b += '<path d="M154,48 L110,48" class="s-ax" marker-end="url(#ws)"/>' + text(130, 62, "②", "t-s f-ink2", "middle")
    b += '<path d="M246,39 L290,39" class="s-ax" marker-end="url(#ws)"/>' + text(268, 33, "③", "t-s f-ink2", "middle")
    return svg(400, 70, b, "W機の状態遷移図") + rows([
        ("① 「乾き」を受信", "ポンプを開始。タイマに30秒を設定", "イベント／処理", True, False),
        ("② 「湿り」を受信", "ポンプを停止。タイマを取り消す。スマホへ完了を送る", "", False, False),
        ("③ タイマ満了", "30秒たっても湿らない → ポンプを停止。スマホへ異常を送る", "", False, False)])

def wseq():
    b = arrow_defs("sq")
    xs = {"s": 52, "m": 156, "p": 260, "c": 348}
    for k, name in (("s", "センサー"), ("m", "メイン"), ("p", "ポンプ"), ("c", "通信")):
        x = xs[k]
        b += f'<rect x="{x - 40}" y="6" width="80" height="24" rx="6" class="{"f-oubg st-ou" if k == "m" else "f-sheet3 st-line"}"/>' + text(x, 22, name, "t-s f-ink", "middle")
        b += f'<path d="M{x},30 L{x},186" class="s-dash"/>'
    msgs = [("s", "m", "乾き"), ("m", "p", "開始"), ("p", "m", "開始完了"), ("s", "m", "湿り"), ("m", "p", "停止"), ("m", "c", "完了（日時・水やりの秒数）")]
    for i, (a, c, lab) in enumerate(msgs):
        y = 52 + i * 25
        x1, x2 = xs[a], xs[c]
        d = 3 if x2 > x1 else -3
        b += f'<path d="M{x1 + d},{y} L{x2 - d},{y}" class="s-main" marker-end="url(#sqo)"/>'
        b += text((x1 + x2) / 2 if i < 5 else 252, y - 5, lab, "t-s f-ink", "middle")
    b += text(8, 198, "上から下へ時間が進む。矢印は 送る側 → 受ける側", "t-s f-ink3")
    return svg(400, 204, b, "W機のシーケンス図")

def clockwake():
    return chain("", [
        ("止める", "クロックの供給を停止", "制御部も止まる"),
        ("起こせるのは", "自分のクロックで動く部品", "R6秋：通信部"),
        ("きっかけ", "外からのデータを受信", "クロック部に知らせる"),
        ("再開", "決まった時間のあとに再開", "R6秋：5ミリ秒後")])

def timerfig():
    return chain("", [
        ("元のクロック", "16MHz など", "1秒に何回刻むか"),
        ("分周", "1/32 などに落とす", "16MHz÷32＝500kHz"),
        ("カウント", "初期値から0まで減らす", "初期値＝周波数×時間"),
        ("0になったら", "割込み・リロード", "仕様によっては −1")])

def ringbuf():
    import math as _m
    cx, cy, r1, r2, n = 120, 100, 78, 46, 8
    b = arrow_defs("rb")
    for k in range(n):
        a0, a1 = -_m.pi / 2 + k * 2 * _m.pi / n, -_m.pi / 2 + (k + 1) * 2 * _m.pi / n
        pts = [(cx + r1 * _m.cos(a0), cy + r1 * _m.sin(a0)), (cx + r1 * _m.cos(a1), cy + r1 * _m.sin(a1)),
               (cx + r2 * _m.cos(a1), cy + r2 * _m.sin(a1)), (cx + r2 * _m.cos(a0), cy + r2 * _m.sin(a0))]
        cls = "f-ou" if k == 0 else ("f-oubg" if k in (1, 2, 3, 4, 5, 6, 7) else "f-sheet3")
        b += f'<path d="{path(pts)} Z" class="{cls} st-line"/>'
        am = (a0 + a1) / 2
        b += text(cx + (r1 + r2) / 2 * _m.cos(am), cy + (r1 + r2) / 2 * _m.sin(am) + 4, str(k), "t-s f-ink", "middle")
    b += text(cx, cy - 2, "1周したら", "t-s f-ink2", "middle") + text(cx, cy + 12, "先頭に戻る", "t-s f-ink2", "middle")
    b += text(214, 30, "書込み：0番に戻ってきた", "t-s f-ou")
    b += text(214, 46, "読込み：まだ0番を読んでいない", "t-s f-ink")
    b += text(214, 76, "→ 読む前に上書きされる", "t-m f-warn")
    b += text(214, 110, "対策の例", "t-s f-ink hand")
    b += text(214, 126, "・バッファを大きくする", "t-s f-ink2")
    b += text(214, 142, "・読む側の優先度を上げる", "t-s f-ink2")
    b += text(214, 158, "・満杯なら書込みを待たせる", "t-s f-ink2")
    return svg(370, 190, b, "リングバッファの上書き")

def chatter():
    c = 30
    b = text(10, 16, "センサーの出力", "t-s f-ink hand")
    vals = ["0", "1", "1", "1", "1", "1"]
    for i, v in enumerate(vals):
        x = 20 + i * (c + 14)
        b += f'<rect x="{x}" y="26" width="{c}" height="26" rx="4" class="{"f-ou" if i == 1 else ("f-oubg" if i > 1 else "f-sheet3")} st-line"/>'
        b += text(x + c / 2, 44, v, "t-m f-ink", "middle")
        b += text(x + c / 2, 68, "変化" if i == 1 else (f"{i - 1}回目" if i > 1 else "前"), "t-s f-ink3", "middle")
    b += text(20, 92, "5回続けて同じ値で確定 → 変化を見つけてから「あと4回」読む", "t-s f-ou")
    b += text(20, 108, "最短の時間 ＝ 4 × 読出し周期（5×ではない）", "t-s f-warn")
    return svg(300, 118, b, "ノイズ対策で何回も読む")

# ───────────────────────── P プロマネ ─────────────────────────
def adaptive():
    return columns(
        column("予測型（ウォーターフォール）", [tile("やることが最初に決まる", "要件が固まっている"), tile("計画どおりに進める", "変更はなるべく抑える"), tile("請負契約と相性がよい", "完成を約束できる")], note="移行・刷新・法対応など", center=True),
        column("適応型（アジャイル・PoC）", [tile("やってみないと分からない", "新しい市場・新しい技術", "o"), tile("短く作って確かめて直す", "仮説検証を繰り返す", "o"), tile("準委任契約と相性がよい", "完成を約束できない", "o")], note="R5秋〜R7秋で毎年これ", center=True))

def riskresp():
    return grid([
        tile("回避", "原因ごとなくす（やり方を変える・やめる）"),
        tile("軽減", "起きにくく・小さくする", "o"),
        tile("転嫁（移転）", "保険・契約で他に移す"),
        tile("受容（保有）", "何もしない。予備費を積むこともある", "o")], cols=2)

def ccpm():
    return rows([
        ("ふつうの計画", "作業ごとに余裕を足す → 余裕を全部使い切ってしまう（学生症候群・パーキンソンの法則）", "遅れる", False, False),
        ("CCPM", "作業ごとの余裕を削って、最後に<b>プロジェクトバッファ</b>、合流点に<b>合流バッファ</b>としてまとめる", "守れる", True, True)])

# ───────────────────────── M サービスマネジメント ─────────────────────────
def smflow():
    return chain("", [
        ("今すぐ戻す", "インシデント管理", "回避策でもいいから早く復旧"),
        ("原因をなくす", "問題管理", "根本原因・既知の誤り"),
        ("直すと決める", "変更管理", "RFC・承認・切り戻し計画"),
        ("本番に入れる", "リリース管理", "リリースノート・受入れ")])

def escalation():
    return columns(
        column("機能的エスカレーション", [tile("詳しい人・部署に回す", "1次 → 2次（技術担当）"), tile("知識・技術が足りないとき", tone="s")], center=True),
        column("階層的エスカレーション", [tile("上の立場の人に上げる", "担当 → 管理者", "o"), tile("影響が大きい・時間が掛かりすぎるとき", "判断・権限が要る", "s")], center=True))

# ───────────────────────── N ネットワーク ─────────────────────────
def nw3():
    return columns(
        column("① 経路を追う", [tile("どの機器を通る？", "図の上で指でなぞる", "o"), tile("毎回出る", tone="s")], center=True),
        column("② 設定を書く", [tile("IP・FW表・DNS・経路", "表と図の字句で穴埋め", "o"), tile("毎回出る", tone="s")], center=True),
        column("③ 障害の原因", [tile("IP重複・DNS・帯域", "「なぜ届かない／遅い」", "o"), tile("2回に1回", tone="s")], center=True))

def subnet():
    return (bits([("10101100", True), ("00010000", True), ("1000", True), ("0010", False), ("00000101", False)])
            + ends("← 前の20ビット＝ネットワーク部（/20）", "後ろの12ビット＝ホスト部 →", "o")
            + mono("172.16.130.5/20 → 3つ目の数 130 ＝ 1000 0010<br>"
                   "前の4ビット（1000＝128）だけ残す → ネットワークアドレス <b>172.16.128.0</b><br>"
                   "ホスト部を全部1 → ブロードキャスト <b>172.16.143.255</b>（128＋15＝143）<br>"
                   "使えるホスト数 ＝ 2¹² − 2 ＝ <b>4,094</b>"))

def napt():
    return chain("", [
        ("社内のPC", "192.168.1.10:50001", "プライベートIP"),
        ("NAPT（ルータ・FW）", "IPとポートを付け替える", "対応表を覚えておく"),
        ("インターネット", "200.a.b.1:60001", "グローバルIP1つを共有"),
        ("返事", "対応表を見て元に戻す", "宛先を 192.168.1.10 に")])

def dnsflow():
    return chain("", [
        ("PC", "www.example.jp は？", "まず社内のDNSへ"),
        ("キャッシュDNS", "覚えていれば即答", "なければ代わりに聞きに行く"),
        ("権威DNS", "そのドメインの原本", "IPアドレスを答える"),
        ("キャッシュDNS", "TTLの間だけ覚える", "TTLを過ぎたら聞き直す")])

def nwlayers():
    return (hrow(tile("MACアドレス", "隣の機器まで（L2）", "s"), tile("IPアドレス", "どの端末へ（L3）", "o s"), tile("ポート番号", "どのアプリへ（L4）", "s"), tile("中身", "URL・メール本文", "s"))
            + ends("← 外側の封筒ほど、近くの機器が見る", "内側ほど、奥の機器が見る →", "o")
            + rows([
                ("L2SW", "MACアドレスだけ見て、同じネットワークの中で届ける", "MAC", False, False),
                ("ルータ・L3SW", "IPアドレスを見て、別のネットワークへ渡す（経路表）", "IP", True, True),
                ("FW", "IPアドレスとポート番号を見て、通す・止める", "IP＋ポート", False, False),
                ("プロキシ・WAF", "中身（URL・HTTP）まで見る。代わりに通信し直す", "中身", False, False)]))

def proxyhop():
    return chain("", [
        ("区間①", "PC → プロキシ", "宛先はプロキシ"),
        ("プロキシ", "代わりに出し直す", "通信が2本に分かれる"),
        ("区間②", "プロキシ → 外", "送信元はプロキシ（NAPTならFWのIP）")])

def arpflow():
    return chain("", [
        ("PC", "「192.168.1.21 は誰？」", "全員に聞く（ブロードキャスト）"),
        ("持ち主", "「私です。MACは○○」", "本人だけが返事"),
        ("PC", "ARPテーブルに覚える", "IP → MAC の対応"),
        ("PC", "以後そのMAC宛てに送る", "重複していると別の機器に届く")])

def mailflow():
    return chain("", [
        ("送る人のPC", "自社のメールサーバへ", "587番＋認証"),
        ("自社のメールサーバ", "相手のドメインのMXを引く", "DNSで宛先サーバを探す"),
        ("相手のメールサーバ", "SMTPで受け取る", "25番"),
        ("受け取る人のPC", "取りに行く", "POP3・IMAP")])

def tcp3way():
    return chain("", [
        ("クライアント", "SYN", "つないでいい？"),
        ("サーバ", "SYN/ACK", "いいよ。こっちからもいい？"),
        ("クライアント", "ACK", "了解。ここから通信"),
        ("終わるとき", "FIN と ACK", "お互いに閉じる")])

def troubleshoot():
    return chain("", [
        ("①つながってる？", "ケーブル・無線・リンク", "ランプ・電波強度"),
        ("②IPは正しい？", "IP・マスク・GWの設定", "重複していないか"),
        ("③届く？", "ping・経路表", "FWで止められていないか"),
        ("④名前は引ける？", "nslookup・dig", "DNSの設定・止まっていないか"),
        ("⑤アプリは？", "ポート・サーバの状態", "混雑・負荷")])

# ───────────────────────── N モデルの会社（X社）─────────────────────────
# 箱の位置（x, y, 幅, 高さ, 名前, 補足）。補足はホスト部（区画の /24 と合わせてIPになる）
_XN = {
    "inet": (150, 6, 100, 26, "インターネット", ""),
    "fw":   (175, 50, 50, 24, "FW", ""),
    "l2d":  (58, 52, 56, 20, "L2SW0", ""),
    "web":  (8, 90, 70, 28, "Webサーバ", ".11"),
    "mail": (94, 90, 68, 28, "メール", ".12"),
    "px":   (8, 124, 70, 28, "プロキシ", ".13"),
    "dns":  (94, 124, 68, 28, "外部DNS", ".14"),
    "l3":   (172, 112, 56, 22, "L3SW1", ""),
    "wan":  (258, 112, 72, 22, "広域イーサ網", ""),
    "l3b":  (268, 46, 52, 20, "L3SW2", ""),
    "bpc":  (332, 46, 56, 20, "PC", ""),
    "l2a":  (198, 166, 56, 20, "L2SW1", ""),
    "pc":   (192, 198, 68, 28, "社員のPC", ".21〜"),
    "l2b":  (314, 166, 64, 20, "L2SW2", ""),
    "idns": (290, 198, 56, 28, "社内DNS", ".11"),
    "ap":   (350, 198, 42, 28, "業務", ".12"),
}
_XL = {
    "inet": "M200,32 L200,50",
    "dmz":  "M175,62 L114,62",
    "dv1":  "M86,72 L86,104",
    "dweb": "M86,104 L78,104",
    "dmail": "M86,104 L94,104",
    "dv2":  "M86,104 L86,138",
    "dpx":  "M86,138 L78,138",
    "ddns": "M86,138 L94,138",
    "core": "M200,74 L200,112",
    "wan":  "M228,123 L258,123",
    "wan2": "M294,112 L294,66",
    "br":   "M320,56 L332,56",
    "pcs":  "M200,134 L200,145 L226,145 L226,166",
    "pc":   "M226,186 L226,198",
    "srv":  "M200,134 L200,145 L346,145 L346,166",
    "idns": "M318,186 L318,198",
    "ap":   "M371,186 L371,198",
}

def _xmap(order=(), on=(), note=""):
    """order：通る順の箱（同じ箱を2回通ってもよい）／on：通る線"""
    hot = set(order)
    b = ('<rect x="4" y="42" width="162" height="134" rx="10" class="f-sheet st-line"/>'
         '<rect x="262" y="36" width="132" height="64" rx="10" class="f-sheet st-line"/>'
         '<rect x="176" y="156" width="106" height="100" rx="10" class="f-sheet st-line"/>'
         '<rect x="286" y="156" width="108" height="100" rx="10" class="f-sheet st-line"/>')
    b += text(12, 170, "DMZ　192.168.0.0/24", "t-s f-ink hand")
    b += text(270, 94, "営業所　10.2.1.0/24", "t-s f-ink hand")
    b += text(184, 250, "172.16.1.0/24", "t-s f-ink hand")
    b += text(294, 250, "172.16.2.0/24", "t-s f-ink hand")
    b += text(206, 96, "NAT", "t-s f-ink3")
    for k, d in _XL.items():
        b += f'<path d="{d}" class="{"s-main" if k in on else "s-ax"}"/>'
    for k, (x, y, w, h, name, sub) in _XN.items():
        fill = "f-oubg st-ou" if k in hot else ("f-oubg st-line" if k == "fw" else "f-sheet3 st-line")
        b += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" class="{fill}"/>'
        if sub:
            b += text(x + w / 2, y + h / 2 - 2, name, "t-s f-ink", "middle") + text(x + w / 2, y + h / 2 + 10, sub, "t-s f-ink3", "middle")
        else:
            b += text(x + w / 2, y + h / 2 + 4, name, "t-m f-ink" if k in ("inet", "fw") else "t-s f-ink", "middle")
    seen = {}
    for i, k in enumerate(order, 1):
        x, y, w, h = _XN[k][:4]
        n = seen.get(k, 0)
        seen[k] = n + 1
        cx, cy = x + w - 4 - n * 16, y + 2
        b += f'<circle cx="{cx}" cy="{cy}" r="7" class="f-ou"/>' + text(cx, cy + 4, str(i), "t-s f-bg", "middle")
    h = 262
    if note:
        b += text(200, 280, note, "t-s f-ou hand", "middle")
        h = 292
    return svg(400, h, b, "X社のネットワーク図")

def xmodel():
    return _xmap()

def xflow_ap():
    return _xmap(("pc", "l2a", "l3", "l2b", "ap"), ("pc", "pcs", "srv", "ap"), "別のネットワークへ行くので、出口（GW）のL3SW1を通る")

def xflow_br():
    return _xmap(("bpc", "l3b", "wan", "l3", "l2b", "ap"), ("br", "wan2", "wan", "srv", "ap"), "営業所のPCの出口（GW）はL3SW2。L3SW1ではない")

def xflow_web():
    return _xmap(("pc", "l2a", "l3", "fw", "l2d", "px", "l2d", "fw", "inet"), ("pc", "pcs", "core", "dmz", "dv1", "dv2", "dpx", "inet"),
                 "PC → プロキシで1本目が終わり、プロキシから2本目が出る")

def xflow_in():
    return _xmap(("inet", "fw", "l2d", "web"), ("inet", "dmz", "dv1", "dweb"), "FWを通る所で、宛先が 200.α.β.1 → 192.168.0.11 に変わる")

def xflow_mail():
    return _xmap(("inet", "fw", "l2d", "mail"), ("inet", "dmz", "dv1", "dmail"), "DNSでMX → A を引いてから、FWのNATを通ってメールサーバへ")

# ───────────────────────── K 経営戦略 ─────────────────────────
def kei3():
    return columns(
        column("① 道具の穴埋め", [tile("SWOT・5F・成長マトリクスなど", "用語の意味で選ぶ・埋める", "o"), tile("毎回出る", tone="s")], center=True),
        column("② 本文の字句を拾う記述", [tile("強み・機会・理由・狙い", "答えは本文の中にある", "o"), tile("毎回いちばん多い", tone="s")], center=True),
        column("③ 計算", [tile("利益・変動費率・回収期間・ROE", "式は数種類", "o"), tile("15回中5回", tone="s")], center=True))

def kpage():
    return rows([
        ("冒頭", "会社の紹介と、経営層の悩み（「〜が課題」「〜を目指す」）", "全部の前提", False, False),
        ("〔外部環境〕", "世の中・業界・競合・客の変化", "機会・脅威", True, True),
        ("〔内部環境〕", "自社の経営資源・得意なこと・できていないこと", "強み・弱み", True, True),
        ("〔戦略の策定〕", "表（SWOT・BSC・成長マトリクス）と下線", "道具の穴埋め", False, False),
        ("〔施策〕", "具体的な打ち手と下線", "狙い・理由・効果", True, True)])

def ymodel():
    return columns(
        column("仕入先", [tile("製粉会社・商社", "小麦・バター"), tile("小麦の値上がり", "脅威", "s")], center=True),
        column("Y社", [tile("自社工場", "生地をまとめて作る", "o"), tile("駅前の20店舗", "毎朝届いた生地を店で焼く", "o")], center=True),
        column("客", [tile("近所の家族・会社員", "看板の食パンのリピート客"), tile("健康志向・家での朝食", "機会", "s")], center=True),
        column("競合", [tile("コンビニ・他のパン屋", "高品質なパンが増えた"), tile("価格では勝てない", "脅威", "s")], center=True))

def envlayers():
    b = '<rect x="6" y="6" width="252" height="214" rx="12" class="f-sheet st-line"/>'
    b += text(14, 22, "マクロ環境（PEST）", "t-s f-ink hand") + text(14, 36, "政治・経済・社会・技術", "t-s f-ink3")
    b += '<rect x="20" y="44" width="224" height="170" rx="10" class="f-sheet3 st-line"/>'
    b += text(28, 60, "業界（ファイブフォース）", "t-s f-ink hand") + text(28, 74, "競争・新規参入・代替品・売り手・買い手", "t-s f-ink3")
    b += '<rect x="34" y="82" width="196" height="126" rx="10" class="f-sheet st-line"/>'
    b += text(42, 98, "市場と競合（3C）", "t-s f-ink hand") + text(42, 112, "顧客・競合・自社", "t-s f-ink3")
    b += '<rect x="48" y="120" width="168" height="80" rx="8" class="f-oubg st-ou"/>'
    b += text(132, 146, "自社", "t-m f-ink", "middle") + text(132, 162, "VRIO・バリューチェーン", "t-s f-ink2", "middle")
    b += text(132, 178, "経営資源と活動", "t-s f-ink3", "middle")
    b += '<path d="M262,8 L268,8 L268,114 L262,114" class="s-ax"/><path d="M262,122 L268,122 L268,198 L262,198" class="s-ax"/>'
    b += text(276, 42, "外部環境", "t-m f-ink") + text(276, 58, "自社では変えられない", "t-s f-ink3") + text(276, 76, "→ 機会 O・脅威 T", "t-s f-ou")
    b += text(276, 150, "内部環境", "t-m f-ink") + text(276, 166, "自社で変えられる", "t-s f-ink3") + text(276, 184, "→ 強み S・弱み W", "t-s f-ou")
    b += text(276, 216, "→ SWOTにまとめる", "t-s f-ink hand")
    return svg(392, 226, b, "環境分析の道具は外から中へ")

def fiveforces():
    return grid([
        blank(), tile("新規参入の脅威", "業界の外から入ってくる", "o"), blank(),
        tile("売り手の交渉力", "仕入先が強いと原価が上がる"), tile("業界内の競争", "同業者どうしの奪い合い", "oo"), tile("買い手の交渉力", "客が強いと値下げを迫られる"),
        blank(), tile("代替品の脅威", "別の物で同じ欲求を満たす", "o"), blank()], cols=3, center_wide=True)

def valuechain():
    b = text(8, 14, "支援活動", "t-s f-ink hand")
    for i, name in enumerate(["全般管理（経営・経理など）", "人事・労務管理", "技術開発", "調達"]):
        y = 20 + i * 23
        b += f'<rect x="8" y="{y}" width="284" height="19" rx="4" class="f-sheet3 st-line"/>' + text(16, y + 13, name, "t-s f-ink")
    b += text(8, 124, "主活動", "t-s f-ink hand")
    w = (284 - 4 * 3) / 5
    mains = [(("購買", "物流"), False), (("製造",), True), (("出荷", "物流"), True), (("販売・", "マーケ", "ティング"), True), (("サービス",), False)]
    for i, (lines, hot) in enumerate(mains):
        x = 8 + i * (w + 3)
        b += f'<rect x="{x:.1f}" y="130" width="{w:.1f}" height="72" rx="6" class="{"f-oubg st-ou" if hot else "f-sheet3 st-line"}"/>'
        y0 = 170 - (len(lines) - 1) * 7
        for j, s in enumerate(lines):
            b += text(x + w / 2, y0 + j * 14, s, "t-s f-ink", "middle")
    b += '<path d="M296,20 L334,20 L374,111 L334,202 L296,202 Z" class="f-oubg st-ou"/>'
    b += text(334, 108, "マージン", "t-m f-ou", "middle") + text(334, 124, "価値−コスト", "t-s f-ink2", "middle")
    return svg(380, 210, b, "バリューチェーン")

def vrio():
    return rows([
        ("V 経済価値", "その資源で、機会を生かしたり脅威を防いだりできるか", "No → 競争劣位", False, False),
        ("R 希少性", "同じ資源を持つ会社は少ないか", "No → 競争均衡", False, False),
        ("I 模倣困難性", "ほかの会社がまねしにくいか（お金・時間・特許）", "No → 一時的な優位", False, False),
        ("O 組織", "その資源を生かす体制・仕組みがあるか", "全部Yes → 持続的な優位", True, True)])

def crossswot():
    return grid([
        blank(), tile("機会 O", "外の追い風"), tile("脅威 T", "外の向かい風"),
        tile("強み S", "自社の武器"), tile("SO 積極化", "強みで機会をつかむ", "oo"), tile("ST 差別化", "強みで脅威をかわす", "o"),
        tile("弱み W", "自社の課題"), tile("WO 改善", "弱みを直して機会を取る", "o"), tile("WT 防衛・撤退", "最悪の事態を避ける")], cols=3)

def economies():
    return rows([
        ("規模の経済", "<b>同じ物</b>を<b>たくさん</b>作る・買う → 1個あたりが安くなる", "量", True, False),
        ("範囲の経済", "<b>同じ設備・ノウハウ</b>で<b>別の物</b>も作る → 別々にやるより安い", "種類", True, False),
        ("シナジー", "<b>事業どうし</b>を組み合わせる → 1＋1＞2（相乗効果）", "組合せ", True, False),
        ("経験曲線", "作った<b>累計</b>が増えて慣れる → コストが下がる", "累計", False, False)])

def ppm():
    b = arrow_defs("pm")
    b += '<rect x="58" y="18" width="134" height="92" rx="8" class="f-sheet3 st-line"/>'
    b += '<rect x="196" y="18" width="136" height="92" rx="8" class="f-sheet3 st-line"/>'
    b += '<rect x="58" y="114" width="134" height="92" rx="8" class="f-oubg st-ou"/>'
    b += '<rect x="196" y="114" width="136" height="92" rx="8" class="f-sheet3 st-line"/>'
    b += text(66, 36, "花形", "t-m f-ink") + text(66, 52, "稼ぐが投資も要る", "t-s f-ink2") + text(66, 100, "Y社：サンドイッチ", "t-s f-ink3")
    b += text(204, 36, "問題児", "t-m f-ink") + text(204, 52, "投資して育てるか決める", "t-s f-ink2") + text(324, 100, "Y社：低糖質パン", "t-s f-ink3", "end")
    b += text(66, 150, "金のなる木", "t-m f-ou") + text(66, 166, "稼いだお金を回す", "t-s f-ink2") + text(66, 196, "Y社：看板の食パン", "t-s f-ink3")
    b += text(204, 150, "負け犬", "t-m f-ink") + text(204, 166, "撤退・売却を考える", "t-s f-ink2") + text(204, 196, "Y社：菓子パン", "t-s f-ink3")
    b += '<path d="M168,128 L226,88" class="s-main" marker-end="url(#pmo)"/>'
    b += text(52, 30, "高", "t-s f-ink3", "end") + text(52, 204, "低", "t-s f-ink3", "end")
    b += text(22, 112, "市場成長率", "t-s f-ink3", "middle", 'transform="rotate(-90 22 112)"')
    b += text(64, 222, "高", "t-s f-ink3") + text(330, 222, "低", "t-s f-ink3", "end") + text(195, 222, "相対的な市場シェア", "t-s f-ink3", "middle")
    return svg(340, 228, b, "PPM")

def stp():
    return chain("", [
        ("S セグメンテーション", "市場を切り分ける", "年齢・地域・好み"),
        ("T ターゲティング", "狙う層を決める", "ターゲットセグメント"),
        ("P ポジショニング", "立ち位置を決める", "競合とどう違うか"),
        ("4P", "売り方を決める", "製品・価格・流通・販促")])

def posmap():
    b = ""
    for x0, title, cls in ((6, "よい軸：関係のない2つ", "t-s f-ou"), (198, "だめな軸：相関が強い2つ", "t-s f-warn")):
        cx = x0 + 89
        b += f'<rect x="{x0}" y="22" width="178" height="170" rx="10" class="f-sheet st-line"/>'
        b += text(cx, 14, title, cls, "middle")
        b += f'<path d="M{x0 + 10},107 L{x0 + 168},107" class="s-ax"/><path d="M{cx},30 L{cx},184" class="s-ax"/>'
        b += text(x0 + 12, 120, "安い", "t-s f-ink3") + text(x0 + 166, 120, "高い", "t-s f-ink3", "end")
    b += text(99, 42, "健康によい", "t-s f-ink3") + text(99, 182, "ふつう", "t-s f-ink3")
    b += '<circle cx="138" cy="60" r="6" class="f-ou"/>' + text(138, 80, "Y社の新商品", "t-s f-ou", "middle")
    b += '<circle cx="40" cy="160" r="5" class="f-ink3"/>' + text(40, 150, "コンビニ", "t-s f-ink2", "middle")
    b += '<circle cx="150" cy="150" r="5" class="f-ink3"/>' + text(150, 140, "高級パン店", "t-s f-ink2", "middle")
    b += text(48, 66, "空いている", "t-s f-ink3 hand", "middle")
    b += text(291, 42, "高級感", "t-s f-ink3") + text(291, 182, "低い", "t-s f-ink3")
    b += '<path d="M212,176 L366,38" class="s-dash"/>'
    for x, y in ((226, 160), (256, 134), (300, 94), (330, 68), (352, 50)):
        b += f'<circle cx="{x}" cy="{y}" r="5" class="f-ink3"/>'
    b += text(287, 206, "斜めに1列 → 違いが見えない", "t-s f-warn", "middle")
    return svg(382, 212, b, "ポジショニングマップの軸")

def aisas():
    return rows([
        ("注意 Attention", "広告・SNS・店の前で知る", "", False, False),
        ("興味 Interest", "気になる", "", False, False),
        ("検索 Search", "スマホで調べる・口コミを見る", "H30春", True, True),
        ("行動 Action", "買う・店に行く", "", False, False),
        ("共有 Share", "SNSに写真を載せる・人にすすめる（拡散）", "H30春", True, True)])

def bmc():
    return rows([
        ("顧客セグメント", "誰に売るか", "", False, False),
        ("価値提案", "どんな価値を届けるか", "", False, False),
        ("チャネル", "どこを通して届けるか", "R4秋：販売店", True, True),
        ("顧客との関係", "どう付き合い続けるか", "", False, False),
        ("収益の流れ", "どうやってお金をもらうか", "R4秋：サブスク", True, True),
        ("主要なリソース", "何を使うか（人・技術・設備）", "", False, False),
        ("主要な活動", "何をするか", "R4秋：プロモーション", True, True),
        ("主要なパートナー", "誰と組むか", "", False, False),
        ("コスト構造", "何にお金がかかるか", "", False, False)])

def bsc():
    b = arrow_defs("bs")
    goals = [("財務", "営業利益を伸ばす", "KPI：営業利益率", False),
             ("顧客", "リピート客を増やす", "KPI：リピート率", True),
             ("業務プロセス", "売れ残りを減らす", "KPI：廃棄率", False),
             ("学習と成長", "職人の技術をそろえる", "KPI：技能テストの合格者数", False)]
    for i, (name, goal, kpi, hot) in enumerate(goals):
        y = 6 + i * 58
        b += f'<rect x="6" y="{y}" width="88" height="50" rx="8" class="f-sheet3 st-line"/>' + text(50, y + 29, name, "t-s f-ink", "middle")
        b += f'<rect x="112" y="{y + 4}" width="208" height="42" rx="8" class="{"f-oubg st-ou" if hot else "f-sheet st-line"}"/>'
        b += text(216, y + 22, goal, "t-s f-ink", "middle") + text(216, y + 38, kpi, "t-s f-ou", "middle")
        if i:
            b += f'<path d="M216,{y + 4} L216,{y - 12}" class="s-main" marker-end="url(#bso)"/>'
    b += '<path d="M346,222 L346,24" class="s-ax" marker-end="url(#bs)"/>'
    b += text(352, 20, "結果", "t-s f-ou") + text(352, 228, "原因", "t-s f-ink3")
    return svg(384, 234, b, "BSCの戦略マップ")

def spc():
    b = arrow_defs("sp")
    top = [("社内の", "サービス品質"), ("従業員", "満足度"), ("定着率・", "スキル"), ("顧客への", "サービス品質")]
    bot = [("顧客", "満足度"), ("顧客", "ロイヤルティ"), ("成長・", "利益")]
    def box(x, y, lines, hot):
        s = f'<rect x="{x}" y="{y}" width="84" height="44" rx="8" class="{"f-oubg st-ou" if hot else "f-sheet3 st-line"}"/>'
        return s + text(x + 42, y + 19, lines[0], "t-s f-ink", "middle") + text(x + 42, y + 34, lines[1], "t-s f-ink", "middle")
    for i, ln in enumerate(top):
        x = 8 + i * 96
        b += box(x, 22, ln, i == 1)
        if i:
            b += f'<path d="M{x - 12},44 L{x - 1},44" class="s-main" marker-end="url(#spo)"/>'
    b += '<path d="M338,66 L338,111" class="s-main" marker-end="url(#spo)"/>'
    for i, ln in enumerate(bot):
        x = 296 - i * 96
        b += box(x, 112, ln, i == 0)
        if i:
            b += f'<path d="M{x + 96},134 L{x + 85},134" class="s-main" marker-end="url(#spo)"/>'
    b += '<path d="M104,134 L50,134 L50,67" class="s-ax" marker-end="url(#sp)"/>'
    b += text(58, 100, "利益を社内に回す", "t-s f-ink3")
    b += text(8, 14, "従業員の側", "t-s f-ink hand") + text(384, 174, "顧客の側", "t-s f-ink hand", "end")
    return svg(392, 180, b, "サービスプロフィットチェーン")

def seci():
    b = arrow_defs("sc")
    q = [(8, 8, "共同化", "暗黙知 → 暗黙知", "隣で一緒に働いて", "コツを覚える"),
         (178, 8, "表出化", "暗黙知 → 形式知", "コツを言葉・図に", "書き出す"),
         (178, 124, "連結化", "形式知 → 形式知", "メモを集めて", "マニュアルにまとめる"),
         (8, 124, "内面化", "形式知 → 暗黙知", "マニュアルで練習して", "自分の技にする")]
    for i, (x, y, name, conv, e1, e2) in enumerate(q):
        b += f'<rect x="{x}" y="{y}" width="150" height="96" rx="10" class="f-sheet3 st-line"/>'
        b += text(x + 10, y + 22, name, "t-m f-ink") + text(x + 10, y + 40, conv, "t-s f-ou")
        b += text(x + 10, y + 62, e1, "t-s f-ink2") + text(x + 10, y + 78, e2, "t-s f-ink2")
        b += f'<circle cx="{x + 136}" cy="{y + 16}" r="8" class="f-ou"/>' + text(x + 136, y + 20, str(i + 1), "t-s f-bg", "middle")
    for d in ("M158,56 L176,56", "M253,104 L253,122", "M178,172 L160,172", "M83,124 L83,106"):
        b += f'<path d="{d}" class="s-main" marker-end="url(#sco)"/>'
    return svg(336, 228, b, "SECIモデル")

def fishbone():
    b = arrow_defs("fb")
    b += '<path d="M10,75 L244,75" class="s-main" marker-end="url(#fbo)"/>'
    b += '<rect x="246" y="55" width="98" height="40" rx="8" class="f-oubg st-ou"/>'
    b += text(295, 72, "特性（結果）", "t-s f-ink3", "middle") + text(295, 88, "待ち時間が長い", "t-s f-ink", "middle")
    for (x0, y0), lab, ly in (((40, 18), "店舗", 12), ((170, 18), "メニュー", 12), ((40, 132), "人", 146), ((170, 132), "手順", 146)):
        b += f'<path d="M{x0},{y0} L{x0 + 40},75" class="s-ax"/>' + text(x0, ly, lab, "t-s f-ink hand", "middle")
    b += text(62, 38, "客席を増やせない", "t-s f-ou") + text(70, 54, "← 増改築が難しい", "t-s f-ink2")
    b += text(190, 112, "原因（要因）を骨に書く", "t-s f-ink3")
    return svg(350, 152, b, "特性要因図")

def abc():
    vals = [35, 25, 10, 10, 8, 5, 4, 3]
    b = '<path d="M40,30 L40,180 L340,180" class="s-ax"/>'
    b += '<path d="M40,75 L340,75" class="s-dash"/><path d="M40,45 L340,45" class="s-dash"/>'
    b += text(344, 79, "70%", "t-s f-ink3") + text(344, 49, "90%", "t-s f-ink3")
    b += text(36, 34, "100%", "t-s f-ink3", "end") + text(36, 184, "0", "t-s f-ink3", "end")
    cum, pts = 0, []
    for i, v in enumerate(vals):
        x = 40 + i * 37.5 + 5.75
        cls = "f-oubg st-ou" if i < 3 else ("f-sheet3 st-line" if i < 5 else "f-sheet st-line")
        b += f'<rect x="{x:.1f}" y="{180 - v * 1.5:.1f}" width="26" height="{v * 1.5:.1f}" class="{cls}"/>'
        b += text(x + 13, 194, str(i + 1), "t-s f-ink3", "middle")
        cum += v
        pts.append((x + 13, 180 - cum * 1.5))
    b += f'<path d="{path(pts)}" class="s-main" fill="none"/>'
    for x, y in pts:
        b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" class="f-ou"/>'
    b += text(pts[1][0] - 8, pts[1][1] - 6, "累積", "t-s f-ou", "end")
    b += text(96, 208, "A", "t-m f-ou", "middle") + text(190, 208, "B", "t-m f-ink", "middle") + text(284, 208, "C", "t-m f-ink3", "middle")
    return svg(372, 214, b, "ABC分析")

def bep():
    b = '<path d="M40,18 L40,200 L326,200" class="s-ax"/>'
    b += '<path d="M40,146 L320,146" class="s-dash"/>'
    b += '<path d="M40,146 L320,74" class="s-main"/>'
    b += '<path d="M40,200 L320,20" class="s-main"/>'
    b += '<circle cx="180" cy="110" r="4" class="f-ou"/>'
    b += text(188, 126, "損益分岐点", "t-s f-ou") + text(188, 140, "売上500万円", "t-s f-ou")
    b += text(290, 64, "利益", "t-m f-ou", "middle") + text(72, 168, "損失", "t-s f-warn", "middle")
    b += text(316, 14, "売上高の線", "t-s f-ou", "end") + text(320, 98, "総費用", "t-s f-ink2", "end")
    b += text(320, 160, "固定費 300", "t-s f-ink3", "end")
    b += text(44, 14, "金額（万円）", "t-s f-ink3")
    b += text(40, 214, "0", "t-s f-ink3", "middle") + text(180, 214, "500", "t-s f-ink3", "middle") + text(320, 214, "1,000", "t-s f-ink3", "middle")
    b += text(110, 214, "売上高 →", "t-s f-ink3", "middle")
    return svg(340, 220, b, "損益分岐点")

def payback():
    cum = [-1000, -700, -300, 200]
    b = '<path d="M24,40 L324,40" class="s-ax"/>' + text(20, 44, "0", "t-s f-ink3", "end")
    pts = []
    for i, v in enumerate(cum):
        cx = 70 + i * 70
        h = abs(v) * 0.12
        y = 40 if v < 0 else 40 - h
        b += f'<rect x="{cx - 18}" y="{y:.1f}" width="36" height="{h:.1f}" rx="3" class="{"f-sheet3 st-line" if v < 0 else "f-oubg st-ou"}"/>'
        lab = f"{v:+,}".replace("-", "−")
        b += text(cx, 40 + h + 14, lab, "t-s f-ink2", "middle") if v < 0 else text(cx + 22, 30, lab, "t-s f-ou")
        b += text(cx, 196, ["投資時", "1年目", "2年目", "3年目"][i], "t-s f-ink3", "middle")
        pts.append((cx, 40 + h if v < 0 else 40 - h))
    b += f'<path d="{path(pts)}" class="s-dash" fill="none"/>'
    b += '<circle cx="252" cy="40" r="4" class="f-ou"/>' + text(252, 58, "2.6年", "t-m f-ou", "middle")
    b += text(24, 14, "累計のキャッシュフロー（万円）", "t-s f-ink3")
    return svg(340, 202, b, "投資の回収期間")
