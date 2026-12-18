# -*- coding: utf-8 -*-
"""Python機械学習（第1〜2章）の図。グラフの数字は全部ここで計算して描く（流れ図と、花・神経細胞・分類の小さい絵は手で書いた）。
色の約束：丸＝クラス0（青緑）／三角＝クラス1（オレンジ）／緑＝探しているもの（線・w・b）と、その動き／珊瑚＝外れ。"""
import math
import random
from figkit import svg, text, path, arrow_defs

# Iris の（がくの長さ, 花びらの長さ）。単位は mm（cm の10倍の整数）
_SETOSA = "51,14 49,14 47,13 46,15 50,14 54,17 46,14 50,15 44,14 49,15 54,15 48,16 48,14 43,11 58,12 57,15 54,13 51,14 57,17 51,15 54,17 51,15 46,10 51,17 48,19 50,16 50,16 52,15 52,14 47,16 48,16 54,15 52,15 55,14 49,15 50,12 55,13 49,15 44,13 51,15 50,13 45,13 44,13 50,16 51,19 48,14 51,16 46,14 53,15 50,14"
_VERSI = "70,47 64,45 69,49 55,40 65,46 57,45 63,47 49,33 66,46 52,39 50,35 59,42 60,40 61,47 56,36 67,44 56,45 58,41 62,45 56,39 59,48 61,40 63,49 61,47 64,43 66,44 68,48 67,50 60,45 57,35 55,38 55,37 58,39 60,51 54,45 60,45 67,47 63,44 56,41 55,40 55,44 61,46 58,40 50,33 56,42 57,42 57,42 62,43 51,30 57,41"

_VIRGI = "63,60 58,51 71,59 63,56 65,58 76,66 49,45 73,63 67,58 72,61 65,51 64,53 68,55 57,50 58,51 64,53 65,55 77,67 77,69 60,50 69,57 56,49 77,67 63,49 67,57 72,60 62,48 61,49 64,56 72,58 74,61 79,64 64,56 63,51 61,56 77,61 63,56 64,55 60,48 69,54 67,56 69,51 58,51 68,59 67,57 67,52 63,50 65,52 62,54 59,51"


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


def _ada2(X, Y, eta, epochs):
    """特徴量2つの ADALINE（全部見てから1歩）。w, b と、周ごとの損失を返す。最初の重みは公式コードの乱数と同じ値"""
    n, w, b, loss = len(X), (0.01624345, -0.00611756), 0.0, []
    for _ in range(epochs):
        e = [y - w[0] * x[0] - w[1] * x[1] - b for x, y in zip(X, Y)]
        loss.append(sum(v * v for v in e) / n)
        w = tuple(w[j] + eta * 2 * sum(v * x[j] for v, x in zip(e, X)) / n for j in (0, 1))
        b += eta * 2 * sum(e) / n
    return w, b, loss


def _std2(X):
    """2列を標準化する（列ごとに、平均を引いて標準偏差で割る）"""
    out = []
    for j in (0, 1):
        c = [x[j] for x in X]
        m = sum(c) / len(c)
        s = math.sqrt(sum((v - m) ** 2 for v in c) / len(c))
        out.append([(v - m) / s for v in c])
    return list(zip(*out))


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


def _lab(x, y, w, h, main, sub="", cls="bx", mc="t-l f-ink", sc="t-s f-ink2"):
    """文字入りの箱。sub は2行目（小さい字）"""
    cx, cy = x + w / 2, y + h / 2
    return (_box(x, y, w, h, cls) + text(cx, cy + (-3 if sub else 5), main, mc, "middle") + (text(cx, cy + 14, sub, sc, "middle") if sub else ""))


def _heads(idn, cls="gf"):
    """矢印の先：idn は灰色、idn+'o' は cls の色（緑の線なら gf、珊瑚の線なら f-warn）"""
    return arrow_defs(idn).replace("f-ou", cls)


def _arr(pts, idn, cls="s-ax"):
    """矢印つきの折れ線。idn は _heads か arrow_defs の id"""
    return f'<path d="{path(pts)}" class="{cls}" marker-end="url(#{idn})"/>'


def _curve(fr, ys, log=False):
    """周ごとの値を、点と線で描く"""
    p = [(i + 1, math.log10(v) if log else v) for i, v in enumerate(ys)]
    return fr.way(p) + "".join(_dot(fr.X(x), fr.Y(y), 3.6) for x, y in p)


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


