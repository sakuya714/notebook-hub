# -*- coding: utf-8 -*-
"""Python機械学習（第1〜2章）の図。数字は全部ここで計算して描く（手で書いた絵は、花・分類の小さい絵だけ）。
色の約束：丸＝クラス0（青緑）／三角＝クラス1（オレンジ）／緑＝探しているもの（線・w・b）と、その動き／珊瑚＝外れ。"""
import math
import random
from figkit import svg, text, path, arrow_defs

# Iris の（がくの長さ, 花びらの長さ）。単位は mm（cm の10倍の整数）
_SETOSA = "51,14 49,14 47,13 46,15 50,14 54,17 46,14 50,15 44,14 49,15 54,15 48,16 48,14 43,11 58,12 57,15 54,13 51,14 57,17 51,15 54,17 51,15 46,10 51,17 48,19 50,16 50,16 52,15 52,14 47,16 48,16 54,15 52,15 55,14 49,15 50,12 55,13 49,15 44,13 51,15 50,13 45,13 44,13 50,16 51,19 48,14 51,16 46,14 53,15 50,14"
_VERSI = "70,47 64,45 69,49 55,40 65,46 57,45 63,47 49,33 66,46 52,39 50,35 59,42 60,40 61,47 56,36 67,44 56,45 58,41 62,45 56,39 59,48 61,40 63,49 61,47 64,43 66,44 68,48 67,50 60,45 57,35 55,38 55,37 58,39 60,51 54,45 60,45 67,47 63,44 56,41 55,40 55,44 61,46 58,40 50,33 56,42 57,42 57,42 62,43 51,30 57,41"


def _pts(s):
    return [tuple(int(v) / 10 for v in p.split(",")) for p in s.split()]


_X = _pts(_SETOSA) + _pts(_VERSI)
_Y = [0] * 50 + [1] * 50


# ───── 計算（公式コードと同じ手順）─────
def _perceptron(X, Y, w, b, eta, epochs):
    """1件ずつ見て、外れたら直す。周ごとの外れた回数も返す"""
    errs = []
    for _ in range(epochs):
        e = 0
        for x, y in zip(X, Y):
            u = eta * (y - (w[0] * x[0] + w[1] * x[1] + b >= 0))
            w, b, e = (w[0] + u * x[0], w[1] + u * x[1]), b + u, e + (u != 0)
        errs.append(e)
    return w, b, errs


def _iris_fit():
    # 最初の重みは、公式コードの乱数（random_state=1）と同じ値
    return _perceptron(_X, _Y, (0.01624345, -0.00611756), 0.0, 0.1, 10)


def _gd1(f, y, eta, steps, batch=None, seed=1):
    """特徴量1つの ADALINE。通った (w, b) を全部返す。batch を渡すと、1周を batch 件ずつに分けて直す"""
    n, w, b = len(f), 0.0, 0.0
    way, idx = [(w, b)], list(range(n))
    if batch:
        random.Random(seed).shuffle(idx)
        groups = [idx[i:i + batch] for i in range(0, n, batch)]
    else:
        groups = [idx] * steps
    for g in groups:
        e = [y[j] - w * f[j] - b for j in g]
        w, b = w + eta * 2 * sum(a * f[j] for a, j in zip(e, g)) / len(g), b + eta * 2 * sum(e) / len(g)
        way.append((w, b))
    return way


def _petal():
    """花びらの長さ：もとの値と、標準化した値"""
    p = [x[1] for x in _X]
    m = sum(p) / len(p)
    s = math.sqrt(sum((v - m) ** 2 for v in p) / len(p))
    return p, [(v - m) / s for v in p]


