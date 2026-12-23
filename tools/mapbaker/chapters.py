"""第 1～4 章地圖：python3 chapters.py <輸出資料夾> [地圖名…]
每張地圖輸出 <名>.png（地面）、<名>_over.png（樹冠等會遮住後排人物的部分，依列分段）、maps.json（地形字元）。

字元：. 草  = 土路  ~ 水  R 崖  P 森林  f/p 單棵樹  , 石板  V 城牆  G 門洞  H 房屋  O 噴水池
     l 路燈  s 攤位  b 酒桶  x 木箱  ^ 牆頂  W 牆面  t 階梯  d 室內地板  D 室內牆  c 地毯  F 營火  C 帳篷
"""
import json, os, sys
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake
from bake import Baker, RAMP, T, hexs, ramp

RAMP["stone"] = hexs("25242a 3a3a42 52525a 6b6a70 858388 a19e9f bebab6")
RAMP["cobble"] = hexs("2b2724 433d38 5a524b 70675d 877c70 a09586 b8ad9c")
RAMP["roofb"] = hexs("171c2c 25304a 344565 465b80 5f7699 8094ad")
RAMP["roofg"] = hexs("1d2215 313a20 47522c 5f6b3a 7b8650 9aa36c")
RAMP["cloth"] = hexs("3b1014 641a1c 922a26 b8443a d0705a e2a184")
RAMP["gold"] = hexs("3a2410 6b4716 9c6c1e c4952f e0bd58 f2dd94")
RAMP["fire"] = hexs("7a1c08 b83c0c e4701a f6a52c fbd45c fff3b4")

RAMP["pineb"] = hexs("0e1622 182638 233a54 2f4e6a 40667e 5c8494 80a0a8")
RAMP["pineo"] = hexs("280f08 45190c 672a12 883e1a a65826 bc7a40 cc9c68")


def plan(w, h, *ops, fill="."):
    """用矩形堆出地圖：(字元, x, y, 寬, 高)，後面的蓋過前面的。"""
    g = [[fill] * w for _ in range(h)]
    for c, x, y, ww, hh in ops:
        for j in range(max(y, 0), min(y + hh, h)):
            for i in range(max(x, 0), min(x + ww, w)): g[j][i] = c
    return "\n".join("".join(r) for r in g)


def art(w, text):
    """手排的字元圖；每列不足寬度時用最後一個字元補滿。"""
    return "\n".join((r + r[-1] * w)[:w] for r in text.strip("\n").split("\n"))