# ───── 1.1 機械学習とは ─────
def _three(names, hi, lines, idn, label):
    o = arrow_defs(idn)
    for i, (a, b) in enumerate(names):
        o += _lab(4 + i * 102, 10, 88, 50, a, b, "cellg" if i == hi else "bx", "t-m gt" if i == hi else "t-m f-ink")
        if i:
            o += _arr([(i * 102 - 8, 35), (i * 102 + 2, 35)], idn)
    for i, t in enumerate(lines):
        o += text(12, 88 + i * 21, t, "t-m f-ink2")
    return svg(300, 136, o, label)


def rule_human():
    return _three((("メール", ""), ("人が考える", ""), ("ルール", "人が書く")), 2,
                  ("・「無料」とあれば、迷惑", "・「当選」とあれば、迷惑", "・手口が変わるたびに、人が書き足す"), "rh", "人がルールを考えて書く")


def rule_ml():
    return _three((("印つきメール", "迷惑／普通"), ("アルゴリズム", "手順"), ("ルール", "＝モデル")), 2,
                  ("・どの言葉がどれだけ怪しいかは、", "　データから計算で決まる", "・新しいメールを足して、学習し直せる"), "rm", "データからルールができる")


def ai_nest():
    o = _box(4, 4, 292, 172, "bx") + text(18, 26, "人工知能（AI）", "t-l f-ink") + text(18, 43, "賢いことをさせる技術、全部", "t-s f-ink2")
    o += _box(28, 54, 256, 112, "bg0") + text(42, 76, "機械学習", "t-l f-link") + text(42, 93, "データからルールを作る", "t-s f-ink2")
    o += _box(62, 104, 210, 52, "bg1") + text(76, 125, "ディープラーニング", "t-l f-ou") + text(76, 143, "ニューラルネットを深く重ねる", "t-s f-ink2")
    return svg(300, 180, o, "AI の中に機械学習があり、その中にディープラーニングがある")


# ───── 1.2 3種類 ─────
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


# ───── 1.2.1 教師あり ─────
def sup_flow():
    o = _heads("sf") + text(8, 14, "学習するとき", "t-s f-ink3")
    o += _lab(8, 22, 112, 42, "訓練データ", "花の長さ") + _lab(8, 70, 112, 42, "正解（ラベル）", "丸か三角か", "bg1", "t-l f-ou")
    o += _lab(176, 40, 118, 54, "学習アルゴリズム", "外れを減らす手順", "bx", "t-m f-ink")
    o += _lab(350, 40, 102, 54, "モデル", "できたルール", "cellg", "t-l gt")
    o += _arr([(124, 43), (172, 58)], "sf") + _arr([(124, 91), (172, 76)], "sf") + _arr([(298, 67), (346, 67)], "sf")
    o += text(8, 152, "使うとき", "t-s f-ink3")
    o += _lab(8, 160, 112, 48, "新しいデータ", "正解は、まだ無い") + _lab(176, 160, 118, 48, "モデル", "", "cellg", "t-l gt") + _lab(350, 160, 102, 48, "予測", "「三角」")
    o += _arr([(124, 184), (172, 184)], "sf") + _arr([(298, 184), (346, 184)], "sf")
    o += '<path d="M401,98 L401,126 L235,126 L235,156" class="gdash" marker-end="url(#sfo)"/>'
    return svg(460, 214, o, "訓練データと正解からモデルを作り、新しいデータの予測に使う")


_CUT = (2.45, 4.75)                                        # 3種類を分ける花びらの長さ（外れがいちばん少ない所）


def iris_three():
    v = _pts(_VIRGI)
    fr = _Frame(4, 8.1, 0.5, 7.2, 300, 240)
    o = fr.axes("がくの長さ", "花びらの長さ", (4, 5, 6, 7, 8), (1, 2, 3, 4, 5, 6, 7))
    o += "".join(fr.mark(p, c, 3.2) for p, c in zip(_X, _Y))
    o += "".join(f'<rect x="{fr.X(x) - 2.9:.1f}" y="{fr.Y(y) - 2.9:.1f}" width="5.8" height="5.8" class="f-ink2"/>' for x, y in v)
    o += "".join(fr.line((4, c), (8.1, c)) for c in _CUT)
    o += text(fr.X(8.05), fr.Y(1.2), "Setosa", "t-s f-link", "end") + text(fr.X(8.05), fr.Y(3.1), "Versicolor", "t-s f-ou", "end") + text(fr.X(4.1), fr.Y(5.9), "Virginica", "t-s f-ink2")
    return svg(300, 240, o, "3種類のアヤメを、2本の線で3つに分ける")


_REG = [(1, 40), (2, 55), (4, 65), (5, 80)]                # 勉強時間と点数。いちばん合う線は 点数 ＝ 33 ＋ 9 × 時間