# ───── 座標と部品 ─────
class _Frame:
    """数学の座標 (x, y) → SVG の座標。y は上向きが正"""
    def __init__(self, x0, x1, y0, y1, w, h, l=34, r=10, t=12, b=38):
        self.x0, self.x1, self.y0, self.y1, self.w, self.h = x0, x1, y0, y1, w, h
        self.l, self.b = l, b
        self.sx, self.sy = (w - l - r) / (x1 - x0), (h - t - b) / (y1 - y0)

    def X(self, x): return self.l + (x - self.x0) * self.sx
    def Y(self, y): return self.h - self.b - (y - self.y0) * self.sy

    def line(self, p, q, cls="gx", extra=""):
        return (f'<line x1="{self.X(p[0]):.1f}" y1="{self.Y(p[1]):.1f}" x2="{self.X(q[0]):.1f}" y2="{self.Y(q[1]):.1f}" class="{cls}" {extra}/>')

    def way(self, pts, cls="gx", extra=""):
        return f'<path d="{path([(self.X(x), self.Y(y)) for x, y in pts])}" class="{cls}" {extra}/>'

    def axes(self, xl="", yl="", xt=(), yt=()):
        o = self.line((self.x0, self.y0), (self.x1, self.y0), "s-ax") + self.line((self.x0, self.y0), (self.x0, self.y1), "s-ax")
        for t in xt:
            o += text(self.X(t), self.Y(self.y0) + 16, f"{t:g}", "t-s f-ink3", "middle")
        for t in yt:
            o += text(self.X(self.x0) - 5, self.Y(t) + 4, f"{t:g}", "t-s f-ink3", "end")
        if xl:
            o += text(self.X(self.x1), self.Y(self.y0) + (34 if xt else 17), xl, "t-s f-ink2", "end")
        if yl:
            o += text(self.X(self.x0) + 6, self.Y(self.y1) + 8, yl, "t-s f-ink2")
        return o

    def half(self, w, b, side):
        """w·x＋b が 0以上（side=1）／0未満（side=0）の側を薄く塗る"""
        poly = [(self.x0, self.y0), (self.x1, self.y0), (self.x1, self.y1), (self.x0, self.y1)]
        g = lambda p: (w[0] * p[0] + w[1] * p[1] + b) * (1 if side else -1)
        out = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            a, c = g(p), g(q)
            if a >= 0:
                out.append(p)
            if a * c < 0:
                t = a / (a - c)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        return f'<path d="{path([(self.X(x), self.Y(y)) for x, y in out])} z" class="{"bg1" if side else "bg0"}"/>' if len(out) > 2 else ""

    def border(self, w, b, cls="gx"):
        """w·x＋b＝0 の線を、枠の中だけ引く"""
        c = []
        if w[1]:
            c += [(x, -(w[0] * x + b) / w[1]) for x in (self.x0, self.x1)]
        if w[0]:
            c += [(-(w[1] * y + b) / w[0], y) for y in (self.y0, self.y1)]
        c = [p for p in c if self.x0 - 1e-9 <= p[0] <= self.x1 + 1e-9 and self.y0 - 1e-9 <= p[1] <= self.y1 + 1e-9]
        return self.line(min(c), max(c), cls) if len(c) >= 2 else ""

    def mark(self, p, c, r=5, cls=""):
        x, y = self.X(p[0]), self.Y(p[1])
        if c == 0:
            return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" class="{cls or "f-link"}"/>'
        return f'<path d="M{x:.1f},{y - r - 1:.1f} L{x + r + .6:.1f},{y + r - .6:.1f} L{x - r - .6:.1f},{y + r - .6:.1f} z" class="{cls or "f-ou"}"/>'

    def ring(self, p, cls="wx", r=12):
        return f'<circle cx="{self.X(p[0]):.1f}" cy="{self.Y(p[1]):.1f}" r="{r}" class="{cls}"/>'


def _dot(x, y, r=4.5, cls="gf"):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" class="{cls}"/>'


def _box(x, y, w, h, cls="bx", r=8):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" class="{cls}"/>'


# ───── はじめに ─────
def flower():
    """花1本から、長さを2つ測る（上から見た絵）"""
    b = arrow_defs("fl")
    cx, cy = 128, 122
    for a in (0, 120, 240):
        b += f'<ellipse cx="{cx}" cy="{cy - 52}" rx="21" ry="50" class="sep" transform="rotate({a} {cx} {cy})"/>'
    for a in (60, 180, 300):
        b += f'<ellipse cx="{cx}" cy="{cy - 27}" rx="12" ry="25" class="pet" transform="rotate({a} {cx} {cy})"/>'
    b += _dot(cx, cy, 5, "f-ink3")
    b += f'<path d="M{cx + 34},{cy} L{cx + 34},{cy - 102}" class="s-ax" marker-start="url(#fl)" marker-end="url(#fl)"/>'
    b += text(cx + 44, cy - 66, "がくの長さ", "t-m f-ink") + text(cx + 44, cy - 48, "5.1", "t-l f-link")
    b += f'<path d="M{cx + 14},{cy + 4} L{cx + 14},{cy + 52}" class="s-ax" marker-start="url(#fl)" marker-end="url(#fl)"/>'
    b += text(cx + 22, cy + 74, "花びらの長さ", "t-m f-ink") + text(cx + 22, cy + 92, "1.4", "t-l f-link")
    return svg(300, 240, b, "花1本から、がくの長さと花びらの長さを測る")


