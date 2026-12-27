"""商店室內景：512×176 像素，全部用程式畫（木料、石材的色階和地圖同一套，陳列品用介面圖示的外形打磨成浮雕）。
python3 tools/shop_bg.py [輸出資料夾]"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
H0 = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H0, os.path.join(H0, "mapbaker")]
import icons
from chapters import RAMP, hexs
W, H, C = 512, 176, 142  # C：櫃檯上緣
RAMP.update(steel=hexs("1a1e2a 343c50 5a6680 8894ac b8c4d4 e4ecf4 ffffff"), red=hexs("2c0810 5c1018 94202a c43c3c e87058 ffc0a0"), green=hexs("0a2418 14482c 24744a 46a468 8cd498 dcffd8"),
            blue=hexs("0c1238 1c2c70 3050b0 5484dc 98c4f8 e8f8ff"), violet=hexs("1c0c34 3c1c66 6a38a0 a068d0 d0a8f0 fbeaff"), amber=hexs("301404 6a340a a8641a dc9c34 f8d478 fff6d0"),
            wall=hexs("1c1410 2c2018 3e2e22 52402e 68543c 7e694c"), stonew=hexs("1a1a22 282832 383844 4a4a58 5e5e6c 767682"), leafd=hexs("10200c 20381a 365626 547a38 7ca054"),
            gild=[tuple(c) for c in icons.RAMP_G])
R = np.random.default_rng(5); Y, X = np.mgrid[0:H, 0:W]
BAY = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47, (H // 4 + 1, W // 4 + 1))[:H, :W]


def ramp(n, v, d=.55):
    r = np.array(RAMP[n], float); k = np.clip(np.round(v * (len(r) - 1) + BAY[:v.shape[0], :v.shape[1]] * d), 0, len(r) - 1).astype(int); return r[k]


class Room:
    def __init__(self): self.im = np.zeros((H, W, 3)); self.L = np.full((H, W), .62); self.warm = np.zeros((H, W)); self.add = np.zeros((H, W, 3))

    def fill(self, x0, y0, x1, y1, n, f):
        x0, y0, x1, y1 = [int(v) for v in (x0, y0, x1, y1)]; a, b = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W), min(y1, H)
        if x1 <= a or y1 <= b: return
        q, p = np.mgrid[b - y0:y1 - y0, a - x0:x1 - x0]; self.im[b:y1, a:x1] = ramp(n, np.clip(np.broadcast_to(f(p, q), p.shape).astype(float), 0, 1))

    def shade(self, x0, y0, x1, y1, k): self.im[max(0, int(y0)):int(y1), max(0, int(x0)):int(x1)] *= k

    def planks(self, x0, y0, x1, y1, n, w=22, base=.5, horiz=False):
        g = nd.gaussian_filter(R.random((H, W)), (7, .6) if not horiz else (.6, 9)); g = (g - g.min()) / np.ptp(g)
        tone = R.random(99) * .22 - .11
        def f(p, q):
            a, b = (p, q) if not horiz else (q, p); i = a // w; e = a % w
            nail = ((np.abs(b % 58 - 5) < 1) & (np.abs(e - 4) < 1))
            return base + tone[i % 99] + (g[int(y0):int(y0) + p.shape[0], int(x0):int(x0) + p.shape[1]] - .5) * .42 - (e == 0) * .5 + (e == 1) * .12 - (e == w - 1) * .14 - nail * .3
        self.fill(x0, y0, x1, y1, n, f)

    def bricks(self, x0, y0, x1, y1, n, bw=26, bh=13, base=.5):
        tone = R.random((60, 60)) * .24 - .12
        def f(p, q):
            j = q // bh; s = p + (j % 2) * bw // 2; i = s // bw; e, g = s % bw, q % bh
            return base + tone[j % 60, i % 60] - ((e == 0) | (g == 0)) * .42 + ((e == 1) | (g == 1)) * .13 - ((e == bw - 1) | (g == bh - 1)) * .10 + (R.random(p.shape) - .5) * .10
        self.fill(x0, y0, x1, y1, n, f)

    def beam(self, x0, y0, x1, y1, base=.45):
        h = y1 - y0 < x1 - x0
        self.fill(x0, y0, x1, y1, "wood", lambda p, q: base + .26 * ((q if h else p) < 2) - .34 * ((q if h else p) >= ((y1 - y0) if h else (x1 - x0)) - 2) - .10 * (((p if h else q) * 7 + (q if h else p) * 31) % 23 < 5))
        if h: self.shade(x0, y1, x1, y1 + 4, .55)
        else: self.shade(x1, y0, x1 + 3, y1, .6)

    def shelf(self, x0, x1, y):
        self.fill(x0, y, x1, y + 5, "wood", lambda p, q: np.where(q == 0, .95, np.where(q == 4, .12, .58 - (p % 37 == 0) * .2))); self.shade(x0, y + 5, x1, y + 11, .5)
        for x in (x0 + 8, x1 - 12): self.fill(x, y + 5, x + 4, y + 12, "wood", lambda p, q: .5 - q * .05)

    def stamp(self, fn, n, x, y, r="gild", shadow=3, flip=False, rot=0, z=1.0):
        """把圖示外形打磨成浮雕：左上受光，落影在牆上。(x,y) 是左上角。"""
        p = icons.Pen(n); getattr(icons, fn)(p); im = p.im.rotate(rot, Image.BICUBIC); m = np.asarray(im) > 128; m = m[:, ::-1] if flip else m
        v, c = icons.relief(m, n); M = c > .46; ys, xs = np.nonzero(M)
        if shadow:
            s = np.zeros((H, W), bool); ok = (ys + y + shadow < H) & (xs + x + shadow < W); s[ys[ok] + y + shadow, xs[ok] + x + shadow] = 1; self.im[s] *= .45
        o = nd.binary_dilation(np.pad(M, 1)); oy, ox = np.nonzero(o); ok = (oy + y - 1 < H) & (ox + x - 1 < W) & (ox + x > 0) & (oy + y > 0)
        self.im[oy[ok] + y - 1, ox[ok] + x - 1] = np.array(RAMP[r][0]) * .6
        q = np.mgrid[0:n, 0:n]; v = v * (.80 if n > 36 else 1) + (.24 - q[0] / n * .34 + ((q[1] - q[0]) % 23 < 5) * .10) * (n > 36)  # 大件：由上而下漸暗，加一道斜的反光
        col = ramp(r, np.clip(v * z, 0, 1)); ok = (ys + y < H) & (xs + x < W); self.im[ys[ok] + y, xs[ok] + x] = col[ys[ok], xs[ok]]

    def sword(self, x, y, w, n):  # 柄朝下、刃朝上掛著：(x,y) 劍尖
        self.im[y + 6:y + n + 24, x + 4:x + 4 + w // 2 + 3] *= .5
        for j in range(n):
            hw = min(w / 2, j * .55); 
            for i in range(-int(hw), int(hw) + 1):
                v = (.92 if i < 0 else .50) - (abs(i) < 1) * .28 + ((j - i) % 29 < 4) * .22 - (abs(i) >= int(hw)) * .18; self.im[y + j, x + i] = np.array(RAMP["steel"])[int(np.clip(round(v * 6), 0, 6))]
        g = w + 3; self.fill(x - g, y + n, x + g + 1, y + n + 5, "gild", lambda p, q: .80 - q * .12 - np.abs(p - g) * .02); self.fill(x - 2, y + n + 5, x + 3, y + n + 19, "cloth", lambda p, q: .75 - p * .12 - (q % 3 == 0) * .3); self.fill(x - 3, y + n + 19, x + 4, y + n + 24, "gild", lambda p, q: .85 - p * .07 - q * .06)

    def pole(self, x, y, n, k):
        self.im[y + 8:y + n, x + 4:x + 7] *= .5
        self.fill(x - 1, y + 14, x + 3, y + n, "wood", lambda p, q: .85 - p * .18 - (q % 17 == 0) * .2); self.fill(x - 2, y + n - 5, x + 4, y + n, "steel", lambda p, q: .6 - p * .06)
        if k == "spear":
            for j in range(24):
                hw = min(j * .5, 5) if j < 14 else max(1, 5 - (j - 14) * .6)
                for i in range(-int(hw), int(hw) + 1): self.im[y + j, x + i] = np.array(RAMP["steel"])[int(np.clip(round(((.92 if i < 0 else .5) - (i == 0) * .25) * 6), 0, 6))]
            self.fill(x - 3, y + 24, x + 5, y + 28, "gild", lambda p, q: .8 - q * .12 - p * .04); return
        for s in (-1, 1) if k == "double" else (1,):
            for i in range(3, 20):
                a, b = 14 - i * .55, 26 + i * .8 - max(0, i - 15) * 1.6
                for j in range(int(a), int(b)):
                    v = .42 + (i > 15) * .42 + (.18 if s < 0 else 0) - (j - 20) * .012 + ((i * 2 + j) % 25 < 4) * .15; self.im[y + 4 + j, x + 1 + s * i] = np.array(RAMP["steel"])[int(np.clip(round(v * 6), 0, 6))]
        self.fill(x - 3, y + 14, x + 6, y + 34, "gild", lambda p, q: .75 - p * .05 - ((q < 2) | (q > 17)) * .3)

    def bottle(self, x, y, w, h, r):  # (x,y) 底部中央
        nk = max(2, w // 4)
        for j in range(h):
            k = j / h; hw = nk if k < .30 else nk + (w / 2 - nk) * min(1, (k - .30) / .16) ** .6
            for i in range(-int(hw), int(hw) + 1):
                t = i / max(hw, 1); glass = k < .42; v = .42 - t * .22 + (abs(t + .5) < .18) * .42 - (abs(t) > .86) * .3 + (k > .8) * .1
                yy, xx = y - h + j, x + i
                if 0 <= xx < W and 0 <= yy < H: self.im[yy, xx] = np.array(RAMP["steel" if glass else r])[int(np.clip(round((v + glass * .1) * 5), 0, 5))]
        self.fill(x - nk, y - h - 3, x + nk + 1, y - h + 1, "wood", lambda p, q: .85 - p * .1)
        self.im[y - int(h * .58):y - int(h * .58) + 1, x - w // 2 + 2:x + w // 2 - 1] = np.array(RAMP[r][-2])

    def jar(self, x, y, w, h, r="plaster", lid="wood"):
        self.fill(x - w // 2, y - h, x + w // 2 + 1, y, r, lambda p, q: .62 - (p / w - .28) ** 2 * 1.2 - (q > h - 3) * .2)
        self.fill(x - w // 2 - 1, y - h - 4, x + w // 2 + 2, y - h, lid, lambda p, q: .8 - q * .14 - p * .02)
        self.fill(x - w // 4, y - h // 2 - 3, x + w // 4 + 1, y - h // 2 + 4, "canvasw", lambda p, q: .8 - (q % 3 == 1) * .3)

    def counter(self, n="wood", trim="gild", base=.46):
        self.shade(0, C - 5, W, C, .62)
        self.fill(0, C, W, C + 9, n, lambda p, q: np.where(q == 0, 1., .80 - q * .035) - ((p * 5 + q * 41) % 67 < 9) * .10)
        self.fill(0, C + 9, W, C + 12, trim, lambda p, q: .62 - q * .2); self.fill(0, C + 12, W, H, n, lambda p, q: base * .72 - q * .006 - (p % 64 < 2) * .3 + (p % 64 == 2) * .2)
        for x in range(8, W, 64): self.fill(x, C + 17, x + 50, H, n, lambda p, q: np.where((p < 2) | (q < 2), .10, np.where((p > 47), .62, .40 - q * .008)))
        self.shade(0, C + 12, W, C + 16, .5)

    def lamp(self, x, y, r=150, k=.62):
        self.beam(x - 1, 0, x + 2, y - 12)
        self.fill(x - 7, y - 12, x + 8, y + 10, "gild", lambda p, q: np.where((p < 2) | (p > 12) | (q < 3) | (q > 18), .30, 1.)); self.fill(x - 9, y - 15, x + 10, y - 11, "gild", lambda p, q: .5 - q * .1); self.glow(x, y, r, k)

    def glow(self, x, y, r, k, warm=1.):
        d = np.sqrt((X - x) ** 2 + ((Y - y) * 1.15) ** 2) / r; g = np.clip(1 - d, 0, 1) ** 1.6 * k; self.L += g; self.warm += g * warm

    def candle(self, x, y, h):
        self.fill(x - 2, y - h, x + 3, y, "canvasw", lambda p, q: .95 - p * .14); self.fill(x - 5, y, x + 6, y + 3, "gild", lambda p, q: .8 - q * .2)
        for j, w in enumerate((0, 1, 1, 2, 2, 1)): self.im[y - h - 8 + j, x - w + 1 if w else x:x + w + 1] = RAMP["fire"][min(5, 3 + j // 2)]
        self.glow(x, y - h - 5, 64, .34)

    def done(self):
        v = 1 - np.clip(((X - W / 2) / (W * .62)) ** 2 + ((Y - 74) / 150) ** 2, 0, 1) * .42
        L = np.round((self.L * v) * 11 + BAY * .9) / 11; w = np.clip(self.warm, 0, 1)[..., None]
        im = self.im * L[..., None] * (1 - w + w * np.array([1.14, 1.0, .78])) * np.array([.98, .97, 1.04]) + self.add
        return Image.fromarray(np.clip(im, 0, 255).astype("uint8"))


def weapon():
    r = Room(); r.bricks(0, 0, W, H, "stonew", 34, 17, .52); r.beam(0, 0, W, 12); r.beam(0, 12, 14, C); r.beam(W - 14, 12, W, C)
    for y in (30, 108): r.fill(150, y, 372, y + 6, "wood", lambda p, q: np.where(q == 0, .9, .52 - q * .06)); r.shade(150, y + 6, 372, y + 10, .5)
    for x, w, n in ((168, 7, 72), (194, 9, 76), (222, 7, 68)): r.sword(x, 38, w, n)
    r.pole(252, 24, 104, "spear"); r.pole(272, 24, 104, "spear"); r.pole(302, 30, 98, "axe"); r.pole(344, 26, 102, "double")
    r.stamp("wait", 60, 24, 24, "steel", 4); r.stamp("armor", 66, 84, 60, "steel", 4); r.stamp("wait", 40, 92, 14, "gild", 3)
    r.stamp("bow", 56, 30, 84, "amber", 3, rot=-6)
    # 右邊：鍛爐
    r.bricks(392, 22, 498, C, "cobble", 24, 12, .42); r.fill(410, 62, 480, 122, "stonew", lambda p, q: .02 + 0 * p)
    for x in range(412, 478):
        h = int(16 + 9 * np.sin(x * .5) + 7 * np.sin(x * 1.3 + 1) + R.integers(0, 5))
        for j in range(h): r.im[121 - j, x] = RAMP["fire"][int(np.clip(5 - j / h * 5, 0, 5))]
    r.fill(404, 122, 486, 130, "stone", lambda p, q: .85 - q * .08); r.fill(400, 56, 490, 62, "stone", lambda p, q: .8 - q * .09)
    r.glow(445, 104, 190, .9); r.lamp(262, 22, 170, .5); r.counter()
    r.fill(300, C - 16, 352, C - 9, "steel", lambda p, q: .62 - q * .06); r.fill(312, C - 9, 340, C + 3, "steel", lambda p, q: .28 + (np.abs(p - 14) > 9) * -.1); r.fill(286, C - 14, 302, C - 10, "steel", lambda p, q: .55 - q * .1)  # 鐵砧
    r.stamp("dagger", 30, 206, C - 19, "steel", 2, rot=-45)
    return r.done()


def item():
    r = Room(); r.planks(0, 0, W, H, "wall", 26, .56); r.beam(0, 0, W, 12)
    c = ["red", "green", "blue", "violet", "amber"]
    for s, y in enumerate((52, 92, 132)):
        for x0, x1 in ((16, 172), (340, 496)):
            r.shelf(x0, x1, y); x = x0 + 14
            while x < x1 - 8:
                k = R.integers(0, 6)
                if k < 4: w = int(R.integers(9, 15)); r.bottle(x, y, w, int(w * R.uniform(1.5, 2.1)), c[R.integers(0, 5)]); x += w + R.integers(3, 7)
                else: w = int(R.integers(14, 19)); r.jar(x + 3, y, w, int(R.integers(15, 24)), ("plaster", "leafd", "canvasb")[R.integers(0, 3)]); x += w + 7
    # 中間：窗與吊著的藥草
    r.fill(196, 26, 316, 112, "wood", lambda p, q: np.where((p < 3) | (q < 3), .8, .42)); r.fill(202, 32, 310, 106, "blue", lambda p, q: .92 - q * .006 - ((p + q) % 31 < 6) * .08)
    for x in (237, 273): r.fill(x, 32, x + 3, 106, "wood", lambda p, q: .6 - p * .2)
    r.fill(202, 67, 310, 70, "wood", lambda p, q: .6 - q * .2); r.glow(256, 66, 150, .55, 0)
    for x in range(20, 500, 26):
        if 190 < x < 322: continue
        for j in range(18):
            w = int(1 + 5 * np.sin(min(1, j / 13) * np.pi * .75))
            for i in range(-w, w + 1): r.im[13 + j, x + i] = RAMP["leafd" if (x // 26) % 3 else "amber"][int(np.clip(3 - (i + w) / (2 * w + 1) * 2.4 + (i * 3 + j * 5) % 4 * .5, 0, 4))]
    r.lamp(184, 30, 130, .5); r.lamp(328, 30, 130, .5); r.counter()
    for x, k in ((52, "red"), (72, "red"), (92, "green"), (430, "blue"), (452, "violet")): r.bottle(x, C + 3, 15, 27, k)
    r.jar(410, C + 3, 20, 22); r.stamp("item", 34, 120, C - 28, "amber", 2)
    return r.done()


def church():
    r = Room(); r.bricks(0, 0, W, H, "stonew", 40, 20, .66)
    def glass(cx, y0, y1, w, seed):
        cs = ["red", "blue", "amber", "green", "violet"]
        for y in range(y0 - w - 4, y1 + 4):
            for x in range(cx - w - 4, cx + w + 5):
                d = max(abs(x - cx) - w, 0) if y > y0 else np.hypot(x - cx, y - y0) - w
                if d > 4: continue
                if d > 0: r.im[y, x] = RAMP["stone"][5 if x < cx else 3]; continue
                a, b = (x - cx + 60) // 9, (y + (abs(x - cx) // 3)) // 13; e = (x - cx + 60) % 9 == 0 or (y + abs(x - cx) // 3) % 13 == 0
                n = cs[(a * 3 + b * 5 + seed) % 5]; r.im[y, x] = np.array([18, 16, 24]) if e else np.array(RAMP[n][3 + ((x + y) % 5 == 0)]) * 1.25
        r.glow(cx, (y0 + y1) // 2, 120, .34, 0)
    for i, x in enumerate((74, 146, 366, 438)): glass(x, 44, 108, 15, i)
    cx, cy = 256, 52  # 中央的聖輪花窗
    for y in range(cy - 48, cy + 49):
        for x in range(cx - 48, cx + 49):
            d = np.hypot(x - cx, y - cy); a = np.arctan2(y - cy, x - cx)
            if d > 47 or y < 0: continue
            sp = abs(np.sin(a * 4)) * d < 5.5
            if d > 42 or 25 < d < 28 or d < 5 or (sp and d > 5): r.im[y, x] = RAMP["gild"][int(np.clip(5 - (x - cx + y - cy) / 24, 2, 7))]
            else: r.im[y, x] = np.array(RAMP[["blue", "amber", "violet", "red"][int((a + np.pi) / (np.pi / 4)) % 4 if d > 28 else int((a + np.pi) / (np.pi / 4) + 1) % 2]][3 + int((x * 3 + y * 7) % 9 == 0)]) * 1.25
    r.glow(cx, cy, 200, .52, .2)
    for x in (14, 104, 186, 304, 388, 476):  # 立柱
        r.fill(x, 0, x + 22, C, "stone", lambda p, q: .86 - np.abs(p - 7) * .055 - (p % 7 == 6) * .2 - (q % 46 == 0) * .2); r.shade(x + 22, 0, x + 27, C, .6)
    r.fill(196, 112, 316, C, "stone", lambda p, q: np.where(q < 5, .95 - q * .06, .62 - ((p % 30 < 2) | (q > 26)) * .22)); r.fill(218, 112, 294, C, "canvasb", lambda p, q: .52 - (p % 13 < 2) * .16 - (q < 5) * -.2)
    r.stamp("sun", 26, 243, 116, "gild", 1)
    for x, h in ((204, 18), (212, 12), (300, 12), (308, 18), (60, 20), (452, 20)): r.candle(x, 110 if 190 < x < 320 else C - 2, h)
    r.counter("stone", "gild", .62); r.fill(196, C, 316, H, "cloth", lambda p, q: .55 - q * .008 - (np.abs(p - 60) > 55) * .25 + (np.abs(np.abs(p - 60) - 52) < 1) * .4)
    for k in range(5):  # 花窗照下來的光
        x0 = 206 + k * 24; m = (np.abs(X - (x0 + (Y - 60) * (k - 2) * .16)) < 7 + (Y - 60) * .05) & (Y > 60); r.add[m] += np.array([30, 28, 18]) * np.clip(1 - (Y[m] - 60) / 130, 0, 1)[:, None]
    return r.done()


def inn():
    r = Room(); r.fill(0, 0, W, H, "plaster", lambda p, q: .50 + (nd.gaussian_filter(R.random(p.shape), 3) - .5) * 1.4); r.planks(0, 96, W, H, "wall", 20, .60); r.beam(0, 92, W, 99)
    r.beam(0, 0, W, 13)
    for x in (0, 128, 372, W - 12): r.beam(x, 13, x + 12, 92 if x in (128, 372) else C)
    # 左：壁爐
    r.bricks(20, 26, 118, C, "cobble", 22, 11, .55); r.fill(38, 74, 100, C, "stonew", lambda p, q: .02 + 0 * p); r.fill(14, 60, 124, 68, "wood", lambda p, q: np.where(q == 0, 1, .55 - q * .05)); r.shade(20, 68, 118, 74, .5)
    for x in range(44, 96):
        h = int(24 + 10 * np.sin(x * .33) + 8 * np.sin(x * .9 + 2) - abs(x - 70) * .5 + R.integers(0, 4)); h = max(h, 5)
        for j in range(h): r.im[C - 5 - j, x] = RAMP["fire"][int(np.clip(5 - j / h * 5.4, 0, 5))]
    r.fill(42, C - 8, 98, C, "wood", lambda p, q: .35 + (q < 2) * .4 - (p % 17 < 2) * .3); r.glow(69, 116, 210, .95)
    for x, k in ((30, "amber"), (104, "blue")): r.bottle(x, 60, 11, 20, k)
    r.stamp("wait", 26, 57, 32, "gild", 2)
    # 右：酒桶架與杯子
    for i, (x, y) in enumerate(((410, 122), (452, 122), (431, 84))):
        d = np.hypot((X - x) / 21., (Y - y) / 20.); m = d < 1; v = .70 - (X - x) / 21 * .20 - (Y - y) / 20 * .22 - ((X - x + 40) % 8 == 0) * .22; r.im[m] = ramp("wood", np.clip(v, 0, 1))[m]
        m = (d > .80) & (d < .92); r.im[m] = ramp("steel", np.clip(.5 - (X - x + Y - y) / 60, 0, 1))[m]; m = (d >= .98) & (d < 1.05); r.im[m] = [26, 16, 12]; r.fill(x - 2, y + 4, x + 3, y + 12, "gild", lambda p, q: .7 - q * .06)
    r.shelf(388, 496, 56)
    for x in range(400, 490, 18): r.fill(x - 5, 42, x + 5, 56, "steel", lambda p, q: .7 - p * .05 - (q == 0) * .3); r.fill(x + 5, 45, x + 8, 52, "steel", lambda p, q: .5 - (q > 1) * (q < 5) * (p < 2) * .5)
    # 中：窗外的白天（使用者指定）與鑰匙板
    r.fill(296, 24, 362, 84, "wood", lambda p, q: np.where((p < 3) | (q < 3), .85, .45)); r.fill(301, 29, 357, 79, "blue", lambda p, q: .74 + q * .005)
    pane = (X >= 301) & (X < 357) & (Y >= 29) & (Y < 79)
    for cx, cy, a, b in ((312, 41, 9, 3.4), (319, 38, 7, 4.4), (345, 48, 9, 3.2), (339, 45, 6, 4)): r.im[pane & (((X - cx) / a) ** 2 + ((Y - cy) / b) ** 2 < 1) & (Y < cy + 3)] = [250, 252, 255]  # 雲
    hill = 68 - 5 * np.sin((X - 296) * .075) ; m = pane & (Y > hill); r.im[m] = ramp("leafd", np.clip(.95 - (Y - hill) * .035, 0, 1))[m]  # 高原的草坡
    for a in (327, ): r.fill(a, 29, a + 3, 79, "wood", lambda p, q: .6 - p * .2)
    r.fill(301, 53, 357, 56, "wood", lambda p, q: .6 - q * .2)
    r.fill(152, 30, 226, 74, "wood", lambda p, q: np.where((p < 2) | (q < 2), .8, .30 - (q % 9 == 0) * .1))
    for i in range(8):
        x, y = 162 + i % 4 * 18, 38 + i // 4 * 18; r.fill(x, y, x + 5, y + 5, "gild", lambda p, q: .8 - (p == 2) * (q == 2) * .8 - p * .06); r.fill(x + 2, y + 5, x + 3, y + 13, "gild", lambda p, q: .6); r.fill(x + 3, y + 10, x + 5, y + 11, "gild", lambda p, q: .5)
    r.glow(262, 30, 170, .55); r.glow(329, 54, 120, .55, 0); r.counter()
    for x in (330, 352): r.fill(x - 6, C - 13, x + 6, C + 4, "steel", lambda p, q: .74 - p * .05); r.fill(x + 6, C - 9, x + 10, C, "steel", lambda p, q: .5)
    r.candle(386, C + 2, 14)
    return r.done()


if __name__ == "__main__":
    o = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H0, "../game/assets/ui"); os.makedirs(o, exist_ok=True)
    for f in (inn, weapon, item, church): f().save(f"{o}/shop_{f.__name__}.png")