def reg_line():
    fr = _Frame(0, 6, 20, 95, 460, 300, 40, 10, 14, 42)
    f = lambda x: 33 + 9 * x
    o = fr.axes("勉強した時間", "点数", range(1, 7), (30, 40, 50, 60, 70, 80, 90)) + fr.line((0, f(0)), (6, f(6)), "gx w3")
    for x, y in _REG:
        d = y - f(x)
        o += fr.line((x, y), (x, f(x)), "wx") + _dot(fr.X(x), fr.Y(y), 5.5, "f-ink")
        o += text(fr.X(x) + (-10 if d > 0 else 0), fr.Y(y) + (5 if d > 0 else 22), f"{d:+d}".replace("-", "−").replace("+", "＋"), "t-l f-warn", "end" if d > 0 else "middle")
    o += fr.line((3, 20), (3, 60), "s-dash") + fr.line((0, 60), (3, 60), "s-dash") + f'<circle cx="{fr.X(3):.1f}" cy="{fr.Y(60):.1f}" r="5.5" class="hollow"/>'
    o += text(fr.X(3) + 10, fr.Y(33), "3時間なら 60点", "t-m f-ink") + text(fr.X(0) + 8, fr.Y(33) + 18, "0時間の所が 33", "t-s gt")
    return svg(460, 300, o, "4人の勉強時間と点数に引いた線。赤い縦線が外れ")


# ───── 1.2.2 強化学習 ─────
def rl_big():
    b = _heads("rb", "f-warn")
    b += _lab(150, 10, 160, 56, "エージェント", "判断して動く側", "cellg", "t-l gt") + _lab(150, 164, 160, 56, "環境", "動いた結果が返る世界")
    b += _arr([(316, 38), (392, 38), (392, 192), (314, 192)], "rb") + text(384, 110, "行動", "t-l f-ink", "end") + text(384, 127, "右へ進む", "t-s f-ink2", "end")
    b += _arr([(146, 206), (44, 206), (44, 26), (146, 26)], "rb") + text(38, 110, "状態", "t-l f-ink", "end") + text(38, 127, "今どこか", "t-s f-ink2", "end")
    b += _arr([(146, 178), (84, 178), (84, 52), (146, 52)], "rbo", "wx") + text(94, 110, "報酬", "t-l f-warn") + text(94, 127, "＋1 や −1", "t-s f-ink2")
    return svg(460, 230, '<g transform="translate(22 0)">' + b + "</g>", "エージェントが行動すると、環境から次の状態と報酬が返る")


def chess_line():
    o = arrow_defs("ch")
    for i in range(7):
        x = 34 + i * 54
        last = i == 6
        o += f'<circle cx="{x}" cy="46" r="16" class="{"cellg" if last else "bx"}"/>' + text(x, 51, "終" if last else f"{i + 1}", "t-m gt" if last else "t-m f-ink2", "middle")
        o += text(x, 86, "＋1" if last else "0", "t-l gt" if last else "t-l f-ink3", "middle")
        if not last:
            o += _arr([(x + 19, 46), (x + 35, 46)], "ch")
    o += text(34, 18, "打った手", "t-s f-ink3", "middle") + text(34, 106, "報酬", "t-s f-ink3", "middle") + text(358, 106, "勝った", "t-s gt", "middle")
    return svg(400, 112, o, "チェスでは、途中の手の報酬は0で、最後の勝ち負けで報酬が付く")


# ───── 1.2.3 教師なし ─────
def _clusters(after):
    rng = random.Random(4)
    fr = _Frame(0, 10, 0, 10, 300, 210, 12, 10, 12, 24)
    o = fr.axes("店に来る回数", "1回に使う金額")
    for i, (cx, cy, nm) in enumerate(((2.3, 7.4, "たまに来て、高く買う"), (7.6, 2.4, "よく来て、少し買う"), (2.6, 2.3, "たまに来て、少し買う"))):
        pts = [(cx + rng.gauss(0, .62), cy + rng.gauss(0, .72)) for _ in range(11)]
        if after:
            o += f'<ellipse cx="{fr.X(cx):.0f}" cy="{fr.Y(cy):.0f}" rx="50" ry="36" class="gdash"/>' + text(fr.X(cx) + 60, fr.Y(cy) + 5, "ABC"[i], "t-l gt", "middle")
        o += "".join(_dot(fr.X(x), fr.Y(y), 4, "f-ink2") for x, y in pts)
    return svg(300, 210, o, "3つのまとまりに分けたあと" if after else "印の付いていない客の点")


def clu_before(): return _clusters(False)
def clu_after(): return _clusters(True)


