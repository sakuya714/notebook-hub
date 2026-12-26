# -*- coding: utf-8 -*-
"""Python機械学習（第1〜7章）の図。グラフの数字は全部ここで計算して描く（流れ図と、花・神経細胞・分類の小さい絵は手で書いた）。
色の約束：丸＝クラス0（青緑）／三角＝クラス1（オレンジ）／四角＝クラス2（グレー）／緑＝探しているもの（線・w・b）と、その動き／珊瑚＝外れ。"""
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


def _wire(y, x, w):
    """入力の丸から「足す」への線と、途中の重みの箱（線は箱の所で切る）"""
    at = lambda u: y + (116 - y) * (u - 42) / 120
    o = f'<circle cx="26" cy="{y}" r="15" class="bx"/>' + text(26, y + 5, x, "t-m f-ink", "middle")
    o += f'<path d="M42,{y} L74,{at(74):.1f} M104,{at(104):.1f} L162,116" class="s-ax"/>'
    return o + _box(74, round(at(89) - 11, 1), 30, 22, "cellg", 6) + text(89, at(89) + 5, w, "t-m gt", "middle")


def _net(ada):
    """予測の流れ（左→右）と、直す流れ（上を戻る）。ADALINE は、戻る場所が1つ手前になる"""
    i = "na" if ada else "np"
    o = _heads(i, "f-warn")
    o += "".join(_wire(y, x, w) for y, x, w in ((70, "1", "b"), (116, "x₁", "w₁"), (162, "x₂", "w₂")))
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


# ═════ 第3章 ═════
# 花びらの長さ・幅（mm）。Setosa 50本・Versicolor 50本・Virginica 50本の順。_TE3 は、テストに回る45本の番号
_PL3 = ("14 14 13 15 14 17 14 15 14 15 15 16 14 11 12 15 13 14 17 15 17 15 10 17 19 16 16 15 14 16 16 15 15 14 15 12 13 14 13 15 13 13 13 16 19 14 16 14 15 14 "
        "47 45 49 40 46 45 47 33 46 39 35 42 40 47 36 44 45 41 45 39 48 40 49 47 43 44 48 50 45 35 38 37 39 51 45 45 47 44 41 40 44 46 40 33 42 42 42 43 30 41 "
        "60 51 59 56 58 66 45 63 58 61 51 53 55 50 51 53 55 67 69 50 57 49 67 49 57 60 48 49 56 58 61 64 56 51 56 61 56 55 48 54 56 51 51 59 57 52 50 52 54 51")
_PW3 = ("2 2 2 2 2 4 3 2 2 1 2 2 1 1 2 4 4 3 3 3 2 4 2 5 2 2 4 2 2 2 2 4 1 2 2 2 2 1 2 2 3 3 2 6 4 3 2 2 2 2 14 15 15 13 15 13 16 10 13 14 10 15 10 14 13 14 "
        "15 10 15 11 18 13 15 12 13 14 14 17 15 10 11 10 12 16 15 16 15 13 13 13 12 14 12 10 13 12 13 13 11 13 25 19 21 18 22 21 17 18 18 25 20 19 21 20 24 23 "
        "18 22 23 15 23 20 20 18 21 18 18 18 21 16 19 20 22 15 14 23 24 18 18 21 24 23 19 23 25 23 19 20 23 18")
