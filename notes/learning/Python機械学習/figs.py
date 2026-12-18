# -*- coding: utf-8 -*-
"""Python機械学習の図。部品は engine/figkit.py（全ノート共通）。
クラスは色だけに頼らず形でも区別する：クラス0＝丸（青緑）、クラス1＝三角（オレンジ）。
座標はすべて本文の例題・公式コードの結果の数値そのもの。"""
from figkit import *  # noqa: F401,F403

# Iris の（がくの長さ, 花びらの長さ）。単位は mm（cm の10倍の整数）
_SETOSA = "51,14 49,14 47,13 46,15 50,14 54,17 46,14 50,15 44,14 49,15 54,15 48,16 48,14 43,11 58,12 57,15 54,13 51,14 57,17 51,15 54,17 51,15 46,10 51,17 48,19 50,16 50,16 52,15 52,14 47,16 48,16 54,15 52,15 55,14 49,15 50,12 55,13 49,15 44,13 51,15 50,13 45,13 44,13 50,16 51,19 48,14 51,16 46,14 53,15 50,14"
_VERSI = "70,47 64,45 69,49 55,40 65,46 57,45 63,47 49,33 66,46 52,39 50,35 59,42 60,40 61,47 56,36 67,44 56,45 58,41 62,45 56,39 59,48 61,40 63,49 61,47 64,43 66,44 68,48 67,50 60,45 57,35 55,38 55,37 58,39 60,51 54,45 60,45 67,47 63,44 56,41 55,40 55,44 61,46 58,40 50,33 56,42 57,42 57,42 62,43 51,30 57,41"


def _pts(s):
    return [tuple(int(v) / 10 for v in p.split(",")) for p in s.split()]


class _Frame:
    """数学の座標 (x, y) → SVG の座標。y は上向きを正にする"""
    def __init__(self, xmin, xmax, ymin, ymax, w, h, pad=36):
        self.xmin, self.xmax, self.ymin, self.ymax = xmin, xmax, ymin, ymax
        self.w, self.h, self.pad = w, h, pad
        self.sx, self.sy = (w - 2 * pad) / (xmax - xmin), (h - 2 * pad) / (ymax - ymin)

    def X(self, x):
        return self.pad + (x - self.xmin) * self.sx

    def Y(self, y):
        return self.h - self.pad - (y - self.ymin) * self.sy

    def line(self, x1, y1, x2, y2, cls="s-main", extra=""):
        return f'<line x1="{self.X(x1):.1f}" y1="{self.Y(y1):.1f}" x2="{self.X(x2):.1f}" y2="{self.Y(y2):.1f}" class="{cls}" {extra}/>'

    def axes(self, xl, yl, xt=(), yt=()):
        b = self.line(self.xmin, self.ymin, self.xmax, self.ymin, "s-ax") + self.line(self.xmin, self.ymin, self.xmin, self.ymax, "s-ax")
        for t in xt:
            b += text(self.X(t), self.Y(self.ymin) + 15, f"{t:g}", "t-s f-ink3", "middle")
        for t in yt:
            b += text(self.X(self.xmin) - 6, self.Y(t) + 4, f"{t:g}", "t-s f-ink3", "end")
        b += text(self.X((self.xmin + self.xmax) / 2), self.Y(self.ymin) + 31, xl, "t-s f-ink2", "middle")
        b += text(self.X(self.xmin) - 4, self.Y(self.ymax) - 10, yl, "t-s f-ink2")
        return b


def _mark(fr, x, y, cls, r=6):
    X, Y = fr.X(x), fr.Y(y)
    if cls == 0:
        return f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{r}" class="f-link"/>'
    return f'<path d="M{X:.1f},{Y - r - 1:.1f} L{X + r + 1:.1f},{Y + r:.1f} L{X - r - 1:.1f},{Y + r:.1f} z" class="f-ou"/>'