def proj():
    """2つの数（そろえた値）を、いちばん散らばりの大きい方向の1本に縮める"""
    p = [(-2.0, -1.4), (-1.2, -1.8), (-1.1, -.4), (-.2, -.9), (-.1, .6), (.7, 0), (.8, 1.4), (1.7, .9), (1.9, 1.9)]
    n = len(p)
    mx, my = sum(a for a, _ in p) / n, sum(c for _, c in p) / n
    sxx, syy, sxy = sum((a - mx) ** 2 for a, _ in p), sum((c - my) ** 2 for _, c in p), sum((a - mx) * (c - my) for a, c in p)
    th = .5 * math.atan2(2 * sxy, sxx - syy)
    u = (math.cos(th), math.sin(th))
    fr = _Frame(-2.7, 2.7, -2.3, 2.3, 324, 282, 6, 6, 12, 26)
    at = lambda t: (mx + t * u[0], my + t * u[1])
    o = fr.axes("身長", "足の大きさ") + fr.line(at(-3), at(3), "gx w3")
    for a, c in p:
        t = (a - mx) * u[0] + (c - my) * u[1]
        q = at(t)
        o += fr.line((a, c), q, "s-dash") + _dot(fr.X(a), fr.Y(c), 4.5, "f-ink2") + _dot(fr.X(q[0]), fr.Y(q[1]), 4)
    o += text(fr.X(.85), fr.Y(-.1), "新しい1つの数", "t-m gt") + text(fr.X(.85), fr.Y(-.1) + 19, "「体の大きさ」", "t-m gt")
    return svg(324, 282, o, "身長と足の大きさの点を、1本の線の上に写す")


_T0, _T1 = 1.5 * math.pi, 4.5 * math.pi                    # 巻いた紙：内側の端と外側の端
_DEP = 22.0                                                # 紙の幅（奥行き）
_A, _B = 4.12 * math.pi, 2.12 * math.pi                    # 同じ向きで、ちょうど1周ちがう2点


def _arc(t):
    """紙の端から測った、紙に沿った長さ"""
    g = lambda v: .5 * (v * math.sqrt(1 + v * v) + math.asinh(v))
    return g(t) - g(_T0)


_ROLL = [(_T0 + (_T1 - _T0) * u ** .62, v * _DEP) for u, v in (lambda r: [(r.random(), r.random()) for _ in range(210)])(random.Random(7))]


def _tone(t):
    return min(7, int(8 * _arc(t) / _arc(_T1)))


def _pair(a, c, up=-11):
    o = ""
    for (x, y), nm in ((a, "A"), (c, "B")):
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" class="hollow"/>' + text(x, y + up, nm, "t-l f-ink", "middle")
    return o


def roll3d():
    ax, ay, k = .50, .30, 6.6                              # 奥行きを斜め上へ逃がして描く
    P = lambda t, y: (112 + k * (t * math.cos(t) + ax * y), 150 - k * (t * math.sin(t) + ay * y))
    n, strips = 72, []
    for i in range(n):
        a, c = _T0 + (_T1 - _T0) * i / n, _T0 + (_T1 - _T0) * (i + 1) / n
        m = (a + c) / 2
        q = f'<path d="{path([P(a, 0), P(c, 0), P(c, _DEP), P(a, _DEP)])} z" class="p{_tone(m)}"/>'
        q += "".join(f'<circle cx="{P(t, y)[0]:.1f}" cy="{P(t, y)[1]:.1f}" r="2.6" class="c{_tone(t)}"/>' for t, y in _ROLL if a <= t < c)
        strips.append((ax * m * math.cos(m) + ay * m * math.sin(m), q))
    o = "".join(q for _, q in sorted(strips))              # 奥の帯から順に描く
    o += f'<path d="{path([P(_T0 + (_T1 - _T0) * i / 160, 0) for i in range(161)])}" class="s-ink"/>'
    return svg(300, 262, o + _pair(P(_A, 0), P(_B, 0)), "くるくる巻いた1枚の紙。AとBは隣の層にある")


def roll_squash():
    k = 8.6
    P = lambda t, y: (146 + k * t * math.cos(t), 232 - 9 * y)
    o = "".join(f'<circle cx="{P(t, y)[0]:.1f}" cy="{P(t, y)[1]:.1f}" r="2.8" class="c{_tone(t)}"/>' for t, y in _ROLL)
    o += _box(18, 22, 264, 222, "ringl", 4)
    return svg(300, 262, o, "巻いたまま上から押しつぶすと、違う色の点が重なる")


