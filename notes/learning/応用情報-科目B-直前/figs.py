# -*- coding: utf-8 -*-
"""応用情報 科目B 直前 の図。部品は engine/figkit.py（全ノート共通）。ここには中身（文字・数字・並び）だけを書く"""
from figkit import *  # noqa: F401,F403


def _box(x, y, w, h, a, c="", hot=False):
    """箱1つ（上に名前、下に小さい補足）"""
    cls = "f-oubg st-ou" if hot else "f-sheet3 st-line"
    b = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" class="{cls}"/>'
    b += text(x + w / 2, y + (h / 2 - 2 if c else h / 2 + 4), a, "t-s f-ink", "middle")
    if c:
        b += text(x + w / 2, y + h / 2 + 12, c, "t-s f-ink3", "middle")
    return b


# ───────────────────────── R1 答え方 ─────────────────────────
def cause3():
    return chain("", [
        ("根っこ（遠い）", "Aレコードが書き換えられた", "ここまで戻らない"),
        ("途中", "PCに偽のIPが返った", ""),
        ("1つ手前", "顧客が偽サイトに誘導された", "これを書く"),
        ("聞かれた現象", "本物のサーバにアクセスが来ない", "")])


# ───────────────────────── S1 セキュリティ ─────────────────────────
def pwgrid():
    """ID×パスワードのマス目。どのマスを試すかで攻撃の名前が決まる"""
    c, rows_, cols_ = 14, 4, 5
    def g(ox, title, cells, l1, l2):
        b = text(ox + cols_ * c / 2, 14, title, "t-s f-ink hand", "middle")
        for r in range(rows_):
            for k in range(cols_):
                on = (r, k) in cells
                b += f'<rect x="{ox + k * c}" y="{24 + r * c}" width="{c - 2}" height="{c - 2}" rx="2" class="{"f-ou" if on else "f-sheet3"} st-line"/>'
        b += text(ox + cols_ * c / 2, 24 + rows_ * c + 16, l1, "t-s f-ink2", "middle")
        b += text(ox + cols_ * c / 2, 24 + rows_ * c + 30, l2, "t-s f-ou", "middle")
        return b
    b = text(2, 34, "ID", "t-s f-ink3") + text(4, 48, "↓", "t-s f-ink3")
    b += g(26, "辞書・総当たり", {(0, k) for k in range(5)}, "1つのIDに何回も", "ロックで止まる")
    b += g(160, "リバースブルートフォース", {(r, 1) for r in range(4)}, "1つのパスワードを全IDに", "ロックが効かない")
    b += g(300, "パスワードスプレー", {(r, 1) for r in range(4)} | {(r, 3) for r in range(4)}, "数個を全IDに", "しきい値に届かない")
    b += text(26, 132, "横＝試すパスワード、縦＝ID。オレンジ＝実際に試すマス", "t-s f-ink3")
    return svg(400, 140, b, "パスワード攻撃の違い")


def dnsattack():
    b = arrow_defs("dn")
    b += _box(300, 6, 94, 28, "攻撃者", hot=True)
    b += _box(6, 80, 90, 40, "顧客のPC", "正しいURLを入力")
    b += _box(150, 80, 100, 40, "キャッシュDNS", "TTLの間 覚える")
    b += _box(300, 80, 94, 40, "権威DNS", "対応表が偽に", hot=True)
    b += _box(6, 160, 90, 36, "偽サイト", "感染する", hot=True)
    b += _box(150, 160, 130, 36, "本物のWebサーバ", "アクセスが来ない")
    b += '<path d="M347,34 L347,78" class="s-main" marker-end="url(#dno)"/>' + text(355, 60, "①", "t-s f-ou")
    b += '<path d="M96,92 L148,92" class="s-ax" marker-end="url(#dn)"/>' + text(122, 88, "②", "t-s f-ink2", "middle")
    b += '<path d="M250,92 L298,92" class="s-ax" marker-end="url(#dn)"/>' + text(274, 88, "②", "t-s f-ink2", "middle")
    b += '<path d="M300,110 L252,110" class="s-main" marker-end="url(#dno)"/>' + text(274, 126, "③", "t-s f-ou", "middle")
    b += '<path d="M150,110 L98,110" class="s-main" marker-end="url(#dno)"/>' + text(122, 126, "③", "t-s f-ou", "middle")
    b += '<path d="M51,120 L51,158" class="s-main" marker-end="url(#dno)"/>' + text(59, 144, "④", "t-s f-ou")
    return svg(400, 202, b, "Aレコードの改ざんで偽サイトに誘導される流れ")


# ───────────────────────── N1 ネットワーク ─────────────────────────
def dhcprelay():
    return chain("", [
        ("PC", "IPをください", "ブロードキャストで出す"),
        ("L3SW", "リレーエージェントが受ける", "ユニキャストに変えて転送"),
        ("DHCPサーバ", "別のセグメントにいる", "IPアドレスを返す")])


def vlanports():
    b = _box(150, 6, 100, 36, "ルータ2", "来訪者の出口", hot=True)
    b += _box(6, 76, 100, 36, "L3SW", "社内LANの入口")
    b += _box(150, 76, 100, 36, "L2SW8", "来訪エリア用")
    b += _box(110, 146, 70, 28, "AP") + _box(220, 146, 70, 28, "AP")
    b += '<path d="M200,42 L200,76" class="s-main"/>' + text(208, 63, "a：VLAN100だけ → 1つ", "t-s f-ou")
    b += '<path d="M106,94 L150,94" class="s-ax"/>' + text(6, 128, "b：VLAN10〜50 → 複数", "t-s f-ink")
    b += '<path d="M185,112 L145,146" class="s-ax"/>' + text(172, 138, "c", "t-s f-ink")
    b += '<path d="M215,112 L255,146" class="s-ax"/>' + text(228, 138, "d", "t-s f-ink", "end")
    b += text(200, 192, "c・d：社員も来訪者も通る → VLAN10〜50 と 100 → 複数", "t-s f-ink", "middle")
    return svg(400, 200, b, "L2SW8のポートごとのVLAN")