# 建築：(種類, 左上格 x, y, 寬, 屋頂色)。house 高 3 格、manor 與 temple 高 4 格、shed 寬 2 高 2
MAPS = {
    "ch1": dict(seed=11, build=[("shed", 21, 3, 2, "wood")], rows=art(26, """
PPpPu....RRRRRRRR...oPuPPP
PuP...f..RRRRRRRR.....oPPP
Pp.......RRRRRR...iiii.pPP
p...........o....C...L..oP
..f...rrr........==......p
.....rr..rr.....===F==...P
P....r....r..o..======..uP
Pp.......................o
PuP..PP......===..rrr.....
PP...PuP...====..rr.rrr..p
p....pP...====...r....rrrP
....====.====..p.......oPP
===========..............P
====..====..f..L....p..PuP
.....==..........rr...oPPP
.f.....~~~~~~~...r..pPuPPP
pP...~~~~~~~~~~.....PPPPPP
PPu.~~~~~~~~~~~~..pPPuPPPP""")),
    "ch2": dict(seed=5, build=[("manor", 3, 0, 9, "roof"), ("temple", 18, 0, 9, "roofb"), ("house", 3, 6, 4, "roofb"), ("house", 8, 6, 4, "roof"),
                               ("house", 20, 6, 4, "roof"), ("house", 25, 6, 4, "roofg"), ("manor", 3, 12, 8, "roof"), ("house", 20, 12, 4, "roofb"),
                               ("house", 25, 12, 4, "roof"), ("shed", 17, 13, 2, "wood")],
                rows=plan(30, 20, (",", 2, 4, 28, 2), (",", 2, 9, 28, 3), (",", 2, 16, 28, 2), (",", 13, 0, 4, 20), (",", 12, 7, 7, 5), (",", 12, 6, 1, 1),
                          ("V", 1, 0, 1, 20), ("=", 0, 10, 1, 2), ("G", 1, 10, 1, 2), ("O", 14, 8, 2, 2),
                          ("l", 12, 3, 1, 1), ("l", 17, 3, 1, 1), ("l", 12, 11, 1, 1), ("l", 18, 11, 1, 1), ("l", 2, 9, 1, 1), ("l", 2, 12, 1, 1), ("l", 12, 15, 1, 1), ("l", 24, 15, 1, 1),
                          ("s", 12, 7, 1, 1), ("s", 17, 7, 1, 1), ("s", 18, 9, 1, 1), ("x", 24, 8, 1, 1), ("b", 11, 14, 1, 1),
                          ("o", 2, 6, 1, 1), ("u", 2, 7, 1, 1), ("o", 24, 6, 1, 1), ("u", 29, 7, 1, 1), ("o", 12, 13, 1, 1), ("u", 19, 14, 1, 1), ("o", 19, 13, 1, 1),
                          ("o", 28, 1, 1, 1), ("u", 28, 3, 1, 1), ("p", 29, 2, 1, 1), ("o", 29, 13, 1, 1), ("u", 2, 14, 1, 1), ("o", 2, 13, 1, 1),
                          ("i", 2, 19, 11, 1), ("i", 17, 19, 13, 1), ("L", 19, 18, 1, 1), ("p", 5, 18, 1, 1), ("o", 6, 18, 1, 1), ("u", 26, 18, 1, 1), ("p", 27, 18, 1, 1))),
    "ch3": dict(seed=23, build=[], rows=art(28, """
PPuPPP...PPPPPu..PPPPuPPPPPP
PPPu.....uPPPP....PPP...PPPP
PPp...p...PPP......o.....pPP
Pu..rrrr...p..PP.......PP..P
P..rr..rr....PPuP..rr..uPP.p
p......PPP...uPP..rr.r..P...
...PP..PuPP......rr..rr.....
..PPuP..PP...===......f....=
P..PP.......======........==
PP........=====.====..======
Pu..o...=====.PP..========..
PP.....====..PuPP...==...PP.
P...======...PPPu......pPuPP
p..=====..f...PP..~~~...PPPP
..====.......rr..~~~~~~..uPP
=====..PP...rr.r~~~~~~~~..PP
===..PPuPP..r..~~~~~~~~~.pPP
==..PPPPPPu...~~~~~~~~~~PPPP""")),
    "ch4": dict(seed=31, build=[("manor", 3, 0, 8, "roofb"), ("house", 12, 1, 4, "roof")],
                rows=plan(24, 20, (",", 1, 3, 22, 8), ("R", 0, 0, 2, 12), ("R", 22, 0, 2, 12), ("R", 0, 10, 1, 6), ("R", 23, 10, 1, 5),
                          ("D", 17, 0, 6, 6), ("d", 18, 2, 4, 4), (",", 18, 6, 4, 1), ("b", 21, 2, 1, 1), ("x", 2, 5, 1, 1), ("b", 2, 8, 1, 1), ("l", 9, 8, 1, 1), ("l", 14, 8, 1, 1),
                          ("^", 1, 9, 22, 1), ("W", 1, 10, 22, 1), ("G", 11, 9, 2, 2), (",", 11, 9, 2, 1), ("t", 4, 8, 1, 1), ("t", 19, 8, 1, 1),
                          ("=", 11, 11, 2, 4), ("=", 9, 13, 4, 2), ("=", 7, 14, 4, 3), ("=", 6, 16, 4, 4),
                          ("i", 4, 13, 3, 1), ("i", 15, 13, 3, 1), ("L", 17, 15, 1, 1), ("o", 2, 12, 1, 1), ("u", 21, 12, 1, 1),
                          ("P", 0, 16, 3, 4), ("u", 3, 17, 1, 1), ("P", 14, 17, 3, 2), ("Q", 20, 15, 3, 2), ("P", 20, 17, 4, 3), ("p", 13, 18, 1, 1), ("o", 19, 18, 1, 1), ("p", 1, 15, 1, 1),
                          ("r", 11, 17, 1, 1), ("r", 12, 17, 1, 1), ("r", 12, 16, 1, 1))),
    "village": dict(seed=7, build=[("manor", 4, 0, 7, "roof"), ("house", 13, 1, 4, "roofg")], rows=art(18, """
PPu..............u
Pp................
P..........o......
o.................
....====.L....==..
==================
==================
..f....r.s..o.....
......rr.===...f..
uP..rrr..===.....p
PPp......===..pPPP""")),
    "camp": dict(seed=13, build=[], rows=art(18, """
PPuPPPPPQPPPPPPuPP
PPPPpQ.PPPu.PpPPPP
PPp....f......uPPP
Pu...C.....L...pPP
P.......F......PPP
P..............pPP
Pp......x......uPP
PPp...o.....p.PPPP
PPPu.....PQ..PPPPP
PPPPPuPPPPPPPPPuPP
PPPPPPPPQPPPPPPPPP""")),
    "hall": dict(seed=17, build=[], rows=plan(18, 11, ("d", 1, 2, 16, 8), ("c", 7, 2, 4, 9), fill="D")),
}
SIZE = dict(house=3, manor=4, temple=4, shed=2)
CITY = ",VGtHdDc^W"