def _iris(fr, r=3.4, yl="花びらの長さ"):
    return fr.axes("がくの長さ", yl, (4, 5, 6, 7), (1, 2, 3, 4, 5)) + "".join(fr.mark(p, c, r) for p, c in zip(_X, _Y))


def iris_dots():
    return svg(300, 240, _iris(_Frame(4, 7.5, 0.5, 5.7, 300, 240)), "花100本を点で打った図")


def iris_split():
    w, b, _ = _iris_fit()
    fr = _Frame(4, 7.5, 0.5, 5.7, 300, 240)
    return svg(300, 240, fr.half(w, b, 1) + fr.half(w, b, 0) + _iris(fr) + fr.border(w, b, "gx w3"), "2種類の間に線を引いた図")


# ───── 01-1 3種類 ─────
def m_class():
    fr = _Frame(0, 10, 0, 8, 200, 140, 8, 8, 8, 8)
    a = [(1.2, 2), (2.2, 3.2), (2.6, 1.3), (3.9, 2.4), (4.9, 1.2), (1.4, 4)]
    c = [(5, 6.4), (6.2, 5.2), (7.3, 6.7), (8.4, 5.1), (8.9, 3.6), (7.2, 4)]
    w, b = (1, 1.35), -9.6
    return svg(200, 140, fr.half(w, b, 1) + fr.half(w, b, 0) + "".join(fr.mark(p, 0, 5) for p in a) + "".join(fr.mark(p, 1, 5) for p in c) + fr.border(w, b), "分類：正解つきの点を線で分ける")


def m_reg():
    fr = _Frame(0, 6, 20, 92, 200, 140, 30, 8, 12, 24)
    b = fr.axes("", "点数", (1, 3, 4, 5), (40, 60, 80)) + fr.line((0, 30), (6, 90))
    b += fr.line((4, 20), (4, 70), "s-dash") + fr.line((0, 70), (4, 70), "s-dash")
    b += "".join(_dot(fr.X(x), fr.Y(y), 4.5, "f-ink2") for x, y in ((1, 40), (3, 60), (5, 80)))
    b += f'<circle cx="{fr.X(4):.1f}" cy="{fr.Y(70):.1f}" r="5" class="hollow"/>' + text(fr.X(4) - 8, fr.Y(70) - 8, "70点と読める", "t-s f-ink", "end")
    return svg(200, 140, b, "回帰：勉強時間と点数の点に線を引いて、4時間の点数を読む")


def m_clu():
    fr = _Frame(0, 10, 0, 8, 200, 140, 8, 8, 8, 8)
    gs = [[(1.4, 5.6), (2.3, 6.4), (2.6, 5.2), (1.9, 4.8)], [(6.8, 6.5), (7.9, 6.9), (8.3, 5.8), (7.2, 5.6)], [(4, 1.6), (5, 2.5), (5.6, 1.4), (4.7, .9)]]
    b = ""
    for g in gs:
        mx, my = sum(p[0] for p in g) / 4, sum(p[1] for p in g) / 4
        b += f'<circle cx="{fr.X(mx):.1f}" cy="{fr.Y(my):.1f}" r="27" class="gdash"/>' + "".join(_dot(fr.X(x), fr.Y(y), 4.5, "f-ink2") for x, y in g)
    return svg(200, 140, b, "クラスタリング：印のない点を、近いもの同士で囲む")


def m_dim():
    b = arrow_defs("dm")
    for r in range(4):
        for c in range(5):
            b += _box(10 + c * 18, 34 + r * 18, 15, 15, "cell", 3)
        for c in range(2):
            b += _box(148 + c * 18, 34 + r * 18, 15, 15, "cellg", 3)
    b += '<path d="M108,69 L138,69" class="s-ax" marker-end="url(#dm)"/>'
    b += text(53, 24, "5教科", "t-s f-ink2", "middle") + text(164, 24, "2つの力", "t-s f-ink2", "middle")
    b += text(100, 130, "行（人）の数はそのまま", "t-s f-ink3", "middle")
    return svg(200, 140, b, "次元削減：5列の表を2列にまとめる")