def roll2d():
    L, w = _arc(_T1), 276
    P = lambda t, y: (12 + w * _arc(t) / L, 196 - 5.4 * y)
    o = "".join(f'<rect x="{12 + w * i / 8:.1f}" y="77" width="{w / 8 + .4:.1f}" height="119" class="p{i}"/>' for i in range(8))
    o += "".join(f'<circle cx="{P(t, y)[0]:.1f}" cy="{P(t, y)[1]:.1f}" r="2.6" class="c{_tone(t)}"/>' for t, y in _ROLL)
    o += f'<path d="M12,196 L288,196" class="s-ink"/>' + _pair(P(_A, 0), P(_B, 0), 20)
    return svg(300, 262, o, "紙を広げると、色の順に並び、AとBは遠く離れる")


# ───── 1.4 ロードマップ ─────
def road():
    o = _heads("rd")
    v = lambda x, a, c: _arr([(x, a), (x, c)], "rd")
    o += _lab(90, 4, 220, 34, "生のデータ") + v(200, 40, 54)
    o += _lab(10, 56, 380, 50, "① 前処理", "欠けた値を直す・使う特徴を作る／選ぶ", "bg1", "t-l f-ou") + v(200, 108, 122)
    o += _lab(90, 124, 220, 34, "表の形のデータ") + v(146, 160, 184) + v(333, 160, 184) + text(240, 177, "② 分ける", "t-m f-ou", "middle")
    # 左：訓練データの道
    o += _lab(44, 186, 206, 36, "訓練データ", "", "bg0", "t-l f-link") + v(146, 224, 238)
    o += _lab(44, 240, 206, 50, "③ 前処理", "幅をそろえる・列を減らす", "bg1", "t-l f-ou") + v(146, 292, 306)
    o += _lab(44, 308, 206, 50, "④ 学習する", "アルゴリズム ＋ つまみ", "bg1", "t-l f-ou") + v(146, 360, 374)
    o += _lab(44, 376, 206, 36, "候補のモデル A・B・C…") + v(146, 414, 462) + text(156, 443, "⑤ 選ぶ", "t-m f-ou")
    o += '<path d="M42,394 L16,394 L16,264 L40,264" class="gdash" marker-end="url(#rdo)"/>'
    o += '<rect x="6" y="282" width="20" height="84" class="f-sheet"/>' + "".join(text(16, 296 + i * 15, c, "t-s gt", "middle") for i, c in enumerate("模試で回す"))
    # 右：テストデータの道
    o += f'<rect x="276" y="186" width="114" height="36" rx="8" class="s-dash"/>' + text(333, 209, "テストデータ", "t-l f-ink", "middle") + text(333, 244, "⑤が終わるまで", "t-s f-ink3", "middle") + text(333, 259, "しまっておく", "t-s f-ink3", "middle")
    o += v(333, 270, 374) + _lab(276, 376, 114, 36, "③と同じ前処理", "", "bg1", "t-m f-ou") + v(333, 414, 462)
    o += _lab(44, 464, 346, 42, "最終モデル", "", "cellg", "t-l gt") + v(333, 508, 532) + _lab(224, 534, 166, 44, "⑥ 実力の点数", "初めて見るデータでの成績")
    # 使うとき
    o += text(10, 620, "⑦ 使うとき", "t-m f-ou")
    for i, (a, c, m) in enumerate((("新しい", "データ", "bx"), ("③と同じ", "前処理", "bg1"), ("最終", "モデル", "cellg"), ("予測", "", "bx"))):
        x = 10 + i * 100
        o += _box(x, 630, 80, 50, m) + text(x + 40, 652 if c else 660, a, "t-m f-ink", "middle") + (text(x + 40, 669, c, "t-m f-ink", "middle") if c else "")
        if i:
            o += _arr([(x - 18, 655), (x - 2, 655)], "rd")
    return svg(400, 686, o, "生のデータから、前処理・分割・学習・選択・評価・予測までの流れ")


# ───── 1.4.2〜1.4.3 選ぶ・測る ─────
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


# ───── 1.5 Python ─────
def pystack():
    o = arrow_defs("ps")
    o += _lab(20, 6, 260, 46, "Python", "短く書けるが、計算は遅い") + _arr([(150, 54), (150, 72)], "ps")
    o += _lab(20, 74, 260, 46, "NumPy・SciPy", "Python から呼べる、計算の窓口", "cellg", "t-l gt") + _arr([(150, 122), (150, 140)], "ps")
    o += _lab(20, 142, 260, 46, "C・Fortran で書いた部品", "重い計算はここでやる。速い")
    return svg(300, 194, o, "Python から NumPy を呼ぶと、C や Fortran の部品が計算する")


