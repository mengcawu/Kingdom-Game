"""地圖繪製器：把格子地形烘成一整張原創像素地圖（不使用任何外部圖磚）。

用法：python3 bake.py <輸出.png> [種子]
每格 40px（一格剛好站一人）。規則仍以格子判定，畫面邊界則由雜訊打碎，所以看不到接縫。
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree

T = 40
LIFT = 8  # 人物往上提，腳踩在格子約 3/4 高處，看起來站在格子中間
hexs = lambda s: np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in s.split()], float)
RAMP = {
    "grass": hexs("28330a 374709 48590c 5a6d10 6f8318 889a26 a0ae3a"),
    "dirt": hexs("2c1a0c 452b14 5c3b1d 734d28 8c6236 a67a48 bd9360"),
    "water": hexs("1c2c5a 2a407c 32509a 375aa2 4068ac 7f9fcb"),
    "rock": hexs("2a1c12 442f1f 5f4630 7a5d41 957654 b1926c ccb18a"),
    "pine": hexs("172009 263410 364a15 4a611b 627a26 7d9336 9aa84c"),
    "leaf": hexs("1f2a08 34440c 4b5f10 657a18 829426 a0ac3c b9bd5a"),
    "wood": hexs("23130a 40250f 5e3a1a 7b5128 98693a b48852"),
    "roof": hexs("2a1517 43201f 5f2f2a 7b4136 965745 b0735a"),
    "wall": hexs("5b5044 7d6f5b 9f8f73 bcab8a d3c4a0"),
}
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.47


def ramp(name, v, dither=0.35):
    r = RAMP[name]
    h, w = v.shape
    b = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    i = np.clip(np.round(v * (len(r) - 1) + b * dither), 0, len(r) - 1).astype(int)
    return r[i]


class Baker:
    lean = 0.0
    def __init__(self, layout, seed=3):
        self.g = layout
        self.H, self.W = len(layout), len(layout[0])
        self.h, self.w = self.H * T, self.W * T
        self.rng = np.random.RandomState(seed)
        self.y, self.x = np.mgrid[0:self.h, 0:self.w]
        self.img = np.zeros((self.h, self.w, 3))
        self.things = []

    # ---- 基礎工具 ----
    def noise(self, sx, sy=None):
        sy = sy or sx
        n = self.rng.rand(int(self.h / sy) + 4, int(self.w / sx) + 4)
        z = nd.map_coordinates(n, [self.y / sy + 1, self.x / sx + 1], order=3)
        return np.clip((z - .5) * 1.3 + .5, 0, 1)

    def cells(self, chars):
        return np.array([[c in chars for c in r] for r in self.g], float)

    def field(self, chars, soft=6.0, warp=9.0):
        m = np.pad(self.cells(chars), 1, mode="edge")
        wx = (self.n1 - .5) * warp * 2 + (self.n3 - .5) * warp
        wy = (self.n2 - .5) * warp * 2 + (self.n4 - .5) * warp
        gy = np.clip(((self.y + wy) // T).astype(int) + 1, 0, self.H + 1)
        gx = np.clip(((self.x + wx) // T).astype(int) + 1, 0, self.W + 1)
        return nd.gaussian_filter(m[gy, gx], soft)

    def stones(self, sp, ax=1.0, ay=1.0, jit=.42, seam=.16):
        """碎石：回傳 (每像素亮度, 縫隙遮罩)。左上受光。"""
        gy, gx = np.mgrid[-1:self.h * ay / sp + 2, -1:self.w * ax / sp + 2]
        p = np.stack([gx + (gy % 2) * .5, gy], -1).reshape(-1, 2)
        p = (p + self.rng.uniform(-jit, jit, p.shape)) * sp
        q = np.stack([self.x * ax, self.y * ay], -1)
        d, i = cKDTree(p).query(q.reshape(-1, 2), k=2)
        d = d.reshape(self.h, self.w, 2)
        i = i[:, 0].reshape(self.h, self.w)
        off = (q - p[i]) / sp
        tone = self.rng.rand(len(p))[i]
        v = .52 - off[..., 0] * .38 - off[..., 1] * .62 + (tone - .5) * .28
        return v, (d[..., 1] - d[..., 0]) < sp * seam

    def relief(self):
        """岩土：每塊碎石各自左上受光、右下陷入暗縫，兩種大小混雜。"""
        big_, g1 = self.stones(10.5, 1, 1.2, .42, .15)
        sml, g2 = self.stones(6, 1, 1.15, .45, .17)
        pick = self.noise(8) > .54
        v = np.where(pick, sml * .92, big_)
        gap = np.where(pick, g2, g1)
        v = np.where(gap, v * .35 + .10, v)
        v = nd.gaussian_filter(v, .45)
        return np.clip(.45 + (v - v.mean()) * .78 + (self.px0 - .5) * .07 + (self.noise(40) - .5) * .10, 0, 1)

    # ---- 地形 ----
    def terrain(self):
        self.n1, self.n2, self.n3, self.n4 = self.noise(26), self.noise(26), self.noise(7), self.noise(7)
        px = self.px0 = self.rng.rand(self.h, self.w)
        big, mid = self.noise(70), self.noise(18)
        # 草：均勻細顆粒，大塊明暗很淡
        fine = nd.gaussian_filter(self.rng.rand(self.h, self.w), .66)
        fine = (fine - fine.mean()) / fine.std()
        gv = .46 + fine * .112 + (big - .5) * .16 + (mid - .5) * .10
        shade = self.noise(90) + (self.n1 - .5) * .35 + (self.n3 - .5) * .12
        gv = gv - np.clip((shade - .60) * 5, 0, 1) * .10  # 成片的暗草
        img = ramp("grass", gv, .15)
        # 土路：整片粗糙岩土，用高度圖打光（左上受光）
        dirt = self.field("=B", 4, 11)
        fr = (dirt + (px - .5) * .42 + (self.n3 - .5) * .30) > .5
        dv = self.relief()
        inner = nd.distance_transform_edt(fr)
        dv = dv - np.clip(1 - inner / 4, 0, 1) * .10
        img[fr] = ramp("dirt", dv, .2)[fr]
        spill = fr & (inner < 7) & (px > .62 + inner * .05)  # 草屑灑進路面
        img[spill] = ramp("grass", gv - .08, .15)[spill]
        # 水：近乎平塗，只留零星波紋
        wf = self.field("~B", 7, 11)
        wm = wf + (self.n4 - .5) * .10 > .5
        dist = nd.distance_transform_edt(wm)
        bank = np.zeros((self.h, self.w))
        for k in range(1, 12):  # 上岸的土坡（高度感）
            q = np.zeros_like(wm); q[k:] = ~wm[:-k]
            bank = np.where((bank == 0) & q & wm, k, bank)
        rip = self.noise(15, 3)
        wv = np.full((self.h, self.w), .53) + np.where((rip > .86), .12, 0) - np.where(rip < .10, .08, 0)
        wv = np.where(dist < 3, .30, wv)
        img[wm] = ramp("water", wv, .1)[wm]
        bm = (bank > 0) & (bank <= 8 + (self.n3 - .5) * 6)
        img[bm] = ramp("dirt", dv - .02 - bank * .035, .2)[bm]
        rim = nd.binary_dilation(wm, iterations=5) & ~wm & ((px - .5) * .5 + nd.gaussian_filter(wm.astype(float), 3) > .22)
        img[rim] = ramp("dirt", dv - .05, .2)[rim]
        self.img, self.wm, self.dirtm, self.px = img, wm, fr & ~wm, px
        self.grassm = ~(fr | wm)
        self.tufts()
        self.cliffs()

    def tufts(self):
        r = RAMP["grass"]
        free = nd.binary_erosion(self.grassm, iterations=5)
        for _ in range(int(self.w * self.h / 2600)):
            x, y = self.rng.randint(4, self.w - 5), self.rng.randint(6, self.h - 4)
            if not free[y, x]:
                continue
            k = self.rng.rand()
            if k < .80:
                for dx, hh, c in ((-2, 2, 4), (-1, 4, 5), (0, 3, 3), (1, 5, 4), (2, 3, 5)):
                    self.img[y - hh:y, x + dx] = r[c]
                self.img[y, x - 2:x + 4] = r[0]
            elif k < .90:
                c = hexs("d8d2a4 d0a838 b8b070")[self.rng.randint(3)]
                for dx, dy in ((0, 0), (4, 2), (-3, 3), (2, -3)):
                    self.img[y + dy, x + dx:x + dx + 2] = c
                    self.img[y + dy + 1, x + dx:x + dx + 2] = r[1]
            else:
                self.pebble(x, y, self.rng.randint(2, 5))

    def pebble(self, x, y, s):
        yy, xx = self.y - y, self.x - x
        e = (xx / (s * 1.35)) ** 2 + (yy / s) ** 2
        sh = ((xx - 1) / (s * 1.45)) ** 2 + ((yy - 1.5) / s) ** 2 < 1
        self.img[sh] *= .6
        m = e < 1
        self.img[m] = ramp("rock", .55 - xx / s * .16 - yy / s * .30 + (self.px - .5) * .15)[m]

    def cliffs(self):
        c = self.cells("R")
        if not c.any():
            return
        lab, n = nd.label(c)
        st, gap = self.stones(25, 1.25, .80, .48, .055)
        st2, gap2 = self.stones(9, .75, 1.5, .46, .10)
        for k in range(1, n + 1):
            m = np.kron(lab == k, np.ones((T, T))) > 0
            wob = ((self.n1 - .5) * 16 + (self.n3 - .5) * 7).astype(int)
            yy = np.clip(self.y + wob, 0, self.h - 1)
            xx = np.clip(self.x + ((self.n2 - .5) * 14).astype(int), 0, self.w - 1)
            m = m[yy, xx]
            top = np.where(m.any(0), m.argmax(0), 0)
            d = self.y - top[None, :]
            tall = np.maximum(m.sum(0), 1)[None, :]
            rel = np.clip(d / tall, 0, 1)
            # 影子落在崖腳
            s = np.zeros_like(m); s[9:, 3:] = m[:-9, :-3]
            s = s & ~m
            self.img[s] *= .58
            v = st * .62 + st2 * .34 + .06 - rel * .26 + (self.px - .5) * .08
            v = np.where(gap2, v - .13, v)
            v = np.where(gap, .10, v)
            v = np.where(d < 5, v + .30, v)
            self.img[m] = ramp("rock", v)[m]
            # 垂下的草
            hang = 3 + (self.n3[0] * 6 + self.rng.rand(self.w) * 6)
            g = m & (d < hang[None, :])
            self.img[g] = ramp("grass", .62 - d / 14 + (self.px - .5) * .4)[g]
            e = m & (d >= hang[None, :]) & (d < hang[None, :] + 2)
            self.img[e] = RAMP["rock"][0]
            foot = m & (rel > .90) & (self.noise(8, 4) > .60)
            self.img[foot] = ramp("grass", .30 + (self.px - .5) * .5)[foot]

    # ---- 立體物件（依底部 y 排序後疊上） ----
    def shadow(self, cx, by, rx, ry, k=.55):
        m = ((self.x - cx) / rx) ** 2 + ((self.y - by) / ry) ** 2 < 1
        self.img[m] *= k

    def leaf_tree(self, cx, by, s=1.0):
        self.shadow(cx + 7 * s, by - 1, 21 * s, 8 * s)
        before = self.img.copy()
        R = RAMP["wood"]
        for i, yy in enumerate(range(int(by - 16 * s), by + 1)):
            wv = int(3 * s) + (2 if yy > by - 3 else 0)
            for xx in range(cx - wv, cx + wv + 1):
                self.put(xx, yy, R[int(np.clip(3 - (xx - cx + wv) / (2 * wv + 1) * 3, 0, 4))])
        blobs = [(0, -32, 14), (-12, -25, 11), (12, -25, 11), (-7, -19, 11), (8, -18, 11), (0, -24, 13)]
        val = np.full((self.h, self.w), -9.0)
        for bx, y0, r in sorted(blobs, key=lambda b: b[1]):
            r *= s; bx = cx + bx * s + self.rng.uniform(-2, 2); y0 = by + y0 * s + self.rng.uniform(-1.5, 1.5)
            dx, dy = (self.x - bx) / r, (self.y - y0) / r
            e = dx ** 2 + dy ** 2 + (self.n3 - .5) * .35 + (self.px - .5) * .22
            m = e < 1
            v = .50 - dx * .22 - dy * .42
            v = np.where(e > .80, v - .16, v)
            val[m] = v[m]
        m = val > -5
        lv = nd.uniform_filter(self.rng.rand(self.h, self.w), (2, 2))
        self.img[m] = ramp("leaf", val + (lv - .5) * .55)[m]
        self.ink(before)

    def pine(self, cx, by, s=1.0, pal="pine", wide=1.42):
        """胖針葉樹：外形由三段裙擺組成，表面柔和打光加斜向枝條。"""
        self.shadow(cx + 6 * s, by - 1, 14 * s, 6 * s, .62)
        before = self.img.copy()
        for yy in range(int(by - 6 * s), by + 1):
            for xx in range(cx - 3, cx + 4):
                self.put(xx, yy, RAMP["wood"][int(np.clip(4 - (xx - cx + 3) * .6, 0, 5))])
        hh, half = 46 * s, 17.5 * s * wide
        u = (self.y - (by - 4 * s - hh)) / hh
        dx = self.x - cx - self.lean * np.maximum(by - 8 * s - self.y, 0)  # lean：被風吹斜的樹
        prof = np.zeros_like(u)
        for a0, a1, w0, w1 in ((0, .42, .06, .62), (.24, .72, .30, .84), (.50, 1.0, .52, 1.0)):
            k = (u - a0) / (a1 - a0)
            prof = np.where((k >= 0) & (k <= 1), np.maximum(prof, w0 + (w1 - w0) * np.clip(k, 0, 1) ** .8), prof)
        prof = prof * half + (self.n4 - .5) * 3.5
        base = 1 + .05 * np.sin(self.x * .9) - (dx / half) ** 2 * .10
        m = (u > 0) & (u < base) & (np.abs(dx) < prof)
        t = dx / np.maximum(prof, 1)
        step = np.where(u < .42, u / .42, np.where(u < .72, (u - .30) / .42, (u - .55) / .45))
        bough = np.sin((self.y + np.abs(dx) * -.55) * 1.15 / s + self.n3 * 5) * .07
        v = .74 - t * .32 - step * .20 + bough + (self.px - .5) * .16 + self.rng.uniform(-.06, .06)
        v = np.where(u > base - .05, v - .16, v)
        self.img[m] = ramp(pal, v, .2)[m] + self.rng.rand() * .3  # 微小差值：和後面那棵同色的像素也算這棵的，描邊才不會破洞
        self.ink(before)

    def grove(self, cx, by, pal="pine"):
        """森林格：一前一後兩棵，看得出一棵一棵的樹。"""
        q = self.rng.choice([-1, 1])  # 兩棵都收在自己那一格內，不蓋到後排的人
        self.pine(cx - 9 * q + self.rng.randint(-1, 2), by - 6, self.rng.uniform(.68, .72), pal)
        self.pine(cx + 8 * q + self.rng.randint(-1, 2), by, self.rng.uniform(.76, .81), pal)

    INK = np.array([30, 19, 14.0])

    def ink(self, before, mask_shadow=None):
        """把這次新畫的物件外緣描上與人物相同的 1px 深框。"""
        m = np.abs(self.img - before).sum(-1) > 0
        if mask_shadow is not None:
            m &= ~mask_shadow
        m = nd.binary_opening(m, np.ones((2, 2)))
        e = nd.binary_dilation(m) & ~m
        self.img[e] = self.INK

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img[int(y), int(x)] = c

    def rect(self, x0, y0, x1, y1, name, fn):
        if y1 <= max(y0, 0) or x1 <= max(x0, 0):
            return
        ys, xs = slice(max(y0, 0), min(y1, self.h)), slice(max(x0, 0), min(x1, self.w))
        v = fn(self.x[ys, xs] - x0, self.y[ys, xs] - y0)
        self.img[ys, xs] = ramp(name, v.astype(float) + (self.px[ys, xs] - .5) * .10, .2)

    def house(self, cx0, cy0, wt=4):
        """左上角格子 (cx0, cy0)，寬 wt 格、高 3 格：上 2 格屋頂、下 1 格牆。"""
        x0, W = cx0 * T, wt * T
        WH = 54  # 牆高；門 47px，略高於 39px 的人物
        wall = (cy0 + 3) * T - 2 - WH
        y0 = wall - 62
        self.img[y0 + 44:wall + WH + 4, x0 + W - 4:x0 + W + 10] *= .6
        self.img[wall + WH:wall + WH + 7, x0 + 6:x0 + W + 6] *= .55
        before = self.img.copy()
        self.rect(x0 + 5, wall, x0 + W - 5, wall + WH, "wall",
                  lambda x, y: .82 - np.clip(1 - y / 9, 0, 1) * .75 + (self.noise(6)[:y.shape[0], :y.shape[1]] - .5) * .25)
        beam = lambda x, y: .55 - y * .0 - (x % 5) * .06
        for bx in (5, W // 3 - 2, 2 * W // 3 - 2, W - 10):
            self.rect(x0 + bx, wall, x0 + bx + 5, wall + WH, "wood", beam)
        self.rect(x0 + 5, wall + 13, x0 + W // 3, wall + 16, "wood", lambda x, y: .5 - y * .12)
        self.rect(x0 + 2 * W // 3, wall + 13, x0 + W - 5, wall + 16, "wood", lambda x, y: .5 - y * .12)
        self.rect(x0 + 5, wall + WH - 5, x0 + W - 5, wall + WH + 1, "rock", lambda x, y: .62 - y * .08 - ((x + y // 3 * 4) % 9 == 0) * .4)
        dx = x0 + W // 2
        self.rect(dx - 14, wall + 8, dx + 14, wall + WH + 1, "wood", lambda x, y: np.where((x < 2) | (x > 25) | (y < 2), .15, .48 - (x % 5 == 1) * .22))
        self.rect(dx + 8, wall + 32, dx + 10, wall + 34, 'wall', lambda x, y: .6 - y * .3)
        for wx in (x0 + W // 6 + 1, x0 + 5 * W // 6 - 1):
            self.rect(wx - 11, wall + 19, wx + 11, wall + 39, "wood", lambda x, y: .22 + 0 * x)
            self.rect(wx - 9, wall + 21, wx + 9, wall + 37, "water", lambda x, y: np.where((x == 8) | (x == 9) | (y == 7) | (y == 8), .1, .72 - y * .05 - x * .02))
        # 屋頂：上窄下寬，瓦片交錯
        for y in range(66):
            ins = int(max(0, 9 - y * .22))
            a, b = x0 - 3 + ins, x0 + W + 3 - ins
            row, r = y // 6, y % 6
            for x in range(a, b):
                q = (x + (row % 2) * 4 - x0) % 8
                n = ((x - x0 + (row % 2) * 4) // 8 * 37 + row * 91) % 17 / 17
                v = .66 - y * .0042 - r * .045 + (n - .5) * .28
                if r == 5: v = .10
                elif q == 0: v -= .24
                elif r == 0: v += .12
                if y < 4: v = .88 - y * .12
                if x - a < 2 or b - x < 3: v = .12 if b - x < 3 else .75
                self.put(x, y0 + y, RAMP["roof"][int(np.clip(round(v * 5), 0, 5))])
        self.rect(x0 + W - 34, y0 - 9, x0 + W - 20, y0 + 16, "rock", lambda x, y: np.where(y < 4, .85, .60 - x * .025 - ((y % 5 == 4) | ((x + y // 5 * 4) % 8 == 0)) * .3))
        self.rect(x0 + W - 31, y0 - 8, x0 + W - 23, y0 - 6, "rock", lambda x, y: 0 * x)
        self.ink(before)

    def stone_bridge(self, cx0, cx1, cy0, cy1):
        """東西向石橋：cx0..cx1、cy0..cy1（含）。"""
        x0, x1, y0, y1 = cx0 * T - 8, (cx1 + 1) * T + 14, cy0 * T, (cy1 + 1) * T
        L = x1 - x0
        cam = lambda x: np.round(-5 * np.sin(np.pi * np.clip((x - x0) / L, 0, 1))).astype(int)  # 微拱
        st, gap = self.stones(11, .8, 1.1, .25)
        for x in range(x0, x1):
            c = int(cam(np.array(x)))
            t, b = y0 + c, y1 + c
            for y in range(b, b + 19):  # 橋側與拱洞
                u = (x - x0) / L * 2 % 1
                arch = (y - b) > 17 - 13 * np.sqrt(max(0, 1 - ((u - .5) / .36) ** 2))
                if abs(u - .5) < .36 and arch:
                    self.put(x, y, RAMP["water"][0]); continue
                if not self.wm[min(y, self.h - 1), min(max(x, 0), self.w - 1)]: continue
                q = ((y - b) // 5 * 5 + x) % 11 == 0 or (y - b) % 5 == 4
                self.put(x, y, RAMP["rock"][1 if q else 3 if (y - b) < 5 else 2])
            for y in range(t, b):
                v = .66 + (st[y, x] - .5) * .42 + (self.px[y, x] - .5) * .06
                if gap[y, x]: v = .30
                if y - t < 11: v -= .16 * (1 - (y - t) / 11)
                self.put(x, y, RAMP["dirt"][int(np.clip(round(v * 5), 0, 5))] * .55 + RAMP["rock"][int(np.clip(round(v * 6), 0, 6))] * .45)
            for base in (t - 7, b - 1):  # 欄牆
                post = (x - x0) % 30 < 7 or x1 - x < 7
                for k in range(-3 if post else 0, 10):
                    q = (x - x0 + (k // 5) * 6) % 12 == 0
                    v = 6 if k <= (-2 if post else 1) else (1 if k == 9 else 3 if q else 4)
                    if post and (x - x0) % 30 == 6: v = 2
                    self.put(x, base + k, RAMP["rock"][v])
        for y in range(y1 + 14, y1 + 26):
            for x in range(x0 + 8, x1 - 2):
                if y < self.h and self.wm[y, x]: self.img[y, x] *= .70

    def fence(self, cx0, cx1, cy):
        for x in range(cx0 * T, (cx1 + 1) * T):
            y = cy * T + 25
            for k, c in ((-9, 4), (-8, 3), (-7, 1), (-3, 4), (-2, 3), (-1, 1)):
                self.put(x, y + k, RAMP["wood"][c])
            if (x - cx0 * T) % 16 < 4:
                q = (x - cx0 * T) % 16
                for k in range(-13, 4):
                    self.put(x, y + k, RAMP["wood"][5 if k < -11 else (4, 3, 3, 1)[q]])
                self.img[min(y + 4, self.h - 1), x:x + 5] *= .6

    def crops(self, cx0, cy0, cx1, cy1):
        m = (self.x > cx0 * T + 3) & (self.x < (cx1 + 1) * T - 3) & (self.y > cy0 * T + 4) & (self.y < (cy1 + 1) * T - 3)
        m &= (self.n3 - .5) * 0 == 0
        r = (self.y - cy0 * T) % 11
        self.img[m] = ramp("dirt", .34 - r * .02 + (self.px - .5) * .25)[m]
        lf = m & (r < 6) & (self.noise(6, 4) + (self.px - .5) * .5 > .40)
        self.img[lf] = ramp("leaf", .85 - r * .12 + (self.px - .5) * .35)[lf]

    def place_unit(self, sprite, cx, cy):
        """把小人物踩進場景：方向一致的落影、腳邊壓暗、草地會蓋住鞋底。"""
        a = np.array(sprite.convert("RGBA")).astype(float)
        px, py = int(round(cx * T)), int(round(cy * T))  # 可傳小數格，表示走到一半
        x0, y0, fx, fy = px, py - 1 - LIFT, px + T // 2, py + T - 3 - LIFT
        d = ((self.x - fx - 4) / 15) ** 2 + ((self.y - fy + 1) / 5.5) ** 2 + (self.n3 - .5) * .25
        self.img[d < 1] *= .60
        d = ((self.x - fx) / 10) ** 2 + ((self.y - fy) / 3) ** 2
        self.img[d < 1] *= .72
        for j in range(T):
            for i in range(T):
                X, Y = x0 + i, y0 + j
                if a[j, i, 3] and 0 <= X < self.w and 0 <= Y < self.h:
                    self.img[Y, X] = a[j, i, :3]
        if self.grassm[min(fy, self.h - 1), fx]:  # 草葉長短不一，蓋過鞋底 1～3px
            for X in range(fx - 13, fx + 14):
                k = (0, 1, 2, 2, 3)[(X * 7919 + py * 104729) % 5]  # 依位置固定，動畫時草不會跳
                for q in range(k):
                    Y = y0 + T - 2 - q
                    if 0 <= X < self.w and Y < self.h:
                        self.img[Y, X] = RAMP["grass"][min(2 + q, 4)]

    def image(self):
        v = np.clip(self.img, 0, 255).astype("uint8") >> 2  # 模擬 VGA 每色 6 位元
        return Image.fromarray((v << 2) | (v >> 4))


# 示範地圖（原創布局）：. 草  = 土路  ~ 水  R 崖面  B 橋  f 闊葉樹  p 針葉樹  P 森林格
DEMO = ["PPp.............~~~~..PP",
        "Pp.....f........~~~~..pP",
        "RRRRR............~~~~..p",
        "RRRRR...........~~~~....",
        "RRRRRRRR....f...~~~~....",
        "...RRRRR.==....~~~~...f.",
        "........===.===BBBB=====",
        "=======.=======BBBB=====",
        "============...~~~~.....",
        "P.....====......~~~~..p.",
        "Pf....===......~~~~~.PP.",
        "PP.....==......~~~~...PP",
        "PPp....===.f..~~~~~..PPP"]


def demo(seed=3):
    b = Baker(DEMO, seed)
    b.terrain()
    b.stone_bridge(15, 18, 6, 7)
    b.crops(11, 9, 13, 10)
    b.fence(11, 13, 11)
    obj = [(4 * T, "house")]
    obj += [((y + 1) * T - 3, c, x) for y, r in enumerate(DEMO) for x, c in enumerate(r) if c in "fpP"]
    for o in sorted(obj, key=lambda o: o[0]):
        if o[1] == "house":
            b.house(8, 1, 4)
        else:
            j = b.rng.randint(-5, 6)
            s = b.rng.uniform(1.10, 1.36)
            cx = o[2] * T + T // 2
            if o[1] == "P":
                b.grove(cx, o[0])
            else:
                (b.leaf_tree if o[1] == "f" else b.pine)(cx + j, o[0] + b.rng.randint(-3, 3), s)
    return b


if __name__ == "__main__":
    demo(int(sys.argv[2]) if len(sys.argv) > 2 else 3).image().save(sys.argv[1])