def m_rl():
    b = arrow_defs("rl")
    b += _box(8, 48, 72, 44, "bx") + text(44, 67, "ロボット", "t-m f-ink", "middle") + text(44, 82, "エージェント", "t-s f-ink3", "middle")
    b += _box(120, 48, 72, 44, "bx") + text(156, 67, "部屋", "t-m f-ink", "middle") + text(156, 82, "環境", "t-s f-ink3", "middle")
    b += '<path d="M44,44 C60,14 140,14 156,44" class="s-ax" marker-end="url(#rl)"/><path d="M156,96 C140,126 60,126 44,96" class="s-ax" marker-end="url(#rl)"/>'
    b += text(100, 16, "行動：右に進む", "t-s f-ink2", "middle") + text(100, 136, "点数（報酬）：ゴミを吸った ＋1", "t-s f-ink2", "middle")
    return svg(200, 142, b, "強化学習：動くと、環境から点数が返ってくる")


# ───── 01-3 確かめ方 ─────
_TR = [(1, 2.4), (2, 2.0), (3, 4.1), (4, 3.5), (5, 5.8), (6, 5.2)]
_TE = [(1.5, 1.7), (2.5, 3.5), (3.5, 3.4), (4.5, 5.0), (5.5, 4.8)]


def _through(x):
    """練習の点を全部通る曲線（6点を通る5次式）"""
    return sum(y * math.prod((x - u) / (a - u) for u, _ in _TR if u != a) for a, y in _TR)


def _fit_line():
    n, mx, my = len(_TR), sum(p[0] for p in _TR) / len(_TR), sum(p[1] for p in _TR) / len(_TR)
    k = sum((x - mx) * (y - my) for x, y in _TR) / sum((x - mx) ** 2 for x, _ in _TR)
    return lambda x: my + k * (x - mx)


def _mse(f, pts):
    return sum((y - f(x)) ** 2 for x, y in pts) / len(pts)


def _study(f, label):
    fr = _Frame(0.6, 6.4, 0, 8, 300, 220, 12, 10, 10, 12)
    xs = [1 + i * 5 / 120 for i in range(121)]
    b = fr.axes() + fr.way([(x, min(8, max(0, f(x)))) for x in xs])
    for x, y in _TE:
        b += fr.line((x, y), (x, f(x)), "wx")
    b += "".join(_dot(fr.X(x), fr.Y(y), 5, "f-ink") for x, y in _TR)
    b += "".join(f'<circle cx="{fr.X(x):.1f}" cy="{fr.Y(y):.1f}" r="4.5" class="hollow"/>' for x, y in _TE)
    return svg(300, 220, b, label)


def study_memo():
    return _study(_through, "練習の点を全部通る曲がった線。新しい点には大きく外れる")


def study_line():
    return _study(_fit_line(), "まっすぐな線。新しい点にも近い")


def kfold():
    b, w, h, g = "", 46, 20, 5
    for i in range(5):
        y = 4 + i * (h + g)
        b += text(38, y + 14, f"{i + 1}回目", "t-s f-ink3", "end")
        for j in range(5):
            b += _box(46 + j * (w + g), y, w, h, "cellg" if i == j else "cell", 4)
            b += text(46 + j * (w + g) + w / 2, y + 14, "模試" if i == j else "練習", "t-s gt" if i == j else "t-s f-ink3", "middle")
    return svg(306, 130, b, "訓練データを5つに分け、1つを模試に、残り4つを練習に使う。これを5回くり返す")


def cands():
    o = ""
    for i, (nm, s) in enumerate((("候補A", "学習率 0.1・10周"), ("候補B", "学習率 0.01・50周"), ("候補C", "学習率 0.001・50周"))):
        o += _box(4, 4 + i * 42, 298, 36, "bx") + text(18, 27 + i * 42, nm, "t-l f-ink") + text(86, 27 + i * 42, s, "t-m f-ink2")
    return svg(306, 130, o, "つまみの値が違う3つの候補")


def final():
    o = arrow_defs("fn") + _box(4, 40, 78, 48, "cellg") + text(43, 69, "候補B", "t-l gt", "middle")
    o += '<path d="M88,64 L112,64" class="s-ax" marker-end="url(#fn)"/><path d="M212,64 L236,64" class="s-ax" marker-end="url(#fn)"/>'
    o += _box(118, 40, 90, 48, "bg1") + text(163, 69, "テスト", "t-l f-ou", "middle") + text(272, 70, "88点", "t-l f-ink", "middle")
    return svg(306, 130, o, "選んだ候補Bを、テストデータで1回だけ測る")


