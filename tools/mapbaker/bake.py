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


def kin(a, b, t):
    """把 a 色階往 b 的同一亮度靠 t：不同材質像在同一片光底下。"""
    A, B = RAMP[a], RAMP[b]; L = A @ [.3, .59, .11]; M = B @ [.3, .59, .11]
    q = np.stack([np.interp(L, M, B[:, i]) for i in range(3)], 1)
    RAMP[a] = A * (1 - t) + q * t


kin("pine", "grass", .30); kin("leaf", "grass", .25)
SH = lambda k: np.array([k * .90, k * .97, min(k * 1.20, 1)])  # 影子：變暗的同時偏冷，不是單純灰掉


def fine(name):
    """色階加密一倍：在相鄰兩色中間補一色，光影轉折更細，仍是一階一階的像素色。"""
    r = RAMP[name]; o = np.empty((len(r) * 2 - 1, 3)); o[::2] = r; o[1::2] = (r[1:] + r[:-1]) / 2
    return o


def ramp(name, v, dither=0.35):
    r = fine(name)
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
        self.lights = []  # 會發光的東西：[x, y, 半徑, 種類]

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
        v = .52 - off[..., 0] * .30 - off[..., 1] * .50 + (tone - .5) * .26
        w = d[..., 1] - d[..., 0]; r = np.hypot(off[..., 0], off[..., 1]) + 1e-6
        face = -(off[..., 0] * .55 + off[..., 1] * .83) / r  # 1＝朝左上的邊
        rim = np.clip(1 - np.abs(w - sp * (seam + .11)) / (sp * .11), 0, 1)
        v = v + rim * np.where(face > 0, face * .30, face * .20)  # 每塊石頭有倒角
        self.tone = tone
        return v, w < sp * seam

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
    def blades(self, v, amp):
        """草葉筆觸：一根一根短草由遠到近疊上去，根部暗、葉尖亮。amp 決定各處的茂密程度。"""
        n = self.w * self.h // 6
        x = self.rng.randint(0, self.w, n); y = np.sort(self.rng.randint(0, self.h + 5, n))
        L = self.rng.choice([2, 3, 3, 4, 5], n); bend = self.rng.choice([-1, 0, 0, 1], n); tone = self.rng.normal(0, .06, n)
        o = v.copy()
        for k in range(5):
            q = k < L
            yy = np.clip(y[q] - k, 0, self.h - 1); xx = np.clip(x[q] + bend[q] * (k // 2), 0, self.w - 1)
            y0 = np.clip(y[q], 0, self.h - 1)
            o[yy, xx] = v[y0, x[q]] + (tone[q] - .19 + .42 * k / (L[q] - 1)) * amp[y0, x[q]]
        return o

    def terrain(self):
        self.n1, self.n2, self.n3, self.n4 = self.noise(26), self.noise(26), self.noise(7), self.noise(7)
        px = self.px0 = self.rng.rand(self.h, self.w)
        big, mid = self.noise(70), self.noise(18)
        # 草：短草地與茂密草叢交錯，每根草都有根部暗、葉尖亮
        shade = self.noise(90) + (self.n1 - .5) * .35 + (self.n3 - .5) * .12
        dark = np.clip((shade - .60) * 5, 0, 1)
        gv = .46 + (big - .5) * .10 + (mid - .5) * .06 - np.round(dark * 3) / 3 * .10
        lush = np.clip(.80 + (self.noise(34) - .5) * .9 + dark * .1, .55, 1.0)
        gv = self.blades(gv, lush)
        self.gv = gv
        img = ramp("grass", gv, .10)
        # 土路：踩實的土面上露出石塊，用高度圖打光（左上受光）
        dirt = self.field("=B", 4, 11)
        cl = nd.gaussian_filter(self.rng.rand(self.h, self.w), 1.1); cl = (cl - cl.mean()) / cl.std()
        fr = (dirt + cl * .13 + (self.n3 - .5) * .34 + (self.noise(14) - .5) * .25) > .5  # 交界是一小撮一小撮的草與土互相交錯
        dv = self.relief()
        inner = nd.distance_transform_edt(fr)
        worn = np.clip((self.noise(24) - .50) * 6, 0, 1) * np.clip(inner / 10, 0, 1)  # 路中央踩平的地方
        grit = .47 + (nd.gaussian_filter(self.rng.rand(self.h, self.w), .7) - .5) * .42 + (self.noise(30, 9) - .5) * .16
        dv = dv * (1 - worn * .72) + grit * worn * .72
        dv = dv - np.clip(1 - inner / 4, 0, 1) * .12
        img[fr] = ramp("dirt", dv, .12)[fr]
        lip = np.zeros_like(fr)  # 草皮比路面高：路的上緣壓一道暗影，草葉垂進來
        for k in (1, 2, 3): lip[k:] |= fr[k:] & ~fr[:-k]
        img[lip & (inner < 3)] *= SH(.86)
        up = np.zeros_like(fr); up[:-1] = fr[1:] & ~fr[:-1]
        img[up & (px > .6)] = ramp("grass", gv + .14, .1)[up & (px > .6)]
        for _ in range(self.w * self.h // 420):  # 路邊的草葉與路面的小石子
            x, y = self.rng.randint(2, self.w - 3), self.rng.randint(5, self.h - 2)
            if not fr[y, x]: continue
            if inner[y, x] < 5:
                for k in range(self.rng.randint(2, 5)): img[y - k, x] = RAMP["grass"][min(1 + k, 5)]
            elif self.rng.rand() < .22:
                img[y, x:x + 2] = RAMP["dirt"][6]; img[y + 1, x:x + 2] = RAMP["dirt"][1]
        # 水：岸邊淺、中間深，水底看得到石影，水面有一道道反光
        wf = self.field("~B", 7, 11)
        wm = wf + (self.n4 - .5) * .10 > .5
        dist = nd.distance_transform_edt(wm)
        bank = np.zeros((self.h, self.w))
        for k in range(1, 12):  # 上岸的土坡（高度感）
            q = np.zeros_like(wm); q[k:] = ~wm[:-k]
            bank = np.where((bank == 0) & q & wm, k, bank)
        deep = np.clip(dist / 46, 0, 1)
        wv = .64 - deep * .20 + (self.noise(38, 14) - .5) * .05
        bed, _ = self.stones(9, 1, 1.5, .46, .1)
        wv = wv + (bed - .5) * .16 * (1 - deep) ** 2
        rip = self.noise(17, 3.2) + (self.noise(60) - .5) * .4
        crest = (rip > .80) & (rip < .93)
        wv = np.where(crest, wv + .13, wv); wv = np.where(np.roll(crest, 1, 0) & ~crest, wv - .07, wv)
        wv = np.where(dist < 3, .26, wv)
        img[wm] = ramp("water", wv, .12)[wm]
        bm = (bank > 0) & (bank <= 8 + (self.n3 - .5) * 6)
        img[bm] = ramp("dirt", dv - .02 - bank * .035, .2)[bm]
        self.wet = wm & ~bm
        shore = nd.distance_transform_edt(self.wet)
        sw = shore + (self.noise(13, 9) - .5) * 5
        foam = self.wet & (sw >= 2) & (sw < 3.1) & (self.noise(9, 5) > .50)  # 岸邊細碎的白浪，斷斷續續
        img[foam] = RAMP["water"][5]
        pale = self.wet & (sw < 7) & ~foam; img[pale] = img[pale] * .84 + RAMP["water"][5] * .16
        und = np.zeros_like(wm)
        for k in (1, 2, 3): und[k:] |= self.wet[k:] & bm[:-k]
        img[und] *= SH(.72)
        self.shore = shore
        rim = nd.binary_dilation(wm, iterations=5) & ~wm & ((px - .5) * .5 + nd.gaussian_filter(wm.astype(float), 3) > .22)
        img[rim] = ramp("dirt", dv - .05, .2)[rim]
        self.img, self.wm, self.dirtm, self.px = img, wm, fr & ~wm, px
        self.grassm = ~(fr | wm | rim)
        self.water0 = self.img.copy()
        self.undergrowth()
        self.reeds()
        self.tufts()
        self.cliffs()

    def undergrowth(self):
        """林下：樹格底下是一片暗的落葉與矮叢，往外慢慢散進草地。林子因此是一整片，而不是一棵棵擺上去。"""
        f = self.field("PUQ", 9, 12) + self.field("puo", 7, 8) * .45
        if f.max() < .05: return
        cl = nd.gaussian_filter(self.rng.rand(self.h, self.w), 1.3); cl = (cl - cl.mean()) / cl.std()
        t = np.clip((f + cl * .10 + (self.n3 - .5) * .3 - .18) * 1.6, 0, 1) * self.grassm
        self.img *= 1 - (np.round(t * 4) / 4 * .60)[..., None] * np.array([1.0, .86, .70])
        lit = (t > .45) & (self.rng.rand(self.h, self.w) > .955)  # 落葉
        self.img[lit] = ramp("dirt", .42 + (self.px - .5) * .5)[lit]
        ys, xs = np.where((t > .40) & (t < .85) & self.grassm)
        for i in self.rng.choice(len(ys), min(len(ys), len(ys) // 170), replace=False) if len(ys) else []:  # 林緣的蕨叢
            for dx in range(-4, 5):
                for j in range(max(1, 5 - abs(dx) + self.rng.randint(-1, 2))): self.put(xs[i] + dx, ys[i] - j, RAMP["pine"][int(np.clip(1 + j * .8 + (dx < 0) * .6, 0, 5))])

    def reeds(self):
        """岸邊的蘆葦與水面的睡蓮。"""
        for _ in range(self.w * self.h // 1100):
            x, y = self.rng.randint(8, self.w - 9), self.rng.randint(12, self.h - 6)
            if not self.wet[y, x]: continue
            if 3 < self.shore[y, x] < 8:
                for k in range(self.rng.randint(4, 8)):
                    X = x + self.rng.randint(-5, 6); hh = self.rng.randint(6, 13); b = self.rng.choice([-1, 0, 1])
                    for j in range(hh): self.put(X + (b if j > hh * .6 else 0), y - j, RAMP["leaf"][1 + min(4, j * 5 // hh)])
                    if self.rng.rand() < .35:
                        for j in range(3): self.put(X + b, y - hh - j, RAMP["wood"][3 if j else 4])
                self.img[y + 1, x - 5:x + 6] *= SH(.75)
            elif 10 < self.shore[y, x] < 34 and self.rng.rand() < .55:
                for ox, oy, r in ((0, 0, 4), (8, 3, 3), (-6, 4, 3))[:self.rng.randint(1, 4)]:
                    X, Y = x + ox, y + oy
                    e = ((self.x - X) / (r * 1.25)) ** 2 + ((self.y - Y) / (r * .72)) ** 2
                    s = ((self.x - X - 1) / (r * 1.25)) ** 2 + ((self.y - Y - 2) / (r * .72)) ** 2
                    self.img[(s < 1) & self.wet] *= SH(.70)
                    m = (e < 1) & self.wet & ~((np.abs(self.y - Y) < 1) & (self.x > X))
                    self.img[m] = ramp("leaf", .70 - (self.y - Y) / r * .16 - (self.x - X) / r * .08 - (e > .6) * .16)[m]
                if self.rng.rand() < .5:
                    for dx, dy, c in ((0, -2, "f4e6ee"), (-1, -1, "e0a8c0"), (1, -1, "e0a8c0"), (0, -1, "f6d878")): self.put(x + dx, y + dy, hexs(c)[0])

    def flower(self, x, y, c, big):
        r = RAMP["leaf"]
        for k in range(1, 4): self.put(x, y - k + 1, r[1 + k])
        self.put(x - 1, y, r[3]); self.put(x + 1, y - 1, r[4])
        a, b = hexs(c)
        if big:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)): self.put(x + dx, y - 4 + dy, a if dy < 1 and dx < 1 else a * .82)
            self.put(x, y - 4, b)
        else: self.put(x, y - 3, a); self.put(x + 1, y - 3, a * .82)

    def tufts(self):
        r = RAMP["grass"]
        free = nd.binary_erosion(self.grassm, iterations=5)
        bloom = self.noise(46)  # 花只成片長在某些地方
        for _ in range(int(self.w * self.h / 900)):
            x, y = self.rng.randint(6, self.w - 7), self.rng.randint(9, self.h - 4)
            if not free[y, x]:
                continue
            k = self.rng.rand()
            if bloom[y, x] > .62 and k < .62:
                c = ("f4efdc e8c050", "f2d050 b87820", "a9b8ee f0e8b0")[int(bloom[y, x] * 997) % 3]
                for _ in range(self.rng.randint(2, 5)):
                    X, Y = x + self.rng.randint(-8, 9), y + self.rng.randint(-5, 6)
                    if 5 < X < self.w - 5 and 6 < Y < self.h - 3 and free[Y, X]: self.flower(X, Y, c, self.rng.rand() < .45)
            elif k < .60:  # 草叢：中間高、兩側外彎
                s = self.rng.randint(0, 3)
                self.img[y, x - 3 - s:x + 5 + s] *= SH(.70); self.img[y + 1, x - 1 - s:x + 5 + s] *= SH(.80)
                for dx in range(-3 - s, 4 + s):
                    hh = int(5 + s * 2 - abs(dx) * 1.0 + self.rng.randint(-1, 2))
                    for j in range(max(hh, 2)):
                        out = int(np.sign(dx) * (j * abs(dx) / 9))
                        self.put(x + dx + out, y - j, r[int(np.clip(1 + j * 5 / max(hh, 2) + (dx < 0) * .6, 0, 6))])
            elif k < .72:  # 貼地的三葉草
                for _ in range(self.rng.randint(5, 10)):
                    X, Y = x + self.rng.randint(-7, 8), y + self.rng.randint(-4, 5)
                    self.put(X, Y, RAMP["leaf"][4]); self.put(X + 1, Y, RAMP["leaf"][5]); self.put(X, Y + 1, RAMP["leaf"][2])
            elif k < .80:
                for _ in range(self.rng.randint(1, 4)): self.pebble(x + self.rng.randint(-6, 7), y + self.rng.randint(-3, 4), self.rng.randint(1, 4))

    def pebble(self, x, y, s):
        w = self.local(x - 3 * s - 3, y - 3 * s - 3, x + 3 * s + 4, y + 3 * s + 4); yy, xx = self.y[w] - y, self.x[w] - x; img = self.img[w]
        e = (xx / (s * 1.35)) ** 2 + (yy / s) ** 2
        sh = ((xx - 1) / (s * 1.45)) ** 2 + ((yy - 1.5) / s) ** 2 < 1
        img[sh] *= SH(.6)
        m = e < 1
        img[m] = ramp("rock", .55 - xx / s * .16 - yy / s * .30 + (self.px[w] - .5) * .15)[m]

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
            self.img[s] *= SH(.58)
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
        w = self.local(cx - rx * 1.4, by - ry * 1.4, cx + rx * 1.4, by + ry * 1.4)
        d = np.sqrt(((self.x[w] - cx) / rx) ** 2 + ((self.y[w] - by) / ry) ** 2) + (self.n3[w] - .5) * .5 + (self.px[w] - .5) * .22
        for lim, a in ((1.12, .5), (.86, 1.)):  # 影子邊緣是散的
            self.img[w][d < lim] *= SH(k) ** (a * .62)

    def local(self, x0, y0, x1, y1):
        """物件只算自己周圍那一塊（整張圖都算會慢上百倍）。"""
        return slice(max(int(y0), 0), min(int(y1), self.h)), slice(max(int(x0), 0), min(int(x1), self.w))

    def trunk(self, cx, by, hh, r):
        R = fine("wood")
        for yy in range(int(by - hh), by + 1):
            wv = r + (1 if yy > by - 4 else 0) + (1 if yy > by - 2 else 0)
            for xx in range(cx - wv, cx + wv + 1):
                k = 8 - (xx - cx + wv) / (2 * wv + 1) * 7 - ((xx * 3 + yy) % 5 == 0) * 2
                self.put(xx, yy, R[int(np.clip(k, 0, 10))])

    def leaf_tree(self, cx, by, s=1.0):
        """闊葉樹：樹冠由幾十簇小葉團疊成，每一簇自己受光，底下壓著暗縫。"""
        self.shadow(cx + 7 * s, by - 1, 21 * s, 8 * s)
        w = self.local(cx - 34 * s, by - 62 * s, cx + 34 * s, by + 6); before = self.img[w].copy()
        self.trunk(cx, by, 16 * s, int(3 * s))
        X, Y = self.x[w], self.y[w]; val = np.full(X.shape, -9.0)
        crown = [(0, -33, 14), (-12, -25, 11), (12, -25, 11), (-7, -19, 11), (8, -18, 11), (0, -24, 13)]
        tuft = []
        for bx, y0, r in crown:
            for _ in range(int(r * 1.35)):
                a, q = self.rng.uniform(0, 6.283), np.sqrt(self.rng.rand()) * r * .86
                tuft.append((bx + np.cos(a) * q, y0 + np.sin(a) * q, self.rng.uniform(3.6, 5.4)))
        for bx, y0, r in sorted(tuft, key=lambda t: t[1] + self.rng.uniform(-7, 7)):
            lit = .47 - bx / 23 * .13 - (y0 + 26) / 20 * .17  # 整棵樹是一顆球：左上亮、右下暗
            px, py = cx + bx * s, by + y0 * s; r *= s
            dx, dy = (X - px) / r, (Y - py) / r
            e = dx ** 2 + dy ** 2 + (self.n3[w] - .5) * .5 + (self.px[w] - .5) * .5
            v = lit - dx * .14 - dy * .26 + self.rng.uniform(-.03, .03)
            v = np.where((e > .55) & (dy > -.2), v - .22, v)
            v = np.where((e < .30) & (dy < 0) & (dx < .2), v + .08, v)
            m = e < 1; val[m] = v[m]
        m = nd.binary_closing(val > -5, iterations=2); val[m & (val < -5)] = .16  # 葉團間的縫是暗的，不透出草地
        self.img[w][m] = ramp("leaf", val, .10)[m] + self.rng.rand() * .3
        self.ink(before, w, True)

    def pine(self, cx, by, s=1.0, pal="pine", wide=1.42):
        """胖針葉樹：一層層下垂的枝條，每層枝尖受光、枝下留暗影，枝緣是參差的針葉。"""
        self.shadow(cx + 6 * s, by - 1, 14 * s, 6 * s, .62)
        w = self.local(cx - 40 * s, by - 62 * s, cx + 40 * s, by + 6); before = self.img[w].copy()
        self.trunk(cx, by, 6 * s, 2)
        X, Y, n3, px = self.x[w], self.y[w], self.n3[w], self.px[w]
        hh, half = 47 * s, 17.5 * s * wide
        dx = X - cx - self.lean * np.maximum(by - 8 * s - Y, 0)  # lean：被風吹斜的樹
        val = np.full(X.shape, -9.0); N = 6; seed = self.rng.uniform(0, 6.28)
        for k in range(N):  # 由下往上疊：上面的枝蓋住下面的枝
            i = N - 1 - k; f = (i + 1) / N
            bot = by - 4 * s - hh * (1 - f) + 1.5; hgt = hh * .36 if i else hh * .30
            hw = half * (.24 + .76 * f ** .9)
            u = (Y - (bot - hgt)) / hgt; t = dx / hw
            hem = 1 - .16 * t ** 2 + .11 * np.sin(dx * 1.25 / s + seed + i * 1.7) + (px - .5) * .10  # 下擺：一叢叢針葉
            prof = np.clip(u, 0, 1) ** .72
            m = (u > 0) & (u < hem) & (np.abs(t) < prof)
            v = .62 - t * .26 - (1 - f) * -.10 + (u - .55) * .30 - (np.abs(t) > prof - .12) * (t > 0) * .10
            v = v + np.sin((Y * 1.3 - np.abs(dx) * .9) / s + n3 * 6) * .06 + (px - .5) * .09  # 斜向針葉
            v = np.where(u > hem - .12, v - .20, v)
            v = np.where((u > hem - .34) & (u < hem - .14) & (t < .25), v + .09, v)
            under = (val > -5) & (u >= hem) & (u < hem + .22) & (np.abs(t) < 1)
            val[under] -= .16  # 上層枝條落在下層的影子
            val[m] = v[m]
        m = val > -5
        val -= np.clip((Y - (by - 15 * s)) / (15 * s), 0, 1) * .16
        self.img[w][m] = ramp(pal, val + self.rng.uniform(-.05, .05), .08)[m] + self.rng.rand() * .3  # 微小差值：和後面那棵同色的像素也算這棵的，描邊才不會破洞
        self.ink(before, w, True)

    def grove(self, cx, by, pal="pine"):
        """森林格：一前一後兩棵，看得出一棵一棵的樹。"""
        q = self.rng.choice([-1, 1])  # 兩棵都收在自己那一格內，不蓋到後排的人
        self.pine(cx - 9 * q + self.rng.randint(-1, 2), by - 6, self.rng.uniform(.68, .72), pal)
        self.pine(cx + 8 * q + self.rng.randint(-1, 2), by, self.rng.uniform(.76, .81), pal)

    def ink(self, before, w=(slice(None), slice(None)), clean=False):
        """收邊：地景不描黑框（黑框只留給人物）。邊緣壓成自己顏色的暗階，腳邊讓地面的草長上來。w：只看這一塊。"""
        raw = np.abs(self.img[w] - before).sum(-1) > 0
        m = nd.binary_opening(raw, np.ones((2, 2)))
        if clean:  # 落單的像素還原
            q = raw & ~m; self.img[w][q] = before[q]
        if not m.any(): return
        up, lf = np.zeros_like(m), np.zeros_like(m)
        up[1:] = m[:-1]; lf[:, 1:] = m[:, :-1]
        dn, rt = np.zeros_like(m), np.zeros_like(m)
        dn[:-1] = m[1:]; rt[:, :-1] = m[:, 1:]
        lit, dark = m & (~up | ~lf), m & (~dn | ~rt)
        self.img[w][lit & ~dark] *= SH(.84); self.img[w][dark] *= SH(.60)
        self.settle(m, w)

    def settle(self, m, w):
        """讓東西長在地上：貼地的一圈壓暗、底部染上地面的顏色，草葉高高低低蓋過底邊。"""
        H, W = m.shape; img = self.img[w]; g = self.grassm[w]; gv = self.gv[w]
        cols = np.where(m.any(0))[0]; low = H - 1 - m[::-1].argmax(0); base = low[cols].max()
        r = fine("grass"); n = len(r) - 1
        for x in cols:
            y = low[x]
            if base - y > 13 or y >= H - 2: continue
            for k, a in ((1, .62), (2, .74), (3, .88)):
                if y + k < H and not m[y + k, x]: img[y + k, x] *= SH(a)
            if not g[min(y + 3, H - 1), x]: continue
            for k in range(7):  # 底部染上草地的反光
                if y - k >= 0 and m[y - k, x]: img[y - k, x] = img[y - k, x] * (1 - .30 * (1 - k / 7)) + r[n // 3] * .30 * (1 - k / 7)
            q = self.rng.rand(); hh = 0 if q < .22 else self.rng.randint(1, 4) if q < .86 else self.rng.randint(4, 8)
            for k in range(hh):
                if 0 <= y - k: img[y - k, x] = r[int(np.clip(round((gv[min(y + 3, H - 1), x] * .55 + .10 + .42 * k / max(hh, 2)) * n), 0, n))]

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
        self.img[y0 + 44:wall + WH + 4, x0 + W - 4:x0 + W + 10] *= SH(.6)
        self.img[wall + WH:wall + WH + 7, x0 + 6:x0 + W + 6] *= SH(.55)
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
                if y < self.h and self.wm[y, x]: self.img[y, x] *= SH(.70)

    def fence(self, cx0, cx1, cy):
        for x in range(cx0 * T, (cx1 + 1) * T):
            y = cy * T + 25
            for k, c in ((-9, 4), (-8, 3), (-7, 1), (-3, 4), (-2, 3), (-1, 1)):
                self.put(x, y + k, RAMP["wood"][c])
            if (x - cx0 * T) % 16 < 4:
                q = (x - cx0 * T) % 16
                for k in range(-13, 4):
                    self.put(x, y + k, RAMP["wood"][5 if k < -11 else (4, 3, 3, 1)[q]])
                self.img[min(y + 4, self.h - 1), x:x + 5] *= SH(.6)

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
        self.img[d < 1] *= SH(.60)
        d = ((self.x - fx) / 10) ** 2 + ((self.y - fy) / 3) ** 2
        self.img[d < 1] *= SH(.72)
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

    def unify(self):
        """最後一道：地面和物件一起過同一片光、同一層顆粒，再收進同一組顏色，像當年整張圖共用一個調色盤。"""
        im = self.img
        g = (self.noise(120) - .5) * .16 + (self.noise(48) - .5) * .06  # 雲隙光：明暗橫跨草、樹、屋頂
        im = im * (1 + np.round(g * 40) / 40)[..., None] * np.array([1.0, 1.0, .97])
        grain = nd.gaussian_filter(self.rng.rand(self.h, self.w), .55); grain = (grain - grain.mean()) / grain.std()
        im = im * (1 + grain * .028)[..., None]
        lum = (im @ [.3, .59, .11])[..., None]
        im = im * .90 + lum * np.array([1.04, 1.06, .74]) * .10  # 共同的環境色
        im = np.where(im > 96, 96 + (im - 96) * .80, im) * .95  # 地圖退到後面：亮部收斂、整體壓暗，讓人物跳出來
        im = np.clip(im, 0, 255)
        pal = Image.fromarray(im.astype("uint8")).quantize(self.colors, Image.MEDIANCUT, kmeans=2)
        P = np.array(pal.getpalette()[:self.colors * 3], float).reshape(-1, 3)
        P = np.concatenate([P] + [RAMP[k] for k in ('wind', 'gold', 'fire', 'cloth', 'leaf', 'water') if k in RAMP])  # 面積小的點綴色（符紋、燈火、旗）一定留著
        b = np.tile(BAYER, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w, None]
        _, i = cKDTree(P).query((im + b * 7).reshape(-1, 3))
        self.img = P[i].reshape(self.h, self.w, 3)

    colors = 160

    def image(self):
        self.unify()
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