def envs():
    o = _box(4, 4, 452, 178, "bx") + text(18, 26, "自分のパソコン", "t-m f-ink2")
    for x, nm, rows, c in ((18, "環境：pyml-book", ("Python 3.9", "NumPy 1.21.2", "pandas 1.3.2"), "cellg"), (238, "環境：別の開発", ("Python 3.13", "NumPy 2.5", "pandas は無し"), "bg0")):
        o += _box(x, 38, 204, 132, c) + text(x + 16, 62, nm, "t-l gt" if c == "cellg" else "t-l f-link")
        o += "".join(_box(x + 14, 74 + i * 31, 176, 26, "cell", 6) + text(x + 26, 92 + i * 31, r, "t-m f-ink") for i, r in enumerate(rows))
    return svg(460, 186, o, "1台のパソコンの中で、環境ごとに別のバージョンを入れておく")


# ───── 2.1 ニューロン ─────
def neuron():
    o = _heads("nr")
    for i, y in enumerate((46, 108, 170)):
        o += f'<path d="M92,{y} C126,{y} 130,108 158,108 M78,{y - 13} L92,{y} L78,{y + 13}" class="s-ink"/>'
        o += _arr([(20, y), (66, y)], "nro", "gx") + text(42, y - 9, f"信号{i + 1}", "t-s gt", "middle")
    o += '<circle cx="196" cy="108" r="40" class="bg1"/><circle cx="196" cy="108" r="40" class="s-ink"/>' + text(196, 105, "足して", "t-m f-ink", "middle") + text(196, 123, "比べる", "t-m f-ink", "middle")
    o += '<path d="M236,108 L372,108 M372,108 C390,108 392,78 410,78 M372,108 C392,108 392,138 410,138" class="s-ink"/>'
    o += _arr([(262, 94), (346, 94)], "nro", "gx") + text(304, 84, "超えたら信号", "t-s gt", "middle")
    o += text(92, 206, "樹状突起", "t-l f-ink", "middle") + text(92, 222, "信号が入ってくる", "t-s f-ink2", "middle")
    o += text(212, 206, "細胞体", "t-l f-ink", "middle") + text(212, 222, "足し合わせる", "t-s f-ink2", "middle")
    o += text(336, 206, "軸索", "t-l f-ink", "middle") + text(336, 222, "次の細胞へ送る", "t-s f-ink2", "middle")
    return svg(460, 230, o, "神経細胞：樹状突起から入った信号を細胞体で足し、ラインを超えたら軸索へ送る")


# ───── 2.1.1 計算で決める ─────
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


def step_fn():
    fr = _Frame(-3, 3, -0.15, 1.35, 300, 200, 26, 10, 10, 30)
    o = f'<rect x="{fr.X(0):.1f}" y="{fr.Y(1.35):.1f}" width="{fr.X(3) - fr.X(0):.1f}" height="{fr.Y(0) - fr.Y(1.35):.1f}" class="bg1"/>'
    o += fr.line((-3, 0), (3, 0), "s-ax") + fr.line((0, 0), (0, 1.35), "s-dash")
    o += fr.line((-3, 0), (0, 0), "gx w3") + fr.line((0, 1), (3, 1), "gx w3")
    o += f'<circle cx="{fr.X(0):.1f}" cy="{fr.Y(0):.1f}" r="4.5" class="hollow"/>' + _dot(fr.X(0), fr.Y(1), 4.5)
    o += text(fr.X(-3), fr.Y(0) - 10, "答えは 0（丸）", "t-m f-link") + text(fr.X(0) + 10, fr.Y(1) - 10, "答えは 1（三角）", "t-m f-ou")
    o += text(fr.X(0), fr.Y(0) + 18, "0", "t-m f-ink", "middle") + text(fr.X(3), fr.Y(0) + 18, "合計点 z", "t-s f-ink2", "end")
    return svg(300, 200, o, "合計点が0になった所で、答えが0から1へ一段上がる")


# ───── 2.1.2 直し方（手計算できる3点）─────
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