# ───── 02-1 計算で決める ─────
def iris_two():
    w, b, _ = _iris_fit()
    fr = _Frame(4, 7.6, 0.5, 5.7, 460, 330)
    o = fr.half(w, b, 1) + fr.half(w, b, 0) + _iris(fr, 3.6) + fr.border(w, b, "gx w3")
    for p, c, dx, dy, an in (((7.0, 4.7), 1, 0, 30, "middle"), ((5.1, 1.4), 0, 0, 34, "middle")):
        z = round(w[0], 3) * p[0] + round(w[1], 3) * p[1] + round(b, 3)   # 本文に書いた丸めた値で計算する（電卓と合うように）
        o += fr.ring(p, "s-ink", 10) + text(fr.X(p[0]) + dx, fr.Y(p[1]) + dy, f"z＝{z:.2f}".replace("-", "−"), "t-l f-ink", an)
    o += text(fr.X(4.12), fr.Y(4.6), "z が 0 以上 → 三角", "t-m f-ou") + text(fr.X(7.5), fr.Y(0.75), "z が 0 より小さい → 丸", "t-m f-link", "end")
    o += text(fr.X(7.5), fr.Y(3.3), "z＝0 の線", "t-m gt", "end")
    return svg(460, 330, o, "z＝0 の線の上側が三角、下側が丸")


# ───── 02-2 直し方（手計算できる3点）─────
_TOY = [((1, 5), 1, "あ"), ((3, 1), 0, "い"), ((4, 2), 0, "う")]
_TOYW = [((-3, 0), 2), ((-2, 5), 3), ((-5, 4), 2)]


def _toy(k, now=None):
    w, b = _TOYW[k]
    fr = _Frame(0, 6, 0, 6, 300, 270, 24, 8, 8, 26)
    o = fr.half(w, b, 1) + fr.half(w, b, 0) + fr.axes("", "", range(1, 7), range(1, 7))
    if k:
        o += fr.border(*_TOYW[k - 1], "gold")
    o += fr.border(w, b, "gx w3")
    for p, c, nm in _TOY:
        o += fr.mark(p, c, 7) + text(fr.X(p[0]) + (19 if nm == now else 13), fr.Y(p[1]) + 5, nm, "t-l f-ink")
        if nm == now:
            o += fr.ring(p, "wx", 14)
    return svg(300, 270, o, f"{k}回直したあとの線")


def toy0(): return _toy(0, "あ")
def toy1(): return _toy(1, "い")
def toy2(): return _toy(2)


def mixed():
    """直線1本では分けられないデータ"""
    fr = _Frame(0, 10, 0, 8, 260, 170, 6, 6, 6, 6)
    a = [(2, 2), (3, 3.2), (1.6, 3.4), (7, 6), (8, 5), (8.3, 6.6)]
    c = [(2, 6.2), (3.1, 5.6), (1.5, 7), (7, 2), (8.2, 2.6), (7.6, 1.1)]
    w, b = (0.1, 1), -4.9
    o = fr.half(w, b, 1) + fr.half(w, b, 0) + fr.border(w, b)
    for pts, k in ((a, 0), (c, 1)):
        for p in pts:
            o += fr.mark(p, k, 5)
            if (w[0] * p[0] + w[1] * p[1] + b >= 0) != k:
                o += fr.ring(p, "wx", 10)
    return svg(260, 170, o, "丸と三角がたすき掛けに並んでいて、どこに線を引いても外れが残る")


# ───── 02-3 コードの結果 ─────
def iris_errors():
    e = _iris_fit()[2]
    fr = _Frame(0.5, 10.4, 0, 3.5, 340, 200, 24, 8, 14, 40)
    o = fr.axes("周（エポック）", "外れた回数", range(1, 11), (0, 1, 2, 3)) + fr.way([(i + 1, v) for i, v in enumerate(e)])
    o += "".join(_dot(fr.X(i + 1), fr.Y(v)) for i, v in enumerate(e)) + text(fr.X(6), fr.Y(0) - 12, "ここから外れなし", "t-s gt")
    return svg(340, 200, o, "周ごとの外れた回数")