_TE3 = ("0 1 5 6 7 8 9 11 12 15 16 25 37 43 47 50 53 54 56 57 62 65 66 68 71 74 75 76 94 98 102 106 107 108 111 112 113 120 121 127 141 144 147 148 149")
_P3 = [(int(a) / 10, int(b) / 10) for a, b in zip(_PL3.split(), _PW3.split())]
_C3 = [i // 50 for i in range(150)]
_T3 = {int(i) for i in _TE3.split()}                       # train_test_split(test_size=0.3, random_state=1, stratify=y) と同じ分け方
_TR3 = [i for i in range(150) if i not in _T3]


def _ms3():
    """訓練データの105本で決めた、平均と標準偏差"""
    out = []
    for j in (0, 1):
        c = [_P3[i][j] for i in _TR3]
        m = sum(c) / len(c)
        out.append((m, math.sqrt(sum((v - m) ** 2 for v in c) / len(c))))
    return out


_MS3 = _ms3()
_std3 = lambda p: tuple((v - m) / s for v, (m, s) in zip(p, _MS3))
_S3 = [_std3(p) for p in _P3]


# ───── 決定領域を塗る ─────
def _thin(p, tol=.12):
    """折れ線から、無くても形が変わらない点を抜く"""
    if len(p) < 3:
        return p
    (x0, y0), (x1, y1) = p[0], p[-1]
    n = math.hypot(x1 - x0, y1 - y0)
    d = [(abs((x1 - x0) * (y0 - y) - (x0 - x) * (y1 - y0)) / n if n else math.hypot(x - x0, y - y0)) for x, y in p[1:-1]]
    k = max(range(len(d)), key=d.__getitem__)
    return [p[0], p[-1]] if d[k] < tol else _thin(p[:k + 2], tol)[:-1] + _thin(p[k + 1:], tol)


def _zones(fr, f, nx=56, ny=80, bg=("bg0", "bg1", "bg2"), edge="gx"):
    """紙の上の点に答え（0・1・2）を出させて、答えごとに塗り、変わり目に線を引く。f(x, y) → 答え"""
    xs = [fr.x0 + (fr.x1 - fr.x0) * i / nx for i in range(nx + 1)]
    ys = [fr.y0 + (fr.y1 - fr.y0) * j / ny for j in range(ny + 1)]
    L = [[f(x, y) for x in xs] for y in ys]

    def cut(p, q, a):                                      # p と q の間で、答えが a から変わる所
        for _ in range(9):
            m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            p, q = (m, q) if f(*m) == a else (p, m)
        return fr.X((p[0] + q[0]) / 2), fr.Y((p[1] + q[1]) / 2)

    H = [{i: cut((xs[i], y), (xs[i + 1], y), r[i]) for i in range(nx) if r[i] != r[i + 1]} for y, r in zip(ys, L)]
    V = [{i: cut((xs[i], ys[j]), (xs[i], ys[j + 1]), L[j][i]) for i in range(nx + 1) if L[j][i] != L[j + 1][i]} for j in range(ny)]
    # 塗り：横1行ずつの帯を、並びが同じ間は1枚の多角形につなぐ
    X0, X1, hh = fr.X(fr.x0), fr.X(fr.x1), (fr.y1 - fr.y0) * fr.sy / ny / 2
    top, low, fills, run = fr.Y(fr.y1), fr.Y(fr.y0), {}, []

    def close():
        if not run:
            return
        for k, c in enumerate(run[0][1]):
            a = [(r[2][k], r[0]) for r in run]
            b = [(r[2][k + 1], r[0]) for r in run]
            lo, hi = min(low, run[0][0] + hh + .2), max(top, run[-1][0] - hh - .2)
            a = [(a[0][0], lo)] + a + [(a[-1][0], hi)]
            b = [(b[0][0], lo)] + b + [(b[-1][0], hi)]
            fills.setdefault(c, []).append(path(_thin(a) + _thin(b)[::-1]) + "z")
        run.clear()

    for y, r, h in zip(ys, L, H):
        seq = [r[0]] + [r[i + 1] for i in sorted(h)]
        if run and run[-1][1] != seq:
            close()
        run.append((fr.Y(y), seq, [X0] + [h[i][0] for i in sorted(h)] + [X1]))
    close()
    o = "".join(f'<path d="{" ".join(d)}" class="{bg[c]}"/>' for c, d in sorted(fills.items()))
    # 線：マス目ごとに、変わり目の点どうしを結んでつなぐ
    pt, nb = {}, {}
    for j in range(ny):
        for i in range(nx):
            e = [(k, q[i]) for k, q in ((("h", j, i), H[j]), (("h", j + 1, i), H[j + 1])) if i in q]
            e += [(("v", j, i + d), V[j][i + d]) for d in (0, 1) if i + d in V[j]]
            if len(e) < 2:
                continue
            pt.update(e)
            ks = [k for k, _ in e]
            if len(e) == 2:
                seg = [tuple(ks)]
            else:
                c = ("c", j, i)
                pt[c] = (sum(p[0] for _, p in e) / len(e), sum(p[1] for _, p in e) / len(e))
                seg = [(c, k) for k in ks]
            for a, b in seg:
                nb.setdefault(a, []).append(b)
                nb.setdefault(b, []).append(a)
    ways = []
    for s in sorted(nb, key=lambda k: (len(nb[k]) == 2, k)):   # 端や、3本が集まる所から先にたどる
        while nb[s]:
            w, a = [s], s
            while nb[a]:
                b = nb[a].pop()
                nb[b].remove(a)
                w.append(b)
                a = b
                if len(nb[a]) != 1:
                    break
            ways.append(path(_thin([pt[k] for k in w])))
    return o + (f'<path d="{" ".join(ways)}" class="{edge}"/>' if edge else "")


def _cells(fr, rects, edges, bg=("bg0", "bg1", "bg2")):
    """四角だけでできた領域（決定木・森）。rects：(左, 右, 下, 上, 答え)、edges：境目の線"""
    cx, cy = lambda v: fr.X(min(fr.x1, max(fr.x0, v))), lambda v: fr.Y(min(fr.y1, max(fr.y0, v)))
    g = {}
    for a, b, c, d, k in rects:
        g.setdefault(k, []).append(f"M{cx(a):.1f},{cy(c):.1f} H{cx(b):.1f} V{cy(d):.1f} H{cx(a):.1f}z")
    o = "".join(f'<path d="{" ".join(d)}" class="{bg[k]}"/>' for k, d in sorted(g.items()))
    return o + f'<path d="{" ".join(f"M{cx(a):.1f},{cy(b):.1f} L{cx(c):.1f},{cy(d):.1f}" for a, b, c, d in edges)}" class="gx"/>'


# ───── 学習のすんだモデル（NumPy の乱数や最適化を使う所は、公式コードを動かした結果を写す）─────
_argmax = lambda v: max(range(len(v)), key=v.__getitem__)
_lin = lambda W: (lambda x, y: _argmax([a * x + b * y + c for a, b, c in W]))
_PPN = _lin(((-.10655, -.11837, -.1), (.3179, -.36709, 0), (.36018, .30004, -.4)))                                   # Perceptron(eta0=0.1)
_LR = _lin(((-5.83038, -4.98273, -6.78699), (2.40996, -2.07349, -.75769), (10.58756, 5.80487, -10.17154)))          # LogisticRegression(C=100) 一対他


def _vote(d01, d02, d12):
    """一対一の3試合：プラスなら番号の小さい方の勝ち。勝ち数の多い種類を答える"""
    v = [0, 0, 0]
    v[0 if d01 > 0 else 1] += 1
    v[0 if d02 > 0 else 2] += 1
    v[1 if d12 > 0 else 2] += 1
    return _argmax(v)


def _SVM(x, y):                                            # SVC(kernel='linear', C=1.0)
    return _vote(-1.28109 * x - 1.08908 * y - 1.48831, -.68216 * x - .569 * y - .31354, -2.20581 * x - 1.93705 * y + 2.63526)


# サポートベクトル（花の番号：重み2つ）。SVC(kernel='rbf', C=1.0) の gamma=0.2 と gamma=100
_RBF02 = ("24:.391,0 44:1,1 23:1,.554 26:1,0 58:0,1 93:-1,0 60:-1,0 51:0,1 63:0,1 61:0,1 72:0,1 86:0,1 79:-1,0 81:-.391,0 52:0,1 85:0,1 70:0,1 78:0,1 "
          "84:0,1 91:0,1 83:0,1 77:0,1 129:0,-1 101:0,-1 126:0,-1 118:-.082,0 134:0,-1 146:0,-1 138:0,-1 137:0,-1 123:0,-1 133:-.397,-1 116:0,-1 "
          "109:-.075,0 142:0,-1 119:-1,-1 110:0,-1 103:0,-1")
_RBF100 = ("20:.56,.645 14:.409,.499 24:1,1 44:1,1 22:1,1 13:1,1 18:.878,.938 40:0,.055 30:.201,.168 31:.871,.919 23:1,1 19:.434,.459 4:.243,.285 32:1,1 "
           "41:.984,.994 26:.338,.381 3:.367,.418 42:.389,.356 58:-.376,.652 93:-.544,.946 59:-.58,1 73:-.569,.991 89:-.382,.666 82:-.391,.682 80:-.322,.553 "
           "63:-.334,.555 61:-.611,1 72:0,.983 86:-.269,.208 79:-.347,.604 67:-.627,1 81:-.483,.842 52:-.518,.981 85:-.558,.97 90:-.409,.712 64:-.634,1 "
           "70:-.619,1 84:-.382,.733 91:-.226,.428 83:-.549,1 96:-.306,.534 69:-.264,.47 95:-.372,.648 97:-.051,.089 87:-.296,.514 77:-.543,1 92:-.113,.194 "
           "115:-.351,-.548 124:-.415,-.652 105:-.407,-.637 129:-.557,-.873 126:0,-.512 118:-.533,-.835 136:-.549,-.859 134:-.557,-.873 104:-.341,-.535 "
           "114:-.509,-.797 117:-.476,-.746 146:-.239,-.342 138:-.362,-.956 128:-.026,-.039 122:-.473,-.741 123:-.246,-.593 133:-.322,-.889 116:-.326,-.511 "
           "109:-.323,-.504 125:-.491,-.769 142:-.282,-.455 135:-.446,-.697 139:-.5,-.784 132:-.365,-.572 130:-.487,-.763 131:-.502,-.786 119:-.322,-1 "
           "110:-.47,-.738 100:-.32,-.502 103:-.315,-.493 143:-.373,-.586 145:-.232,-.365")


def _rbf3(s, gamma, b):
    sv = [(*_S3[int(k)], _C3[int(k)], *map(float, v.split(","))) for k, v in (p.split(":") for p in s.split())]

    def f(x, y):
        d = [b[0], b[1], b[2]]
        for a, c, k, u, v in sv:
            q = gamma * ((x - a) ** 2 + (y - c) ** 2)
            if q < 40:
                e = math.exp(-q)
                if k == 0:
                    d[0] += u * e; d[1] += v * e
                elif k == 1:
                    d[0] += u * e; d[2] += v * e
                else:
                    d[1] += u * e; d[2] += v * e
        return _vote(*d)
    return f


_SVR = _rbf3(_RBF02, .2, (.0103, -.0401, -.1218))
_SVR100 = _rbf3(_RBF100, 100, (-.3526, -.4424, -.1266))


def _knn3(k):
    tr = [(*_S3[i], _C3[i]) for i in _TR3]

    def f(x, y):
        c = [0, 0, 0]
        for _, q in sorted([(round((x - a) ** 2 + (y - b) ** 2, 9), -i) for i, (a, b, _) in enumerate(tr)])[:k]:   # 同じ距離なら、番号の大きい花を先に見る（公式の結果と同じになる）
            c[tr[-q][2]] += 1
        return _argmax(c)
    return f


# ───── 決定木（公式コードと同じ決まりで、ここで育てる）─────
def _gini(c):
    n = sum(c)
    return 1 - sum((v / n) ** 2 for v in c)


def _cart(idx, depth):
    """切り方を全部ためして、不純度がいちばん減る所で分ける。同点なら幅で切る（公式の結果と同じ）"""
    c = [sum(_C3[i] == k for i in idx) for k in (0, 1, 2)]
    node = {"c": c, "g": _gini(c), "k": _argmax(c)}
    if depth and node["g"] > 0:
        best = None
        for j in (1, 0):
            u = sorted({_P3[i][j] for i in idx})
            for t in ((a + b) / 2 for a, b in zip(u, u[1:])):
                l, r = [i for i in idx if _P3[i][j] <= t], [i for i in idx if _P3[i][j] > t]
                g = node["g"] - sum(len(s) / len(idx) * _gini([sum(_C3[i] == k for i in s) for k in (0, 1, 2)]) for s in (l, r))
                if best is None or g > best[0] + 1e-9:
                    best = (g, j, t, l, r)
        g, j, t, l, r = best
        node.update(j=j, t=t, gain=g, l=_cart(l, depth - 1), r=_cart(r, depth - 1))
    return node


def _tree_at(n):
    def f(x, y):
        m = n
        while "j" in m:
            m = m["l"] if (x, y)[m["j"]] <= m["t"] else m["r"]
        return m["k"]
    return f


def _tree_zone(fr, n):
    rects, edges = [], []

    def go(m, a, b, c, d):
        if "j" not in m:
            return rects.append((a, b, c, d, m["k"]))
        if m["j"]:
            go(m["l"], a, b, c, m["t"]); go(m["r"], a, b, m["t"], d)
        else:
            go(m["l"], a, m["t"], c, d); go(m["r"], m["t"], b, c, d)
        same = lambda q: {q["k"]} if "j" not in q else same(q["l"]) | same(q["r"])
        if len(same(m["l"]) | same(m["r"])) > 1:           # 両側とも同じ答えなら、境目ではない
            edges.append((a, m["t"], b, m["t"]) if m["j"] else (m["t"], c, m["t"], d))
    go(n, fr.x0, fr.x1, fr.y0, fr.y1)
    return _cells(fr, rects, edges)


_TREE = _cart(_TR3, 4)
# ランダムフォレスト（25本、random_state=1）の答えを、しきい値で区切ったマスごとに写した表。下の行から上へ
_FX = (2.5, 2.6, 2.7, 4.75, 4.85, 4.9, 4.95, 5.0, 5.05, 5.15, 5.35, 5.4, 5.45)
_FY = (.7, .75, 1.35, 1.45, 1.55, 1.6, 1.65, 1.7, 1.75, 1.85)
_FG = ("00011111222222", "00111111122222", "00111111122222", "00111111222222", "00111112222222", "00111111111222",
       "00111111111222", "00111111111222", "00111111122222", "00112222222222", "00222222222222")


def _FOREST(x, y):
    return int(_FG[sum(y > t for t in _FY)][sum(x > t for t in _FX)])


def _forest_zone(fr):
    ex, ey = (fr.x0, *_FX, fr.x1), (fr.y0, *_FY, fr.y1)
    rects = [(ex[i], ex[i + 1], ey[j], ey[j + 1], int(c)) for j, r in enumerate(_FG) for i, c in enumerate(r)]
    edges = [(ex[i], ey[j], ex[i], ey[j + 1]) for j, r in enumerate(_FG) for i in range(1, 14) if r[i] != r[i - 1]]
    edges += [(ex[i], ey[j], ex[i + 1], ey[j]) for j in range(1, 11) for i in range(14) if _FG[j][i] != _FG[j - 1][i]]
    return _cells(fr, rects, edges)


# ───── 花びらの2つの長さで、3種類を分けた図 ─────
def _sq(x, y, r, cls="f-ink2"):
    return f'<rect x="{x - r:.1f}" y="{y - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}" class="{cls}"/>'


def _m3(fr, p, c, r):
    return _sq(fr.X(p[0]), fr.Y(p[1]), r - .3) if c == 2 else fr.mark(p, c, r)


def _three_kinds(f, label, std=True, w=460, h=330, zone=None, names=True, mini=False, seto=(1.45, .74, "middle")):
    """f は答えを出す関数（標準化した値か、cm の値を受け取る）。黒い輪＝テストの花、赤い輪＝外れ"""
    P = _S3 if std else _P3
    bx = (-2.15, 2.25, -1.95, 2.1) if std else (.5, 7.3, 0, 2.75)
    fr = _Frame(*bx, w, h, 6, 6, 6, 6) if mini else _Frame(*bx, w, h, t=26)
    o = zone(fr) if zone else _zones(fr, f, 40, 48) if mini else _zones(fr, f)
    if not mini:
        o += fr.axes("花びらの長さ（標準化）" if std else "花びらの長さ（cm）", "", (-2, -1, 0, 1, 2) if std else range(1, 8), (-1, 0, 1, 2) if std else (.5, 1, 1.5, 2, 2.5))
        o += text(6, 14, "花びらの幅（標準化）" if std else "花びらの幅（cm）", "t-s f-ink2")
    r = 2.5 if mini else 4 if w > 400 else 3.2
    for p, c in sorted({(p, c) for p, c in zip(P, _C3)}):
        o += _m3(fr, p, c, r)
    if not mini:
        o += "".join(f'<circle cx="{fr.X(x):.1f}" cy="{fr.Y(y):.1f}" r="{r + 3}" class="tring"/>' for x, y in sorted({P[i] for i in _T3}))
    miss = sorted({P[i] for i in range(150) if f(*P[i]) != _C3[i]})
    if len(miss) < 20:                                     # 1種類がまるごと外れる図では、輪を付けると見えなくなる
        o += "".join(fr.ring(p, "wx", 5.5 if mini else r + 3) for p in miss)
    if names:
        for k, (x, y, a) in enumerate(((-1.3, -.58, "middle"), (.3, -.62, "middle"), (2.18, .6, "end")) if std else (seto, (3.95, .82, "middle"), (7.2, 1.55, "end"))):
            o += text(fr.X(x), fr.Y(y), ("Setosa", "Versicolor", "Virginica")[k], ("t-m f-link", "t-m f-ou", "t-m f-ink2")[k], a)
    return svg(w, h, o, label)


def ppn3(): return _three_kinds(_PPN, "パーセプトロンが3種類を分けた線。テストの花は黒い輪で囲んである")
def lr3(): return _three_kinds(_LR, "ロジスティック回帰が3種類を分けた線")
def svm3(): return _three_kinds(_SVM, "線形SVMが3種類を分けた線")
def rbf_s(): return _three_kinds(_SVR, "ガンマ0.2。なめらかな境目", w=300, h=240, names=False)
def rbf_l(): return _three_kinds(_SVR100, "ガンマ100。訓練の花のすぐまわりだけを囲む境目", w=300, h=240, names=False)
def tree_zone(): return _three_kinds(_tree_at(_TREE), "決定木が3種類を分けた線。縦と横の線だけでできている", False, zone=lambda fr: _tree_zone(fr, _TREE), seto=(2.1, .3, "start"))
def forest_zone(): return _three_kinds(_FOREST, "ランダムフォレストが3種類を分けた線", False, zone=_forest_zone)
def knn3(): return _three_kinds(_knn3(5), "近い5本の多数決で3種類を分けた線")


def _mini(f, label, std=True, zone=None):
    """まとめの小さい図。目盛りは省く"""
    return _three_kinds(f, label, std, 200, 150, zone, False, True)


def cmp_raw():
    fr = _Frame(.5, 7.3, 0, 2.75, 200, 150, 6, 6, 6, 6)
    return svg(200, 150, "".join(_m3(fr, p, c, 2.5) for p, c in sorted(set(zip(_P3, _C3)))), "もとの花150本")


def cmp_ppn(): return _mini(_PPN, "パーセプトロンの分け方")
def cmp_lr(): return _mini(_LR, "ロジスティック回帰の分け方")
def cmp_svm(): return _mini(_SVM, "線形SVMの分け方")
def cmp_rbf(): return _mini(_SVR, "カーネルSVMの分け方")
def cmp_tree(): return _mini(_tree_at(_TREE), "決定木の分け方", False, lambda fr: _tree_zone(fr, _TREE))
def cmp_forest(): return _mini(_FOREST, "ランダムフォレストの分け方", False, _forest_zone)
def cmp_knn(): return _mini(_knn3(5), "k近傍法の分け方")
def knn_1(): return _mini(_knn3(1), "k＝1。境目がでこぼこになる")
def knn_15(): return _mini(_knn3(15), "k＝15。なめらかな境目")
def knn_70(): return _mini(_knn3(70), "k＝70。1種類がまるごと消える")


# ───── 3.3.1 ロジスティック回帰 ─────
_sig = lambda z: 1 / (1 + math.exp(-z))


def sigmoid():
    fr = _Frame(-6.5, 6.5, 0, 1.12, 460, 270, 34, 12, 12, 40)
    o = f'<rect x="{fr.X(0):.1f}" y="{fr.Y(1.12):.1f}" width="{fr.X(6.5) - fr.X(0):.1f}" height="{fr.Y(0) - fr.Y(1.12):.1f}" class="bg1"/>'
    o += f'<rect x="{fr.X(-6.5):.1f}" y="{fr.Y(1.12):.1f}" width="{fr.X(0) - fr.X(-6.5):.1f}" height="{fr.Y(0) - fr.Y(1.12):.1f}" class="bg0"/>'
    o += fr.axes("合計点 z", "", (-6, -4, -2, 0, 2, 4, 6), (0, .5, 1)) + fr.line((-6.5, 1), (6.5, 1), "s-dash") + fr.line((-6.5, .5), (0, .5), "s-dash") + fr.line((0, 0), (0, 1.12), "s-dash")
    o += fr.way([(-6.5 + i * .1, _sig(-6.5 + i * .1)) for i in range(131)], "gx w3")
    for z, dx, dy, a in ((-4, 0, -12, "middle"), (0, 12, 6, "start"), (2, 12, 8, "start")):
        o += _dot(fr.X(z), fr.Y(_sig(z)), 5) + text(fr.X(z) + dx, fr.Y(_sig(z)) + dy, f"{_sig(z):.2f}", "t-l f-ink", a)
    o += text(fr.X(-6.3), fr.Y(1) + 20, "答えは 0（丸）", "t-m f-link") + text(fr.X(6.3), fr.Y(.12), "答えは 1（三角）", "t-m f-ou", "end") + text(fr.X(-6.5) + 8, fr.Y(.5) - 7, "確率 0.5", "t-s f-ink2")
    return svg(460, 270, o, "シグモイド関数。合計点を0から1の数に変えるS字の曲線")


def logi_flow():
    """ADALINE の流れ図（_net）と同じ並び。活性化関数だけが S 字に変わり、その出口から確率が取れる"""
    i = "nl"
    o = _heads(i, "f-warn")
    o += "".join(_wire(y, x, w) for y, x, w in ((70, "1", "b"), (116, "x₁", "w₁"), (162, "x₂", "w₂")))
    o += '<circle cx="186" cy="116" r="23" class="bx"/>' + text(186, 121, "足す", "t-m f-ink", "middle") + text(186, 157, "合計点 z", "t-s f-ink2", "middle")
    o += _arr([(210, 116), (238, 116)], i) + '<circle cx="262" cy="116" r="22" class="cellg"/>'
    o += f'<path d="{path([(262 - 13 + k * 1.3, 116 + 9 - 18 * _sig((k - 10) * .6)) for k in range(21)])}" class="gx"/>'
    o += text(256, 157, "活性化関数", "t-s f-ink2", "middle") + text(256, 171, "＝シグモイド", "t-s gt", "middle")
    o += _arr([(285, 116), (314, 116)], i) + '<circle cx="338" cy="116" r="22" class="bx"/>' + _glyph(338, 116, True) + text(346, 157, "丸める", "t-s f-ink2", "middle")
    o += _arr([(361, 116), (396, 116)], i) + _lab(398, 98, 56, 36, "予測", "", "bx", "t-m f-ink")
    o += f'<path d="M300,112 L300,48" class="wx" marker-end="url(#{i}o)"/>' + _lab(240, 14, 128, 32, "正解 y と比べる", "", "bx", "t-m f-warn")
    o += f'<path d="M238,30 L89,30 L89,52" class="wx" marker-end="url(#{i}o)"/>' + text(166, 22, "重みと b を直す", "t-s f-warn", "middle")
    o += '<path d="M300,120 L300,186" class="gdash"/>' + _lab(212, 188, 176, 36, "三角である確率 0.8", "", "cellg", "t-m gt")
    return svg(460, 230, o, "ロジスティック回帰の流れ。活性化関数がシグモイドになり、その出口の値が確率として読める")


def ppn_flow2(): return _net(False).replace('"np', '"np2').replace("#np", "#np2")
def ada_flow2(): return _net(True).replace('"na', '"na2').replace("#na", "#na2")


# ───── 3.3 ADALINE とロジスティック回帰に、長さ20の花を足す ─────
def _far(logi):
    """長さ 1・2（丸）と 3・4（三角）で引いた線に、長さ20の三角を足して引き直す。
    ADALINE は最小二乗の答え、ロジスティック回帰は scikit-learn（C=10）の答え"""
    fr = _Frame(0, 21, -.35, 1.75, 300, 224, 26, 8, 10, 40)
    o = fr.axes("花びらの長さ", "", (5, 10, 15, 20), (0, 1))
    if logi:
        f, cut = (lambda x: _sig(2.651 * x - 6.627)), 2.5
        o += fr.line((0, 1), (21, 1), "s-dash") + fr.way([(i * .1, f(i * .1)) for i in range(211)], "gx w3")
        o += text(fr.X(20), fr.Y(1.17), "ずれ ほぼ0", "t-m f-ink", "end")
    else:
        old, f, cut = (lambda x: .4 * x - .5), (lambda x: .036 * x + .384), 3.222
        o += fr.line((.375, old(.375)), (5.4, old(5.4)), "gold") + fr.line((0, f(0)), (21, f(21)), "gx w3")
        o += text(fr.X(5.9), fr.Y(1.5), "足す前の線", "t-s f-ink2")
        o += text(fr.X(20), fr.Y(1.25), "これに合わせて寝た", "t-m f-ink", "end")
    o += fr.line((cut, -.35), (cut, 1.75), "s-dash")
    o += text(fr.X(cut) + 5, fr.Y(-.27), f"境目 {cut:.1f}", "t-m gt")
    for x, c in ((1, 0), (2, 0), (3, 1), (4, 1), (20, 1)):
        o += fr.mark((x, c), c, 5)
    if not logi:
        o += fr.ring((3, 1), "wx", 10)
    return svg(300, 224, o, "長さ20の花を足すと、" + ("ロジスティック回帰の境目は2.5のまま" if logi else "ADALINEの境目は3.2に動き、長さ3の花を外す"))


def far_ada(): return _far(False)
def far_logi(): return _far(True)


def log01():
    """log のグラフ。確率が入る 0〜1 の所だけ色を付ける"""
    fr = _Frame(0, 3, -4.2, 1.4, 300, 250, 30, 10, 10, 14)
    o = f'<rect x="{fr.X(0):.1f}" y="{fr.Y(0):.1f}" width="{fr.X(1) - fr.X(0):.1f}" height="{fr.Y(-4.2) - fr.Y(0):.1f}" class="bg1"/>'
    o += fr.line((0, 0), (3, 0), "s-ax") + fr.line((0, -4.2), (0, 1.4), "s-ax")
    o += "".join(text(fr.X(0) - 5, fr.Y(v) + 4, f"{v}".replace("-", "−"), "t-s f-ink3", "end") for v in (1, 0, -1, -2, -3, -4))
    o += fr.way([(math.exp(-4.2 + i * .05), -4.2 + i * .05) for i in range(int((4.2 + math.log(3)) / .05) + 1)], "gx w3")
    for p in (.1, .5, 1):
        o += _dot(fr.X(p), fr.Y(math.log(p)), 5)
    o += text(fr.X(1) + 8, fr.Y(0) + 18, "log 1 ＝ 0", "t-m f-ink") + text(fr.X(1) + 8, fr.Y(-1.15) + 5, "log 0.5 ＝ −0.69", "t-m f-ink") + fr.line((.56, -.78), (1.02, -1.12), "s-dash")
    o += text(fr.X(1) + 8, fr.Y(-2.3) + 5, "log 0.1 ＝ −2.30", "t-m f-ink") + fr.line((.17, -2.3), (.98, -2.3), "s-dash")
    o += text(fr.X(1) + 8, fr.Y(-3.6), "確率は、色の所だけ", "t-s f-ink2")
    return svg(300, 250, o, "logのグラフ。1でちょうど0になり、1より小さいとマイナス")


# ───── 3.3.2 損失 ─────
def nll():
    fr = _Frame(0, 1, 0, 4.8, 460, 290, 34, 14, 14, 40)
    o = text(fr.X(0) + 14, fr.Y(fr.y1) + 8, "損失", "t-s f-ink2") + fr.axes("シグモイドを通した値（三角である確率）", "", (0, .2, .4, .6, .8, 1), (0, 1, 2, 3, 4))
    ps = [.0083 + i * (.9917 - .0083) / 160 for i in range(161)]
    o += fr.way([(p, -math.log(p)) for p in ps], "orx") + fr.way([(p, -math.log(1 - p)) for p in ps], "lkx")
    o += text(fr.X(.045), fr.Y(4.2), "正解が 1（三角）のとき", "t-m f-ou") + text(fr.X(.955), fr.Y(3.55), "正解が 0（丸）のとき", "t-m f-link", "end")
    for p, dx, dy, a in ((.1, 12, 0, "start"), (.9, 0, -12, "middle")):
        o += fr.mark((p, -math.log(p)), 1, 6) + text(fr.X(p) + dx, fr.Y(-math.log(p)) + dy, f"{-math.log(p):.2f}", "t-l f-ink", a)
    return svg(460, 290, o, "確率の外れ具合と損失。正解から離れるほど、損失が急に大きくなる")


# ───── 3.3.3 自分で書いたロジスティック回帰 ─────
def _lrgd():
    """訓練データのうち Setosa と Versicolor の70本で、学習率0.3・1000周。最初の重みは公式コードの乱数と同じ値"""
    X, Y = [_S3[i] for i in _TR3 if _C3[i] < 2], [_C3[i] for i in _TR3 if _C3[i] < 2]
    n, w, b, loss = len(X), (0.01624345, -0.00611756), 0.0, []
    for _ in range(1000):
        a = [_sig(w[0] * x[0] + w[1] * x[1] + b) for x in X]
        loss.append(-sum(math.log(p if y else 1 - p) for p, y in zip(a, Y)) / n)
        e = [y - p for y, p in zip(Y, a)]
        w = tuple(w[j] + .3 * sum(v * x[j] for v, x in zip(e, X)) / n for j in (0, 1))
        b += .3 * sum(e) / n
    return w, b, loss, X, Y


def lrgd_split():
    w, b, _, X, Y = _lrgd()
    fr = _Frame(-1.9, 1.1, -1.8, 1.2, 300, 240, t=26)
    o = fr.half(w, b, 1) + fr.half(w, b, 0) + fr.axes("花びらの長さ（標準化）", "", (-1, 0, 1), (-1, 0, 1)) + text(6, 14, "花びらの幅（標準化）", "t-s f-ink2")
    return svg(300, 240, o + "".join(fr.mark(p, c, 3.6) for p, c in sorted(set(zip(X, Y)))) + fr.border(w, b, "gx w3"), "ロジスティック回帰が、丸と三角の間に引いた線")


def lrgd_loss():
    ls = _lrgd()[2]
    fr = _Frame(0, 1000, 0, .85, 300, 240, 30, 12, 12, 40)
    o = fr.axes("周（エポック）", "損失", (1, 250, 500, 750, 1000), (0, .2, .4, .6))
    pick = [*range(0, 100, 4), *range(100, 1000, 25), 999]
    o += fr.way([(i + 1, ls[i]) for i in pick], "gx w3")
    for i in (0, 99, 999):
        o += _dot(fr.X(i + 1), fr.Y(ls[i]), 4.5) + text(fr.X(i + 1) + (10 if i < 900 else 2), fr.Y(ls[i]) + (-6 if i else 5), f"{ls[i]:.2f}", "t-m f-ink", "start" if i < 900 else "end")
    return svg(300, 240, o, "損失が0.69から0.01まで下がる")


# ───── 3.3.5 過学習と正則化 ─────
def _smooth(p, n=14):
    """点を順に通る、なめらかな曲線"""
    q, out = [p[0], *p, p[-1]], []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i / n
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out + [p[-1]]


_FA = [(1, 3), (1.7, 5.2), (2.5, 3.5), (3.2, 6.3), (4.4, 4.3), (5.1, 6.9), (6, 5.6), (6.9, 7.3), (2, 7.1), (6.6, 2.5)]
_FB = [(2.4, .9), (4, 1.5), (5.2, 2.5), (7.4, 4.5), (8.1, 2.9), (8.8, 5.6), (9.3, 7.2), (7.7, 1), (5.6, .8), (3.5, 4.9)]


def _fit(way, miss, label):
    fr = _Frame(0, 10, 0, 8, 200, 150, 6, 6, 6, 6)
    o = fr.way(way, "gx w3") + "".join(fr.mark(p, 0, 5) for p in _FA) + "".join(fr.mark(p, 1, 5) for p in _FB)
    return svg(200, 150, o + "".join(fr.ring(p, "wx", 9.5) for p in miss), label)


def fit_low(): return _fit([(0, 5.2), (10, 3.9)], [(1, 3), (2.5, 3.5), (4.4, 4.3), (6.6, 2.5), (8.8, 5.6), (9.3, 7.2), (7.4, 4.5), (3.5, 4.9)], "まっすぐな線では、たくさん外れる")
def fit_ok(): return _fit(_smooth([(0, 1.6), (2, 2), (4, 2.7), (6, 4), (7.6, 5.9), (8.8, 8)]), [(6.6, 2.5), (3.5, 4.9)], "ゆるく曲がった線。外れは2つ")
def fit_high(): return _fit(_smooth([(0, 1.5), (1.7, 1.9), (2.9, 2.6), (3.2, 3.9), (2.8, 5), (3.4, 5.6), (4.1, 5.2), (3.8, 3.7), (4.4, 3.1), (5.6, 3.4), (6, 2.3), (6.5, 1.7), (7.2, 2.2), (7, 3.5), (6.6, 4.6), (7.3, 5.8), (8.1, 6.4), (8.5, 8)]), [], "全部の点に合わせて、くねくね曲がった線")


def _dart(pts, label):
    o = "".join(f'<circle cx="80" cy="80" r="{r}" class="{c}"/>' for r, c in ((72, "ringl"), (50, "ringl"), (28, "ringl"), (9, "gf")))
    return svg(160, 160, o + "".join(f'<circle cx="{x}" cy="{y}" r="5.5" class="hollow"/>' for x, y in pts), label)


# 矢の平均は、バイアスが低い2つで (80, 80)、高い2つで (112, 50)
def dart_ll(): return _dart([(70, 72), (91, 74), (88, 92), (69, 89), (82, 68), (80, 85)], "矢が真ん中に集まっている")
def dart_lh(): return _dart([(38, 52), (116, 34), (128, 98), (84, 138), (30, 104), (84, 54)], "矢の平均は真ん中だが、ばらばら")
def dart_hl(): return _dart([(102, 42), (123, 44), (120, 62), (101, 59), (114, 38), (112, 55)], "矢はそろっているが、右上にずれている")
def dart_hh(): return _dart([(74, 30), (140, 24), (146, 72), (112, 98), (84, 62), (116, 14)], "矢が右上にずれていて、ばらばら")


def l2_min():
    """もとの損失 0.25(w−3)² に、罰 0.25w² を足す。底は 3 から 1.5 へ動く"""
    fr = _Frame(-.6, 4.6, 0, 4.2, 300, 240, 26, 8, 12, 40)
    a, b = (lambda w: .25 * (w - 3) ** 2), (lambda w: .25 * w * w)
    ws = [-.6 + i * 5.2 / 100 for i in range(101)]
    way = lambda f, c: fr.way([(w, f(w)) for w in ws if f(w) <= 4.2], c)
    o = fr.axes("重み w", "", (0, 1, 2, 3, 4), (0, 1, 2, 3, 4)) + way(a, "s-2") + way(b, "wx") + way(lambda w: a(w) + b(w), "gx w3")
    for w, f, c in ((3, a, "f-ink2"), (1.5, lambda w: a(w) + b(w), "gf")):
        o += fr.line((w, 0), (w, f(w)), "s-dash") + _dot(fr.X(w), fr.Y(f(w)), 5, c)
    o += text(fr.X(1.5), fr.Y(1.125) - 12, "新しい底", "t-m gt", "middle") + text(fr.X(3) + 2, fr.Y(0) - 10, "もとの底", "t-m f-ink2", "middle")
    o += text(fr.X(4.55), fr.Y(.98), "もとの損失", "t-m f-ink2", "end") + text(fr.X(3.55), fr.Y(2.35), "罰", "t-m f-warn") + text(fr.X(3.35), fr.Y(3.4), "合計", "t-m gt", "end")
    return svg(300, 240, o, "損失に罰を足すと、いちばん低い所が0の方へ動く")


# C を 10 の −5 乗から 4 乗まで変えて、LogisticRegression（一対他、クラス1の機械）を動かした重み（長さ, 幅）
_CPATH = ((.0001, .0001), (.0009, .0006), (.0091, .0054), (.0706, .034), (.3095, -.0312), (1.1569, -.8196), (2.1593, -1.8205), (2.41, -2.0735), (2.4394, -2.1033), (2.4424, -2.1063))


def c_path():
    fr = _Frame(-5.2, 4.3, -2.6, 2.9, 300, 240, 30, 8, 12, 40)
    o = fr.axes("C（10の何乗か）", "重み", (-4, -2, 0, 2, 4), (-2, -1, 0, 1, 2)) + fr.line((-5.2, 0), (4.3, 0), "s-dash")
    for j, c, d in ((0, "gx w3", "gf"), (1, "s-2", "f-ink2")):
        p = [(i - 5, v[j]) for i, v in enumerate(_CPATH)]
        o += fr.way(p, c) + "".join(_dot(fr.X(x), fr.Y(y), 3.4, d) for x, y in p)
    o += text(fr.X(4.2), fr.Y(1.72), "長さの重み", "t-m gt", "end") + text(fr.X(4.2), fr.Y(-1.55), "幅の重み", "t-m f-ink2", "end")
    o += text(fr.X(-5), fr.Y(-.42), "0 に近い", "t-m f-ink2")
    return svg(300, 240, o, "Cを小さくすると、2つの重みが0に近づく")


# ───── 3.4 SVM ─────
_MA, _MB = [(1, 3), (3, 1), (1, 1), (2, 1), (.8, 2)], [(3, 5), (6, 2), (5, 5), (6, 4), (4.6, 6)]
_SA, _SB = [(1, 4.2), (1.3, 3.1), (2, 2.3), (1.2, 1.2), (2.1, .9), (5.2, .8)], [(4.4, 5), (4.8, 3.6), (5.6, 4.4), (6.3, 3), (5.9, 5.6), (4.3, 2.9)]


def _road(fr, w, b):
    """道（合計点が −1 から 1 の間）を塗り、両側の道の端と、真ん中の線を引く"""
    poly = [(fr.x0, fr.y0), (fr.x1, fr.y0), (fr.x1, fr.y1), (fr.x0, fr.y1)]
    for s in (1, -1):                                      # s·(w·x+b) ≦ 1 の側だけ残す
        g = lambda p: 1 - s * (w[0] * p[0] + w[1] * p[1] + b)
        out = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            a, c = g(p), g(q)
            if a >= 0:
                out.append(p)
            if a * c < 0:
                t = a / (a - c)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        poly = out
    return f'<path d="{path([(fr.X(x), fr.Y(y)) for x, y in poly])}z" class="road-in"/>' + fr.border(w, b - 1, "gdash") + fr.border(w, b + 1, "gdash") + fr.border(w, b, "gx w3")


def _svm_dots(fr, a, b):
    return "".join(fr.mark(p, 0, 6) for p in a) + "".join(fr.mark(p, 1, 6) for p in b)


def svm_many():
    fr = _Frame(0, 7, 0, 7, 300, 270, 12, 8, 8, 14)
    o = fr.axes() + "".join(fr.border(w, b, "s-2") for w, b in (((1.6, 1), -7), ((.5, 1), -4.3), ((3.2, 1), -12)))
    return svg(300, 270, o + _svm_dots(fr, _MA, _MB), "2種類を分ける線は、何本も引ける")


def svm_best():
    fr = _Frame(0, 7, 0, 7, 300, 270, 12, 8, 8, 14)
    o = _heads("sv") + _road(fr, (.5, .5), -3) + fr.axes() + _svm_dots(fr, _MA, _MB)
    o += "".join(fr.ring(p, "s-ink", 11) for p in (_MA[0], _MA[1], _MB[0], _MB[1]))
    a, c = (2.05, 1.95), (4.05, 3.95)
    o += f'<path d="M{fr.X(a[0]):.1f},{fr.Y(a[1]):.1f} L{fr.X(c[0]):.1f},{fr.Y(c[1]):.1f}" class="gx" marker-start="url(#svo)" marker-end="url(#svo)"/>'
    o += text(fr.X(2.6), fr.Y(1.98), "2.83", "t-l gt")
    o += text(fr.X(6.9), fr.Y(.35), "z＝0", "t-m gt", "end") + text(fr.X(3.95), fr.Y(.35), "z＝−1", "t-s f-ink2", "start") + text(fr.X(1.6), fr.Y(6.55), "z＝1", "t-s f-ink2")
    return svg(300, 270, o, "いちばん近い点までの幅が、いちばん広くなる線")


def _soft(w, b, label, slack=()):
    fr = _Frame(0, 7, -.6, 6.3, 300, 270, 12, 8, 8, 14)
    n2 = w[0] ** 2 + w[1] ** 2
    o = _road(fr, w, b) + fr.axes()
    for p, s in slack:                                     # 道の端からどれだけ入り込んだか（端への垂線）
        z = w[0] * p[0] + w[1] * p[1] + b
        o += fr.line(p, (p[0] + (s - z) * w[0] / n2, p[1] + (s - z) * w[1] / n2), "wx")
    return svg(300, 270, o + _svm_dots(fr, _SA, _SB), label)


# 上の点で SVC(kernel='linear') を動かした結果。C=1000 と C=0.2
def svm_hard(): return _soft((1.18, 1.458), -8.304, "Cが大きいとき。外れを許さず、道がせまい")
def svm_soft(): return _soft((.574, .302), -2.843, "Cが小さいとき。1つの外れを許して、道が広い", [((5.2, .8), -1), ((4.3, 2.9), 1)])


def hinge():
    fr = _Frame(-2, 4, 0, 3.2, 300, 240, 26, 8, 12, 40)
    zs = [-2 + i * .1 for i in range(61)]
    o = fr.axes("合計点 z（正解は三角）", "損失", (-2, -1, 0, 1, 2, 3, 4), (1, 2, 3))
    o += fr.way([(z, math.log(1 + math.exp(-z))) for z in zs], "s-2") + fr.way([(-2, 3), (1, 0), (4, 0)], "gx w3")
    o += text(fr.X(.72), fr.Y(.82), "ロジスティック回帰", "t-m f-ink2") + text(fr.X(-1.25), fr.Y(2.6), "SVM", "t-m gt") + text(fr.X(3.1), fr.Y(.3), "ちょうど 0", "t-m gt", "middle")
    return svg(300, 240, o, "合計点と損失。SVMは1を超えるとちょうど0、ロジスティック回帰は0にならない")


# ───── 3.5 カーネル SVM ─────
_XORD = ("1624,-612 -528,-1073 865,-2302 1745,-761 319,-249 1462,-2060 -322,-384 1134,-1100 -172,-878 42,583 -1101,1145 902,502 901,-684 -123,-936 -268,530 "
         "-692,-397 -687,-845 -671,-13 -1117,234 1660,742 -192,-888 -747,1692 51,-637 191,2100 120,617 300,-352 -1143,-349 -209,587 839,931 286,885 -754,1253 "
         "513,-298 489,-76 1132,1520 2186,-1396 -1444,-504 160,876 316,-2022 -306,828 230,762 -222,-201 187,410 198,119 -671,378 122,1129 1199,185 -375,-639 "
         "423,77 -344,44 -620,698 -447,1225 403,594 -1095,169 741,-954 -266,33 -1373,315 846,-860 351,-1312 -39,-1616 1121,409 -25,-775 1274,1967 -1858,1236 "
         "1628,338 -1199,863 -181,-604 -1230,551 793,-624 521,-1144 802,47 -187,-102 869,750 529,138 78,618 232,683 -310,-2435 1039,2187 441,-100 -136,-119 "
         "17,-1122 -517,-997 249,-297 495,-175 986,214 2191,-1896 -647,901 2528,-249 44,-226 1331,-287 680,-320 -1273,314 503,1293 -110,-617 563,241 281,-73 "
         "1160,369 1905,1111 659,-1627 602,420 811,1044 -401,824 -562,1955 -1332,-1761 -1651,-891 -1119,1956 -326,-1343 1114,-587 -1237,876 623,-435 1408,129 "
         "1617,503 1559,109 -1220,2449 -546,-199 -700,-203 243,202 661,1792 -120,-1233 -1182,-666 -1674,825 -498,-311 -2,-1397 -861,675 619,-443 1811,-1306 "
         "-345,-231 -2793,1938 366,-1045 2051,586 430,-607 106,-1526 795,-374 134,1202 285,262 276,-733 836,1543 759,885 -877,-868 -1441,1232 -254,1400 "
         "-782,-438 95,921 61,211 17,177 -1116,81 -187,-57 492,-681 -85,-297 417,785 -955,586 2066,-1471 -830,-881 -279,1623 13,-695 622,-600 1123,305 "
         "1389,-661 3031,825 655,-51 -726,-868 -136,-797 283,-826 621,956 -706,1193 -238,1155 438,1122 -997,-107 1451,-618 -2037,-1943 -2506,-2114 -412,1279 "
         "-442,324 -110,9 -168,-174 461,-1176 1010,920 -195,805 -701,-537 156,-190 -449,-672 -557,939 -1943,352 -236,728 515,-2783 585,324 22,-469 853,-413 "
         "1835,564 2138,-786 -1756,715 853,35 -1539,-448 618,-184 -116,-175 -934,-533 -1427,1768 -475,478 -1022,795 -1873,921 -35,2111")
_XORSV = ("6:-10 8:-10 9:-10 13:-10 17:-10 20:-10 23:-8 24:-10 36:-10 40:-10 41:-10 42:-10 44:-10 45:-6.205 47:-10 58:-10 60:-10 65:-10 69:-10 70:-10 72:-10 "
          "73:-10 78:-10 92:-10 93:-10 109:-10 111:-10 113:-10 114:-10 115:-10 117:-10 120:-1.565 121:-10 125:-10 132:-10 133:-10 141:-10 142:-10 143:-10 "
          "145:-10 147:-10 160:-10 166:-10 173:-10 190:-10 193:-10 4:10 14:10 18:10 22:10 25:10 27:10 31:10 32:10 38:10 43:10 48:10 52:10 54:10 77:10 79:10 "
          "81:10 82:10 86:1.232 87:10 89:10 94:10 100:10 108:10 123:10 127:9.958 129:10 130:10 131:10 134:10 139:10 144:10 146:10 153:10 158:10 161:10 164:10 "
          "171:10 172:10 176:10 178:10 182:10 185:10 186:4.581 192:10 196:10 199:10")
_XOR = [(int(a) / 1000, int(b) / 1000) for a, b in (p.split(",") for p in _XORD.split())]
_XY = [int((a > 0) != (b > 0)) for a, b in _XOR]           # どちらか片方だけがプラスなら 1
_XFR = lambda: _Frame(-3.1, 3.2, -3, 2.6, 300, 270, 26, 6, 6, 22)


def xor_dots():
    fr = _XFR()
    o = fr.axes("", "", (-2, 0, 2), (-2, 0, 2)) + fr.line((-3.1, 0), (3.2, 0), "s-dash") + fr.line((0, -3), (0, 2.6), "s-dash")
    return svg(300, 270, o + "".join(fr.mark(p, c, 3.6) for p, c in zip(_XOR, _XY)), "右上と左下が丸、左上と右下が三角")


def xor_rbf():
    sv = [(*_XOR[int(k)], float(v)) for k, v in (p.split(":") for p in _XORSV.split())]
    f = lambda x, y: int(sum(v * math.exp(-.1 * ((x - a) ** 2 + (y - b) ** 2)) for a, b, v in sv) + .160255 > 0)
    fr = _XFR()
    o = _zones(fr, f, 44, 56) + fr.axes("", "", (-2, 0, 2), (-2, 0, 2)) + "".join(fr.mark(p, c, 3.6) for p, c in zip(_XOR, _XY))
    return svg(300, 270, o + "".join(fr.ring(p, "wx", 7) for p, c in zip(_XOR, _XY) if f(*p) != c), "RBFカーネルのSVMが引いた、曲がった境目")


_RING = (lambda r: [((.12 + .42 * r.random(), 6.283 * r.random()), 0) for _ in range(30)] + [((.92 + .22 * r.random(), 6.283 * (i + r.random()) / 44), 1) for i in range(44)])(random.Random(3))
_RING = [((d * math.cos(t), d * math.sin(t)), c) for (d, t), c in _RING]


def _ring2(line):
    fr = _Frame(-1.3, 1.3, -1.3, 1.3, 220, 216, 12, 8, 6, 20)
    o = fr.axes("x₁", "x₂") + (f'<circle cx="{fr.X(0):.1f}" cy="{fr.Y(0):.1f}" r="{math.sqrt(.55) * fr.sx:.1f}" class="gx w3"/>' if line else "")
    return svg(220, 216, o + "".join(fr.mark(p, c, 4) for p, c in _RING), "もとの平面に戻すと、境目は円になる" if line else "丸を三角が囲んでいる")


def ring_a(): return _ring2(False)
def ring_c(): return _ring2(True)


def ring_b():
    """3つ目の軸に x₁²＋x₂² を取って、斜め上から見る。平らな板（高さ 0.55）で上下に分かれる"""
    P = lambda x, y, z: (106 + 60 * (x * .94 + y * .34), 158 - 74 * z + 60 * (x * .16 - y * .30))
    o = ""
    for z in (0,):
        o += f'<path d="{path([P(-1.25, -1.25, z), P(1.25, -1.25, z), P(1.25, 1.25, z), P(-1.25, 1.25, z)])}z" class="ringl"/>'
    pts = sorted(((p, p[0] ** 2 + p[1] ** 2, c) for p, c in _RING), key=lambda q: (q[2], q[0][1] * -1))
    dots = lambda k: "".join((f'<circle cx="{P(*p, z)[0]:.1f}" cy="{P(*p, z)[1]:.1f}" r="4" class="f-link"/>' if c == 0 else
                              (lambda u, v: f'<path d="M{u:.1f},{v - 5:.1f} l4.6,8.4 h-9.2z" class="f-ou"/>')(*P(*p, z))) for p, z, c in pts if c == k)
    q = [P(a, b, .55) for a, b in ((-1.25, -1.25), (1.25, -1.25), (1.25, 1.25), (-1.25, 1.25))]
    o += dots(0) + f'<path d="{path(q)}z" class="plate"/>' + dots(1)
    a, b = P(-1.25, -1.25, 0), P(-1.25, -1.25, 1.75)
    o += f'<path d="{path([a, b])}" class="s-ax"/>' + text(b[0], b[1] - 8, "x₁²＋x₂²", "t-s f-ink2")
    return svg(220, 210, o, "中心からの遠さを高さにすると、三角だけが高い所へ上がり、平らな板で分けられる")


def rbf_sim():
    fr = _Frame(0, 5, 0, 1.1, 300, 230, 30, 8, 12, 40)
    o = fr.axes("2本の花の距離", "似ている度合い", (0, 1, 2, 3, 4, 5), (0, .5, 1))
    xs = [i * .05 for i in range(101)]
    for g, c in ((.2, "gx w3"), (100, "wx")):
        o += fr.way([(x, math.exp(-g * x * x)) for x in ([i * .01 for i in range(40)] + [5] if g > 1 else xs)], c)
    for x in (1, 2, 3):
        o += _dot(fr.X(x), fr.Y(math.exp(-.2 * x * x)), 4.5) + text(fr.X(x) + 8, fr.Y(math.exp(-.2 * x * x)) - 6, f"{math.exp(-.2 * x * x):.2f}", "t-m f-ink")
    o += text(fr.X(3.15), fr.Y(.42), "γ＝0.2", "t-m gt") + text(fr.X(.32), fr.Y(.1), "γ＝100", "t-m f-warn")
    return svg(300, 230, o, "距離が離れるほど、似ている度合いが0に近づく。ガンマが大きいと、すぐ0になる")


# ───── 3.6 決定木 ─────
def lunch():
    o = arrow_defs("lu")
    e = lambda a, b, t, x, y, an="middle": f'<path d="{path([a, b])}" class="s-ax" marker-end="url(#lu)"/>' + text(x, y, t, "t-m gt", an)
    o += e((150, 46), (72, 92), "いいえ", 92, 66, "end") + e((190, 46), (256, 92), "はい", 240, 66, "start")
    o += e((226, 134), (140, 182), "500円まで", 166, 152, "end") + e((300, 134), (352, 182), "それ以上", 342, 154, "start")
    o += e((330, 224), (262, 270), "はい", 280, 244, "end") + e((384, 224), (412, 270), "いいえ", 412, 244, "start")
    o += _lab(70, 8, 200, 38, "30分以上ある？", "", "cellg", "t-l f-ink") + _lab(186, 94, 156, 40, "いくら使える？", "", "cellg", "t-l f-ink") + _lab(278, 184, 156, 40, "友だちも来る？", "", "cellg", "t-l f-ink")
    o += _lab(8, 94, 120, 40, "コンビニ") + _lab(76, 184, 120, 40, "学食") + _lab(196, 272, 120, 40, "定食屋") + _lab(336, 272, 120, 40, "ラーメン")
    o += text(280, 32, "根：最初の質問", "t-s f-ink3") + text(352, 119, "節：次の質問", "t-s f-ink3") + text(8, 152, "葉：答え", "t-s f-ink3")
    return svg(460, 318, o, "昼ごはんを決める木。質問に答えながら下へ進むと、答えに着く")


def _split(kids, label):
    """1つのまとまりを2つに分ける。帯の長さが本数（青緑＝丸、オレンジ＝三角）"""
    o = arrow_defs("sp")

    def bar(cx, y, a, b, k=1.5):
        w = (a + b) * k
        s = _box(cx - w / 2, y, a * k, 24, "f-link", 0) + (_box(cx - w / 2 + a * k, y, b * k, 24, "f-ou", 0) if b else "")
        return s + text(cx, y + 42, f"丸{a}・三角{b}", "t-m f-ink", "middle")
    o += bar(150, 8, 40, 40)
    for cx, (a, b) in zip((74, 226), kids):
        o += f'<path d="M{150 + (cx - 150) * .25:.0f},58 L{cx},84" class="s-ax" marker-end="url(#sp)"/>' + bar(cx, 90, a, b)
    return svg(300, 140, o, label)


def split_a(): return _split(((30, 10), (10, 30)), "丸40・三角40を、30と10、10と30に分ける")
def split_b(): return _split(((20, 40), (20, 0)), "丸40・三角40を、20と40、20と0に分ける")


def impurity():
    fr = _Frame(0, 1, 0, 1.12, 460, 290, 34, 12, 12, 40)
    H = lambda p: 0 if p in (0, 1) else -p * math.log2(p) - (1 - p) * math.log2(1 - p)
    ps = [i / 100 for i in range(101)]
    o = fr.axes("三角の割合", "不純度", (0, .25, .5, .75, 1), (0, .5, 1))
    o += fr.way([(p, H(p)) for p in ps], "s-ink") + fr.way([(p, H(p) / 2) for p in ps], "s-dash") + fr.way([(0, 0), (.5, .5), (1, 0)], "wx") + fr.way([(p, 2 * p * (1 - p)) for p in ps], "gx w3")
    o += text(fr.X(.5), fr.Y(1) - 8, "エントロピー", "t-m f-ink", "middle") + text(fr.X(.5), fr.Y(.5) - 9, "ジニ不純度", "t-m gt", "middle")
    o += text(fr.X(.5), fr.Y(.26), "分類誤差", "t-m f-warn", "middle")
    o += text(fr.X(.5), fr.Y(.72), "点線は、エントロピーの半分", "t-s f-ink2", "middle")
    return svg(460, 290, o, "3つの不純度。どれも、割合が半々のときに最大、片方だけなら0")


def _cutfig(depth, label):
    n = _cart(_TR3, depth)
    return _mini(_tree_at(n), label, False, lambda fr: _tree_zone(fr, n))


def cut1(): return _cutfig(1, "1回切ったところ。下がSetosa")
def cut2(): return _cutfig(2, "2回切ったところ。右上がVirginica")
def cut4(): return _cutfig(4, "深さ4まで切ったところ")


def tree_iris():
    """公式の図と同じ木。数字は _cart で計算した値"""
    at = {"": (148, 6), "l": (62, 104), "r": (232, 104), "rl": (112, 202), "rr": (306, 202), "rrl": (140, 300), "rrr": (346, 300),
          "rrll": (57, 398), "rrlr": (172, 398), "rrrl": (288, 398), "rrrr": (403, 398)}
    o, boxes = arrow_defs("tr"), ""

    def go(m, k):
        nonlocal o, boxes
        x, y = at[k]
        leaf = "j" not in m
        w = 108 if leaf else 148
        boxes += _box(x - w / 2, y, w, 66, ("bg0", "bg1", "bx")[m["k"]] if leaf else "cellg")
        boxes += text(x, y + 20, ("Setosa", "Versicolor", "Virginica")[m["k"]] if leaf else f'{("長さ", "幅")[m["j"]]} ≦ {m["t"]:.2f}', ("t-m f-link", "t-m f-ou", "t-m f-ink")[m["k"]] if leaf else "t-l gt", "middle")
        boxes += text(x, y + 39, "・".join(map(str, m["c"])), "t-m f-ink", "middle") + text(x, y + 56, f'ジニ {m["g"]:.3f}'.replace("0.000", "0"), "t-s f-ink2", "middle")
        for s in "lr" if not leaf else "":
            q = at[k + s]
            o += f'<path d="M{x + (q[0] - x) * .22:.0f},{y + 66} L{q[0]},{q[1] - 3}" class="s-ax" marker-end="url(#tr)"/>'
            go(m[s], k + s)
    go(_TREE, "")
    o += text(80, 88, "はい", "t-s gt", "end") + text(214, 86, "いいえ", "t-s gt")
    return svg(460, 470, o + boxes, "決定木の中身。花びらの幅と長さについての質問が5つ並ぶ")


def forest_flow():
    o = arrow_defs("ff") + _lab(150, 4, 160, 34, "訓練データ 105本")
    for x, nm, v, c in ((76, "1本目の木", "三角", "t-l f-ou"), (230, "2本目の木", "四角", "t-l f-ink2"), (384, "25本目の木", "三角", "t-l f-ou")):
        o += _arr([(230 + (x - 230) * .3, 40), (x, 62)], "ff") + _lab(x - 68, 64, 136, 44, "くじ引きで105本", "同じ花が何度も入る", "bg1", "t-m f-ou") + _arr([(x, 110), (x, 126)], "ff")
        o += _box(x - 68, 128, 136, 84, "cellg") + text(x, 147, nm, "t-m gt", "middle")
        t = [(x, 162), (x - 22, 182), (x + 22, 182), (x + 4, 202), (x + 40, 202)]
        o += "".join(f'<path d="{path([t[a], t[b]])}" class="gx"/>' for a, b in ((0, 1), (0, 2), (2, 3), (2, 4))) + "".join(_dot(p[0], p[1], 4) for p in t)
        o += _arr([(x, 214), (x, 230)], "ff") + text(x, 249, v, c, "middle") + _arr([(x, 256), (230 + (x - 230) * .3, 282)], "ff")
    o += text(307, 174, "…", "t-l f-ink3", "middle")
    o += _lab(120, 284, 220, 46, "多数決 → 三角", "三角17票・四角8票", "bx")
    return svg(460, 334, o, "くじ引きで作ったデータごとに木を育て、最後に多数決を取る")


# ───── 3.7 k近傍法 ─────
_KQ = (5, 4)
_KA = [(4.2, 4.5), (2.2, 5.6), (1.4, 3.2), (2.9, 2), (3.2, 6.8), (1.6, 6.9), (3.4, 4.1)]
_KB = [(5.9, 4.9), (6.2, 3.3), (5.3, 2.5), (7.6, 4.6), (7.2, 6.3), (8.3, 2.9), (6.6, 1.3), (8.7, 5.4)]


def knn_idea():
    fr = _Frame(0, 10, 0, 8, 300, 250, 12, 8, 8, 14)
    al = sorted([(math.dist(p, _KQ), p, 0) for p in _KA] + [(math.dist(p, _KQ), p, 1) for p in _KB])
    r = (al[4][0] + al[5][0]) / 2
    o = f'<circle cx="{fr.X(5):.1f}" cy="{fr.Y(4):.1f}" r="{r * fr.sx:.1f}" class="road-in"/><circle cx="{fr.X(5):.1f}" cy="{fr.Y(4):.1f}" r="{r * fr.sx:.1f}" class="gdash"/>' + fr.axes()
    o += "".join(fr.line(_KQ, p, "gold") for _, p, _ in al[:5]) + _svm_dots(fr, _KA, _KB)
    o += f'<circle cx="{fr.X(5):.1f}" cy="{fr.Y(4):.1f}" r="11" class="hollow"/>' + text(fr.X(5), fr.Y(4) + 5, "？", "t-m f-ink", "middle")
    return svg(300, 250, o, "新しい点のまわりの5点を囲む。三角が3つ、丸が2つ")


def knn_dist():
    fr = _Frame(0, 5.6, 0, 6, 300, 250, 24, 8, 8, 26)
    o = fr.axes("", "", range(1, 6), range(1, 6)) + "".join(fr.line((i, 0), (i, 6), "ringl") for i in range(1, 6)) + "".join(fr.line((0, i), (5.6, i), "ringl") for i in range(1, 6))
    o += fr.line((1, 1), (4, 5), "gx w3") + fr.way([(1, 1), (4, 1), (4, 5)], "wx")
    o += text(fr.X(2.3), fr.Y(3.2), "5", "t-l gt", "end") + text(fr.X(2.5), fr.Y(1) + 18, "3", "t-l f-warn", "middle") + text(fr.X(4) + 9, fr.Y(3) + 5, "4", "t-l f-warn")
    for p, n, dx in (((1, 1), "A", -14), ((4, 5), "B", 14)):
        o += _dot(fr.X(p[0]), fr.Y(p[1]), 6, "f-ink") + text(fr.X(p[0]) + dx, fr.Y(p[1]) - 8, n, "t-l f-ink", "middle")
    return svg(300, 250, o, "まっすぐ測ると5、道に沿って測ると7")


def curse():
    o = ""
    for i, m in enumerate((1, 2, 3, 10, 100)):
        y, v = 10 + i * 38, .1 ** (1 / m)
        o += text(62, y + 18, f"{m}個", "t-m f-ink", "end") + _box(72, y, 176, 26, "cell", 4) + _box(72, y, round(176 * v, 1), 26, "cellg", 4) + text(256, y + 18, f"{v * 100:.0f}%", "t-m gt")
    return svg(300, 200, o, "データの1割を集めるのに、軸ごとに必要な幅。特徴が100個なら98%")


# ═════ 第4章 ═════
def _tab(rows, hl=None, gray=None, w=300, cw=46, x0=52, idx=True, head=("A", "B", "C", "D")):
    """小さな表の絵。hl＝緑で塗るマス、gray＝薄くするマス、None の値は点線の空きマス"""
    hl, gray = hl or {}, gray or set()
    n = len(head)
    x0 = (w - cw * n - (24 if idx else 0)) / 2 + (24 if idx else 0)
    b = "".join(text(x0 + cw * j + cw / 2, 20, h, "t-m f-ink3", "middle") for j, h in enumerate(head))
    for i, r in enumerate(rows):
        y = 30 + i * 38
        if idx:
            b += text(x0 - 14, y + 21, str(i), "t-m f-ink3", "middle")
        for j, v in enumerate(r):
            x = x0 + cw * j
            if (i, j) in gray:
                b += f'<g opacity=".28">{_box(x + 2, y, cw - 4, 32, "bx", 5)}' + text(x + cw / 2, y + 21, "" if v is None else v, "t-m f-ink3", "middle") + "</g>"
            elif v is None:
                b += f'<rect x="{x + 2}" y="{y}" width="{cw - 4}" height="32" rx="5" class="wx" stroke-dasharray="4 3"/>' + text(x + cw / 2, y + 21, "NaN", "t-m f-warn", "middle")
            else:
                g = (i, j) in hl
                b += _box(x + 2, y, cw - 4, 32, "cellg" if g else "bx", 5) + text(x + cw / 2, y + 21, v, "t-l gt" if g else "t-m f-ink", "middle")
    return b, 30 + len(rows) * 38 + 6


_NA = [["1", "2", "3", "4"], ["5", "6", None, "8"], ["10", "11", "12", None]]


def _na(label, **k):
    b, h = _tab(k.pop("rows", _NA), **k)
    return svg(300, h, b, label)


def na_raw(): return _na("3行4列の表。1行目のCと2行目のDが抜けている")
def na_row(): return _na("抜けのある行を捨てると、0行目だけが残る", gray={(i, j) for i in (1, 2) for j in range(4)})
def na_col(): return _na("抜けのある列を捨てると、AとBだけが残る", gray={(i, j) for i in range(3) for j in (2, 3)})
def na_fill(): return _na("抜けた所を列の平均で埋める。Cは7.5、Dは6", rows=[["1", "2", "3", "4"], ["5", "6", "7.5", "8"], ["10", "11", "12", "6"]], hl={(1, 2): 1, (2, 3): 1})


def api_tf():
    b = arrow_defs("a1")
    b += _lab(14, 8, 118, 40, "訓練データ") + _lab(208, 8, 118, 40, "テストデータ")
    b += _lab(110, 100, 120, 44, "変換器", "平均などを覚える", "cellg", "t-l gt")
    b += _lab(14, 200, 118, 42, "変えた", "訓練データ") + _lab(208, 200, 118, 42, "変えた", "テストデータ")
    b += _arr([(98, 48), (140, 98)], "a1", "gx") + text(126, 72, "① fit", "t-l gt")
    b += _arr([(40, 48), (40, 198)], "a1") + text(48, 172, "② transform", "t-m f-ink2")
    b += _arr([(300, 48), (300, 198)], "a1") + text(292, 172, "③ transform", "t-m f-ink2", "end")
    return svg(340, 250, b, "変換器：訓練データでfitし、訓練とテストの両方をtransformする")


def api_est():
    b = arrow_defs("a2")
    b += _lab(8, 8, 104, 40, "訓練データ") + _lab(118, 8, 104, 40, "正解のラベル", "", "bg1")
    b += _lab(228, 8, 104, 40, "テストデータ")
    b += _lab(54, 100, 122, 44, "予測器", "重みなどを覚える", "cellg", "t-l gt")
    b += _lab(214, 200, 118, 42, "予測した", "ラベル", "bg1")
    b += _arr([(60, 48), (92, 98)], "a2", "gx") + _arr([(170, 48), (138, 98)], "a2", "gx") + text(115, 78, "① fit", "t-l gt", "middle")
    b += _arr([(280, 48), (280, 198)], "a2") + _arr([(176, 122), (274, 122)], "a2") + text(225, 113, "② predict", "t-m f-ink2", "middle")
    return svg(340, 250, b, "予測器：訓練データと正解でfitし、テストデータのラベルをpredictする")


def oh_bad():
    b = arrow_defs("o1") + _arr([(30, 90), (286, 90)], "o1")
    for x, n, v in ((62, "blue", 0), (150, "green", 1), (238, "red", 2)):
        b += _dot(x, 90, 7, "f-link" if v == 0 else "gf" if v == 1 else "f-ou") + text(x, 116, str(v), "t-l f-ink", "middle") + text(x, 134, n, "t-m f-ink2", "middle")
    b += f'<path d="M62,78 Q106,50 150,78" class="s-ax"/>' + text(106, 54, "1", "t-l f-ink2", "middle")
    b += f'<path d="M62,74 Q150,-14 238,74" class="wx"/>' + text(150, 22, "2（2倍遠い？）", "t-l f-warn", "middle")
    return svg(300, 146, b, "色を番号にすると、blueとredが2倍遠くなる")


def oh_good():
    head, rows = ("blue", "green", "red"), [("blue", 1, 0, 0), ("green", 0, 1, 0), ("red", 0, 0, 1)]
    b = "".join(text(118 + 62 * j, 20, h, "t-m f-ink3", "middle") for j, h in enumerate(head))
    for i, (n, *r) in enumerate(rows):
        y = 30 + i * 38
        b += text(74, y + 21, n, "t-m f-ink", "end")
        for j, v in enumerate(r):
            b += _box(92 + 62 * j, y, 52, 32, "cellg" if v else "bx", 5) + text(118 + 62 * j, y + 21, str(v), "t-l gt" if v else "t-m f-ink3", "middle")
    return svg(300, 146, b, "one-hot：色ごとに列を作り、当てはまる所だけ1")


def scale6():
    ex = [0, 1, 2, 3, 4, 5]
    m = 2.5
    s = math.sqrt(sum((v - m) ** 2 for v in ex) / 6)
    b = ""
    X = lambda v: 330 + v * 78
    for y, n, f, c in ((34, "もとの値", lambda v: v - 2.5, "f-ink3"), (100, "標準化", lambda v: (v - m) / s, "gf"), (166, "正規化", lambda v: v / 5, "f-ou")):
        b += text(20, y + 5, n, "t-l f-ink")
        b += f'<path d="M110,{y} L570,{y}" class="ringl"/>'
        if n != "もとの値":
            b += f'<path d="M{X(0)},{y - 14} L{X(0)},{y + 14}" class="s-ink"/>'
        for v in ex:
            p = f(v)
            b += _dot(X(p), y, 6, c)
            lab = f"{v}" if n == "もとの値" else f"{p:.2f}".replace("-", "−") if n == "標準化" else f"{p:g}"
            if n == "正規化":
                b += text(X(p), y + (24 if v % 2 == 0 else -14), lab, "t-s f-ink2", "middle")
            else:
                b += text(X(p), y + 24, lab, "t-s f-ink2", "middle")
    return svg(590, 200, b, "0から5の6つの値を、標準化と正規化で変えた結果")


# ───── 4.5 罰の絵：損失 (w1−1)²＋(w2−3)²、予算 1.5 ─────
def _geo(kind):
    fr = _Frame(-2.1, 3.1, -2.1, 4.6, 300, 372, 14, 14, 14, 14)
    r = 1.5
    k = fr.sx
    b = ""
    if kind == "l2":
        b += f'<circle cx="{fr.X(0):.1f}" cy="{fr.Y(0):.1f}" r="{r * k:.1f}" class="plate"/>'
    if kind == "l1":
        b += f'<path d="{path([(fr.X(x), fr.Y(y)) for x, y in ((r, 0), (0, r), (-r, 0), (0, -r))])} z" class="plate"/>'
    best = {"l2": (r / math.sqrt(10), 3 * r / math.sqrt(10)), "l1": (0, r)}.get(kind)
    R = [.5, 1, 1.5, 2.1, 2.7] if not best else [.5, 1, math.hypot(best[0] - 1, best[1] - 3), 2.4]
    clip = f'<clipPath id="gc{kind}"><rect x="6" y="6" width="288" height="360"/></clipPath><g clip-path="url(#gc{kind})">'
    b += clip + "".join(f'<circle cx="{fr.X(1):.1f}" cy="{fr.Y(3):.1f}" r="{q * k:.1f}" class="{"s-ink" if best and i == 2 else "ringl"}"/>' for i, q in enumerate(R)) + "</g>"
    b += fr.line((-2.05, 0), (3.05, 0), "s-ax") + fr.line((0, -2.05), (0, 4.5), "s-ax")
    b += text(fr.X(3.05), fr.Y(0) + 16, "w₁", "t-l f-ink2", "end") + text(fr.X(0) - 8, fr.Y(4.4) + 6, "w₂", "t-l f-ink2 halo", "end")
    b += _dot(fr.X(1), fr.Y(3), 5, "f-ink") + text(fr.X(1) + 9, fr.Y(3) - 7, "谷の底（1, 3）", "t-m f-ink halo")
    if best:
        b += _dot(fr.X(best[0]), fr.Y(best[1]), 7, "gf")
        if kind == "l1":
            b += text(fr.X(0) - 10, fr.Y(1.5) - 2, "w₁＝0", "t-l gt halo", "end")
        else:
            b += fr.line((best[0] + .12, best[1] - .12), (1.5, .62), "gx") + text(fr.X(1.52), fr.Y(.62) + 12, "触れた所", "t-l gt halo")
        b += text(fr.X(-.6), fr.Y(-.5) + 4, "予算", "t-m gt", "middle")
    return svg(300, 372, b, {"mse": "損失の谷の底が答え", "l2": "円の予算と輪が触れる所", "l1": "ひし形の角で触れて、w1がちょうど0"}[kind])


def geo_mse(): return _geo("mse")
def geo_l2(): return _geo("l2")
def geo_l2b(): return _geo("l2").replace("gcl2", "gcl2b")
def geo_l1(): return _geo("l1")


# L1 正則化パス（品種2の機械。公式コードと同じ C＝10^-4〜10^5 を動かした結果。1行が C 1つ）
_L1P = """0 0 0 0 0 0 0 0 0 0 0 0 0|0 0 0 0 0 0 0 0 0 0 0 0 0|0 0 0 0 0 0 0 0 0 0 0 0 0|-.77 -.04 0 0 0 0 0 0 0 -.82 .01 .06 -.42|-1.54 -.39 -1 .37 -.06 0 .67 0 0 -1.93 1.23 0 -2.23|-2.69 -1.1 -2.85 1.44 0 0 1.88 .97 0 -6.06 2.39 0 -5.36|-4.3 -2.01 -5 2.59 -.17 0 3.39 1.98 0 -12.48 3.94 .22 -10.88|-5.97 -2.93 -6.98 3.85 -.98 0 4.46 2.32 -.27 -17.71 5.41 .75 -14.98|-6.83 -3.29 -7.89 4.39 -1.48 -.01 5.38 2.45 -.8 -20.03 5.84 1.15 -16.75|-6.98 -3.33 -8.05 4.48 -1.54 -.03 5.46 2.45 -.87 -20.3 5.94 1.21 -16.92"""


def l1_path():
    W = [[float(v) for v in r.split()] for r in _L1P.split("|")]
    fr = _Frame(-4, 5, -22, 8, 590, 330, 40, 130, 14, 40)
    b = fr.axes("C（10の何乗か）→ 罰が弱い", "重み", range(-4, 6), (-20, -15, -10, -5, 0, 5))
    b += fr.line((-4, 0), (5, 0), "s-ink", 'stroke-dasharray="5 4"')
    for j in range(13):
        c = {0: "gx w3", 9: "orx", 12: "lkx"}.get(j, "ringl")
        b += fr.way([(k - 4, W[k][j]) for k in range(10)], c)
    for j, n, c, dy in ((9, "Color intensity", "t-m t1x", 4), (12, "Proline", "t-m f-link", 4), (0, "Alcohol", "t-m gt", 10), (10, "Hue など", "t-m f-ink3", 0)):
        b += text(fr.X(5) + 6, fr.Y(W[9][j]) + dy, n, c.replace("t1x", "f-ou"))
    return svg(590, 330, b, "Cを大きくするほど、0でない重みが増えていく")


_SBS = (.9677, 1, 1, 1, 1, 1, 1, .9677, .9677, .9677, 1, .9355, .7742)          # 特徴13個 → 1個（公式コードを動かした結果）


def sbs_curve():
    fr = _Frame(.4, 13.4, .7, 1.07, 340, 240, 34, 10, 14, 40)
    b = fr.axes("特徴の数", "検証の正解率", (1, 3, 5, 7, 9, 11, 13), (.7, .8, .9, 1))
    p = [(13 - i, v) for i, v in enumerate(_SBS)]
    b += fr.way(p) + "".join(_dot(fr.X(x), fr.Y(y), 4) for x, y in p) + fr.ring((3, 1), "wx", 10) + text(fr.X(3), fr.Y(.9) + 4, "3個で100%", "t-m f-warn")
    return svg(340, 240, b, "特徴を減らしていったときの、検証データの正解率")


def sbs_split():
    b = arrow_defs("sp")
    W = 560 / 178
    b += _lab(15, 10, 124 * W - 3, 46, "訓練データ 124本", "SBS に渡すのは、ここだけ") + _lab(15 + 124 * W, 10, 54 * W, 46, "テスト 54本", "最後まで触らない", "bg1")
    b += _arr([(15 + 62 * W, 56), (15 + 62 * W, 88)], "sp") + text(15 + 62 * W + 10, 78, "SBS の中で、さらに分ける", "t-m f-ink2")
    b += _lab(15, 92, 93 * W - 3, 46, "学習用 93本", "特徴を変えて、何度も学習する", "cellg", "t-m gt") + _lab(15 + 93 * W, 92, 31 * W - 3, 46, "検証 31本", "採点する", "cellg", "t-m gt")
    return svg(590, 148, b, "訓練データ124本を、SBSの中で学習用93本と検証用31本に分ける")


_RF = (("Proline", .1855), ("Flavanoids", .1748), ("Color intensity", .1439), ("OD280/OD315", .1362), ("Alcohol", .1185), ("Hue", .0587), ("Total phenols", .0509), ("Magnesium", .0314),
       ("Malic acid", .0256), ("Proanthocyanins", .0256), ("Alcalinity of ash", .0224), ("Nonflavanoid phenols", .0134), ("Ash", .0133))


def rf_bar():
    b = ""
    for i, (n, v) in enumerate(_RF):
        y = 8 + i * 24
        b += text(168, y + 13, n, "t-m f-ink" if i < 5 else "t-m f-ink2", "end") + f'<rect x="178" y="{y}" width="{v * 1900:.1f}" height="17" rx="3" class="{"gf" if i < 5 else "bx"}"/>'
        b += text(178 + v * 1900 + 8, y + 13, f"{v:.3f}", "t-m gt" if i < 5 else "t-s f-ink3")
    return svg(590, 324, b, "ランダムフォレストの重要度。上から5つが0.1を超える")


# ═════ 第5章 ═════
_pts2 = lambda s: [tuple(map(float, p.split(","))) for p in s.split()]
# ワインを、PCA と LDA の2個にまとめた座標（公式コードの結果）と、品種。手書き数字は、1797枚から240枚を選んで写した
_W5 = _pts2("2.38,.45 -1.97,1.65 -2.54,1.03 -1.43,.6 3.14,.66 .5,-2.09 .05,-2.28 2.48,-.09 2.02,-1.35 .75,-2.55 .72,-1.18 -3,.95 2.58,-1.07 3.73,1.02 -1.12,.14 2.86,2.29 -.75,-3.22 -1.58,.16 3.39,2.12 3.15,.54 -1.28,-1.73 -1.71,.72 -1.55,-1.76 1.11,-1.2 -.69,-1.71 -2.09,-1.68 2.9,1.95 -2.08,1.47 -1.75,-1.26 2.59,-.11 -2.5,.7 -2.19,2.19 3.92,.16 -1.12,.52 -.9,-2.05 -1.71,.61 -2.49,.77 -.76,-1.68 2.93,.19 2.94,1.35 -2.39,1.08 2.64,.75 2.51,2.25 3.65,1.75 -2.65,1.02 .53,-2.14 2.7,.56 3.18,2.58 1.13,-1.85 2.92,.42 -1.96,-1.29 .54,-1.08 -.77,-1.93 -1.17,0 -1.36,-2.14 .44,-2.57 2.96,1.91 2.84,.65 1.9,-.35 -2.49,-.21 -2.17,1.15 .01,-.94 1.07,3.31 2.13,1.91 1.54,-1.51 -2.67,1.76 .57,-2.75 -.71,-2.44 -1,-1.48 -2.67,1.36 -2.36,1.67 -.39,.14 -2.99,2.17 -1.92,1.6 2.31,.21 -1.06,.6 -2.75,-.29 2.27,2.14 -1.16,-.5 .17,-2.27 1.36,.33 -3.31,1.39 -.33,-2.16 -2.23,.53 .19,-1.44 .85,.17 2.7,2.75 .45,-.62 -1.89,-.04 -3.08,1.6 -3.46,1.21 3.88,.46 1.58,-1.82 -3.43,1.61 -4.21,2.2 -.14,-2.37 1.83,-1.39 2.21,1.28 1.65,2.33 -1.46,-.46 -.6,.01 -3.08,.28 .45,-2.2 .91,-2.09 3.25,-.18 -3.08,.7 2.54,1.89 -2.85,.63 -.89,-.68 .32,-2.07 .32,-2.89 .45,-2.15 -2.47,1.07 2.82,.56 -2.17,.17 -2.67,1.38 -3.53,2.58 -1.97,1.18 1.69,-1.35 .44,-2.4 2.59,1.64 4.35,.67 -1.84,-1.51 -.41,-1.3")
_W5T = _pts2("-2.24,1.86 .54,-1.66 -2.36,1.15 -2.1,-.16 -2.17,-1.44 3.34,1.16 1.48,-1.3 2.33,2.51 -2.09,.96 2.85,1.54 -2.06,.74 -.95,-2.36 2.97,1.61 -2.68,.74 3.18,.7 1.76,1.26 -1.77,-.56 -2.47,1.55 3.6,1.13 -2.53,.13 -3.7,2.53 3.55,.89 -.27,-1.8 .12,-2.02 1.22,-.74 .07,-1.44 -3.26,1.3 2.32,.37 2.27,2.11 -2.03,-1.94 -1.1,-.11 2.42,2.39 -1.12,1.5 -.98,-2.29 1.42,-1.92 -2.71,.58 1.61,-.75 -1.44,-.56 -2,-.15 2.11,.27 2.23,1.12 .65,-2.31 .63,-2.13 -.75,-2.19 -2.06,.84 1.85,-1.77 -.54,-3.68 2.77,.25 .77,-2.13 2.39,.37 1.56,-.8 1.1,-2.34 -1.39,.67 -1.64,-.65")
_L5 = _pts2("2.96,1.16 -3.35,2.07 -3.06,1.09 -2.73,1.49 3.55,.99 -.02,-2.96 .27,-3.71 3.35,.14 .83,-1.92 1.47,-3.92 .56,-1.78 -4.42,2.29 1.9,-.77 5.5,1.46 -2.01,.9 4.66,2.65 -.11,-5.06 -3.2,.38 4.09,3.55 3.45,1.17 .68,-3.7 -3.35,2.11 -1.84,-2.28 .67,-2.01 -.99,-2.3 -1.69,-3.13 4.49,1.76 -3.98,3.29 -.83,-2.6 1.86,-.54 -2.77,.32 -3.34,2.83 3.83,1.13 -2.04,.39 -.56,-2.85 -3.76,2.19 -3.37,1.41 -.51,-1.75 3.67,0 4.93,2.15 -3.7,1.89 2.9,1.72 4.15,3.31 4.72,2.3 -3.66,1.9 .01,-3.86 2.65,1.37 5.16,3.07 .26,-2 3.13,1.17 -.2,-2.43 .09,-1.67 -.69,-2.56 -2.64,1.22 -1.17,-4.04 .55,-3.44 4.78,2.52 4.08,.44 2.5,-1.32 -4.55,.91 -3.39,2.17 -.27,-1.39 5,2.93 3.87,2.4 1.03,-3.21 -3.5,1.97 -.07,-3.11 -.17,-3.28 -1.6,-1.76 -2.78,1.69 -2.91,2.72 -1.07,.37 -4.41,3.29 -2.95,1.42 3.73,.31 -1.33,.49 -1.87,-2.03 4.83,2.84 -.73,-1.52 -.56,-3.42 2.1,.27 -5.25,2.14 -1.03,-2.42 -3.24,.95 -.05,-1.71 .41,.37 4.64,3.45 2.01,-.58 -2.73,.04 -3.69,2.22 -4.76,2.09 4.73,.51 1.42,-2.37 -4.04,2.15 -5.3,3.6 -.14,-2.99 1.17,-1.35 3.1,2.12 5.23,2.2 -3.1,-3.08 -2.2,.75 -3.04,.62 1.23,-3.61 1.46,-3.17 3.98,.46 -3.34,.54 5.24,1.59 -4.2,1.98 -.69,-1.49 .47,-3.16 .12,-3.53 -.66,-2.48 -1.91,1.19 3.29,.92 -3.03,1.34 -3.64,2.17 -5.14,3.57 -2.37,1.36 .44,-1.98 .39,-3.06 4.15,2.14 4.48,1.81 -.21,-1.93 -.35,-2.63")
_L5T = _pts2("-3.35,3.14 .87,-2.84 -4.37,3.39 -3.86,1.18 -1.84,-3.25 4.4,1.39 1.11,-1.53 4.97,2.64 -3.07,1.6 4.63,2.05 -3.5,2.14 -.6,-3.65 4.57,2.09 -3.2,1.41 5.21,.7 4.92,.34 -3.08,.15 -2.9,2.6 4.64,2.21 -1.74,-1.36 -4.19,3.88 4.27,1.33 .39,-3.02 -.04,-3.6 -.11,-.82 -.55,-3.02 -4.54,2.21 2.17,2.05 4.14,1.69 -.12,-3.93 -1.41,.74 3.85,2.93 -2.49,2.84 1,-3.53 .65,-2.33 -3.37,.75 .94,-.54 -2.78,-.31 -2.5,-.36 3.72,.19 3.56,2.11 -.05,-2.52 .07,-2.34 -.8,-3.2 -2.8,1.8 -.19,-2.5 .15,-6.19 2.65,1.45 .89,-3.53 3.15,.55 1.16,-1.03 1.93,-2.46 -2.36,1.58 -2.82,.51")
_Y5 = "2000211211101202102210111120110020100122022201221211101122100122101110000020121120101121000210011221001120201111020000112211"
_Y5T = "010012120201202200210211110221020110100221110112121100"
_TS = _pts2("-1,48 2,58 -1,48 -0,49 -6,51 -6,51 7,51 9,52 -2,62 1,53 3,58 1,58 -3,56 1,59 -2,54 -5,55 -2,55 4,59 0,56 -1,55 -6,51 3,55 5,48 0,59 15,-10 6,-14 1,-14 -46,-26 -0,-16 6,-11 3,-15 -48,-28 5,-16 9,-9 3,-13 15,-8 5,-8 15,-10 5,-15 -46,-28 19,-9 21,-8 1,-13 -0,-11 2,-8 10,-12 18,-10 -2,-12 -25,-36 -34,-22 -32,-28 -24,-28 -33,-28 -25,-34 -34,-26 -23,-30 -31,-26 -32,-35 -32,-36 -27,-38 -21,-31 -25,-33 -33,-23 -14,-20 -31,-24 -30,-26 -33,-25 -26,-37 -22,-32 -34,-24 -32,-33 -33,-33 -40,-5 -42,4 -39,2 -37,-4 -40,6 -40,-4 -43,5 -35,1 -42,3 -38,-7 -38,-2 -38,6 -42,-1 -26,3 -37,-2 -38,-4 -38,-6 -38,5 -36,2 -41,4 -37,-2 -39,-5 -36,-6 -40,-4 49,-18 48,-20 47,-10 43,-16 47,-6 45,-13 48,-19 43,-17 37,-6 48,-6 49,-14 52,-16 35,-5 47,-7 36,-5 38,-16 34,-4 48,-17 50,-12 36,-7 33,-6 50,-14 45,-12 38,-9 0,16 6,16 0,16 4,13 8,11 -6,24 -7,25 5,17 10,16 -4,26 11,10 -4,19 -3,17 10,11 1,20 -1,19 8,15 -5,22 -6,22 7,13 4,14 -1,18 -3,22 -7,24 32,21 32,16 38,25 37,16 34,26 36,25 35,17 31,17 29,18 36,14 40,22 38,18 36,13 34,15 34,19 35,16 28,23 33,15 35,23 37,25 32,25 30,15 30,24 39,24 6,-46 14,-44 13,-42 6,-37 12,-36 16,-43 9,-37 2,-48 7,-47 5,-42 5,-44 15,-39 17,-32 18,-32 5,-47 7,-43 3,-49 16,-30 4,-42 15,-41 2,-41 10,-35 14,-42 16,-43 -11,-13 -1,-6 -14,-7 -3,-2 -15,2 -13,6 -7,-7 -13,-14 -12,0 -13,4 -16,-3 9,-9 -14,4 -10,-6 -5,-8 -5,-7 -14,-14 -11,-3 -12,-2 -7,-4 -10,-6 -7,-4 -12,-15 -16,-8 -21,27 -19,24 -30,21 -30,22 -19,24 -21,16 -22,18 24,-17 -23,21 -23,22 -24,18 -21,26 16,-26 21,-16 -28,21 0,-31 -30,16 -21,17 23,-17 -20,21 22,-18 -29,22 -19,20 -28,21")
_DP = _pts2("-6,18 -2,23 -9,19 0,22 -4,12 0,17 10,14 11,20 5,18 7,21 -4,19 -4,20 5,21 -7,24 -0,24 4,18 1,21 3,24 -9,18 1,22 -1,12 1,20 6,16 -3,24 8,-11 8,-23 9,-17 -8,1 6,-26 14,-16 8,-23 5,-5 4,-25 8,-16 11,-21 13,-12 15,-8 6,-15 4,-24 -5,2 2,2 -5,-1 10,-26 16,-17 17,-12 13,-20 -0,-8 10,-14 -4,-4 -18,-0 -11,-11 -10,-9 -18,-8 -11,-7 -13,-6 -13,-5 -13,-6 -6,-3 -6,-5 -0,6 -11,-3 -16,-6 -10,-6 3,-8 -10,-4 -7,-5 -14,-3 -4,-3 -10,-10 -3,-4 -11,-7 -14,-10 -27,1 -26,6 -16,-1 -22,-9 -22,4 -24,4 -28,5 -12,-6 -29,8 -17,-8 -23,-2 -20,7 -26,6 -18,6 -17,-2 -17,-2 -25,-5 -24,3 -21,6 -22,-0 -18,-3 -20,-9 -23,-13 -24,1 19,-2 18,-3 30,7 26,-4 21,13 27,2 15,-4 24,-0 21,-4 18,7 29,-1 16,0 19,-10 24,11 18,-4 14,1 21,-13 21,1 30,4 21,-7 22,-11 27,-1 28,4 20,-2 -5,-2 9,-11 -4,0 -6,-18 -0,-8 -12,17 -15,14 1,-8 8,-8 -14,14 2,0 -5,6 -10,-3 5,-11 -8,-1 -3,-3 4,-10 -14,11 -12,11 -0,-12 -4,-18 -7,-3 -9,4 -13,14 16,12 24,6 15,15 14,14 13,17 15,16 21,9 20,2 11,3 24,1 20,18 18,14 21,8 21,8 21,11 17,7 18,12 20,7 17,12 15,16 19,18 22,2 18,14 13,15 1,-22 6,-10 1,-15 -5,-15 0,-13 8,-15 4,-15 -2,-18 1,-18 -2,-20 1,-18 2,-17 7,-2 6,-1 -2,-17 2,-18 3,-16 -2,-2 -0,-23 -1,-19 -3,-21 5,-14 -2,-16 6,-12 4,0 2,-5 -0,6 -2,-14 -12,4 4,5 -10,-17 2,-6 -7,-4 -3,-9 -9,5 10,-6 -7,0 -2,-4 -4,-13 -4,-12 1,-1 -4,-2 -4,0 4,-11 2,-4 10,-8 6,-2 -4,-7 -15,14 -10,11 -17,11 -17,13 -14,14 -5,12 -12,11 10,-3 -14,11 -24,14 -20,10 -13,8 1,-12 1,-4 -18,11 -8,-19 -14,9 -15,5 8,1 -20,13 2,2 -15,11 -12,11 -21,10")
_DY = "000000000000000000000000111111111111111111111111222222222222222222222222333333333333333333333333444444444444444444444444555555555555555555555555666666666666666666666666777777777777777777777777888888888888888888888888999999999999999999999999"
_TM = [(2, 54), (5, -12), (-29, -30), (-37, 2), (43, -13), (2, 19), (34, 22), (8, -42), (-11, -6), (-23, 18)]
_DM = [(2, 21), (6, -14), (-11, -7), (-20, 2), (23, 0), (-3, 0), (16, 12), (0, -17), (-1, -5), (-15, 11)]
_DIG = ("005d910000dfaf5003f20b8004c008800580098004b01c7002e5ac00006da000", "000cd500000bf900003ff60007fff200001ff300001ff600001ff600000bfa00", "0004fc00003ffe00008d8f000016fb00018df10009ff500003dffb500003bf90", "007fd10008d6f400021dd000002fb1000001cc1000001a8000845e90007dd900")
_EV = (.3695, .1843, .1182, .0733, .0642, .0505, .0395, .0264, .0239, .0163, .0138, .0117, .0082)      # 分散説明率（公式コードの結果）
_LOAD = (("Alcohol", -.30), ("Malic acid", .54), ("Ash", -.06), ("Alcalinity of ash", .46), ("Magnesium", -.34), ("Total phenols", -.87), ("Flavanoids", -.92),
         ("Nonflavanoid phenols", .67), ("Proanthocyanins", -.67), ("Color intensity", .17), ("Hue", -.72), ("OD280/OD315", -.81), ("Proline", -.65))
_P6 = [(2, 2), (-2, -1), (1, 0), (-1, 1), (0, -2), (0, 0)]        # 共分散行列が [[2,1],[1,2]] になる6点
_U5, _V5 = (.7071, .7071), (.7071, -.7071)


def _hd(idn, cls="gf"):
    """矢印の先（cls の色）と、その id"""
    return _heads(idn, cls), idn + "o"


def _strip(x, y, w, hs, cls, r=3):
    """縦に並ぶ細い棒（特徴を表す）"""
    return "".join(f'<rect x="{x + i * w:.1f}" y="{y}" width="{w - 3:.1f}" height="{h}" rx="{r}" class="{c}"/>' for i, (h, c) in enumerate(zip(hs, cls)))


def fx_pick():
    hs = [46] * 13
    keep = {0: 0, 1: 1, 11: 2}
    b = text(150, 20, "もとの特徴（13個）", "t-m f-ink2", "middle") + _strip(20, 30, 20, hs, ["cellg" if i in keep else "bx" for i in range(13)])
    h, m = _hd("fpk", "f-ink3")
    for i, j in keep.items():
        b += _arr([(28 + i * 20, 82), (126 + j * 24, 136)], m)
    b += _strip(116, 142, 24, [46] * 3, ["cellg"] * 3) + text(150, 210, "そのまま残った3個", "t-m gt", "middle")
    return svg(300, 224, h + b, "13個の特徴から、3個をそのまま選ぶ")


def fx_mix():
    b = text(150, 20, "もとの特徴（13個）", "t-m f-ink2", "middle") + _strip(20, 30, 20, [46] * 13, ["cellg"] * 13)
    for j in (0, 1):
        for i in range(13):
            b += f'<line x1="{28 + i * 20}" y1="80" x2="{132 + j * 36}" y2="138" class="{"lkx" if j == 0 else "orx"} thin"/>'
    b += _box(117, 140, 30, 46, "cellg", 4) + _box(153, 140, 30, 46, "cellg", 4) + text(150, 210, "混ぜて作った2個", "t-m gt", "middle")
    return svg(300, 224, b, "13個の特徴を全部混ぜて、新しい2個を作る")


def _six(fr, r=5):
    return "".join(_dot(fr.X(x), fr.Y(y), r, "f-ink") for x, y in _P6)


def pca_axes():
    fr = _Frame(-3.2, 3.2, -3.2, 3.2, 340, 340, 12, 12, 12, 12)
    k = fr.sx
    h, m = _hd("pax", "gf")
    b = f'<ellipse cx="{fr.X(0):.1f}" cy="{fr.Y(0):.1f}" rx="{3.05 * k:.1f}" ry="{1.75 * k:.1f}" transform="rotate(-45 {fr.X(0):.1f} {fr.Y(0):.1f})" class="bx" opacity=".55"/>'
    b += fr.line((-3.1, 0), (3.1, 0), "s-ax") + fr.line((0, -3.1), (0, 3.1), "s-ax") + text(fr.X(3.1), fr.Y(0) + 17, "x₁", "t-m f-ink2", "end") + text(fr.X(0) - 8, fr.Y(2.85), "x₂", "t-m f-ink2", "end")
    b += _arr([(fr.X(0), fr.Y(0)), (fr.X(1.8), fr.Y(1.8))], m, "gx w3") + _arr([(fr.X(0), fr.Y(0)), (fr.X(-.95), fr.Y(.95))], m, "gx w3") + _six(fr)
    b += text(fr.X(2.1), fr.Y(1.25), "PC1", "t-l gt halo") + text(fr.X(-1.35), fr.Y(1.55), "PC2", "t-l gt halo", "end")
    return svg(340, 340, h + b, "6つの点。いちばん広がっている右上がりの向きがPC1、それに直角な向きがPC2")


def _shadow(d, label):
    fr = _Frame(-3.2, 3.2, -3.2, 3.2, 300, 300, 10, 10, 10, 10)
    n = math.hypot(*d)
    u = (d[0] / n, d[1] / n)
    b = fr.line((-3 * u[0], -3 * u[1]), (3 * u[0], 3 * u[1]), "gx" if d == (1, 1) else "s-2")
    for p in _P6:
        s = p[0] * u[0] + p[1] * u[1]
        q = (s * u[0], s * u[1])
        if math.hypot(p[0] - q[0], p[1] - q[1]) > .05:
            b += fr.line(p, q, "gdash")
        b += _dot(fr.X(p[0]), fr.Y(p[1]), 4, "f-ink3") + _dot(fr.X(q[0]), fr.Y(q[1]), 6, "gf" if d == (1, 1) else "f-ink")
    return svg(300, 300, b, label)


def shadow_x(): return _shadow((1, 0), "横の軸に影を落とす")
def shadow_1(): return _shadow((1, 1), "右上がりの向きに影を落とすと、いちばん広がる")
def shadow_2(): return _shadow((1, -1), "右下がりの向きに影を落とすと、つぶれる")


def _eig(v, w, idn, label, t1, t2):
    fr = _Frame(-1.2, 3.5, -1.4, 3.5, 240, 250, 8, 8, 8, 8)
    h, m = _hd(idn + "a", "f-ink2")
    h2, m2 = _hd(idn + "b", "gf")
    b = fr.line((-1.1, 0), (3.4, 0), "s-ax") + fr.line((0, -1.3), (0, 3.4), "s-ax")
    same = v == w
    b += _arr([(fr.X(0), fr.Y(0)), (fr.X(w[0]), fr.Y(w[1]))], m2, "gx w3")
    if not same:
        b += _arr([(fr.X(0), fr.Y(0)), (fr.X(v[0]), fr.Y(v[1]))], m, "s-ink")
    b += text(fr.X(t1[0]), fr.Y(t1[1]), t1[2], "t-m f-ink2 halo") if not same else ""
    b += text(fr.X(t2[0]), fr.Y(t2[1]), t2[2], "t-m gt halo")
    return svg(240, 250, h + h2 + b, label)


def eig_a(): return _eig((1, 0), (2, 1), "eg1", "（1, 0）に掛けると、向きが変わる", (.75, -.45, "（1, 0）"), (1.35, 1.35, "（2, 1）"))
def eig_b(): return _eig((1, 1), (3, 3), "eg2", "（1, 1）に掛けると、同じ向きのまま3倍", (1.15, .75, "（1, 1）"), (1.05, 2.9, "（3, 3）"))
def eig_c(): return _eig((1, -1), (1, -1), "eg3", "（1, −1）に掛けても、そのまま", None, (1.15, -.9, "（1, −1）"))


def evr_bar():
    fr = _Frame(.3, 13.7, 0, 1.05, 600, 290, 40, 14, 18, 42)
    b = fr.axes("主成分の番号", "", range(1, 14), (0, .2, .4, .6, .8, 1))
    c, pts = 0, []
    for i, v in enumerate(_EV, 1):
        b += f'<rect x="{fr.X(i - .38):.1f}" y="{fr.Y(v):.1f}" width="{.76 * fr.sx:.1f}" height="{v * fr.sy:.1f}" rx="2" class="{"gf" if i < 3 else "bx"}"/>'
        c += v
        pts += [(i - .5, c), (i + .5, c)]
    b += fr.way(pts, "s-ink") + text(fr.X(2.6), fr.Y(.5539) + 16, "2個で55.4%", "t-m gt") + text(fr.X(8.6), fr.Y(.88), "足していった合計", "t-m f-ink") + text(fr.X(2.6), fr.Y(.2), "1個ずつの割合", "t-m f-ink2")
    return svg(600, 290, b, "分散説明率の棒と、足していった合計の階段")


def _wine2(P, Y, box, f=None, w=340, h=280, xl="PC1", yl="PC2", label="", r=3.6, xt=(), yt=()):
    fr = _Frame(*box, w, h, 26, 8, 20, 36)
    b = _zones(fr, f, 44, 56) if f else ""
    b += fr.axes(xl, "", xt, yt) + text(4, 12, yl, "t-s f-ink2")
    miss = 0
    for p, c in zip(P, Y):
        b += _m3(fr, p, int(c), r)
        if f and f(*p) != int(c):
            b += fr.ring(p, "wx", r + 4)
    return fr, b


_LR5 = _lin(((-1.739, 1.461, -2.088), (.002, -3.108, -1.008), (1.718, 1.745, -3.296)))             # PCA の2個で学習した重み
_LR5L = _lin(((-1.6553, 1.6, -1.886), (.0543, -2.5603, -1.0261), (1.609, 1.3458, -3.5531)))         # LDA の2個で学習した重み


def pca_tr():
    fr, b = _wine2(_W5, _Y5, (-4.7, 4.9, -3.7, 3.7), None, 360, 300, xt=(-4, -2, 0, 2, 4), yt=(-2, 0, 2))
    b += text(fr.X(-3.9), fr.Y(3.1), "品種1", "t-m f-link") + text(fr.X(-3.2), fr.Y(-2.6), "品種2", "t-m f-ou") + text(fr.X(4.7), fr.Y(-1.2), "品種3", "t-m f-ink2", "end")
    return svg(360, 300, b, "13個の特徴を、2つの主成分にまとめた124本のワイン")


def pca_zone_tr():
    _, b = _wine2(_W5, _Y5, (-4.7, 4.9, -4.2, 3.7), _LR5, xt=(-4, -2, 0, 2, 4), yt=(-2, 0, 2))
    return svg(340, 280, b, "主成分2つで学習した境目と、訓練データ")


def pca_zone_te():
    _, b = _wine2(_W5T, _Y5T, (-4.7, 4.9, -4.2, 3.7), _LR5, xt=(-4, -2, 0, 2, 4), yt=(-2, 0, 2))
    return svg(340, 280, b, "主成分2つで学習した境目と、テストデータ")


def lda_zone_tr():
    _, b = _wine2(_L5, _Y5, (-6, 6.3, -6.8, 4.6), _LR5L, xl="LD1", yl="LD2", xt=(-4, -2, 0, 2, 4), yt=(-6, -4, -2, 0, 2, 4))
    return svg(340, 280, b, "線形判別2つで学習した境目と、訓練データ")


def lda_zone_te():
    _, b = _wine2(_L5T, _Y5T, (-6, 6.3, -6.8, 4.6), _LR5L, xl="LD1", yl="LD2", xt=(-4, -2, 0, 2, 4), yt=(-6, -4, -2, 0, 2, 4))
    return svg(340, 280, b, "線形判別2つで学習した境目と、テストデータ")


def load_bar():
    b, x0, k = "", 356, 160
    b += f'<line x1="{x0}" y1="14" x2="{x0}" y2="336" class="s-ax"/>' + text(x0 - k, 12, "−1", "t-s f-ink3", "middle") + text(x0, 12, "0", "t-s f-ink3", "middle") + text(x0 + k, 12, "＋1", "t-s f-ink3", "middle")
    for i, (n, v) in enumerate(_LOAD):
        y = 22 + i * 24
        big = abs(v) > .8
        b += text(148, y + 13, n, "t-m f-ink" if big else "t-m f-ink2", "end")
        b += f'<rect x="{x0 + min(0, v) * k:.1f}" y="{y}" width="{abs(v) * k:.1f}" height="17" rx="3" class="{"gf" if big else "bx"}"/>'
        b += text(x0 + v * k + (7 if v > 0 else -7), y + 13, f"{v:.2f}".replace("-", "−"), "t-s gt" if big else "t-s f-ink3", "start" if v > 0 else "end")
    return svg(560, 342, b, "PC1 と、もとの13個の特徴との相関")


_LA, _LB = [(1, 0), (1, 12), (0, 6), (2, 6)], [(5, 0), (5, 12), (4, 6), (6, 6)]


def _lda2(axis, label):
    """縦長の2クラス。axis=1 なら縦の向き、0 なら横の向きに影を落とす"""
    fr = _Frame(-2.2, 7.4, -4.2, 13.4, 300, 300, 10, 10, 10, 10)
    b = ""
    good = axis == 0
    if axis:
        x = -1.4
        b += fr.line((x, -1), (x, 13), "s-2")
        for P, c in ((_LA, 0), (_LB, 1)):
            for p in P:
                b += fr.line(p, (x, p[1]), "gdash") + fr.mark(p, c, 6)
        for y in (0, 6, 12):
            b += fr.mark((x - .22, y), 0, 5) + fr.mark((x + .22, y), 1, 5)
        b += text(fr.X(2.6), fr.Y(-3.2), "縦に落とすと、丸と三角が重なる", "t-m f-warn", "middle")
    else:
        y = -2
        b += fr.line((-.8, y), (7, y), "gx")
        for P, c in ((_LA, 0), (_LB, 1)):
            for p in P:
                b += fr.line(p, (p[0], y), "gdash") + fr.mark(p, c, 6)
            for v in sorted({p[0] for p in P}):
                b += fr.mark((v, y), c, 5)
        b += text(fr.X(2.6), fr.Y(-3.7), "横に落とすと、きれいに分かれる", "t-m gt", "middle")
    return svg(300, 300, b, label)


def lda_bad(): return _lda2(1, "PCAが選ぶ縦の向きでは、2つのクラスが重なる")
def lda_good(): return _lda2(0, "LDAが選ぶ横の向きでは、2つのクラスが分かれる")


def _scat(kind):
    fr = _Frame(0, 10, 0, 8, 300, 236, 8, 8, 8, 8)
    A = [(1.4, 5.8), (2.8, 6.6), (3.6, 5.2), (2.2, 4.4)]
    B = [(6.2, 2.4), (7.4, 3.6), (8.6, 2.6), (7.0, 1.2)]
    ma, mb = tuple(sum(c) / 4 for c in zip(*A)), tuple(sum(c) / 4 for c in zip(*B))
    m = tuple((p + q) / 2 for p, q in zip(ma, mb))
    b = ""
    if kind == "w":
        for P, q in ((A, ma), (B, mb)):
            b += "".join(fr.line(p, q, "gx") for p in P)
    else:
        b += fr.line(ma, m, "gx w3") + fr.line(mb, m, "gx w3")
    b += "".join(fr.mark(p, 0, 6) for p in A) + "".join(fr.mark(p, 1, 6) for p in B)
    for q in (ma, mb):
        b += _dot(fr.X(q[0]), fr.Y(q[1]), 5, "f-ink")
    if kind == "b":
        b += _dot(fr.X(m[0]), fr.Y(m[1]), 6, "gf") + text(fr.X(m[0]) + 12, fr.Y(m[1]) - 8, "全体の平均", "t-m gt")
    b += (text(fr.X(ma[0]) - 10, fr.Y(ma[1]) + 22, "平均", "t-s f-ink", "end") if kind == "w" else text(fr.X(ma[0]) + 9, fr.Y(ma[1]) - 5, "平均", "t-s f-ink")) + text(fr.X(mb[0]) + 12, fr.Y(mb[1]) + 20, "平均", "t-s f-ink")
    return svg(300, 236, b, {"w": "クラス内：点から、自分のクラスの平均までの離れ具合", "b": "クラス間：クラスの平均から、全体の平均までの離れ具合"}[kind])


def scat_w(): return _scat("w")
def scat_b(): return _scat("b")


def disc_bar():
    fr = _Frame(.3, 13.7, 0, 1.05, 600, 250, 40, 14, 18, 42)
    b = fr.axes("線形判別の番号", "", range(1, 14), (0, .2, .4, .6, .8, 1))
    for i, v in enumerate((.669, .331), 1):
        b += f'<rect x="{fr.X(i - .38):.1f}" y="{fr.Y(v):.1f}" width="{.76 * fr.sx:.1f}" height="{v * fr.sy:.1f}" rx="2" class="gf"/>'
    b += fr.way([(.5, .669), (1.5, .669), (1.5, 1), (13.5, 1)], "s-ink") + text(fr.X(2.6), fr.Y(.88), "2個で100%。3個目から先は 0", "t-m gt")
    return svg(600, 250, b, "判別性の割合。1個目66.9%、2個目33.1%")


def dig4():
    b = ""
    for k, s in enumerate(_DIG):
        for i, c in enumerate(s):
            v = int(c, 16) / 15
            x, y = 8 + k * 146 + i % 8 * 16, 6 + i // 8 * 16
            b += f'<rect x="{x}" y="{y}" width="16.4" height="16.4" class="f-ink" opacity="{.05 + .95 * v:.2f}"/>'
        b += text(8 + k * 146 + 64, 154, str(k), "t-l gt", "middle")
    return svg(582, 162, b, "手書き数字の画像。0・1・2・3 が、8×8のマス目で描かれている")


def _digmap(P, M, box, label):
    fr = _Frame(*box, 340, 330, 8, 8, 8, 8)
    b = "".join(text(fr.X(x), fr.Y(y) + 4, c, "t-s f-ink3", "middle") for (x, y), c in zip(P, _DY))
    b += "".join(text(fr.X(x), fr.Y(y) + 8, str(i), "t-l gt halo big", "middle") for i, (x, y) in enumerate(M))
    return svg(340, 330, b, label)


def dig_pca(): return _digmap(_DP, _DM, (-33, 34, -31, 32), "PCAで2個にまとめた手書き数字。真ん中で混ざっている")
def dig_tsne(): return _digmap(_TS, _TM, (-50, 54, -52, 65), "t-SNEで2次元に置いた手書き数字。数字ごとに島ができている")
# ═════ 第6章 ═════
# 数字は、公式コードを動かした結果（Breast Cancer Wisconsin。訓練455人、テスト114人）
_LC_LR = ((40, 81, 122, 163, 204, 245, 286, 327, 368, 409), (1.0, 1.0, 0.993, 0.998, 0.992, 0.986, 0.986, 0.987, 0.989, 0.989), (0.945, 0.954, 0.96, 0.971, 0.969, 0.971, 0.974, 0.978, 0.982, 0.98), (0.0, 0.0, 0.003, 0.003, 0.004, 0.003, 0.003, 0.002, 0.001, 0.001), (0.041, 0.023, 0.026, 0.014, 0.015, 0.01, 0.009, 0.014, 0.016, 0.021))
_LC_STUMP = ((40, 81, 122, 163, 204, 245, 286, 327, 368, 409), (0.955, 0.953, 0.963, 0.961, 0.949, 0.946, 0.942, 0.933, 0.929, 0.923), (0.86, 0.899, 0.901, 0.897, 0.881, 0.91, 0.896, 0.89, 0.883, 0.875), (0.015, 0.012, 0.01, 0.006, 0.005, 0.004, 0.005, 0.007, 0.004, 0.003), (0.063, 0.032, 0.029, 0.028, 0.034, 0.044, 0.041, 0.035, 0.033, 0.025))
_LC_TREE = ((40, 81, 122, 163, 204, 245, 286, 327, 368, 409), (1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0), (0.89, 0.914, 0.932, 0.941, 0.923, 0.925, 0.932, 0.93, 0.941, 0.956), (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0), (0.066, 0.041, 0.031, 0.035, 0.024, 0.028, 0.03, 0.046, 0.032, 0.022))
_VC = ((0.001, 0.01, 0.1, 1, 10, 100), (0.889, 0.95, 0.985, 0.989, 0.989, 0.992), (0.886, 0.943, 0.976, 0.98, 0.971, 0.956), (0.003, 0.004, 0.003, 0.001, 0.003, 0.003), (0.051, 0.033, 0.018, 0.021, 0.022, 0.017))
_HO = (0.934, 0.912, 0.934, 0.923, 0.945, 0.945, 0.956, 0.956, 0.956, 0.923, 0.967, 0.956, 0.934, 0.923, 0.956, 0.923, 0.945, 0.923, 0.956, 0.89, 0.956, 0.989, 0.956, 0.901, 0.901, 0.967, 0.956, 0.956, 0.912, 0.89)
_KF = (0.943, 0.947, 0.952, 0.945, 0.952, 0.949, 0.95, 0.952, 0.947, 0.95, 0.954, 0.947, 0.949, 0.95, 0.947, 0.945, 0.956, 0.949, 0.949, 0.947, 0.947, 0.949, 0.941, 0.947, 0.945, 0.949, 0.947, 0.945, 0.947, 0.947)
_CV10 = (.935, .935, .957, .957, .935, .956, .978, .933, .956, .956)
_GR = ((0.626, 0.626, 0.626, 0.626, 0.626, 0.626, 0.626, 0.626), (0.626, 0.626, 0.626, 0.626, 0.626, 0.626, 0.626, 0.626), (0.626, 0.626, 0.626, 0.626, 0.626, 0.626, 0.626, 0.626), (0.626, 0.778, 0.939, 0.941, 0.626, 0.626, 0.626, 0.626), (0.778, 0.945, 0.974, 0.965, 0.626, 0.626, 0.626, 0.626), (0.945, 0.974, 0.982, 0.967, 0.635, 0.626, 0.626, 0.626), (0.974, 0.985, 0.98, 0.967, 0.635, 0.626, 0.626, 0.626), (0.985, 0.976, 0.974, 0.967, 0.635, 0.626, 0.626, 0.626))
_ROC = (_pts2("0,0 .011,0 .011,.193 .032,.193 .032,.211 .042,.211 .042,.228 .105,.228 .105,.246 .116,.246 .116,.281 .126,.281 .126,.316 .137,.316 .137,.386 .147,.386 .147,.421 .158,.421 .158,.439 .179,.439 .179,.456 .189,.456 .189,.596 .232,.596 .232,.614 .284,.614 .284,.632 .316,.632 .316,.649 .337,.649 .337,.719 .411,.719 .411,.737 .432,.737 .432,.754 .453,.754 .453,.772 .463,.772 .463,.789 .495,.789 .495,.842 .558,.842 .558,.86 .589,.86 .589,.895 .621,.895 .621,.912 .632,.912 .632,.93 .737,.93 .737,.947 .821,.947 .821,.982 .926,.982 .926,1 1,1"),
        _pts2("0,0 0,.193 .011,.193 .011,.211 .021,.211 .021,.246 .032,.246 .032,.281 .053,.281 .053,.351 .084,.351 .084,.368 .095,.368 .095,.491 .147,.491 .147,.509 .189,.509 .189,.526 .211,.526 .211,.544 .221,.544 .221,.561 .232,.561 .232,.579 .263,.579 .263,.596 .305,.596 .305,.649 .389,.649 .389,.719 .411,.719 .411,.772 .421,.772 .421,.789 .442,.789 .442,.807 .505,.807 .505,.825 .526,.825 .526,.877 .558,.877 .558,.912 .589,.912 .589,.93 .611,.93 .611,.947 .632,.947 .632,.965 .821,.965 .821,.982 1,.982 1,1"),
        _pts2("0,0 .011,0 .011,.089 .021,.089 .021,.107 .032,.107 .032,.214 .042,.214 .042,.232 .063,.232 .063,.304 .074,.304 .074,.321 .084,.321 .084,.393 .105,.393 .105,.429 .116,.429 .116,.607 .168,.607 .168,.625 .253,.625 .253,.643 .263,.643 .263,.661 .274,.661 .274,.732 .284,.732 .284,.75 .305,.75 .305,.768 .389,.768 .389,.786 .4,.786 .4,.804 .495,.804 .495,.821 .505,.821 .505,.839 .516,.839 .516,.857 .537,.857 .537,.875 .547,.875 .547,.893 .579,.893 .579,.929 .632,.929 .632,.946 .642,.946 .642,.964 .684,.964 .684,.982 .8,.982 .8,1 1,1"))
_ROCM = _pts2("0,0 .03,.182 .061,.27 .091,.33 .121,.46 .152,.512 .182,.53 .212,.588 .242,.606 .273,.624 .303,.659 .333,.689 .364,.712 .394,.741 .424,.777 .455,.794 .485,.8 .515,.835 .545,.865 .576,.888 .606,.918 .636,.947 .667,.953 .697,.959 .727,.959 .758,.965 .788,.965 .818,.971 .848,.988 .879,.988 .909,.988 .939,.994 .97,.994 1,1")


def pipe6():
    h, m = _hd("pp6", "f-ink3")
    X, W, N = (150, 292, 434), 116, ("標準化", "PCA", "分類")
    b = text(8, 60, "訓練データ", "t-m f-ink") + text(8, 78, "＋正解", "t-s f-ink2") + text(8, 196, "テストデータ", "t-m f-ink")
    b += _box(136, 14, 428, 222, "ringl", 14) + text(350, 256, "パイプライン（1本につないだもの）", "t-s f-ink2", "middle")
    for i, (x, n) in enumerate(zip(X, N)):
        b += _lab(x, 98, W, 46, n)
        b += text(x + W / 2, 50, ("覚えて、変える", "覚えて、変える", "覚える")[i], "t-s gt", "middle") + text(x + W / 2, 68, "fit", "t-s f-ink3", "middle")
        b += text(x + W / 2, 188, ("変えるだけ", "変えるだけ", "答える")[i], "t-s f-ink", "middle") + text(x + W / 2, 206, "predict", "t-s f-ink3", "middle")
        if i < 2:
            b += _arr([(x + W + 3, 82), (x + W + 23, 82)], m) + _arr([(x + W + 3, 164), (x + W + 23, 164)], m)
    b += _arr([(92, 56), (132, 56)], m) + _arr([(104, 191), (132, 191)], m) + _arr([(566, 191), (590, 191)], m) + text(598, 196, "答え", "t-m f-ink")
    return svg(640, 266, h + b, "パイプライン。訓練データでは順に覚えて変え、テストデータでは変えるだけで答えを出す")


def split3():
    k, x0, h = 536 / 569, 52, 34
    def row(y, parts):
        o, x = "", x0
        for n, t, c in parts:
            o += _box(x, y, n * k - 4, h, c, 6) + text(x + (n * k - 4) / 2, y + 22, t, "t-m f-ink", "middle")
            x += n * k
        return o
    b = row(6, [(569, "全部 569人", "bx")]) + row(62, [(455, "訓練 455人", "bx"), (114, "テスト 114人", "bx")]) + row(118, [(364, "訓練 364人", "bx"), (91, "検証 91人", "cellg"), (114, "テスト", "bx")])
    for a, w, t, s in ((0, 364, "ここで学習する", "つまみごとに、何度も"), (364, 91, "ここで選ぶ", "何度も使う"), (455, 114, "最後に1回だけ", "本番の実力")):
        c = x0 + (a + w / 2) * k - 2
        b += text(c, 176, t, "t-s gt" if w == 91 else "t-s f-ink", "middle") + text(c, 194, s, "t-s f-ink2", "middle")
    return svg(640, 204, b, "データを、訓練・検証・テストの3つに分ける")


def cv10():
    b = text(236, 14, "緑＝試験に使う組。残りの9組で学習する", "t-s f-ink2", "middle") + text(500, 14, "正解率", "t-s f-ink2", "middle")
    for i, s in enumerate(_CV10):
        y = 24 + i * 22
        b += text(66, y + 14, f"{i + 1}回目", "t-s f-ink2", "end")
        for j in range(10):
            b += _box(78 + j * 36, y, 33, 17, "gf" if i == j else "bx", 3)
        b += text(500, y + 14, f"{s * 100:.1f}%", "t-s f-ink", "middle")
    b += f'<line x1="470" y1="248" x2="530" y2="248" class="s-ax"/>' + text(460, 268, "平均", "t-s f-ink2", "end") + text(500, 269, "95.0%", "t-m gt", "middle")
    return svg(600, 280, b, "10分割の交差検証。試験に使う組を1つずつずらして10回くり返し、正解率を平均する")


def ho_kf():
    fr = _Frame(.88, 1.0, 0, 2, 600, 236, 136, 16, 6, 44)
    b = "".join(fr.line((t / 100, 0), (t / 100, 2), "ringl") for t in range(88, 101, 2))
    b += "".join(text(fr.X(t / 100), fr.Y(0) + 18, f"{t}%", "t-s f-ink3", "middle") for t in range(88, 101, 2)) + text(fr.X(1), fr.Y(0) + 36, "正解率", "t-s f-ink2", "end")
    for D, y, c, n in ((_HO, 1.5, "f-ou", "1回だけ分ける"), (_KF, .5, "gf", "10分割の平均")):
        seen = {}
        for v in sorted(D):
            k = seen[v] = seen.get(v, -1) + 1
            b += _dot(fr.X(v), fr.Y(y) + (k + 1) // 2 * (9 if k % 2 else -9), 4, c)
        b += text(126, fr.Y(y) + 5, n, "t-m f-ink", "end")
    return svg(600, 236, b, "分け方を30通り変えたときの正解率。1回だけ分けると89%から99%までばらつき、10分割の平均は94%から96%に集まる")


def _band(fr, xs, m, s, cls):
    up = [(x, min(1, a + d)) for x, a, d in zip(xs, m, s)]
    dn = [(x, a - d) for x, a, d in zip(xs, m, s)][::-1]
    return f'<path d="{path([(fr.X(x), fr.Y(max(fr.y0, y))) for x, y in up + dn])} z" class="{cls}" opacity=".16"/>'


def _lc(D, label, big=False):
    n, a, v, sa, sv = D
    fr = _Frame(20, 430, .8, 1.02, *((600, 300, 44, 14, 14, 42) if big else (300, 230, 36, 10, 14, 40)))
    b = fr.axes("学習に使う人数", "", (50, 150, 250, 350) if not big else (50, 100, 150, 200, 250, 300, 350, 400), (.8, .85, .9, .95, 1))
    b += _band(fr, n, a, sa, "f-ink") + _band(fr, n, v, sv, "gf") + fr.way(list(zip(n, a)), "s-ink") + fr.way(list(zip(n, v)), "gx")
    b += "".join(_dot(fr.X(x), fr.Y(y), 3.4 if big else 2.8, "f-ink") for x, y in zip(n, a)) + "".join(_dot(fr.X(x), fr.Y(y), 3.4 if big else 2.8, "gf") for x, y in zip(n, v))
    return fr, b, label


def lc_lr():
    fr, b, l = _lc(_LC_LR, "ロジスティック回帰の学習曲線。人数が増えると、訓練と検証の正解率が近づく", True)
    return svg(600, 300, b + text(fr.X(204), fr.Y(1.004), "訓練", "t-m f-ink") + text(fr.X(204), fr.Y(.945), "検証", "t-m gt"), l)


def lc_stump():
    fr, b, l = _lc(_LC_STUMP, "深さ1の決定木。訓練も検証も低いまま")
    return svg(300, 230, b + text(fr.X(300), fr.Y(.965), "訓練", "t-s f-ink") + text(fr.X(300), fr.Y(.845), "検証", "t-s gt"), l)


def lc_tree():
    fr, b, l = _lc(_LC_TREE, "深さを決めない決定木。訓練は100%、検証は93%前後で差が開いたまま")
    return svg(300, 230, b + text(fr.X(300), fr.Y(.98), "訓練", "t-s f-ink") + text(fr.X(300), fr.Y(.895), "検証", "t-s gt"), l)


def val_c():
    L, a, v, sa, sv = _VC
    xs = [math.log10(x) for x in L]
    fr = _Frame(-3.3, 2.3, .82, 1.01, 600, 300, 44, 14, 14, 42)
    b = fr.axes("", "", (), (.85, .9, .95, 1)) + "".join(text(fr.X(x), fr.Y(.82) + 16, f"{q:g}", "t-s f-ink3", "middle") for x, q in zip(xs, L)) + text(fr.X(2.3), fr.Y(.82) + 34, "C（大きいほど、正則化が弱い）", "t-s f-ink2", "end")
    b += _band(fr, xs, a, sa, "f-ink") + _band(fr, xs, v, sv, "gf") + fr.way(list(zip(xs, a)), "s-ink") + fr.way(list(zip(xs, v)), "gx")
    b += "".join(_dot(fr.X(x), fr.Y(y), 3.6, "f-ink") for x, y in zip(xs, a)) + "".join(_dot(fr.X(x), fr.Y(y), 3.6, "gf") for x, y in zip(xs, v))
    b += text(fr.X(-2.15), fr.Y(.87), "学習不足", "t-m f-warn") + text(fr.X(2.1), fr.Y(.915), "過学習ぎみ", "t-m f-warn", "end") + text(fr.X(0), fr.Y(.94), "ちょうどいい", "t-m gt", "middle")
    b += text(fr.X(2) + 2, fr.Y(.992) - 8, "訓練", "t-s f-ink", "end") + text(fr.X(2) + 2, fr.Y(.956) + 20, "検証", "t-s gt", "end")
    return svg(600, 300, b, "Cを変えたときの検証曲線。C＝1で検証の正解率がいちばん高い")


def grid_rbf():
    R = ("0.0001", "0.001", "0.01", "0.1", "1", "10", "100", "1000")
    x0, y0, w, h = 78, 28, 62, 30
    b = text(x0 + 4 * w, 14, "ガンマ", "t-s f-ink2", "middle") + text(20, y0 + 4 * h + 22, "C", "t-m f-ink2", "middle")
    for j, r in enumerate(R):
        b += text(x0 + j * w + w / 2, y0 + 14, r, "t-s f-ink3", "middle") + text(x0 - 8, y0 + 40 + j * h, r, "t-s f-ink3", "end")
    for i, row in enumerate(_GR):
        for j, v in enumerate(row):
            t = max(0, (v - .626) / .359)
            x, y = x0 + j * w, y0 + 20 + i * h
            b += f'<rect x="{x}" y="{y}" width="{w - 3}" height="{h - 3}" rx="4" class="bx"/><rect x="{x}" y="{y}" width="{w - 3}" height="{h - 3}" rx="4" class="gf" opacity="{.55 * t ** 2:.2f}"/>'
            if (i, j) == (6, 1):
                b += f'<rect x="{x}" y="{y}" width="{w - 3}" height="{h - 3}" rx="4" class="gx"/>'
            b += text(x + (w - 3) / 2, y + 18, f"{v * 100:.1f}", "t-s f-ink" if v > .7 else "t-s f-ink3", "middle")
    return svg(580, 292, b, "RBFカーネルの、Cとガンマの64通りの正解率。C＝100、ガンマ＝0.001が98.5%でいちばん高い")


def _search(P, label, note):
    b = _box(30, 14, 240, 220, "ringl", 6)
    b += '<ellipse cx="183" cy="100" rx="20" ry="74" class="cellg"/>' + text(183, 104, "当たり", "t-s gt", "middle")
    for x, y in P:
        hit = ((x - 183) / 20) ** 2 + ((y - 100) / 74) ** 2 <= 1
        b += f'<line x1="{x}" y1="234" x2="{x}" y2="244" class="{"gx" if hit else "s-ink"}"/>' + _dot(x, y, 5.5, "gf" if hit else "f-ink")
    b += text(270, 262, "つまみ1（よく効く）", "t-s f-ink2", "end") + text(30, 262, note, "t-s f-ink")
    return svg(300, 272, b, label)


def s_grid():
    return _search([(x, y) for x in (70, 150, 230) for y in (50, 124, 198)], "グリッドサーチの9点。つまみ1は3通りしか試していない", "試した値：3通り")


def s_rand():
    return _search([(52, 90), (80, 190), (103, 46), (126, 150), (152, 214), (176, 62), (208, 178), (232, 100), (254, 36)], "ランダムサーチの9点。つまみ1を9通り試している", "試した値：9通り")


def halve():
    A, B = (22, 15, 10, 7, 5, 4, 3, 2), (20, 30, 45, 67, 101, 151, 227, 341)
    b = text(290, 16, "残っている候補の数", "t-s f-ink2", "end") + text(360, 16, "学習に使う人数", "t-s f-ink2")
    for i, (p, q) in enumerate(zip(A, B)):
        y = 28 + i * 25
        b += text(325, y + 14, f"{i + 1}回目", "t-s f-ink2", "middle")
        b += f'<rect x="{290 - p * 9}" y="{y}" width="{p * 9}" height="18" rx="3" class="bx"/>' + text(290 - p * 9 - 7, y + 14, str(p), "t-s f-ink", "end")
        b += f'<rect x="360" y="{y}" width="{q * .55:.1f}" height="18" rx="3" class="gf"/>' + text(360 + q * .55 + 7, y + 14, f"{q}人", "t-s f-ink")
    return svg(600, 234, b, "回が進むほど候補は22個から2個に減り、学習に使う人数は20人から341人に増える")


def nested():
    b = text(20, 18, "外側：5つに分ける（実力を測る）", "t-m f-ink")
    for i in range(5):
        for j in range(5):
            b += _box(20 + j * 62, 30 + i * 25, 59, 19, "gf" if i == 4 - j else "bx", 3)
    h, m = _hd("nst", "f-ink3")
    b += f'<rect x="79" y="127" width="251" height="25" rx="5" class="gold"/>' + _arr([(204, 156), (204, 184)], m)
    b += text(20, 206, "内側：残りを2つに分ける（つまみを選ぶ）", "t-m f-ink")
    for i in range(2):
        for j in range(2):
            b += _box(82 + j * 124, 218 + i * 25, 121, 19, "f-ou" if i != j else "bx", 3)
    b += text(352, 62, "緑：試験の組", "t-s gt") + text(352, 82, "つまみ選びには、使わない", "t-s f-ink2") + text(352, 232, "珊瑚色：検証の組", "t-s f-ou") + text(352, 252, "つまみの良し悪しを比べる", "t-s f-ink2")
    return svg(600, 266, h + b, "入れ子の交差検証。外側の5分割で実力を測り、内側の2分割でつまみを選ぶ")


def conf():
    b = text(200, 16, "予測", "t-m f-ink2", "middle") + text(136, 38, "良性", "t-s f-ink", "middle") + text(264, 38, "悪性", "t-s f-ink", "middle")
    b += text(24, 142, "実際", "t-m f-ink2", "middle") + text(64, 96, "良性", "t-s f-ink", "end") + text(64, 194, "悪性", "t-s f-ink", "end")
    for i, (n, t, c, k) in enumerate(((71, "真陰性 TN", "cellg", "gt"), (1, "偽陽性 FP", "bx", "f-warn"), (2, "偽陰性 FN", "bx", "f-warn"), (40, "真陽性 TP", "cellg", "gt"))):
        x, y = 74 + i % 2 * 128, 46 + i // 2 * 98
        b += _box(x, y, 124, 94, c, 8) + text(x + 62, y + 50, str(n), f"t-l big {k}", "middle") + text(x + 62, y + 76, t, "t-s f-ink2", "middle")
    return svg(340, 246, b, "混同行列。良性を良性が71人、良性を悪性が1人、悪性を良性が2人、悪性を悪性が40人")


_T8 = ((.9, 1), (.8, 1), (.7, 0), (.6, 1), (.5, 0), (.4, 1), (.3, 0), (.1, 0))


def th8():
    X = lambda v: 40 + v * 520
    b = f'<line x1="{X(0)}" y1="70" x2="{X(1)}" y2="70" class="s-ax"/>' + "".join(text(X(t / 10), 90, f"{t / 10:g}", "t-s f-ink3", "middle") for t in range(0, 11, 2)) + text(X(1), 108, "悪性の確率", "t-s f-ink2", "end")
    b += f'<rect x="{X(.55):.1f}" y="30" width="{X(1) - X(.55):.1f}" height="40" class="gf" opacity=".12"/><line x1="{X(.55):.1f}" y1="24" x2="{X(.55):.1f}" y2="76" class="gx"/>'
    b += text(X(.55) + 8, 20, "ここから右を「悪性」と答える", "t-s gt")
    b += "".join(_m3(_Frame(0, 1, 0, 1, 600, 120, 40, 40, 0, 0), (v, .567), c, 6) for v, c in _T8)
    return svg(600, 116, b, "8人を、悪性の確率の順に並べる。境目より右の4人を悪性と答える")


def roc8():
    fr = _Frame(0, 1, 0, 1, 340, 314, 40, 14, 30, 42)
    P = [(0, 0), (0, .25), (0, .5), (.25, .5), (.25, .75), (.5, .75), (.5, 1), (.75, 1), (1, 1)]
    b = f'<path d="{path([(fr.X(x), fr.Y(y)) for x, y in P + [(1, 0)]])} z" class="gf" opacity=".14"/>'
    b += fr.axes("", "", (0, .25, .5, .75, 1), (.25, .5, .75, 1)) + text(fr.X(1), fr.Y(0) + 38, "偽陽性率", "t-s f-ink2", "end") + fr.line((0, 0), (1, 1), "s-2", 'stroke-dasharray="4 4"') + fr.way(P, "gx w3")
    b += "".join(_dot(fr.X(x), fr.Y(y), 4, "gf") for x, y in P) + fr.ring((.25, .75), "s-ink", 9)
    b += text(fr.X(.62), fr.Y(.32), "緑の面積", "t-s f-ink2", "middle") + text(fr.X(.62), fr.Y(.2), "AUC 0.81", "t-l gt", "middle") + text(6, 12, "真陽性率", "t-s f-ink2")
    return svg(340, 314, b, "8人のROC曲線。下の面積は0.81")


def roc3():
    fr = _Frame(0, 1, 0, 1, 520, 370, 44, 14, 30, 42)
    b = fr.axes("偽陽性率", "", (0, .2, .4, .6, .8, 1), (.2, .4, .6, .8, 1)) + text(6, 12, "真陽性率", "t-s f-ink2")
    b += fr.line((0, 0), (1, 1), "s-2", 'stroke-dasharray="4 4"') + fr.way([(0, 0), (0, 1), (1, 1)], "s-ink", 'stroke-dasharray="2 4"')
    b += "".join(fr.way(r, "ringl") for r in _ROC) + fr.way(_ROCM + [(1, 1)], "gx w3")
    b += text(fr.X(.04), fr.Y(.94), "完ぺき（1.0）", "t-s f-ink") + text(fr.X(.44), fr.Y(.68), "3回の平均（0.76）", "t-m gt") + text(fr.X(.6), fr.Y(.5), "でたらめ（0.5）", "t-s f-ink2")
    return svg(520, 370, b, "2つの特徴だけで学習したときのROC曲線。3回の平均の面積は0.76")


def _imb(a, b_, label, extra=0):
    k = .46
    o = "".join(f'<rect x="{x}" y="{186 - n * k:.1f}" width="64" height="{n * k:.1f}" rx="4" class="{c}"/>' for x, n, c in ((62, a, "f-link"), (174, b_, "f-ou")))
    if extra:
        o += f'<rect x="174" y="{186 - b_ * k:.1f}" width="64" height="{extra * k:.1f}" rx="4" class="bx"/>' + text(206, 186 - b_ * k + extra * k / 2 + 5, "くり返し", "t-s f-ink2", "middle")
    o += '<line x1="40" y1="186" x2="260" y2="186" class="s-ax"/>' + text(94, 204, "良性", "t-s f-ink2", "middle") + text(206, 204, "悪性", "t-s f-ink2", "middle")
    o += text(94, 186 - a * k - 8, str(a), "t-m f-ink", "middle") + text(206, 186 - b_ * k - 8, str(b_), "t-m f-ink", "middle")
    return svg(300, 214, o, label)


def imb_a(): return _imb(357, 40, "良性357人、悪性40人")
def imb_up(): return _imb(357, 357, "少ない悪性を、くり返し取り出して357人に増やす", 317)
def imb_dn(): return _imb(40, 40, "多い良性を、40人に減らす")
# ═════ 第7章 ═════
# 分けた面は、公式コードを動かした結果を「行の範囲:列の範囲」で書いたもの
_IB, _WB = (-3.082, 3.846, -3.344, 3.284), (10.03, 15.34, 0.27, 4.69)
_IP = "-0.23,-0.09,0 -0.23,-0.22,0 -0.23,-0.97,0 -0.23,-1.09,0 -0.23,0.28,1 -0.23,0.91,1 -0.23,1.53,1 -0.54,-0.97,0 -0.54,-1.22,0 -0.54,0.28,1 -0.54,0.53,1 -0.85,-0.59,0 -0.85,-1.09,0 -0.85,-1.72,0 -1.16,-1.09,0 -1.16,-1.22,0 -1.16,-2.34,0 -1.16,0.03,0 -1.16,0.16,1 -1.47,-1.47,0 -1.77,-1.09,0 -2.08,0.16,1 0.07,-0.22,0 0.07,-0.72,0 0.07,-0.84,0 0.38,-0.09,1 0.38,-0.34,0 0.38,-0.84,0 0.38,-0.97,0 0.38,0.03,1 0.38,0.16,0 0.38,0.41,1 0.38,1.16,1 0.38,1.28,1 0.38,2.16,1 0.69,-0.22,0 0.69,0.03,0 0.69,0.66,1 0.69,0.78,1 0.69,0.91,1 1,0.28,1 1,1.03,1 1,1.28,1 1.61,-0.47,0 1.61,0.91,1 2.85,1.91,1 2.85,2.28,1"
_WP = "11.03,2.87,0 11.41,2.31,0 11.45,3.39,0 11.46,2.81,0 11.56,3.69,0 11.62,2.96,0 11.64,2.75,0 11.65,3.21,0 11.76,2.5,0 11.79,2.44,0 11.82,2.44,0 11.82,3.33,0 11.84,2.52,0 11.87,3.64,0 11.96,3.13,0 12,2.65,0 12,3.12,0 12.04,2.57,0 12.07,3.28,0 12.08,2.27,0 12.08,2.72,0 12.08,2.96,0 12.08,3.19,0 12.08,3.21,0 12.16,2.26,0 12.2,1.83,1 12.21,3.07,0 12.22,3.02,0 12.25,1.27,1 12.25,2,1 12.25,3.17,0 12.29,1.82,0 12.29,2.74,0 12.29,2.83,0 12.29,3.3,0 12.33,2.31,0 12.34,3.38,0 12.36,1.58,1 12.37,1.82,0 12.37,2.77,0 12.37,2.87,0 12.37,3.48,0 12.42,2.96,0 12.42,3.12,0 12.42,3.3,0 12.43,2.84,0 12.47,2.63,0 12.51,1.51,1 12.52,2.78,0 12.53,1.69,1 12.58,1.55,1 12.6,1.58,1 12.6,2.77,0 12.64,1.59,0 12.67,3.16,0 12.69,2.06,0 12.7,3.13,0 12.72,2.42,0 12.72,3.14,0 12.77,1.63,1 12.77,2.12,0 12.79,1.47,1 12.81,1.36,1 12.84,2.15,1 12.86,1.29,1 12.87,1.86,1 12.88,1.42,1 12.93,2.31,1 12.96,1.75,1 12.99,3.5,0 13.03,2.48,0 13.05,2.01,0 13.11,1.33,1 13.16,1.68,1 13.17,1.48,1 13.17,1.62,1 13.27,1.56,1 13.32,1.62,1 13.36,2.47,1 13.4,1.56,1 13.48,1.78,1 13.49,2.78,0 13.5,1.3,1 13.52,2.06,1 13.62,2.05,1 13.67,2.46,0 13.69,1.82,1 13.71,1.74,1 13.73,1.75,1 13.78,1.68,1 13.84,1.64,1 13.88,1.33,1 14.13,1.6,1 14.16,1.71,1 14.34,1.96,1"
_Z_LR = "12-13:59-60 13-14:56-60 14-15:53-60 15-16:49-60 16-17:46-60 17-18:43-60 18-19:39-60 19-20:36-60 20-21:32-60 21-22:29-60 22-23:26-60 23-24:22-60 24-25:19-60 25-26:16-60 26-27:12-60 27-28:9-60 28-29:5-60 29-30:2-60 30-44:0-60"
_Z_TREE = "23-44:0-60"
_Z_KNN = "17-18:0-2 18-19:0-7 19-21:0-12 21-22:0-12,20-21,28-32,36-38 22-23:0-13,20-23,28-31,35-39,57-60 23-24:0-27,34-41,55-60 24-44:0-60"
_Z_MV = "21-22:29-32,36-38 22-23:28-31,35-39,57-60 23-44:0-60"
_W_TREE = "0-16:0-70 16-20:0-30,32-70 20-23:0-30,40-70 23-24:0-30,32-70 24-27:37-46"
_W_BAG = "0-16:0-70 16-18:0-34,35-70 18-20:0-30,32-34,35-70 20-21:0-30,35-70 21-22:0-30,37-39,41-70 22-24:37-70 24-26:37-47 26-27:42-45"
_W_STUMP = "0-24:0-70"
_W_ADA = "0-16:0-70 16-19:28-70 19-27:28-30,36-39,40-70"
_R_LR = ((0.0, 0.0), (0.0, 0.04), (0.0, 0.28), (0.0, 0.36), (0.0, 0.48), (0.0, 0.56), (0.0, 0.84), (0.16, 0.84), (0.16, 0.88), (0.2, 0.88), (0.2, 0.96), (0.24, 0.96), (0.32, 0.96), (0.6, 0.96), (0.6, 1.0), (1.0, 1.0))
_R_TREE = ((0.0, 0.0), (0.04, 0.84), (1.0, 1.0))
_R_KNN = ((0.0, 0.0), (0.08, 0.8), (1.0, 1.0))
_R_MV = ((0.0, 0.0), (0.0, 0.04), (0.0, 0.28), (0.0, 0.36), (0.0, 0.48), (0.0, 0.56), (0.0, 0.76), (0.04, 0.76), (0.04, 0.8), (0.08, 0.8), (0.08, 0.88), (0.2, 0.88), (0.2, 0.92), (0.24, 0.92), (0.24, 0.96), (0.28, 0.96), (0.36, 0.96), (0.64, 0.96), (0.64, 1.0), (1.0, 1.0))
_GBP = ((0.667, 0.667), (0.699, 0.597), (0.728, 0.536), (0.755, 0.482), (0.778, 0.434), (0.8, 0.392), (0.819, 0.353), (0.836, 0.319), (0.852, 0.288), (0.866, 0.26), (0.879, 0.235), (0.891, 0.212), (0.901, 0.192), (0.911, 0.173), (0.919, 0.157), (0.927, 0.142), (0.934, 0.128), (0.94, 0.116), (0.946, 0.105), (0.951, 0.095), (0.956, 0.086), (0.96, 0.077), (0.964, 0.07), (0.967, 0.063), (0.97, 0.057), (0.973, 0.052), (0.976, 0.047), (0.978, 0.042), (0.98, 0.038), (0.982, 0.035), (0.984, 0.031))


def _reg(fr, Z, nx, ny):
    """クラス1の面を、まとめて1つの形で塗る"""
    w, h, d = fr.sx * (fr.x1 - fr.x0) / nx, fr.sy * (fr.y1 - fr.y0) / ny, ""
    for row in Z.split():
        r, cs = row.split(":")
        p, q = map(int, r.split("-"))
        for c in cs.split(","):
            i, j = map(int, c.split("-"))
            d += f"M{fr.X(fr.x0) + i * w:.1f} {fr.Y(fr.y0) - q * h:.1f}h{(j - i) * w:.1f}v{(q - p) * h:.1f}h{(i - j) * w:.1f}z"
    return f'<rect x="{fr.X(fr.x0):.1f}" y="{fr.Y(fr.y1):.1f}" width="{nx * w:.1f}" height="{ny * h:.1f}" class="bg0"/><path d="{d}" class="bg1"/>'


def _pan(box, pts, Z, nx, ny, xl, yl, xt, yt, label, w=300, h=236):
    fr = _Frame(*box, w, h, 30, 8, 24, 38)
    b = _reg(fr, Z, nx, ny) + fr.axes(xl, "", xt, yt) + text(4, 13, yl, "t-s f-ink2")
    for p in pts.split():
        x, y, c = p.split(",")
        b += _m3(fr, (float(x), float(y)), int(c), 3.4)
    return svg(w, h, b, label)


def _iz(Z, s): return _pan(_IB, _IP, Z, 60, 44, "がく片の幅（標準化）", "花びらの長さ（標準化）", (-2, 0, 2), (-2, 0, 2), s)
def _wz(Z, s): return _pan(_WB, _WP, Z, 70, 54, "アルコール", "OD280/OD315", (11, 12, 13, 14, 15), (1, 2, 3, 4), s)
def iz_lr(): return _iz(_Z_LR, "ロジスティック回帰が分けた面。右下がりのまっすぐな線")
def iz_tree(): return _iz(_Z_TREE, "深さ1の決定木が分けた面。横の線1本")
def iz_knn(): return _iz(_Z_KNN, "k近傍法が分けた面。でこぼこの線")
def iz_mv(): return _iz(_Z_MV, "3つの多数決が分けた面")
def wz_tree(): return _wz(_W_TREE, "1本の決定木が分けた面。細い出っぱりがある")
def wz_bag(): return _wz(_W_BAG, "500本のバギングが分けた面")
def wz_stump(): return _wz(_W_STUMP, "深さ1の決定木が分けた面。横の線1本")
def wz_ada(): return _wz(_W_ADA, "AdaBoostが分けた面。段のある線")


def vote3():
    b = ""
    for i, (n, k, s) in enumerate((("満場一致", (9, 0, 0), "9人とも丸"), ("多数決", (5, 4, 0), "丸が半分より多い（5÷9）"), ("相対多数決", (4, 3, 2), "半分には届かない。でも丸が最多"))):
        fr = _Frame(0, 9, 0, 1, 300, 40, 100, 0, 0, 0)
        b += f'<g transform="translate(0 {6 + i * 46})">' + text(88, 25, n, "t-m f-ink", "end")
        cs = [0] * k[0] + [1] * k[1] + [2] * k[2]
        b += "".join(_m3(fr, (j + .5, .5), c, 7.5) for j, c in enumerate(cs)) + text(312, 25, s, "t-s f-ink2") + "</g>"
    return svg(540, 146, b, "3種類の多数決。9人が丸・三角・四角に投票する")


def ens_flow():
    h, m = _hd("ef7", "f-ink3")
    b = _lab(180, 4, 200, 36, "訓練データ")
    for i, (x, n, a, c) in enumerate(((90, "モデル1", "丸", "f-link"), (280, "モデル2", "三角", "f-ou"), (470, "モデル3", "丸", "f-link"))):
        b += _arr([(280 + (x - 280) * .4, 42), (x, 66)], m) + _lab(x - 60, 70, 120, 40, n) + _arr([(x, 112), (x, 132)], m)
        b += text(x, 152, a, f"t-l {c}", "middle") + _arr([(x, 160), (280 + (x - 280) * .4, 186)], m)
    b += _lab(180, 190, 200, 44, "投票：丸2・三角1", "", "bx") + _arr([(280, 236), (280, 254)], m) + text(280, 274, "答え：丸", "t-l gt", "middle")
    return svg(560, 284, h + b, "アンサンブルの流れ。同じデータで3つのモデルを学習し、答えを投票でまとめる")


def binom():
    P = (.0422, .1549, .2581, .2581, .1721, .0803, .0268, .0064, .0011, .0001, 0, 0)
    fr = _Frame(-.5, 11.5, 0, .3, 600, 236, 20, 10, 30, 42)
    b = f'<line x1="{fr.X(5.5):.1f}" y1="4" x2="{fr.X(5.5):.1f}" y2="{fr.Y(0):.1f}" class="gdash"/>'
    for k, p in enumerate(P):
        x, y = fr.X(k), fr.Y(p)
        b += f'<rect x="{x - 17:.1f}" y="{y:.1f}" width="34" height="{max(1, fr.Y(0) - y):.1f}" rx="3" class="{"f-ou" if k > 5 else "bx"}"/>'
        if p > .001: b += text(x, y - 6, f"{p * 100:.1f}%", "t-s f-ink2", "middle")
        b += text(x, fr.Y(0) + 16, str(k), "t-s f-ink3", "middle")
    b += f'<line x1="{fr.X(-.5)}" y1="{fr.Y(0)}" x2="{fr.X(11.5)}" y2="{fr.Y(0)}" class="s-ax"/>' + text(fr.X(11.5), fr.Y(0) + 36, "11個のうち、まちがえた数", "t-s f-ink2", "end")
    b += text(fr.X(5.5) - 10, 17, "多数決は当たり", "t-m gt", "end") + text(fr.X(5.5) + 10, 17, "多数決も外れ：合計 3.4%", "t-m f-ou")
    return svg(600, 236, b, "11個のモデルが25%ずつまちがえるとき、同時に何個まちがえるかの確率")


def ens_err():
    fr = _Frame(0, 1, 0, 1, 520, 372, 44, 14, 36, 44)
    def E(n, e): return sum(math.comb(n, k) * e ** k * (1 - e) ** (n - k) for k in range((n + 1) // 2, n + 1))
    X = [i / 50 for i in range(51)]
    b = fr.axes("モデル1個の誤分類率", "", (0, .25, .5, .75, 1), (.25, .5, .75, 1)) + text(6, 13, "多数決の誤分類率", "t-s f-ink2")
    b += fr.line((0, 0), (1, 1), "s-2", 'stroke-dasharray="4 4"') + fr.way([(x, E(3, x)) for x in X], "ringl") + fr.way([(x, E(101, x)) for x in X], "s-ink") + fr.way([(x, E(11, x)) for x in X], "gx w3")
    b += fr.line((.25, 0), (.25, .25), "gdash") + _dot(fr.X(.25), fr.Y(.25), 4, "f-ink") + _dot(fr.X(.25), fr.Y(.0343), 5, "gf")
    b += text(fr.X(.235), fr.Y(.27), "25%", "t-s f-ink", "end") + text(fr.X(.235), fr.Y(.055), "3.4%", "t-m gt", "end")
    b += text(fr.X(.372), fr.Y(.14), "11個", "t-m gt") + text(fr.X(.485), fr.Y(.72), "101個", "t-s f-ink", "end") + text(fr.X(.86), fr.Y(.79), "1個のまま", "t-s f-ink2") + text(fr.X(.8), fr.Y(.832), "3個", "t-s f-ink2", "middle")
    b += text(fr.X(.98), fr.Y(.05), "50%より悪いと、集めるほど悪くなる", "t-s f-warn", "end")
    return svg(520, 372, b, "モデル1個の誤分類率と、多数決の誤分類率。50%より良ければ、集めるほど良くなる")


def roc7():
    fr = _Frame(0, 1, 0, 1, 520, 360, 44, 14, 30, 42)
    b = fr.axes("偽陽性率", "", (0, .2, .4, .6, .8, 1), (.2, .4, .6, .8, 1)) + text(6, 12, "真陽性率", "t-s f-ink2") + fr.line((0, 0), (1, 1), "s-2", 'stroke-dasharray="4 4"')
    b += fr.way(_R_KNN, "ringl") + fr.way(_R_TREE, "ringl") + fr.way(_R_LR, "s-ink", 'stroke-dasharray="3 3"') + fr.way(_R_MV, "gx w3")
    b += text(fr.X(.98), fr.Y(.44), "多数決 0.95", "t-m gt", "end") + text(fr.X(.98), fr.Y(.36), "ロジスティック回帰（点線） 0.95", "t-s f-ink", "end") + text(fr.X(.98), fr.Y(.28), "決定木（灰） 0.90", "t-s f-ink2", "end") + text(fr.X(.98), fr.Y(.2), "k近傍法（灰） 0.86", "t-s f-ink2", "end")
    return svg(520, 360, b, "テストデータのROC曲線。多数決とロジスティック回帰が0.95でならぶ")


def agree():
    b, W = "", ((39, "bx", "3つとも当たり"), (6, "gf", "1つだけ外れ → 多数決で救われた"), (1, "f-ink3", "2つ外れ → 多数決も外れ"), (4, "f-ou", "3つとも外れ → どうにもならない"))
    i = 0
    for n, c, _ in W:
        for _k in range(n):
            b += _box(20 + i % 25 * 22, 8 + i // 25 * 24, 18, 19, c, 4)
            i += 1
    for j, (n, c, s) in enumerate(W):
        x, y = 20 + j % 2 * 280, 72 + j // 2 * 26
        b += _box(x, y, 14, 14, c, 3) + text(x + 22, y + 12, f"{n}本：{s}", "t-s f-ink")
    return svg(590, 124, b, "テストの花50本。3つとも当たりが39本、1つだけ外れが6本、2つ外れが1本、3つとも外れが4本")


def boot():
    b = text(20, 26, "もとの7人", "t-m f-ink") + "".join(_box(160 + j * 38, 8, 32, 28, "bx", 5) + text(176 + j * 38, 27, str(j + 1), "t-m f-ink", "middle") for j in range(7))
    for i, (L, no) in enumerate((((1, 1, 3, 4, 6, 7, 7), "2・5"), ((2, 2, 2, 3, 5, 6, 7), "1・4"), ((1, 3, 4, 4, 5, 5, 6), "2・7"))):
        y = 58 + i * 40
        b += text(20, y + 19, f"木{i + 1}のデータ", "t-m f-ink")
        for j, v in enumerate(L):
            d = L.count(v) > 1
            b += _box(160 + j * 38, y, 32, 28, "cellg" if d else "bx", 5) + text(176 + j * 38, y + 19, str(v), "t-m gt" if d else "t-m f-ink", "middle")
        b += text(440, y + 19, f"選ばれなかった：{no}", "t-s f-ink2")
    return svg(600, 176, b, "復元抽出の例。7人から7回引くと、同じ人が何度も入り、選ばれない人も出る")


def par_seq():
    h, m = _hd("ps7", "f-ink3")
    b = text(16, 20, "バギング：同時に、ばらばらに", "t-m f-ink") + _lab(16, 66, 90, 40, "データ")
    for i in range(3):
        y = 34 + i * 40
        b += _arr([(108, 86), (150, y + 14)], m) + _lab(154, y, 170, 28, f"くじ引き{i + 1} → 木{i + 1}") + _arr([(326, y + 14), (368, 78 + i * 8)], m)
    b += _lab(372, 66, 150, 40, "多数決")
    b += text(16, 190, "ブースティング：1つずつ、前の外れを引きついで", "t-m f-ink") + _lab(16, 204, 90, 40, "データ")
    for i in range(3):
        x = 138 + i * 128
        b += _arr([(x - 30 if i == 0 else x - 34, 224), (x - 4, 224)], m) + _lab(x, 204, 92, 40, f"木{i + 1}", "", "cellg", "t-m gt")
        if i < 2: b += text(x + 110, 262, "外れを重く", "t-s gt", "middle")
    b += _arr([(488, 224), (514, 224)], m) + _lab(518, 204, 70, 40, "合計")
    return svg(600, 272, h + b, "バギングは木を同時に別々に作り、ブースティングは前の木の外れを引きついで順に作る")


def ada3():
    Y = (1, 1, 1, 0, 0, 0, 1, 1, 1, 0)
    W = ((.1,) * 10, (.0714,) * 6 + (.1667,) * 3 + (.0714,), (.0455,) * 3 + (.1667,) * 3 + (.1061,) * 3 + (.0455,))
    T, F = ((3.5, 1, (7, 8, 9), "0.300", "0.42"), (9.5, 1, (4, 5, 6), "0.214", "0.65"), (6.5, 0, (1, 2, 3, 10), "0.182", "0.75")), (.32, .32, .32, -.53, -.53, -.53, .98, .98, .98, -.32)
    X = lambda v: 64 + (v - .5) * 40
    b = ""
    for i, (t, left, miss, e, a) in enumerate(T):
        y = 8 + i * 74
        b += text(52, y + 32, f"{i + 1}回目", "t-m f-ink", "end")
        for x0, x1, c in ((.5, t, left), (t, 10.5, 1 - left)):
            b += f'<rect x="{X(x0)}" y="{y}" width="{X(x1) - X(x0)}" height="54" class="bg{c}"/>'
        b += f'<line x1="{X(t)}" y1="{y - 4}" x2="{X(t)}" y2="{y + 58}" class="gx"/>'
        fr = _Frame(.5, 10.5, 0, 1, 464, 54, 64, 0, 0, 0)
        for j in range(10):
            b += f'<g transform="translate(0 {y})">' + _m3(fr, (j + 1, .5), Y[j], 27 * W[i][j] ** .5) + "</g>"
            if j + 1 in miss: b += f'<circle cx="{X(j + 1)}" cy="{y + 27}" r="17" class="tring"/>'
        b += text(478, y + 23, f"外れの重み ε {e}", "t-s f-ink2") + text(478, y + 43, f"発言力 α {a}", "t-s gt")
    y = 236
    b += text(52, y + 26, "合計", "t-m f-ink", "end")
    for j, v in enumerate(F):
        b += f'<rect x="{X(j + .5) + 1}" y="{y}" width="38" height="40" rx="4" class="bg{int(v > 0)}"/>' + text(X(j + 1), y + 25, f"{v:+.2f}".replace("-", "−"), "t-s f-ink", "middle")
    b += text(478, y + 17, "＋は三角、−は丸", "t-s f-ink2") + text(478, y + 35, "全部当たり", "t-s gt")
    return svg(600, 284, b, "AdaBoostの3回の流れ。外れたデータの重みを大きくして次の線を引き、最後に足すと全部当たる")


def curve3():
    N = (1, 2, 3, 5, 10, 20, 50, 100)
    A = ((.924, .924, .944, .945, .951, .961, .96, .958), "s-ink", "f-ink"), ((.905, .902, .91, .909, .916, .91, .91, .914), "ringl", "f-ink3"), ((.893, .896, .932, .942, .946, .965, .961, .968), "gx w3", "gf")
    fr = _Frame(0, 7, .88, .98, 600, 310, 48, 170, 14, 42)
    b = fr.axes("", "", (), (.88, .9, .92, .94, .96, .98)) + "".join(text(fr.X(i), fr.Y(.88) + 16, str(n), "t-s f-ink3", "middle") for i, n in enumerate(N)) + text(fr.X(7), fr.Y(.88) + 34, "木の数", "t-s f-ink2", "end")
    for L, c, d in A:
        b += fr.way(list(enumerate(L)), c) + "".join(_dot(fr.X(i), fr.Y(v), 3.6, d) for i, v in enumerate(L))
    x = fr.X(7) + 12
    b += text(x, fr.Y(.968) - 8, "ブースティング", "t-m gt") + text(x, fr.Y(.968) + 11, "（深さ1の木）", "t-s gt")
    b += text(x, fr.Y(.958) + 15, "バギング", "t-m f-ink") + text(x, fr.Y(.958) + 34, "（深い木）", "t-s f-ink")
    b += text(x, fr.Y(.914) - 4, "バギング", "t-m f-ink2") + text(x, fr.Y(.914) + 15, "（深さ1の木）", "t-s f-ink2")
    return svg(600, 310, b, "木の数を増やしたときの正解率。深い木のバギングと、浅い木のブースティングは伸びる。浅い木のバギングはほとんど伸びない")


def golf():
    b, x0, k = "", 96, 4.4
    P = ((0, 70), (70, 20), (90, 7))
    for i, ((s, w), n) in enumerate(zip(P, ("1本目の木", "2本目の木", "3本目の木"))):
        y = 28 + i * 44
        b += text(x0 - 10, y + 20, n, "t-s f-ink", "end")
        if s: b += _box(x0, y, s * k, 30, "bx", 4) + text(x0 + s * k / 2, y + 20, f"ここまで {s}", "t-s f-ink2", "middle")
        b += _box(x0 + s * k, y, w * k, 30, "cellg", 4)
        b += text(x0 + 100 * k + 10, y + 20, f"残り {100 - s - w}", "t-s f-warn")
        if s: b += text(x0 + (s + w / 2) * k, y + 20, str(w), "t-m gt", "middle")
        if i == 0: b += text(x0 + 35 * k, y + 20, "70 と答える", "t-m gt", "middle")
    b += f'<line x1="{x0 + 100 * k}" y1="20" x2="{x0 + 100 * k}" y2="156" class="gdash"/>' + text(x0 + 100 * k, 14, "正解 100", "t-s f-ink", "middle")
    return svg(600, 164, b, "正解100に、1本目が70、2本目が差30のうち20、3本目が差10のうち7を足して近づく")


def gb_tree():
    h, m = _hd("gt7", "f-ink3")
    b = _lab(200, 6, 160, 38, "x2 は 2 より大きい？") + _arr([(250, 46), (150, 84)], m) + _arr([(310, 46), (410, 84)], m) + text(180, 62, "いいえ", "t-s f-ink2", "end") + text(380, 62, "はい", "t-s f-ink2")
    b += _lab(60, 88, 180, 48, "1番・3番の差", "+0.33、+0.33", "bg1", "t-m f-ink") + _lab(320, 88, 180, 48, "2番の差", "−0.67", "bg0", "t-m f-ink")
    b += _arr([(150, 138), (150, 160)], m) + _arr([(410, 138), (410, 160)], m) + text(150, 182, "葉の答え γ＝+1.5", "t-m gt", "middle") + text(410, 182, "葉の答え γ＝−3.0", "t-m gt", "middle")
    b += text(150, 204, "0.69＋0.1×1.5＝0.84", "t-s f-ink", "middle") + text(410, 204, "0.69＋0.1×(−3.0)＝0.39", "t-s f-ink", "middle")
    return svg(560, 216, h + b, "差を当てる木。左の葉は1番と3番、右の葉は2番。葉の答えに学習率0.1を掛けて足す")


def gb_p():
    fr = _Frame(0, 30, 0, 1, 600, 280, 44, 130, 14, 42)
    b = fr.axes("足した木の数", "", (0, 5, 10, 15, 20, 25, 30), (0, .5, 1)) + fr.line((0, .5), (30, .5), "s-2", 'stroke-dasharray="4 4"')
    b += fr.way([(i, p[0]) for i, p in enumerate(_GBP)], "gx w3") + fr.way([(i, p[1]) for i, p in enumerate(_GBP)], "wx w3") + _dot(fr.X(0), fr.Y(2 / 3), 5, "f-ink") + text(fr.X(0) + 38, fr.Y(2 / 3) + 4, "はじめは、全員 0.67", "t-s f-ink")
    b += text(fr.X(30) + 10, fr.Y(.98) + 6, "1番・3番", "t-m gt") + text(fr.X(30) + 10, fr.Y(.98) + 24, "（正解は 1）", "t-s f-ink2") + text(fr.X(30) + 10, fr.Y(.04) - 14, "2番", "t-m f-warn") + text(fr.X(30) + 10, fr.Y(.04) + 4, "（正解は 0）", "t-s f-ink2") + text(fr.X(30) + 10, fr.Y(.5) + 5, "境目 0.5", "t-s f-ink3")
    return svg(600, 280, b, "木を足すごとの、クラス1の確率。1番と3番は1へ、2番は0へ近づく")