def _net(ada):
    """予測の流れ（左→右）と、直す流れ（上を戻る）。ADALINE は、戻る場所が1つ手前になる"""
    i = "na" if ada else "np"
    o = _heads(i, "f-warn")
    for y, x, w in ((70, "1", "b"), (116, "x₁", "w₁"), (162, "x₂", "w₂")):
        o += f'<circle cx="26" cy="{y}" r="15" class="bx"/>' + text(26, y + 5, x, "t-m f-ink", "middle")
        o += f'<line x1="42" y1="{y}" x2="162" y2="116" class="s-ax"/>' + _box(74, y + (116 - y) * .4 - 11, 30, 22, "cellg", 6) + text(89, y + (116 - y) * .4 + 5, w, "t-m gt", "middle")
    o += '<circle cx="186" cy="116" r="23" class="bx"/>' + text(186, 121, "足す", "t-m f-ink", "middle") + text(186, 157, "合計点 z", "t-s f-ink2", "middle")
    sx = 338 if ada else 290
    if ada:
        o += _arr([(210, 116), (238, 116)], i) + '<circle cx="262" cy="116" r="22" class="bx"/>' + _glyph(262, 116, False) + text(262, 157, "活性化関数", "t-s f-ink2", "middle") + text(262, 171, "（そのまま）", "t-s f-ink2", "middle")
        o += _arr([(285, 116), (sx - 24, 116)], i)
    else:
        o += _arr([(210, 116), (sx - 24, 116)], i)
    o += f'<circle cx="{sx}" cy="116" r="22" class="bx"/>' + _glyph(sx, 116, True) + text(sx, 157, "丸める", "t-s f-ink2", "middle")
    o += _arr([(sx + 23, 116), (396, 116)], i) + _lab(398, 98, 56, 36, "予測", "", "bx", "t-m f-ink")
    bx = 300 if ada else 426                               # 正解と比べる値を、どこから取るか
    o += f'<path d="M{bx},{112 if ada else 96} L{bx},48" class="wx" marker-end="url(#{i}o)"/>'
    ex = 300 if ada else 370
    o += _lab(ex - 60, 14, 128, 32, "正解 y と比べる", "", "bx", "t-m f-warn")
    o += f'<path d="M{ex - 62},30 L89,30 L89,52" class="wx" marker-end="url(#{i}o)"/>' + text(166, 22, "重みと b を直す", "t-s f-warn", "middle")
    return svg(460, 184, o, "入力に重みを掛けて足し、丸めて予測。正解との差で重みを直す")


def _glyph(cx, cy, step):
    """丸の中の小さなグラフ（階段／まっすぐ）"""
    p = [(cx - 12, cy + 8), (cx, cy + 8), (cx, cy - 8), (cx + 12, cy - 8)] if step else [(cx - 11, cy + 10), (cx + 11, cy - 10)]
    return f'<path d="{path(p)}" class="gx"/>'


def ppn_flow(): return _net(False)
def ada_flow(): return _net(True)


def _sep(kind):
    fr = _Frame(0, 10, 0, 8, 200, 150, 6, 6, 6, 6)
    a, c, o = [], [], ""
    if kind == 0:
        a, c = [(1.2, 2), (2.2, 3.2), (2.6, 1.3), (3.9, 2.4), (4.9, 1.2), (1.4, 4)], [(5, 6.4), (6.2, 5.2), (7.3, 6.7), (8.4, 5.1), (8.9, 3.6), (7.2, 4)]
        o += fr.border((1, 1.35), -9.6, "gx w3")
    elif kind == 1:
        a, c = [(1.4, 2), (2.4, 4), (3.2, 1.6), (4.4, 2.6), (2, 5.6), (6.6, 3.4)], [(4.2, 4.4), (5.6, 6.2), (7, 5.2), (8.4, 6.4), (8.6, 3.2), (7.6, 1.8)]
        o += fr.way([(3.1, 8), (3.2, 5.4), (3.6, 3.8), (5, 3.8), (6, 4.6), (7.4, 4.2), (7.4, 3), (6.4, 2), (6, 0)], "gdash")
    else:
        a = [(5 + 1.2 * math.cos(t), 4 + 1.1 * math.sin(t)) for t in (0, 1.3, 2.5, 3.8, 5)] + [(5, 4)]
        c = [(5 + 3.6 * math.cos(t), 4 + 3 * math.sin(t)) for t in (.2, 1, 1.8, 2.7, 3.5, 4.3, 5.1, 5.8)]
        o += f'<ellipse cx="{fr.X(5):.0f}" cy="{fr.Y(4):.0f}" rx="44" ry="37" class="gdash"/>'
    o += "".join(fr.mark(p, 0, 5) for p in a) + "".join(fr.mark(p, 1, 5) for p in c)
    return svg(200, 150, o, ("直線1本で分けられる", "直線1本では分けられない。曲がった線が要る", "輪の内と外。直線では分けられない")[kind])


def sep_ok(): return _sep(0)
def sep_mix(): return _sep(1)
def sep_ring(): return _sep(2)


# ───── 2.2 コードの結果 ─────
def iris_errors():
    e = _iris_fit()[2]
    fr = _Frame(0.5, 10.4, 0, 3.5, 340, 200, 24, 8, 14, 40)
    o = fr.axes("周（エポック）", "外れた回数", range(1, 11), (0, 1, 2, 3)) + fr.way([(i + 1, v) for i, v in enumerate(e)])
    o += "".join(_dot(fr.X(i + 1), fr.Y(v)) for i, v in enumerate(e)) + text(fr.X(6), fr.Y(0) - 12, "ここから外れなし", "t-s gt")
    return svg(340, 200, o, "周ごとの外れた回数")