# ───── 02-4 弱点 ─────
def _zline(adaline):
    X = lambda z: 40 + (z + 0.2) * 190
    o = ""
    if not adaline:
        o += f'<rect x="{X(0):.0f}" y="30" width="{X(1.2) - X(0):.0f}" height="52" class="bg1"/>' + text(X(0.6), 46, "0 以上は、ぜんぶ 1", "t-m f-ou", "middle")
    o += f'<line x1="{X(-0.2):.0f}" y1="82" x2="{X(1.2):.0f}" y2="82" class="s-ax"/>'
    for t in (0, 0.2, 0.9, 1):
        if t in (0, 1):
            o += f'<line x1="{X(t):.0f}" y1="78" x2="{X(t):.0f}" y2="86" class="s-ax"/>' + text(X(t), 100, f"{t}", "t-s f-ink3", "middle")
    for z in (0.2, 0.9):
        y = 66 if not adaline else 82
        o += f'<path d="M{X(z):.1f},{y - 7} l7,12 l-14,0 z" class="f-ou"/>'
    if adaline:
        o += f'<line x1="{X(1):.0f}" y1="20" x2="{X(1):.0f}" y2="82" class="gdash"/>' + text(X(1), 14, "正解は 1", "t-m gt", "middle")
        o += f'<line x1="{X(0.2):.0f}" y1="66" x2="{X(1):.0f}" y2="66" class="wx"/>' + text(X(0.5), 59, "外れ 0.8", "t-l f-warn", "middle")
        o += f'<line x1="{X(0.9):.0f}" y1="30" x2="{X(1):.0f}" y2="30" class="wx"/>' + text(X(0.87), 35, "外れ 0.1", "t-l f-warn", "end")
    o += text(X(0.2), 118, "z＝0.2", "t-m f-ink", "middle") + text(X(0.9), 118, "z＝0.9", "t-m f-ink", "middle")
    return svg(340, 126, o, "z が 0.2 の花と 0.9 の花の外れ具合")


def z_step(): return _zline(False)
def z_line(): return _zline(True)


# ───── 02-5 坂を下る：データ (1,2)(2,4)、予測 w×x、損失 2.5(2−w)² ─────
def _L(w):
    return 2.5 * (2 - w) ** 2


def _walk(eta, n):
    ws = [0.0]
    for _ in range(n):
        ws.append(ws[-1] + eta * 5 * (2 - ws[-1]))
    return ws


def _slope(fr, ws, idn, arrows, r=4.5):
    xs = [fr.x0 + i * (fr.x1 - fr.x0) / 200 for i in range(201)]
    o = arrow_defs(idn).replace("f-ou", "gf") + fr.way([(x, _L(x)) for x in xs if _L(x) <= fr.y1], "s-2")
    for i, (a, c) in enumerate(zip(ws, ws[1:])):
        o += fr.line((a, _L(a)), (c, _L(c)), "gx", f'marker-end="url(#{idn}o)"' if i < arrows else "")
    return o + "".join(_dot(fr.X(w), fr.Y(_L(w)), r) for w in ws)


def slope_main():
    fr = _Frame(-1, 4.4, 0, 13, 460, 290)
    ws = _walk(0.1, 3)
    o = fr.axes("重み w", "損失 L", (0, 1, 3, 4), (0, 5, 10)) + _slope(fr, ws, "sm", 2, 5.5)
    o += text(fr.X(0) + 14, fr.Y(10) - 2, "はじめ：w＝0、坂の傾き −10", "t-m f-ink")
    o += text(fr.X(1) + 14, fr.Y(2.5) - 6, "1歩目：傾き −5", "t-m f-ink") + text(fr.X(1.5) + 12, fr.Y(0.625) - 8, "2歩目", "t-m f-ink2")
    o += f'<circle cx="{fr.X(2):.1f}" cy="{fr.Y(0):.1f}" r="5" class="hollow"/>' + text(fr.X(2), fr.Y(0) + 17, "底（w＝2）", "t-m gt", "middle")
    return svg(460, 290, o, "損失の坂を、傾きの逆へ下っていく")


def eta_small():
    fr = _Frame(-1, 4.4, 0, 13, 300, 220, 26)
    return svg(300, 220, fr.axes("w", "損失", (0, 2, 4), (0, 5, 10)) + _slope(fr, _walk(0.02, 5), "e1", 0, 4), "学習率0.02。5歩でも底は遠い")