class CBaker(Baker):
    def __init__(self, rows, seed):
        super().__init__(rows, seed)
        # 物件腳下的地面跟著鄰格走（酒桶在木地板上、木箱在草地上）
        g = [list(r) for r in rows]
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c in "lsbxOLiSp" or c in "uo":
                    near = [rows[j][i] for i, j in ((x - 1, y), (x + 1, y), (x, y + 1), (x, y - 1)) if 0 <= i < len(r) and 0 <= j < len(rows)]
                    near = [n for n in near if n in ",.=d"] or [","]
                    g[y][x] = max(set(near), key=near.count)
        self.base = ["".join(r) for r in g]
        self.owner = np.full((self.h, self.w), -1)

    def own(self, row, before):
        """記錄這次畫上的像素屬於哪一列，之後切成前景。"""
        self.owner[np.abs(self.img - before).sum(-1) > 0] = row

    def cellmask(self, chars):
        return np.kron(np.array([[c in chars for c in r] for r in self.base], float), np.ones((T, T))) > 0

    def paving(self):
        m0 = self.cells(CITY)
        if not m0.any():
            return
        hard = self.cellmask(CITY)
        m = self.field(CITY, 1.5, 3) + (self.px - .5) * .25 > .5
        m = np.where(hard, True, m) if m0.mean() > .8 else m
        v, gap = self.stones(13, .85, 1.15, .22, .13)
        v = np.where(gap, .16, .50 + (v - .5) * .55 + (self.px - .5) * .08 + (self.noise(60) - .5) * .12)
        self.img[m] = ramp("cobble", v, .2)[m]
        self.grassm &= ~m
        self.paved = m
        for ch, name, base in (("d", "wood", .42), ("c", "cloth", .46)):
            q = self.cellmask(ch)
            if not q.any(): continue
            if ch == "d":
                r = self.y % 10
                off = (self.y // 10 * 37) % 60
                vv = base + ((self.y // 10 * 7 + (self.x + off) // 60 * 3) % 5 - 2) * .035 - (r == 9) * .28 - ((self.x + off) % 60 == 0) * .22 + (self.noise(20, 2) - .5) * .12
            else:
                e = nd.distance_transform_edt(np.pad(q, 1, constant_values=True))[1:-1, 1:-1]
                vv = base + ((self.x + self.y) % 4 == 0) * .05 + (self.px - .5) * .08
            self.img[q] = ramp(name, vv, .15)[q]
            if ch == "c":
                ed = q & (e > 4) & (e <= 7)
                self.img[ed] = ramp("gold", .6 + 0 * vv)[ed]
                self.img[q & (e < 2)] = RAMP["cloth"][0]

    def blocks(self, x0, y0, x1, y1, name="stone", bh=10, bw=20, lum=.52, top=False):
        def f(x, y):
            r = y // bh
            q = (x + (r % 2) * (bw // 2))
            n = ((q // bw) * 37 + r * 91) % 17 / 17
            v = lum + (n - .5) * .22 - (y % bh) * .012 - (x * 0)
            v = np.where((y % bh == bh - 1) | (q % bw == bw - 1), .12, v)
            v = np.where((y % bh == 0) | (q % bw == 0), v + .10, v)
            return v if top else v - np.clip(y / 90, 0, 1) * .25
        self.rect(x0, y0, x1, y1, name, f)

    def walls(self):
        """牆面、牆頂、室內牆、門洞。"""
        for y, r in enumerate(self.g):
            x = 0
            while x < self.W:
                c = r[x]
                e = x
                while e < self.W and r[e] == c: e += 1
                X0, X1, Y0 = x * T, e * T, y * T
                if c == "W":
                    self.blocks(X0, Y0 - 2, X1, Y0 + T)
                    for k in range(X0, X1, 1):
                        self.put(k, Y0 + T - 1, RAMP["stone"][0])
                    self.img[Y0 + T:Y0 + T + 8, X0:X1] *= .6
                    for q in range(X0 + 50, X1 - 20, 120):  # 旗幟
                        for j in range(28):
                            for i in range(14):
                                if j > 22 and abs(i - 6.5) < (j - 22): continue
                                self.put(q + i, Y0 + 5 + j, RAMP["roofb"][3 if 1 < i < 12 else 1] if not (9 < j < 18 and abs(i - 6.5) < 4 - abs(j - 13)) else RAMP["gold"][4])
                elif c == "^":
                    self.blocks(X0, Y0, X1, Y0 + T, lum=.66, bh=13, bw=26, top=True)
                    for k in range(X0 + 2, X1 - 8, 20):  # 垛口，畫在前緣（下方）
                        self.img[Y0 + T - 13:Y0 + T + 2, k - 1:k + 13] = RAMP["stone"][0]
                        self.rect(k, Y0 + T - 12, k + 12, Y0 + T + 1, "stone", lambda a, b: np.where(b < 5, .95, .62) - a * .012)
                        self.img[Y0 + T + 1:Y0 + T + 4, k:k + 12] = RAMP["stone"][1]
                    self.rect(X0, Y0, X1, Y0 + 4, "stone", lambda a, b: .85 - b * .12)
                elif c == "D":
                    last = y + 1 >= self.H or self.g[y + 1][x] != "D"
                    top = y == 0 or self.g[y - 1][x] != "D"
                    self.blocks(X0, Y0, X1, Y0 + T, lum=.34 if not last else .46)
                    if top: self.rect(X0, Y0, X1, Y0 + 5, "stone", lambda a, b: .7 - b * .1)
                elif c == "V":
                    self.blocks(X0, Y0, X1, Y0 + T, lum=.62, bh=13, bw=20, top=True)
                    for k in (2, 22):
                        self.blocks(X0 - 2, Y0 + k, X0 + 9, Y0 + k + 13, lum=.82, bh=13, bw=11, top=True)
                        self.blocks(X1 - 9, Y0 + k, X1 + 2, Y0 + k + 13, lum=.82, bh=13, bw=11, top=True)
                    if y + 1 < self.H and self.g[y + 1][x] == "G":  # 城門上緣看得到牆的厚度
                        self.blocks(X0, Y0 + T - 26, X1, Y0 + T, lum=.50)
                    self.img[Y0:Y0 + T, X1 + 2:X1 + 10] *= .62
                elif c == "G" and y > 0 and self.g[y - 1][x] in "W^":
                    pass
                elif c == "t":
                    self.rect(X0, Y0, X1, Y0 + T, "stone", lambda a, b: .80 - (b % 8) * .07 - (b // 8) * .035)
                x = e
        # 垂直方向的石門洞（第 4 章：牆面中的大門）
        for y, r in enumerate(self.g):
            for x, c in enumerate(r):
                if c == "G" and y > 0 and "W" in r:
                    X0, Y0 = x * T, y * T
                    left = r[x - 1] != "G"
                    self.rect(X0, Y0 - T, X0 + T, Y0 + T, "cobble", lambda a, b: .36 + ((a // 13 + b // 11) % 3) * .05 - ((a % 13 == 0) | (b % 11 == 0)) * .2)
                    px = X0 if left else X0 + T - 9
                    self.blocks(px, Y0 - T, px + 9, Y0 + T, lum=.72, bh=10, bw=9)
                    dx = X0 + 9 if left else X0 + T - 16  # 敞開的門板
                    self.rect(dx, Y0 - 8, dx + 7, Y0 + T - 4, "wood", lambda a, b: .45 - (a % 3 == 0) * .2 - (b % 14 < 2) * .25)

    def lines(self, ch, name, th, hh):
        """矮崖／石堆牆：沿著同字元的格子中心連成蜿蜒的線。"""
        pts = [(x, y) for y, r in enumerate(self.g) for x, c in enumerate(r) if c == ch]
        if not pts: return
        m = np.full((self.h, self.w), 99.)
        wx = self.x + (self.n1 - .5) * 22 + (self.n3 - .5) * 8; wy = self.y + (self.n2 - .5) * 22 + (self.n4 - .5) * 8
        P = set(pts)
        for x, y in pts:
            X, Y = x * T + 20, y * T + 22
            for dx, dy in ((1, 0), (0, 1), (1, 1), (-1, 1), (0, 0)):
                if (x + dx, y + dy) not in P: continue
                if dx and dy and ((x + dx, y) in P or (x, y + dy) in P): continue
                L = max(dx * dx + dy * dy, 1e-6) * T * T
                k = np.clip(((wx - X) * dx * T + (wy - Y) * dy * T) / L, 0, 1)
                m = np.minimum(m, np.hypot(wx - X - k * dx * T, wy - Y - k * dy * T))
        a = m < th
        sh = np.zeros_like(a); sh[5:, 4:] = a[:-5, :-4]
        self.img[sh & ~a] *= .62
        st, gap = self.stones(9 if name == "stone" else 7, .9, 1.2, .42, .16)
        v = np.where(gap, .10, .60 + (st - .5) * .8)
        up = np.zeros_like(a); up[3:] = a[:-3]
        v = np.where(a & ~up, v + .22, v)
        self.img[a] = ramp(name, v, .2)[a]
        e = nd.binary_dilation(a) & ~a
        self.img[e] = self.img[e] * .5
        self.grassm &= ~a

    def tiles(self, x, y, h, name):
        row, r = y // 6, y % 6
        q = (x + (row % 2) * 4) % 8
        n = ((x + (row % 2) * 4) // 8 * 37 + row * 91) % 17 / 17
        v = .70 - y * .30 / max(h, 1) - r * .045 + (n - .5) * .24
        return .10 if r == 5 else v - .22 if q == 0 else v

    def gable(self, cx, by, w, wh, rise, name, door, star=False):
        """正面山牆：五邊形灰泥牆、兩側斜屋簷、木骨架。"""
        half = w // 2; top = by - wh - rise
        for y in range(top - 7, by + 1):
            k = (y - top) / rise
            lim = half if y >= by - wh else k * half
            for x in range(-half - 6, half + 7):
                ax = abs(x)
                if y < by - wh + 6 and lim - 1 <= ax <= lim + 6 and (y >= by - wh or ax <= lim + 6):
                    if y > by - wh + 3 and ax < half: continue
                    self.put(cx + x, y, RAMP[name][int(np.clip((4 if x < 0 else 2) + (y % 5 == 0) * -1 - (ax > lim + 4) * 2, 0, 5))]); continue
                if ax < lim and y >= top:
                    v = .80 - max(0, 1 - (y - (by - wh)) / 10) * .12 - (x + half) / w * .16 + (self.px[y % self.h, (cx + x) % self.w] - .5) * .10
                    if ax < 2 and y < by - wh: self.put(cx + x, y, RAMP["wood"][2]); continue
                    if y in (by - wh, by - wh + 1) or ax > lim - 4 and y >= by - wh: self.put(cx + x, y, RAMP["wood"][3 if x < 0 else 2]); continue
                    if y > by - 7: self.put(cx + x, y, RAMP["stone"][4 - (y - by + 7) // 3 - ((x + y // 4 * 5) % 9 == 0)]); continue
                    self.put(cx + x, y, RAMP["wall"][int(np.clip(round(v * 4), 0, 4))])
        ry = by - wh - rise // 3 + (4 if not star else 0)
        R = 7 if star else 5
        for j in range(-R, R + 1):  # 彩繪圓窗
            for i in range(-R, R + 1):
                d = i * i + j * j
                if d <= R * R:
                    self.put(cx + i, ry + j, self.INK if d > (R - 1.6) ** 2 else RAMP[("cloth", "gold", "water", "leaf")[(i > 0) + 2 * (j > 0)]][4 if (i + j) % 3 else 5])
        if door:  # 拱門
            H = 46
            for y in range(by - H, by + 1):
                hw = 13 if y > by - H + 11 else int(13 * np.sqrt(max(0, 1 - ((by - H + 11 - y) / 11.5) ** 2)))
                for x in range(-hw - 2, hw + 3):
                    self.put(cx + x, y, RAMP["stone"][4 if x < 0 else 3] if abs(x) > hw else RAMP["wood"][0 if abs(x) < 1 or y < by - H + 3 else 2 if x % 5 else 1])
            self.put(cx + 3, by - 18, RAMP["gold"][4]); self.put(cx - 3, by - 18, RAMP["gold"][4])
        else:
            for y in range(24):
                for x in range(-9, 10):
                    e = abs(x) > 7 or y < 2 or y > 21 or x == 0 or y == 11
                    self.put(cx + x, by - 38 + y, RAMP["wood"][1] if e else RAMP["water"][4 - y // 8])
            for x in range(-11, 12):  # 窗下花台
                self.put(cx + x, by - 13, RAMP["wood"][3]); self.put(cx + x, by - 12, RAMP["wood"][1])
                if x % 3 == 0: self.put(cx + x, by - 15, RAMP["cloth"][4]); self.put(cx + x, by - 14, RAMP["leaf"][4])

    def manor(self, cx0, cy0, w, name, temple=False):
        """大型建築：長屋頂加數個突出的山牆，高 4 格。"""
        X0, X1, by = cx0 * T + 2, (cx0 + w) * T - 2, (cy0 + 4) * T - 3
        self.img[by:min(by + 8, self.h), X0 + 5:X1 + 7] *= .55
        self.img[by - 90:by, X1:X1 + 9] *= .62
        before = self.img.copy()
        WH, RH = 48, 62
        self.rect(X0 + 4, by - WH, X1 - 4, by + 1, "wall", lambda x, y: .74 - np.clip(1 - y / 9, 0, 1) * .6 - x / (X1 - X0) * .08)
        for bx in range(X0 + 4, X1 - 6, 34): self.rect(bx, by - WH, bx + 4, by, "wood", lambda x, y: .5 - x * .08)
        self.rect(X0 + 4, by - 6, X1 - 4, by + 1, "stone", lambda x, y: .6 - y * .05 - ((x + y // 3 * 5) % 10 == 0) * .3)
        for y in range(RH):
            ins = int(max(0, 12 - y * .3))
            for x in range(X0 - 3 + ins, X1 + 3 - ins):
                v = self.tiles(x, y, RH, name)
                if y < 4: v = .9 - y * .12
                self.put(x, by - WH - RH + 4 + y, RAMP[name][int(np.clip(round(v * 5), 0, 5))])
        n = max(2, w // 3) | 1 if temple else max(2, w // 3)
        for i in range(n):
            gx = int(X0 + (X1 - X0) * (i + .5) / n)
            mid = temple and i == n // 2
            if mid:
                self.gable(gx, by + 2, 76, 74, 50, name, True, True)
                self.rect(gx - 5, by - 145, gx + 5, by - 118, "stone", lambda x, y: .7 - x * .05)
                for y in range(22):
                    for x in range(-(y // 3) - 1, y // 3 + 2): self.put(gx + x, by - 166 + y, RAMP[name][4 if x < 0 else 2])
                for x, y in ((0, -6), (0, -5), (0, -4), (0, -3), (0, -2), (0, -1), (-2, -4), (-1, -4), (1, -4), (2, -4), (-1, -3), (1, -3), (-1, -5), (1, -5)): self.put(gx + x, by - 164 + y, RAMP["gold"][4])
            else: self.gable(gx, by + 1, 58, 54, 34, name, not temple and i % 2 == 0)
        self.ink(before)

    def shed(self, cx0, cy0):
        """茅草木棚。"""
        X, by = (cx0 + 1) * T, (cy0 + 2) * T - 4
        self.shadow(X + 12, by, 34, 9)
        b = self.img.copy()
        for y in range(74):
            half = min(30, int(y * .62) + 1)
            for x in range(-half, half + 1):
                roofp = abs(x) > half - 7 or y < 30 and abs(x) > half - 9
                if y > 48 and roofp and abs(x) > 25: continue
                if roofp: self.put(X + x, by - 73 + y, RAMP["wall"][int(np.clip(3 - (x > 0) - (x * 3 + y * 2) % 7 // 5 - (y > 44), 0, 4))] * np.array([1, .88, .62]))
                elif abs(x) < 9 and y > 40: self.put(X + x, by - 73 + y, RAMP["wood"][0])
                else: self.put(X + x, by - 73 + y, RAMP["wood"][int(np.clip(4 - (x > 0) - (x % 6 == 0) * 2, 0, 5))])
        self.ink(b)

    def logs(self, X, by):
        self.shadow(X + 44, by - 2, 38, 8)
        b = self.img.copy()
        for ox, oy in ((2, 0), (26, 0), (50, 0), (14, -13), (38, -13)):
            for j in range(-7, 8):
                for i in range(-13, 14):
                    if (i / 13) ** 2 + (j / 7.2) ** 2 <= 1:
                        end = i < -5
                        d = ((i + 9) / 4.) ** 2 + (j / 6.5) ** 2
                        v = (5 if d < .35 else 3 if d < .7 else 4) if end and d < 1.1 else int(np.clip(3 - j / 3.2 - (i % 6 == 0), 0, 4))
                        self.put(X + 14 + ox + i, by - 8 + oy + j, RAMP["wood"][v])
        self.ink(b)

    def palisade(self, X, by):
        b = self.img.copy()
        for k in range(0, 40, 8):
            t = int((X + k) * 7 % 5)
            for y in range(34 - t):
                w = 1 if y == 0 else 2 if y == 1 else 3
                for x in range(-w, w + 1): self.put(X + 4 + k + x, by - 34 + t + y, RAMP["wood"][int(np.clip(4 - (x + 3) // 2 - ((y + k) % 11 == 0), 0, 5))])
        self.rect(X, by - 20, X + 40, by - 17, "wood", lambda x, y: .5 - y * .15)
        self.ink(b)
        self.img[by:by + 4, X:X + 40] *= .65

    def fountain(self, cx, cy):
        X, Y = (cx + 1) * T, (cy + 1) * T
        self.shadow(X + 5, Y + 8, 42, 34, .65)
        d = np.sqrt(((self.x - X) / 38.) ** 2 + ((self.y - Y) / 32.) ** 2)
        lit = -(self.x - X) / 38 * .12 - (self.y - Y) / 32 * .20
        for a, b, n, v in ((0, 1, "stone", .55), (0, .93, "stone", .82), (0, .80, "stone", .25), (0, .76, "water", .62)):
            m = (d >= a) & (d < b)
            self.img[m] = ramp(n, v + lit * (1 if n == "stone" else .4) + (self.px - .5) * .08)[m]
        for r0 in (.40, .60):
            m = (np.abs(d - r0) < .02) & (self.noise(9) > .45)
            self.img[m] = RAMP["water"][5]
        before = self.img.copy()
        for w, y0, y1, v in ((9, 2, 12, .5), (5, -16, 4, .62), (14, -21, -15, .8), (3, -32, -20, .7)):
            self.rect(X - w, Y + y0, X + w, Y + y1, "stone", lambda a, b, v=v, w=w: v - a / (2 * w) * .4 - b * .01)
        self.ink(before)
        for s in (-1, 1):
            for k in range(26):
                x = X + s * (3 + k * .62); y = Y - 30 + (k - 5) ** 2 * .075
                self.put(int(x), int(y), RAMP["water"][5]); self.put(int(x), int(y) + 1, np.array([214, 228, 240.]))

    def lamp(self, cx, by):
        self.shadow(cx + 4, by - 2, 9, 4)
        b = self.img.copy()
        self.rect(cx - 5, by - 5, cx + 5, by, "stone", lambda a, q: .5 - a * .03)
        self.rect(cx - 1, by - 44, cx + 2, by - 4, "stone", lambda a, q: .45 - a * .12)
        self.rect(cx - 6, by - 58, cx + 7, by - 43, "gold", lambda a, q: np.where((a == 0) | (a == 12) | (q == 0) | (q == 14), .1, .95 - np.abs(a - 6) * .05))
        self.rect(cx - 8, by - 61, cx + 9, by - 57, "stone", lambda a, q: .3 + 0 * a)
        self.ink(b)

    def stall(self, X, by):
        self.shadow(X + 24, by - 2, 24, 8)
        b = self.img.copy()
        self.rect(X + 3, by - 22, X + 37, by - 2, "wood", lambda a, q: .5 - (a % 8 == 0) * .25 - q * .01)
        for i, n in enumerate(("cloth", "gold", "leaf", "cloth", "gold")):
            self.rect(X + 5 + i * 6, by - 27, X + 11 + i * 6, by - 20, n, lambda a, q: .75 - np.abs(a - 2) * .1 - q * .05)
        for k in (3, 34): self.rect(X + k, by - 46, X + k + 3, by - 20, "wood", lambda a, q: .5 - a * .1)
        self.rect(X, by - 58, X + 40, by - 42, "cloth", lambda a, q: np.where(a // 8 % 2 == 0, .62, .98) - q * .015 - (q > 12) * .2)
        self.ink(b)

    def barrel(self, X, by):
        self.shadow(X + 22, by - 3, 16, 6)
        b = self.img.copy()
        for ox, oy in ((4, -8), (20, -8), (12, 0)):
            self.rect(X + ox, by + oy - 24, X + ox + 15, by + oy - 2, "wood",
                      lambda a, q: np.where((q == 5) | (q == 16), .12, .78 - np.abs(a - 5) * .055 - (a % 4 == 0) * .12) + (q < 3) * .1)
        self.ink(b)

    def crate(self, X, by):
        self.shadow(X + 24, by - 3, 18, 6)
        b = self.img.copy()
        for ox, oy, s in ((3, -10, 20), (17, -1, 20)):
            self.rect(X + ox, by + oy - s, X + ox + s, by + oy - 1, "wood",
                      lambda a, q, s=s: np.where((a < 2) | (a > s - 3) | (q < 2) | (q > s - 4) | (np.abs(a - q) < 2), .72, .42 - (q % 5 == 0) * .15) - a * .008)
        self.ink(b)

    def tent(self, X, by):
        self.shadow(X + 46, by - 3, 46, 10)
        b = self.img.copy()
        for j in range(52):
            w = int(4 + j * .78)
            for i in range(-w, w):
                v = .80 - (i + w) / (2 * w) * .42 - ((i * 3 + j) % 11 == 0) * .1
                if abs(i) < (j - 14) * .30: v = .10
                self.put(X + 40 + i, by - 52 + j, RAMP["wall"][int(np.clip(round(v * 4), 0, 4))] if v > .2 else RAMP["wood"][0])
        self.ink(b)

    def campfire(self, X, by):
        m = ((self.x - X - 20) / 34) ** 2 + ((self.y - by + 12) / 20) ** 2 < 1 + (self.n3 - .5) * .5
        self.img[m] = ramp("dirt", .42 + (self.px - .5) * .3)[m]
        for k in range(10):
            a = k / 10 * 6.283
            self.pebble(int(X + 20 + np.cos(a) * 17), int(by - 11 + np.sin(a) * 9), 3)
        self.rect(X + 10, by - 14, X + 31, by - 10, "wood", lambda a, q: .4 - q * .08)
        self.rect(X + 13, by - 11, X + 28, by - 7, "wood", lambda a, q: .3 - q * .06)

    def build(self, houses):
        full, self.g = self.g, self.base
        self.terrain()
        self.paving()
        self.g = full
        self.walls()
        if any("B" in r for r in self.g): pass
        self.lines("r", "rock", 8.5, 0)
        self.lines("w", "stone", 10, 0)
        obj = [((cy + SIZE[k]) * T, k, cx, cy, w, n) for k, cx, cy, w, n in houses]
        for y, r in enumerate(self.g):
            for x, c in enumerate(r):
                if c in "fpuoPUQlsbxCFLi" or (c == "O" and r[x - 1] != "O" and self.g[y - 1][x] != "O"):
                    obj.append(((y + 1) * T - 3, c, x, y, 0, ""))
        for o in sorted(obj, key=lambda o: (o[0], o[2])):
            by, c, x, y = o[:4]
            before = self.img.copy()
            cx = x * T + T // 2
            if c == "house":
                keep = RAMP["roof"]; RAMP["roof"] = RAMP[o[5]]
                self.house(x, y, o[4]); RAMP["roof"] = keep
            elif c in ("manor", "temple"): self.manor(x, y, o[4], o[5], c == "temple")
            elif c == "shed": self.shed(x, y)
            elif c == "L": self.logs(x * T, by)
            elif c == "i": self.palisade(x * T, by)
            elif c in "PUQ": self.grove(cx, by, ("pine", "pineb", "pineo")["PUQ".index(c)])
            elif c == "f": self.leaf_tree(cx, by, self.rng.uniform(1.05, 1.2))
            elif c in "puo": self.pine(cx, by, self.rng.uniform(1.1, 1.25), ("pine", "pineb", "pineo")["puo".index(c)])
            elif c == "l": self.lamp(cx, by)
            elif c == "s": self.stall(x * T, by)
            elif c == "b": self.barrel(x * T, by)
            elif c == "x": self.crate(x * T, by)
            elif c == "C": self.tent(x * T, by)
            elif c == "F": self.campfire(x * T, by)
            elif c == "O": self.fountain(x, y)
            if c in "fpuoPUQlsCi": self.own(y, before)

    def over(self, img):
        """第 r 列物件高出自己那格的部分：遮住站在後面（上方）的人。回傳 RGBA，依列往右排不下，故以列分頁直排。"""
        out = np.zeros((self.H, T * 2, self.w, 4), "uint8")
        a = np.asarray(img)
        dark = {(0): 0}
        for r in range(self.H):
            y1 = r * T; y0 = y1 - T * 2
            for j in range(T * 2):
                Y = y0 + j
                if Y < 0: continue
                m = self.owner[Y] == r
                out[r, j, m, :3] = a[Y, m]; out[r, j, m, 3] = 255
        return out


def make(name, out):
    from PIL import Image
    d = MAPS[name]
    rows = d["rows"].strip("\n").split("\n")
    assert len({len(r) for r in rows}) == 1, (name, [len(r) for r in rows])
    b = CBaker(rows, d["seed"])
    b.build(d["build"])
    im = b.image()
    im.save(f"{out}/{name}.png")
    ov = b.over(im)
    # 影子（只是變暗）不算前景：只留下物件本體
    Image.fromarray(ov.reshape(-1, b.w, 4), "RGBA").save(f"{out}/{name}_over.png")
    g = [list(r) for r in rows]
    for k, cx, cy, w, _ in d["build"]:
        for y in range(cy, cy + SIZE[k]):
            for x in range(cx, min(cx + w, b.W)): g[y][x] = "H"
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in "CL" and x + 1 < b.W: g[y][x + 1] = c  # 帳篷與木堆占兩格
    json.dump(["".join(r) for r in g], open(f"{out}/{name}.json", "w"), ensure_ascii=False)
    print(name, b.W, b.H)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for n in sys.argv[2:] or MAPS: make(n, out)