# ───────────────────────── E1 組込み ─────────────────────────
def utilbar3():
    x0, k = 20, 2
    b = text(x0 + 100 * k, 10, "100%", "t-s f-ink3", "middle")
    def bar(y, segs, title, verdict):
        s = f'<path d="M{x0 + 100 * k},{y - 8} L{x0 + 100 * k},{y + 24}" class="s-dash"/>' + text(x0, y - 5, title, "t-s f-ink hand")
        x, tot = x0, sum(v for _, v in segs)
        for i, (name, v) in enumerate(segs):
            hot = tot > 100 and i == len(segs) - 1
            if hot:
                s += f'<rect x="{x:.1f}" y="{y}" width="{v * k:.1f}" height="20" rx="3" class="f-sheet"/>'
            s += f'<rect x="{x:.1f}" y="{y}" width="{v * k:.1f}" height="20" rx="3" class="{"f-oubg st-ou" if hot else "f-sheet3 st-line"}"/>'
            s += text(x + v * k / 2, y + 14, name, "t-s f-ink", "middle")
            x += v * k
        return s + text(x0, y + 35, verdict, "t-s f-ou")
    b += bar(30, [("スピーカー 68", 68), ("マイク 50", 50), ("特定語検出 50", 50)], "音源再生＋音声アシスト", "168% → 1.5倍は112%で✕、2倍は84%で○ → 答えは 2")
    b += bar(88, [("スピーカー 68", 68), ("マイク 50", 50)], "音源再生＋ノイズキャンセル", "118% → 1.5倍で79% → 答えは 1.5")
    b += bar(146, [("", 10), ("マイク 50", 50)], "通話（スピーカー10 ＋ マイク50）", "60% → 1倍で○。0.5倍は120%で✕ → 答えは 1")
    return svg(400, 190, b, "使用率を足して100%と比べる")


def echo():
    b = arrow_defs("ec")
    b += _box(10, 60, 80, 36, "ロボット", "出した瞬間")
    b += _box(150, 60, 80, 36, "ロボット", "戻った瞬間", hot=True)
    b += _box(330, 30, 60, 66, "障害物")
    b += '<path d="M86,60 L86,40 L328,40" class="s-main" marker-end="url(#eco)"/>' + text(200, 34, "行き：1 ＋ 0.5t", "t-s f-ou", "middle")
    b += '<path d="M330,84 L232,84" class="s-ax" marker-end="url(#ec)"/>' + text(281, 78, "帰り：1m", "t-s f-ink", "middle")
    b += '<path d="M90,78 L148,78" class="s-dash" marker-end="url(#ec)"/>' + text(119, 72, "前進", "t-s f-ink3", "middle")
    for x in (90, 230, 330):
        b += f'<path d="M{x},106 L{x},118" class="s-ax"/>'
    b += '<path d="M90,112 L330,112" class="s-ax"/>'
    b += text(160, 132, "0.5t（進んだ分）", "t-s f-ink2", "middle") + text(280, 132, "1m", "t-s f-ink2", "middle")
    b += text(200, 154, "音が進んだ距離：340t ＝（1 ＋ 0.5t）＋ 1", "t-s f-ink", "middle")
    return svg(400, 162, b, "前進するロボットの超音波の行きと帰り")


def resend():
    return rows([
        ("① 指示", "アプリ → 機械", "10ミリ秒", False, False),
        ("② 処理（失敗）", "失敗でも時間はかかる", "1秒", True, True),
        ("③ 応答", "機械 → アプリ（結果＝失敗）", "10ミリ秒", False, False),
        ("④ 再送まで待つ", "", "0.5秒", True, True),
        ("⑤ 指示", "もう一度送る", "10ミリ秒", False, False),
        ("⑥ 処理（成功）", "", "1秒", False, False),
        ("⑦ 応答", "機械 → アプリ（結果＝成功）", "10ミリ秒", False, False),
        ("合計", "10ミリ秒 × 4 ＋ 1秒 × 2 ＋ 0.5秒", "2.54秒", True, True)])


# ───────────────────────── M1 サービスマネジメント ─────────────────────────
def cloud():
    cols = [("オンプレ", 5), ("IaaS", 3), ("PaaS", 1), ("SaaS", 0)]  # 上から何段目までが利用者か
    layers_ = ["アプリ・データ", "ミドルウェア", "OS", "仮想化の基盤", "機器・設備"]
    b = ""
    for j, (name, _) in enumerate(cols):
        b += text(92 + j * 78 + 35, 14, name, "t-s f-ink hand", "middle")
    for i, lay in enumerate(layers_):
        y = 24 + i * 24
        b += text(6, y + 14, lay, "t-s f-ink2")
        for j, (_, n) in enumerate(cols):
            mine = i < n
            x = 92 + j * 78
            b += f'<rect x="{x}" y="{y}" width="70" height="20" rx="4" class="{"f-oubg st-ou" if mine else "f-sheet3 st-line"}"/>'
            b += text(x + 35, y + 14, "利用者" if mine else "事業者", "t-s f-ou" if mine else "t-s f-ink3", "middle")
    return svg(400, 148, b, "クラウドの管理の分担")