def ml_tree():
    return tree(("機械学習", "ルールをデータから見つける", False, [
        ("教師あり学習", "正解付きのデータで練習", True, [
            ("分類", "どれ？ 迷惑メールか普通か", True, []),
            ("回帰", "いくつ？ 家賃は何万円か", False, [])]),
        ("教師なし学習", "正解なし。まとまりを見つける", False, [
            ("クラスタリング", "似たもの同士を集める", False, []),
            ("次元削減", "列の数を減らす", False, [])]),
        ("強化学習", "動いたあとの点数で覚える", False, [])]))


def kfold():
    b = ""
    w, h, g, x0, y0 = 58, 26, 6, 52, 26
    for j in range(5):
        b += text(x0 + j * (w + g) + w / 2, 16, f"かたまり{j + 1}", "t-s f-ink3", "middle")
    for i in range(5):
        y = y0 + i * (h + g)
        b += text(x0 - 10, y + 17, f"{i + 1}回目", "t-s f-ink2", "end")
        for j in range(5):
            hot = i == j
            b += f'<rect x="{x0 + j * (w + g)}" y="{y}" width="{w}" height="{h}" rx="5" class="{"f-oubg st-ou" if hot else "f-sheet3"}"/>'
            b += text(x0 + j * (w + g) + w / 2, y + 17, "採点" if hot else "学習", "t-s f-ou" if hot else "t-s f-ink3", "middle")
    return svg(380, 190, b, "5分割の交差検証")


def hand_boundary():
    """手計算の答え −x₁＋2x₂−1＝0 と、点 A(2,1)・B(3,4)"""
    fr = _Frame(0, 5, 0, 5, 340, 330)
    b = fr.axes("x₁", "x₂", range(6), range(1, 6))
    b += fr.line(0, 0.5, 5, 3, "s-main")
    b += _mark(fr, 2, 1, 0, 7) + _mark(fr, 3, 4, 1, 7)
    b += text(fr.X(2) + 12, fr.Y(1) + 5, "A（クラス0） z＝−1", "t-m f-ink2")
    b += text(fr.X(3) - 12, fr.Y(4) + 5, "B（クラス1） z＝4", "t-m f-ink2", "end")
    b += text(fr.X(4.95), fr.Y(3.2), "z＝0", "t-m f-ou", "end")
    b += text(fr.X(0.25), fr.Y(2.3), "z＞0 → 1", "t-s f-ink3")
    b += text(fr.X(3.5), fr.Y(0.3), "z＜0 → 0", "t-s f-ink3")
    return svg(340, 330, b, "手計算で求めた決定境界")


def iris_boundary():
    """公式コード（η＝0.1、10周）の w と b で引いた線"""
    w1, w2, b0 = -0.35375655, 0.91388244, -0.2
    fr = _Frame(4, 7.5, 0.5, 5.5, 400, 330)
    b = fr.axes("がくの長さ（cm）", "花びらの長さ（cm）", (4, 5, 6, 7), (1, 2, 3, 4, 5))
    f = lambda x: -(w1 * x + b0) / w2
    b += fr.line(4, f(4), 7.5, f(7.5), "s-main")
    for p in _pts(_SETOSA):
        b += _mark(fr, *p, 0, 3.6)
    for p in _pts(_VERSI):
        b += _mark(fr, *p, 1, 3.6)
    b += text(fr.X(4.1), fr.Y(4.4), "Versicolor（1）", "t-m f-ou")
    b += text(fr.X(6.1), fr.Y(1.3), "Setosa（0）", "t-m f-link")
    return svg(400, 330, b, "アヤメの決定境界")


def iris_errors():
    e = [2, 2, 3, 2, 1, 0, 0, 0, 0, 0]
    fr = _Frame(0.5, 10.5, 0, 3.4, 400, 250)
    b = fr.axes("周（エポック）", "外れた回数", range(1, 11), (0, 1, 2, 3))
    b += f'<path d="{path([(fr.X(i + 1), fr.Y(v)) for i, v in enumerate(e)])}" class="s-main"/>'
    for i, v in enumerate(e):
        b += f'<circle cx="{fr.X(i + 1):.1f}" cy="{fr.Y(v):.1f}" r="4" class="f-ou"/>'
    b += text(fr.X(6), fr.Y(0) - 14, "ここから全問正解", "t-s f-ink2")
    return svg(400, 250, b, "エポックごとの誤りの数")