def eta_good():
    fr = _Frame(-1, 4.4, 0, 13, 300, 220, 26)
    return svg(300, 220, fr.axes("w", "損失", (0, 2, 4), (0, 5, 10)) + _slope(fr, _walk(0.1, 5), "e2", 2, 4), "学習率0.1。5歩でほぼ底")


def eta_big():
    fr = _Frame(-4.6, 7.2, 0, 60, 300, 220, 26)
    return svg(300, 220, fr.axes("w", "損失", (-2, 0, 2, 4, 6), (0, 20, 40)) + _slope(fr, _walk(0.5, 2), "e3", 2, 4), "学習率0.5。底を飛び越えて、離れていく")


# ───── 02-6 標準化・02-7 SGD：谷を真上から見る（花びらの長さ1つで計算）─────
def _valley(fr, f, levels):
    """損失が同じ高さの輪（等高線）。谷の底と、輪の縦横の比は f から計算する"""
    n = len(f)
    a, c = sum(v * v for v in f) / n, sum(f) / n           # 損失 − 最小 ＝ a·dw² ＋ 2c·dw·db ＋ db²
    my = sum(_Y) / n
    w0 = (sum(v * y for v, y in zip(f, _Y)) / n - c * my) / (a - c * c)
    b0 = my - w0 * c
    tr, det = a + 1, a - c * c
    l1 = (tr + math.sqrt(tr * tr - 4 * det)) / 2
    l2 = det / l1
    th = math.atan2(l1 - a, c) if abs(c) > 1e-9 else 0.0   # 急な方向の角度
    o = ""
    for v in levels:
        p = []
        for i in range(121):
            t = 2 * math.pi * i / 120
            u, q = math.sqrt(v / l1) * math.cos(t), math.sqrt(v / l2) * math.sin(t)
            p.append((w0 + u * math.cos(th) - q * math.sin(th), b0 + u * math.sin(th) + q * math.cos(th)))
        run = []
        for x, y in p + [(None, None)]:                    # 図の枠から出る所は描かない（輪を途中で切る）
            if x is not None and fr.x0 <= x <= fr.x1 and fr.y0 <= y <= fr.y1:
                run.append((x, y))
            else:
                o += fr.way(run, "ringl") if len(run) > 1 else ""
                run = []
    return o, (w0, b0)


def _bottom(fr, w0, b0, dx=11):
    return _dot(fr.X(w0), fr.Y(b0), 4.5, "f-ink") + text(fr.X(w0) + dx, fr.Y(b0) + 5, "底", "t-l f-ink")


def _scale(raw):
    p, q = _petal()
    f = p if raw else q
    x0, y0 = (-0.5, -0.98) if raw else (-0.26, -0.2)       # 左右で縮尺（1.45 四方）はそろえ、見る場所だけ変える
    fr = _Frame(x0, x0 + 1.45, y0, y0 + 1.45, 300, 300, 6, 6, 6, 6)
    o, (w0, b0) = _valley(fr, f, (0.02, 0.1, 0.25, 0.483) if raw else (0.02, 0.1, 0.25, 0.47))
    way = _gd1(f, _Y, 0.08, 20)
    o += fr.way(way) + "".join(_dot(fr.X(w), fr.Y(b), 2.8) for w, b in way)
    o += text(fr.X(0) - 9, fr.Y(0) + 5, "はじめ", "t-m f-ink", "end") + _bottom(fr, w0, b0)
    o += text(294, 14, "横：w ／ 縦：b", "t-s f-ink3", "end")
    return svg(300, 300, o, "損失の谷を真上から見た図と、20歩の道すじ")


def valley_raw(): return _scale(True)
def valley_std(): return _scale(False)


def _batch(size):
    q = _petal()[1]
    fr = _Frame(-0.17, 0.73, -0.1, 0.8, 300, 300, 6, 6, 6, 6)
    o, (w0, b0) = _valley(fr, q, (0.01, 0.05, 0.12, 0.22, 0.35))
    way = _gd1(q, _Y, 0.05, 1, size)
    o += fr.way(way) + "".join(_dot(fr.X(w), fr.Y(b), 2.4 if size == 1 else 4) for w, b in way)
    o += text(fr.X(0) + 12, fr.Y(0) + 12, "はじめ", "t-m f-ink") + _bottom(fr, w0, b0, 20 if size == 1 else 11)
    return svg(300, 300, o, f"{size}本見るごとに1歩進んだときの道すじ")


def sgd_full(): return _batch(100)
def sgd_mini(): return _batch(20)
def sgd_one(): return _batch(1)