def mesh():
    """決定領域の描き方：すき間なく並べた点に、ぜんぶ答えを出させて色を付ける（見やすいように、間隔は粗くした）"""
    w, b, _ = _iris_fit()
    fr = _Frame(3.9, 7.6, 0.2, 6.5, 300, 240)
    o = fr.axes("がくの長さ", "花びらの長さ", (4, 5, 6, 7), (1, 2, 3, 4, 5))
    for i in range(18):
        for j in range(19):
            x, y = 4.05 + i * .2, .35 + j * .29
            o += _dot(fr.X(x), fr.Y(y), 3, "f-ou" if w[0] * x + w[1] * y + b >= 0 else "f-link")
    return svg(300, 240, o, "格子状に並べた点のひとつひとつに、予測の色が付いている")


# ───── 2.3 弱点 ─────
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


# ───── 2.3.1 坂を下る：データ (1,2)(2,4)、予測 w×x、損失 2.5(2−w)² ─────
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


# ───── 2.3.2〜2.3.4 花のデータで動かした結果 ─────
def ada_big():
    fr = _Frame(0.5, 15.5, -1, 24, 300, 220, 30, 8, 12, 40)
    o = fr.axes("周（エポック）", "損失のけた（10の何乗か）", (1, 5, 10, 15), (0, 5, 10, 15, 20))
    return svg(300, 220, o + _curve(fr, _ada2(_X, _Y, 0.1, 15)[2], True), "学習率0.1。損失が周ごとに約50倍になる")


def ada_small():
    fr = _Frame(0.5, 15.5, 0, 0.5, 300, 220, 30, 8, 12, 40)
    o = fr.axes("周（エポック）", "損失", (1, 5, 10, 15), (0, .1, .2, .3, .4))
    return svg(300, 220, o + _curve(fr, _ada2(_X, _Y, 0.0001, 15)[2]), "学習率0.0001。15周してもほとんど減らない")


# 確率的勾配降下法は NumPy の乱数で並べ替えるので、公式コードを動かした結果（eta=0.01, n_iter=15, random_state=1）を写す
_SGD = ((-0.07867268, 0.56739355), 0.50889617, (.13445, .02808, .01935, .01559, .01389, .0133, .01283, .01288, .01252, .01269, .01267, .01269, .01233, .01271, .01246))


def _split_std(w, b, label):
    """標準化したデータと、0.5 になる線"""
    fr = _Frame(-2.4, 2.9, -1.9, 2.1, 300, 240)
    o = fr.half(w, b - .5, 1) + fr.half(w, b - .5, 0) + fr.axes("がくの長さ（標準化）", "花びらの長さ（標準化）", (-2, -1, 0, 1, 2), (-1, 0, 1, 2))
    o += "".join(fr.mark(p, c, 3.4) for p, c in zip(_std2(_X), _Y)) + fr.border(w, b - .5, "gx w3")
    return svg(300, 240, o, label)


def _loss_std(ys, label, ticks, compare=None):
    fr = _Frame(0.5, len(ys) + .5, 0, .55, 300, 240, 30, 8, 12, 40)
    o = fr.axes("周（エポック）", "損失", ticks, (0, .1, .2, .3, .4, .5))
    if compare:
        o += fr.way([(i + 1, v) for i, v in enumerate(compare)], "s-2") + text(fr.X(8.4), fr.Y(compare[8]) - 12, "全部見てから1歩", "t-m f-ink2")
        o += text(fr.X(len(ys)), fr.Y(ys[-1]) - 12, "1本ごとに1歩", "t-m gt", "end")
    return svg(300, 240, o + _curve(fr, ys), label)


def ada_std_split():
    w, b, _ = _ada2(_std2(_X), _Y, .5, 20)
    return _split_std(w, b, "標準化したデータで ADALINE が引いた線")


def ada_std_loss():
    return _loss_std(_ada2(_std2(_X), _Y, .5, 20)[2], "学習率0.5。損失が0.49から0.012まで下がる", (1, 5, 10, 15, 20))


def sgd_std_split():
    return _split_std(_SGD[0], _SGD[1], "確率的勾配降下法で引いた線")


def sgd_std_loss():
    return _loss_std(_SGD[2], "同じ学習率0.01での、損失の減り方", (1, 5, 10, 15), _ada2(_std2(_X), _Y, .01, 15)[2])


# ───── 2.3.3 標準化・2.3.4 SGD：谷を真上から見る（花びらの長さ1つで計算）─────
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