def neuron_compare():
    return (chain("パーセプトロン", [("入力×重み", "合計点 z", ""), ("0以上か", "1 か 0 に丸める", ""), ("正解と比べる", "誤差 y−ŷ", "丸めた後")], "link")
            + chain("ADALINE", [("入力×重み", "合計点 z", ""), ("正解と比べる", "誤差 y−z", "丸める前"), ("答えを出すときだけ", "1 か 0 に丸める", "")], "o"))


def gd_eta():
    """L(w)＝2.5(2−w)² を、η＝0.1 と η＝0.5 で下る"""
    L = lambda w: 2.5 * (2 - w) ** 2
    out = []
    for k, (eta, ymax, xr, steps, cap) in enumerate(((0.1, 12, (-0.4, 4.4), 4, "η＝0.1：近づく"), (0.5, 60, (-3.4, 7.4), 2, "η＝0.5：離れていく"))):
        idn = f"gd{k}"
        fr = _Frame(xr[0], xr[1], 0, ymax, 350, 270)
        b = arrow_defs(idn) + fr.axes("w", "損失 L", (0, 1, 2, 3, 4) if k == 0 else (-2, 0, 2, 4, 6), (0, 5, 10) if k == 0 else (0, 20, 40, 60))
        xs = [fr.xmin + i * (fr.xmax - fr.xmin) / 160 for i in range(161)]
        b += f'<path d="{path([(fr.X(x), fr.Y(L(x))) for x in xs if L(x) <= ymax])}" class="s-2"/>'
        w = 0.0
        for n in range(steps + 1):
            b += f'<circle cx="{fr.X(w):.1f}" cy="{fr.Y(L(w)):.1f}" r="4.5" class="f-ou"/>'
            if n < steps:
                nw = w + eta * 5 * (2 - w)
                mk = f'marker-end="url(#{idn}o)"' if k or n < 2 else ""
                b += fr.line(w, L(w), nw, L(nw), "s-main", mk)
                w = nw
        b += text(fr.X(0) + 12, fr.Y(10) + (2 if k == 0 else 16), "はじめ", "t-s f-ink2")
        b += text(fr.X(2), fr.Y(ymax) - 10, cap, "t-l f-ink", "middle")
        out.append(column(items=[svg(350, 270, b, cap)]))
    return columns(*out)


def valley():
    """損失の等高線の模式図：標準化の前（細長い）と後（丸に近い）"""
    cx, cy = 175, 130
    b = arrow_defs("vla") + "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{150 * s:.1f}" ry="{26 * s:.1f}" class="s-ax"/>' for s in (1, .75, .5, .25))
    zig = [(40, 119), (64, 141), (86, 120), (106, 139), (124, 121), (140, 138)]
    b += f'<path d="{path(zig)}" class="s-main" marker-end="url(#vlao)"/>'
    b += f'<circle cx="{cx}" cy="{cy}" r="4" class="f-link"/>' + text(cx + 9, cy + 4, "底", "t-s f-link")
    b += text(cx, 22, "標準化の前：細長い谷", "t-l f-ink", "middle") + text(cx, 248, "ジグザグして、なかなか進まない", "t-s f-ink2", "middle")
    left = svg(350, 260, b, "標準化の前の谷")
    b = arrow_defs("vlb") + "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{100 * s:.1f}" ry="{88 * s:.1f}" class="s-ax"/>' for s in (1, .75, .5, .25))
    b += f'<path d="{path([(95, 78), (130, 101), (152, 115), (165, 124)])}" class="s-main" marker-end="url(#vlbo)"/>'
    b += f'<circle cx="{cx}" cy="{cy}" r="4" class="f-link"/>' + text(cx + 9, cy + 4, "底", "t-s f-link")
    b += text(cx, 22, "標準化の後：丸に近い谷", "t-l f-ink", "middle") + text(cx, 248, "大きい歩幅で、まっすぐ底へ", "t-s f-ink2", "middle")
    return columns(column(items=[left]), column(items=[svg(350, 260, b, "標準化の後の谷")]))
