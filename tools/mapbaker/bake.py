"""地圖繪製器：把格子地形烘成一整張原創像素地圖（不使用任何外部圖磚）。

用法：python3 bake.py <輸出.png> [種子]
每格 32px。規則仍以格子判定，畫面邊界則由雜訊打碎，所以看不到接縫。
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree

T = 32
hexs = lambda s: np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in s.split()], float)
RAMP = {
    "grass": hexs("29351b 35451f 425524 50652a 5f7632 72883d"),
    "dirt": hexs("33261d 49372a 604a37 775e45 8d7355 a48a68"),
    "water": hexs("182c49 1f3a5e 274872 305786 41699a 6d93b4"),
    "rock": hexs("261f1e 3d3430 574a42 736256 8f7c69 ab987f c4b496"),
    "pine": hexs("101c19 192c22 25402b 355636 4a6d40 66874c"),
    "leaf": hexs("1a2415 2a3a1a 3f5321 576d2a 738737 929f4c"),
    "wood": hexs("21160f 38251a 523727 6d4c34 896446 a5805c"),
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

    # ---- 地形 ----
    def terrain(self):
        self.n1, self.n2, self.n3, self.n4 = self.noise(26), self.noise(26), self.noise(7), self.noise(7)
        px = self.rng.rand(self.h, self.w)
        big, mid = self.noise(70), self.noise(18)
        # 草：直向短草紋 + 大塊明暗
        blade = nd.uniform_filter1d(px, 3, axis=0)
        fine = nd.uniform_filter(self.rng.rand(self.h, self.w), (2, 1))
        gv = .40 + (big - .5) * .34 + (mid - .5) * .22 + (blade - .5) * .62 + (fine - .5) * .25
        img = ramp("grass", gv)
        # 泥土路：沙土底，碎石成片出現
        dirt = self.field("=B", 5)
        fr = (dirt + (px - .5) * .30 + (self.n3 - .5) * .22) > .5
        st, gap = self.stones(7.5, 1, 1.35)
        sand = .47 + (mid - .5) * .30 + (px - .5) * .20
        dv = np.where(self.noise(30) + (self.n4 - .5) * .5 > .50, np.where(gap, .16, st * .95), sand)
        inner = nd.distance_transform_edt(fr)
        dv = dv - np.clip(1 - inner / 5, 0, 1) * .22
        img[fr] = ramp("dirt", dv)[fr]
        # 水
        wf = self.field("~B", 7, 11)
        wm = wf + (self.n4 - .5) * .10 > .5
        dist = nd.distance_transform_edt(wm)
        up = np.zeros_like(wm); bank = np.zeros((self.h, self.w))
        for k in range(1, 9):  # 上岸的土坡（高度感）
            s = np.zeros_like(wm); s[k:] = ~wm[:-k]
            bank = np.where((bank == 0) & s & wm, k, bank)
        wv = .56 - np.clip(dist / 40, 0, 1) * .34 + (big - .5) * .15 + (self.noise(16, 5) - .5) * .20
        rip = self.noise(13, 2.6)
        wv = np.where(rip > .80, wv + .20, wv)
        wv = np.where(rip < .16, wv - .12, wv)
        foam = wm & (dist > 1) & (dist < 3.4) & (self.noise(9, 4) > .52)
        wv = np.where(foam, .92, wv)
        img[wm] = ramp("water", wv, .5)[wm]
        bm = (bank > 0) & (bank <= 6 + (self.n3 - .5) * 5)
        img[bm] = ramp("dirt", np.where(gap, .05, .52 - bank * .075 + (st - .5) * .4))[bm]
        rim = nd.binary_dilation(wm, iterations=2) & ~wm
        img[rim] *= .72
        self.img, self.wm, self.dirtm, self.px = img, wm, fr & ~wm, px
        self.grassm = ~(fr | wm)
        self.tufts()
        self.cliffs()

    def tufts(self):
        r = RAMP["grass"]
        free = nd.binary_erosion(self.grassm, iterations=5)
        for _ in range(int(self.w * self.h / 520)):
            x, y = self.rng.randint(4, self.w - 5), self.rng.randint(6, self.h - 4)
            if not free[y, x]:
                continue
            k = self.rng.rand()
            if k < .80:
                for dx, hh, c in ((-2, 2, 4), (-1, 4, 5), (0, 3, 3), (1, 5, 4), (2, 3, 5)):
                    self.img[y - hh:y, x + dx] = r[c]
                self.img[y, x - 2:x + 4] = r[0]
            elif k < .90:
                c = hexs("d8d2b4 c9a24e 9a8fb4")[self.rng.randint(3)]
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
            foot = m & (rel > .90) & (self.noise(8, 4) > .55)
            self.img[foot] = ramp("grass", .30 + (self.px - .5) * .5)[foot]

    # ---- 立體物件（依底部 y 排序後疊上） ----
    def shadow(self, cx, by, rx, ry, k=.55):
        m = ((self.x - cx) / rx) ** 2 + ((self.y - by) / ry) ** 2 < 1
        self.img[m] *= k

    def leaf_tree(self, cx, by, s=1.0):
        self.shadow(cx + 7 * s, by - 1, 21 * s, 8 * s)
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
        self.img[m] = ramp("leaf", val + (lv - .5) * .85)[m]
        edge = m & ~nd.binary_erosion(m) & (self.y > by - 26 * s)
        self.img[edge] = RAMP["leaf"][0]

    def pine(self, cx, by, s=1.0):
        self.shadow(cx + 6 * s, by - 1, 15 * s, 6 * s)
        for yy in range(int(by - 7 * s), by + 1):
            for xx in range(cx - 2, cx + 3):
                self.put(xx, yy, RAMP["wood"][3 - (xx - cx + 2) * 2 // 3])
        top = by - 50 * s
        tiers = 6
        for t in range(tiers - 1, -1, -1):
            y0 = top + t * 7.2 * s
            hh = 12.5 * s
            half = (4.5 + t * 2.35) * s
            u = (self.y - y0) / hh
            dx = (self.x - cx) / np.maximum(half * np.clip(u, .02, 1), .6)
            low = 1 + .22 * np.sin(self.x * 1.55 / s + t * 2.1) + (self.px - .5) * .22 - np.abs(self.x - cx) / half * .10
            m = (u > 0) & (u < low) & (np.abs(dx) < 1 + (self.n4 - .5) * .3)
            v = .66 - u * .40 - dx * .20 + (self.px - .5) * .30
            self.img[m] = ramp("pine", v)[m]
            rim = m & (u > low - .13)
            self.img[rim] = RAMP["pine"][0]

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img[int(y), int(x)] = c

    def rect(self, x0, y0, x1, y1, name, fn):
        ys, xs = slice(max(y0, 0), min(y1, self.h)), slice(max(x0, 0), min(x1, self.w))
        v = fn(self.x[ys, xs] - x0, self.y[ys, xs] - y0)
        self.img[ys, xs] = ramp(name, v.astype(float) + (self.px[ys, xs] - .5) * .10, .2)

    def house(self, cx0, cy0, wt=4):
        """左上角格子 (cx0, cy0)，寬 wt 格、高 3 格：上 2 格屋頂、下 1 格牆。"""
        x0, y0, W = cx0 * T, cy0 * T + 4, wt * T
        wall = y0 + 58
        self.img[y0 + 44:wall + 38, x0 + W - 4:x0 + W + 9] *= .6
        self.img[wall + 34:wall + 40, x0 + 6:x0 + W + 6] *= .55
        self.rect(x0 + 5, wall, x0 + W - 5, wall + 34, "wall",
                  lambda x, y: .82 - np.clip(1 - y / 9, 0, 1) * .75 + (self.noise(6)[:y.shape[0], :y.shape[1]] - .5) * .25)
        beam = lambda x, y: .55 - y * .0 - (x % 5) * .06
        for bx in (5, W // 3 - 2, 2 * W // 3 - 2, W - 10):
            self.rect(x0 + bx, wall, x0 + bx + 5, wall + 34, "wood", beam)
        self.rect(x0 + 5, wall + 13, x0 + W // 3, wall + 16, "wood", lambda x, y: .5 - y * .12)
        self.rect(x0 + 2 * W // 3, wall + 13, x0 + W - 5, wall + 16, "wood", lambda x, y: .5 - y * .12)
        self.rect(x0 + 5, wall + 30, x0 + W - 5, wall + 35, "rock", lambda x, y: .62 - y * .08 - ((x + y // 3 * 4) % 9 == 0) * .4)
        dx = x0 + W // 2
        self.rect(dx - 9, wall + 9, dx + 9, wall + 35, "wood", lambda x, y: np.where((x < 2) | (x > 15) | (y < 2), .15, .48 - (x % 4 == 0) * .22))
        self.put(dx + 4, wall + 23, (201, 162, 78)); self.put(dx + 4, wall + 24, (140, 105, 50))
        for wx in (x0 + W // 6 + 1, x0 + 5 * W // 6 - 1):
            self.rect(wx - 8, wall + 17, wx + 8, wall + 29, "wood", lambda x, y: .22 + 0 * x)
            self.rect(wx - 6, wall + 19, wx + 6, wall + 27, "water", lambda x, y: np.where((x == 5) | (x == 6) | (y == 4), .1, .72 - y * .05 - x * .02))
        # 屋頂：上窄下寬，瓦片交錯
        for y in range(62):
            ins = int(max(0, 9 - y * .22))
            a, b = x0 - 3 + ins, x0 + W + 3 - ins
            row, r = y // 6, y % 6
            for x in range(a, b):
                q = (x + (row % 2) * 4 - x0) % 8
                n = ((x - x0 + (row % 2) * 4) // 8 * 37 + row * 91) % 17 / 17
                v = .66 - y * .0045 - r * .045 + (n - .5) * .28
                if r == 5: v = .10
                elif q == 0: v -= .24
                elif r == 0: v += .12
                if y < 4: v = .88 - y * .12
                if x - a < 2 or b - x < 3: v = .12 if b - x < 3 else .75
                self.put(x, y0 + y, RAMP["roof"][int(np.clip(round(v * 5), 0, 5))])
        self.rect(x0 + W - 34, y0 - 9, x0 + W - 20, y0 + 16, "rock", lambda x, y: np.where(y < 4, .85, .60 - x * .025 - ((y % 5 == 4) | ((x + y // 5 * 4) % 8 == 0)) * .3))
        self.rect(x0 + W - 31, y0 - 8, x0 + W - 23, y0 - 6, "rock", lambda x, y: 0 * x)

    def stone_bridge(self, cx0, cx1, cy0, cy1):
        """東西向石橋：cx0..cx1、cy0..cy1（含）。"""
        x0, x1, y0, y1 = cx0 * T - 6, (cx1 + 1) * T + 6, cy0 * T, (cy1 + 1) * T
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
            for base in (t - 5, b - 7):  # 欄牆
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
            y = cy * T + 20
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

    def image(self):
        return Image.fromarray(np.clip(self.img, 0, 255).astype("uint8"))


# 示範地圖（原創布局）：. 草  = 土路  ~ 水  R 崖面  B 橋  f 闊葉樹  p 針葉樹
DEMO = ["pp..............~~~~..p.",
        "p..p...f........~~~~...p",
        "RRRRR............~~~~..p",
        "RRRRR...........~~~~....",
        "RRRRRRRR....f...~~~~....",
        "...RRRRR.=.....~~~~...f.",
        ".........=.====BBBB=====",
        "=======..======BBBB=====",
        "=======.====...~~~~.....",
        "f.....====......~~~~..p.",
        "..f....==......~~~~~.p..",
        "f......==......~~~~...pp",
        "..p....==..f..~~~~~..p.."]


def demo(seed=3):
    b = Baker(DEMO, seed)
    b.terrain()
    b.stone_bridge(15, 18, 6, 7)
    b.crops(11, 9, 13, 10)
    b.fence(11, 13, 11)
    obj = [((5 + 0) * T, "house")]
    obj += [((y + 1) * T - 3, c, x) for y, r in enumerate(DEMO) for x, c in enumerate(r) if c in "fp"]
    for o in sorted(obj, key=lambda o: o[0]):
        if o[1] == "house":
            b.house(8, 1, 4)
        else:
            j = b.rng.randint(-5, 6)
            s = b.rng.uniform(.88, 1.12)
            (b.leaf_tree if o[1] == "f" else b.pine)(o[2] * T + 16 + j, o[0] + b.rng.randint(-3, 3), s)
    return b


if __name__ == "__main__":
    demo(int(sys.argv[2]) if len(sys.argv) > 2 else 3).image().save(sys.argv[1])
