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
        column("盗んだ攻撃者は？", [tile("総当たりで計算したい", "s"), tile("ペッパーが無いので計算できない", "", "o")], center=True))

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
        column("① 計算", [tile("データ量・タイマ・電池", "式を立てて単位をそろえる", "o"), tile("毎回1〜2問", "s")], center=True),
        column("② 状態とタスク", [tile("状態遷移図・シーケンス図", "表の字句で穴埋め", "o"), tile("毎回1〜2問", "s")], center=True),
        column("③ 競合と上書き", [tile("同時に起きる・上書きされる", "不具合の原因を書く", "o"), tile("2回に1回", "s")], center=True))

def taskstate():
    return chain("", [
        ("休止", "まだ起動していない", "生成される前"),
        ("実行可能", "動ける。CPUの順番待ち", "優先度の高い順に"),
        ("実行", "CPUを使って動いている", "1つのCPUで1つだけ"),
        ("待ち", "何か（時間・通知）を待つ", "来たら実行可能へ")])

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
        column("機能的エスカレーション", [tile("詳しい人・部署に回す", "1次 → 2次（技術担当）"), tile("知識・技術が足りないとき", "s")], center=True),
        column("階層的エスカレーション", [tile("上の立場の人に上げる", "担当 → 管理者", "o"), tile("影響が大きい・時間が掛かりすぎるとき", "判断・権限が要る", "s")], center=True))

# ───────────────────────── N ネットワーク ─────────────────────────
def nw3():
    return columns(
        column("① 経路を追う", [tile("どの機器を通る？", "図の上で指でなぞる", "o"), tile("毎回出る", "s")], center=True),
        column("② 設定を書く", [tile("IP・FW表・DNS・経路", "表と図の字句で穴埋め", "o"), tile("毎回出る", "s")], center=True),
        column("③ 障害の原因", [tile("IP重複・DNS・帯域", "「なぜ届かない／遅い」", "o"), tile("2回に1回", "s")], center=True))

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
