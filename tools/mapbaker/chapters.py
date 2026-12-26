"""第 1～5 章地圖：python3 chapters.py <輸出資料夾> [地圖名…]
每張地圖輸出 <名>.png（地面）、<名>_over.png（樹冠等會遮住後排人物的部分，依列分段）、maps.json（地形字元）。

字元：. 草  = 土路  ~ 水  R 崖  P 森林  f/p 單棵樹  , 石板  V 城牆  G 門洞  H 房屋  O 噴水池
     l 路燈  s 攤位  b 酒桶  x 木箱  ^ 牆頂  W 牆面  t 階梯  d 室內地板  D 室內牆  c 地毯  F 營火  C 帳篷  S 立石
"""
import json, os, sys
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bake
from bake import Baker, RAMP, SH, T, fine, hexs, kin, ramp

RAMP["stone"] = hexs("25242a 3a3a42 52525a 6b6a70 858388 a19e9f bebab6")
RAMP["cobble"] = hexs("2b2724 433d38 5a524b 70675d 877c70 a09586 b8ad9c")
RAMP["roof"] = hexs("3a120c 6a2214 943620 b64e2c cf6c40 e6966a")
RAMP["roofb"] = hexs("131c40 20336c 2f4a92 4365b4 6386cc 93afe2")
RAMP["roofg"] = hexs("182612 2a401c 406028 587e38 789c50 a2bc78")
RAMP["thatch"] = hexs("3a2812 64481f 8c6a34 ae8c4c ccae6e e6d09a")
RAMP["plaster"] = hexs("4a3622 7c5f3e a5835a c4a276 d8bc90 ead6ae")
RAMP["plinth"] = hexs("1c2224 2f3a3c 47565a 647478")
RAMP["canvasb"] = hexs("1c2848 2f4478 4a66a4 6c8ac4 98b0dc")
RAMP["canvasr"] = hexs("3a1210 662420 923a2e b45a44 d08a6c")
RAMP["canvasw"] = hexs("4c4a4c 7c7a78 aca89e d2ccba f0ead6")
RAMP["cloth"] = hexs("3b1014 641a1c 922a26 b8443a d0705a e2a184")
RAMP["gold"] = hexs("3a2410 6b4716 9c6c1e c4952f e0bd58 f2dd94")
RAMP["fire"] = hexs("7a1c08 b83c0c e4701a f6a52c fbd45c fff3b4")

RAMP["pineb"] = hexs("0e1622 182638 233a54 2f4e6a 40667e 5c8494 80a0a8")
RAMP["pineo"] = hexs("280f08 45190c 672a12 883e1a a65826 bc7a40 cc9c68")
RAMP["highland"] = hexs("1c2210 2c3416 414a1e 5a6028 757636 938e4a b2a862")
RAMP["pinehigh"] = hexs("121a0c 1e2c14 2c401c 3c5424 50692e 6a8240 889c58")
RAMP["winddim"] = hexs("17181c 1c1d22 212228 26272e")
RAMP["wind"] = hexs("2c6a70 5cb4b0 b4f0e0 f0fffa")


kin("pineb", "grass", .34); kin("pineo", "grass", .16); kin("pinehigh", "highland", .30)
kin("roof", "dirt", .20); kin("roofb", "stone", .22); kin("roofg", "grass", .15); kin("plaster", "dirt", .14); kin("stone", "cobble", .30)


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
    "ch1": dict(seed=11, tent="canvasr", build=[("shed", 21, 3, 2, "wood")], rows=art(26, """
PPpPu....RRRRRRRR...oPuPPP
PuP...f..RRRRRRRR.....oPPP
Pp.......RRRRRR...iiii.pPP
p...........o....C...L..oP
..f..rrrrrr......==......p
.....r....r.....===F==...P
P....r....r..o..======..uP
Pp.......................o
PuP..PP......===.rrr..rrr.
PP...PuP...====..r.......p
p....pP...====...r.......P
....====.====..p.......oPP
===========..............P
====..====..f..L....p..PuP
.....==..........rr...oPPP
.f.....~~~~~~~...r..pPuPPP
pP...~~~~~~~~~~.....PPPPPP
PPu.~~~~~~~~~~~~..pPPuPPPP""")),
    "ch2": dict(seed=5, flags=[(12, 3, 17, 3), (12, 11, 18, 11), (12, 15, 17, 14), (18, 11, 24, 12)], build=[("manor", 3, 0, 9, "roof"), ("temple", 18, 0, 9, "roofb"), ("house", 3, 6, 4, "roofb"), ("house", 8, 6, 4, "roof"),
                               ("house", 20, 6, 4, "roof"), ("house", 25, 6, 4, "roofg"), ("manor", 3, 12, 8, "roof"), ("house", 20, 12, 4, "roofb"),
                               ("house", 25, 12, 4, "roof"), ("shed", 17, 13, 2, "wood")],
                rows=plan(30, 20, (",", 2, 4, 28, 2), (",", 2, 9, 28, 3), (",", 2, 16, 28, 2), (",", 13, 0, 4, 20), (",", 12, 7, 7, 5), (",", 12, 6, 1, 1),
                          ("V", 1, 0, 1, 20), ("=", 0, 10, 1, 2), ("G", 1, 10, 1, 2), ("O", 14, 8, 2, 2),
                          ("l", 12, 3, 1, 1), ("l", 17, 3, 1, 1), ("l", 12, 11, 1, 1), ("l", 18, 11, 1, 1), ("l", 2, 9, 1, 1), ("l", 12, 15, 1, 1), ("l", 24, 15, 1, 1), ("l", 24, 12, 1, 1),
                          ("s", 12, 7, 1, 1), ("s", 17, 7, 1, 1), ("s", 18, 9, 1, 1), ("x", 24, 8, 1, 1), ("b", 11, 14, 1, 1),
                          ("o", 2, 6, 1, 1), ("u", 2, 7, 1, 1), ("o", 24, 6, 1, 1), ("u", 29, 7, 1, 1), ("o", 12, 13, 1, 1), ("u", 19, 14, 1, 1), ("o", 19, 13, 1, 1),
                          ("o", 28, 1, 1, 1), ("u", 28, 3, 1, 1), ("p", 29, 2, 1, 1), ("o", 29, 13, 1, 1), ("u", 2, 14, 1, 1), ("o", 2, 13, 1, 1),
                          ("i", 2, 19, 11, 1), ("i", 17, 19, 13, 1), ("L", 19, 18, 1, 1), ("p", 5, 18, 1, 1), ("o", 6, 18, 1, 1), ("u", 26, 18, 1, 1), ("p", 27, 18, 1, 1))),
    "ch3": dict(seed=23, build=[], rows=art(28, """
PPuPPP...PPPPPu..PPPPuPPPPPP
PPPu.....uPPPP....PPP...PPPP
PPp...p...PPP......o.....pPP
Pu..rrrr...p..PP.......PP..P
P..rr..rr....PPuP..rrr.uPP.p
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
=====..PP...rr..~~~~~~~~..PP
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
    "ch5": dict(seed=41, swap=dict(grass="highland", pine="pinehigh"), lean=.30, build=[("gate5", 15, 0, 5, ""), ("house", 1, 3, 4, "thatch")],
                rows=plan(28, 20, ("R", 9, 0, 17, 3), ("R", 0, 9, 8, 2), ("R", 11, 9, 10, 2), ("R", 24, 9, 4, 2),
                          ("=", 0, 15, 7, 2), ("=", 5, 14, 5, 2), ("=", 8, 9, 2, 6), ("=", 8, 6, 3, 4), ("=", 10, 6, 5, 1), ("=", 9, 14, 14, 2), ("=", 21, 9, 2, 6), ("=", 20, 6, 3, 4), ("=", 22, 6, 6, 2), ("=", 23, 14, 5, 1),
                          (",", 14, 4, 7, 4), ("S", 13, 4, 1, 1), ("S", 21, 4, 1, 1), ("S", 13, 7, 1, 1), ("S", 21, 8, 1, 1), ("S", 15, 8, 1, 1), ("S", 19, 8, 1, 1), ("S", 6, 5, 1, 1),
                          ("r", 12, 11, 1, 3), ("r", 12, 13, 5, 1), ("r", 24, 12, 4, 1), ("~", 13, 17, 9, 3), ("~", 15, 16, 5, 1),
                          ("r", 2, 13, 3, 1), ("r", 2, 12, 1, 1),
                          ("P", 0, 0, 3, 2), ("u", 3, 0, 1, 1), ("p", 6, 1, 1, 1), ("P", 26, 0, 2, 3), ("p", 25, 4, 1, 1), ("u", 27, 3, 1, 1), ("p", 6, 8, 1, 1), ("o", 0, 7, 1, 1), ("u", 11, 4, 1, 1), ("p", 24, 8, 1, 1),
                          ("P", 0, 18, 4, 2), ("u", 0, 17, 1, 1), ("p", 6, 18, 1, 1), ("P", 7, 19, 3, 1), ("p", 10, 17, 1, 1), ("p", 6, 12, 1, 1), ("P", 25, 18, 3, 2), ("u", 27, 17, 1, 1), ("p", 19, 12, 1, 1), ("o", 24, 16, 1, 1), ("p", 0, 12, 1, 1))),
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
    # 章節之間的商圈：旅店、武器店、道具店、教堂，最右邊出鎮
    "town": dict(seed=31, build=[("manor", 2, 0, 5, "roof"), ("house", 9, 1, 4, "roofb"), ("house", 15, 1, 4, "roofg"), ("temple", 20, 0, 7, "roofb")],
                 signs=[(6, 4, "bed"), (12, 4, "sword"), (18, 4, "potion"), (26, 4, "sun")], flags=[(8, 6, 14, 6), (14, 6, 19, 6)], rows=art(30, """
Pp.........................o.P
P.......f.....u.............uP
u............................p
.............................P
.,,,,,,.,,,,,,,,,,,,,,,,,,,,,,
,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,
,,,,,,,,l,,,,,l,,,,l,,,,,,,,,,
.x..s....bOO..s...,,,,.f....u.
P..f...p..OO....f..,,,,...p..o
PPp...f....u.....,,,,....f..PP""")),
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
    "t": dict(seed=9, tent="canvasr", build=[("house", 11, 1, 4, "roof"), ("shed", 16, 1, 2, "wood")], rows=art(19, """
PPp....f..........o
PUP..RRRR..........
Pp...RRRR....,,...l
.f..........,,,,,,,
...rrr.......,,,,,,
=....r..===...bx...
=====.====....L...S
.=======...f...ii..
..~~~~~...s......PP
.~~~~~~~~.....C..PQ
~~~~~~~~~~...p..PPP""")),
    "hall": dict(seed=17, build=[], rows=plan(18, 11, ("d", 1, 2, 16, 8), ("c", 7, 2, 4, 9), fill="D")),
}
MAPS["ch5n"] = {**MAPS["ch5"], "swap": dict(MAPS["ch5"]["swap"], wind="winddim")}  # 封印鬆動後：刻紋熄滅
SIZE = dict(house=3, manor=4, temple=4, shed=2, gate5=4)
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
                    near = [n for n in near if n in ",.=d"] or (["."] if any(n in "PUQpuo" for n in [rows[j][i] for i, j in ((x - 1, y), (x + 1, y), (x, y + 1), (x, y - 1)) if 0 <= i < len(r) and 0 <= j < len(rows)]) else [","])
                    g[y][x] = max(set(near), key=near.count)
        self.base = ["".join(r) for r in g]
        self.owner = np.full((self.h, self.w), -1)

    def own(self, row, before, w=(slice(None), slice(None))):
        """記錄這次畫上的像素屬於哪一列，之後切成前景。"""
        self.owner[w][np.abs(self.img[w] - before).sum(-1) > 0] = row

    def cellmask(self, chars):
        return np.kron(np.array([[c in chars for c in r] for r in self.base], float), np.ones((T, T))) > 0

    def paving(self):
        m0 = self.cells(CITY)
        if not m0.any():
            return
        hard = self.cellmask(CITY)
        v, gap = self.stones(13, .85, 1.15, .22, .13)
        m = self.field(CITY, 5, 5) + (self.tone - .5) * .62 > .5
        m = np.where(hard, True, m) if m0.mean() > .8 else m
        tone = self.tone
        v = np.where(gap, .13, .50 + (v - .5) * .62 + (nd.gaussian_filter(self.px, .6) - .5) * .22 + (self.noise(60) - .5) * .12)
        cr = self.noise(11, 7); crack = (np.abs(cr - .5) < .014) & (tone > .66) & ~gap  # 少數石板有裂紋
        v = np.where(crack, v - .24, v); v = np.where(np.roll(crack, 1, 0) & ~crack & ~gap, v + .08, v)
        self.img[m] = ramp("cobble", v, .12)[m]
        edge = nd.distance_transform_edt(m); indoor = self.cellmask("dDc")
        moss = m & ~indoor & (self.noise(30) + np.clip(1 - edge / 16, 0, 1) * .42 + (self.noise(6) - .5) * .5 > (.88 if "=" in "".join(self.base) or "." in "".join(self.base) else .95))
        g = moss & gap; self.img[g] = ramp("grass", .34 + (self.px - .5) * .5)[g]
        g = moss & nd.binary_dilation(gap) & ~gap & (self.px > .55); self.img[g] = ramp("grass", .52 + (self.px - .5) * .4)[g]
        for k in (1, 2): q = np.zeros_like(m); q[k:] = m[k:] & ~m[:-k]; self.img[q & ~indoor] *= SH(.78)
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
            v = v + (((x * 7 + y * 13) % 11) / 11 - .5) * .07 + (((x // 3 * 5 + y // 2 * 3) % 7) / 7 - .5) * .06
            v = np.where((y % bh == bh - 2) | (q % bw == bw - 2), v - .10, v)
            v = np.where((y % bh == 0) | (q % bw == 0), v + .15, v)
            v = np.where((y % bh == bh - 1) | (q % bw == bw - 1), .10, v)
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
                    self.img[Y0 + T:Y0 + T + 8, X0:X1] *= SH(.6)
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
                    self.img[Y0:Y0 + T, X1 + 2:X1 + 10] *= SH(.62)
                elif c == "G" and y > 0 and self.g[y - 1][x] in "W^":
                    pass
                elif c == "t":
                    self.rect(X0, Y0, X1, Y0 + T, "stone", lambda a, b: .80 - (b % 8) * .07 - (b // 8) * .035)
                x = e
        # 南北向城牆上的城門：上下各一座突出的門塔，掛王國藍旗，門板往城內敞開
        for y, r in enumerate(self.g):
            for x, c in enumerate(r):
                if c == "G" and y > 1 and self.g[y - 1][x] == "V":
                    n = 1
                    while self.g[y + n][x] == "G": n += 1
                    X0, a, b = x * T - 5, y * T, (y + n) * T
                    for top, bot in ((a - 58, a + 2), (b - 6, b + 54)):
                        k = self.img.copy()
                        self.blocks(X0, top, X0 + 50, top + 20, lum=.74, bh=10, bw=17, top=True)
                        self.blocks(X0, top + 20, X0 + 50, bot, lum=.66, bh=10, bw=17)
                        for q in range(X0, X0 + 48, 12): self.rect(q, top - 5, q + 8, top + 4, "stone", lambda i, j: .92 - j * .05 - i * .02)
                        for j in range(26):
                            for i in range(16):
                                if j > 20 and abs(i - 7.5) < (j - 20): continue
                                e = i in (0, 15) or j == 0
                                self.put(X0 + 17 + i, top + 25 + j, RAMP["gold"][3] if e or (8 < j < 17 and abs(i - 7.5) < 4 - abs(j - 12.5)) else RAMP["roofb"][3 if i < 11 else 2])
                        self.img[top - 5:bot, X0:X0 + 50] += .3  # 和原本城牆同色的磚也算塔身，描邊才不會破
                        self.ink(k)
                    self.img[a + 2:a + 9, X0:X0 + 50] *= SH(.6)
                    for yy in (a + 3, b - 15):
                        k = self.img.copy(); self.rect(X0 + 46, yy, X0 + 74, yy + 9, "wood", lambda i, j: .55 - (i % 7 == 0) * .25 - j * .03); self.ink(k)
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

    def ledge(self, ch="r"):
        """懸崖線：上下地面有高低差，地面部隊不能穿越（飛行可以）。天然崖壁：崖頂垂草、受光的崖緣、往下變暗的岩面、崖腳落影。"""
        P = {(x, y) for y, r in enumerate(self.g) for x, c in enumerate(r) if c == ch}
        if not P: return
        wx = self.x + (self.n1 - .5) * 12 + (self.n3 - .5) * 8; wy = self.y + (self.n2 - .5) * 9 + (self.n4 - .5) * 8
        m = np.zeros((self.h, self.w), bool)
        for x, y in P:
            X, Y = x * T + 20, y * T + 23
            for dx, dy in ((1, 0), (0, 1), (0, 0)):
                if (x + dx, y + dy) not in P: continue
                k = 0 if dx or dy else 2
                m |= (wx > X - 10 - k) & (wx < X + dx * T + 10 + k) & (wy > Y - 17) & (wy < Y + dy * T + 15)
        m = nd.gaussian_filter(m.astype(float), 2.2) + (self.n3 - .5) * .22 > .5
        depth = np.zeros((self.h, self.w)); run = np.zeros(self.w)  # 從崖頂往下幾像素
        for y in range(self.h):
            run = np.where(m[y], run + 1, 0); depth[y] = run
        below = np.zeros((self.h, self.w)); run = np.zeros(self.w)  # 離崖腳幾像素
        for y in range(self.h - 1, -1, -1):
            run = np.where(m[y], run + 1, 0); below[y] = run
        sh = np.zeros_like(m)
        for k in range(1, 9): sh[k:, k // 2:] |= m[:-k, :self.w - k // 2]
        self.img[sh & ~m] *= SH(.56)
        st, gap = self.stones(13, 1.1, .85, .46, .07)
        st2, gap2 = self.stones(6, .8, 1.4, .46, .12)
        rel = np.clip(depth / 26, 0, 1)
        v = .16 + st * .58 + st2 * .30 - rel * .24 + (self.px - .5) * .08
        v = np.where(gap2, v - .12, v); v = np.where(gap, .10, v)
        v = np.where(below < 4, v - .16, v)
        self.img[m] = ramp("rock", v)[m]
        self.img[m & ((below < 2) | ~np.roll(m, -1, 1))] *= SH(.66)
        hang = 4 + self.n3 * 5 + self.rng.rand(self.w)[None, :] * 5  # 崖頂的草皮蓋過邊緣垂下來
        g = m & (depth < hang)
        self.img[g] = ramp("grass", .74 - depth / 16 + (self.px - .5) * .4)[g]
        up = np.zeros_like(m); up[:-1] = m[1:]
        g = up & ~m; self.img[g] = ramp("grass", .78 + (self.px - .5) * .3)[g]
        self.img[m & (depth >= hang) & (depth < hang + 2)] = RAMP["rock"][0]
        self.img[m & (depth >= hang + 2) & (depth < hang + 4)] = RAMP["rock"][-2]
        foot = m & (below < 5) & (self.noise(8, 4) > .62)
        self.img[foot] = ramp("grass", .30 + (self.px - .5) * .5)[foot]
        self.grassm &= ~m

    def tiles(self, x, y, h, name):
        row, r = y // 6, y % 6
        q = (x + (row % 2) * 4) % 8
        n = ((x + (row % 2) * 4) // 8 * 37 + row * 91) % 17 / 17
        v = .70 - y * .30 / max(h, 1) - r * .045 + (n - .5) * .24
        return .10 if r == 5 else v - .22 if q == 0 else v

    # ---- 房屋：正面斜頂翼樓＋大片瓦頂。翼樓屋頂左亮右暗、牆面素淨、屋頂飽和 ----
    def dot(self, x, y, name, v):
        r = fine(name); self.put(x, y, r[int(np.clip(round(v * (len(r) - 1)), 0, len(r) - 1))])

    def shingle(self, u, d, v):
        """瓦片：u 沿簷方向，d 往屋脊方向的距離。每排 5px、每片 6px，隔排錯開。"""
        row, r = d // 5, d % 5; q = (u + (row % 2) * 3) % 6; n = ((u + (row % 2) * 3) // 6 * 37 + row * 91) % 17 / 17
        return v + (n - .5) * .16 - (.10 if n > .93 else 0) + (.10 if r == 4 else .03 if r == 3 else -.19 if r == 0 else 0) - (.11 if q == 0 else -.04 if q == 1 else 0)

    def slab(self, x0, x1, y0, y1, name):
        """主屋頂：正面看到的整片瓦，上緣亮脊、下緣暗簷。"""
        for y in range(y0, y1):
            for x in range(x0, x1):
                v = self.shingle(x - x0, y1 - y, .70 - (y - y0) / (y1 - y0) * .16)
                if y < y0 + 3: v = .98 - (y - y0) * .12
                if y >= y1 - 2: v = .06
                if x < x0 + 2: v += .14
                if x >= x1 - 3: v -= .28
                self.dot(x, y, name, v)

    def wall(self, x0, x1, y0, y1, wood=False):
        nz = self.noise(9, 5)
        for y in range(y0, y1):
            for x in range(x0, x1):
                Y, X = y % self.h, x % self.w
                v = .80 - (x - x0) / (x1 - x0) * .14 - max(0, 1 - (y - y0) / 10) * .44 + (self.px[Y, X] - .5) * .05 + (nz[Y, X] - .5) * .16
                if x == x0: v += .10
                if x >= x1 - 2: v -= .22
                if wood: self.dot(x, y, "thatch", v - .12 - ((x - x0) % 5 == 0) * .32 + ((x - x0) % 5 == 1) * .08 - ((x * 3 + y) % 23 == 0) * .14); continue
                k = y - y1 + 8
                if k >= 0:  # 牆腳：一塊塊有倒角的石頭
                    q = (x + (k // 4) * 5) % 10
                    self.dot(x, y, "plinth", .74 - k * .05 + (.22 if k % 4 == 0 else 0) - (.42 if q == 0 or k % 4 == 3 else -.10 if q == 1 else 0) + ((x // 10 * 7) % 5 - 2) * .04); continue
                e = min(x - x0, x1 - 1 - x); r = (y1 - y) // 6
                if e < (6 if r % 2 else 3) and y > y0 + 5:  # 轉角石
                    v = .66 - (x - x0 > 9) * .16 - ((y1 - y) % 6 == 0) * .34 + ((y1 - y) % 6 == 5) * .12 - (e == (5 if r % 2 else 2)) * .16
                    self.dot(x, y, "cobble", v); continue
                if (nz[Y, X] > .82) and (self.px[Y, X] > .35): v -= .17  # 剝落
                self.dot(x, y, "plaster", v)

    def ivy(self, x0, y0, h, w=9):
        """攀在牆角的常春藤。"""
        for _ in range(h * w // 6):
            t = self.rng.rand() ** .8; y = y0 - t * h; x = x0 + (self.rng.rand() - .5) * w * (1.25 - t) + np.sin(t * 6) * 2
            for dx, dy, v in ((0, 0, .62), (1, 0, .48), (0, 1, .40), (1, 1, .22), (-1, 0, .70)): self.dot(int(x) + dx, int(y) + dy, "leaf", v + self.rng.uniform(-.08, .12))

    def planter(self, cx, y):
        """窗台花箱。"""
        self.rect(cx - 9, y, cx + 10, y + 4, "wood", lambda a, b: .66 - b * .12)
        for x in range(cx - 9, cx + 10):
            for k in range(self.rng.randint(1, 4)): self.dot(x, y - k, "leaf", .35 + k * .16)
            if x % 3 == 0: self.put(x, y - 2 - x % 2, hexs(("f0d468", "e8785a", "f4ece0")[x // 3 % 3])[0])

    def arch(self, cx, by, w, h, door=False):
        """拱門：木框，內部全黑；door=True 是關著的木門。"""
        hw = w // 2; R = hw + 1
        for y in range(by - h - 3, by + 1):
            for x in range(-hw - 3, hw + 4):
                t = by - h + R - y
                d = np.hypot(x, max(0, t)); 
                if d > hw + 3: continue
                if d > hw: self.dot(cx + x, y, "wood", .62 if x < 0 else .38); continue
                if not door: self.put(cx + x, y, np.array([14, 11, 14.]) if y < by - 5 else np.array([30, 23, 20.])); continue
                v = .52 - (x % 5 == 0) * .24 - (x + hw) / w * .12
                if y in (by - h + 13, by - h + 14, by - 11, by - 10): v = .16
                self.dot(cx + x, y, "wood", v)
        if door: self.put(cx + hw - 4, by - h // 2 + 3, RAMP["gold"][5]); self.put(cx + hw - 4, by - h // 2 + 4, RAMP["gold"][3])
        self.rect(cx - hw - 5, by - 2, cx + hw + 6, by + 3, "stone", lambda a, b: .72 - b * .12)

    def awning(self, cx, y, name):
        """雨篷窗：半圓雨篷、暗窗、木窗台。"""
        self.lights.append([cx, y + 14, 30, "window"])
        self.rect(cx - 10, y + 3, cx + 11, y + 19, "wood", lambda a, b: np.where((a < 2) | (a > 18) | (b > 13), .5, .04))
        for i in (-4, 1): self.rect(cx + i, y + 11, cx + i + 4, y + 17, "gold", lambda a, b: .62 - b * .06)
        for j in range(10):
            w = int(13 * np.sqrt(1 - ((9 - j) / 10) ** 2)) + 1
            for i in range(-w, w + 1): self.dot(cx + i, y - 4 + j, name, .12 if j == 9 else .86 - (i + 13) / 26 * .42 - j * .02)
        self.rect(cx - 12, y + 19, cx + 13, y + 22, "wood", lambda a, b: .72 - b * .2)

    def window(self, cx, y, w=11, h=15):
        self.lights.append([cx, y + h // 2, 28, "window"])
        self.rect(cx - w // 2 - 2, y - 2, cx + w // 2 + 3, y + h + 2, "wood", lambda a, b: .30 + (a == 0) * .3)
        self.rect(cx - w // 2, y, cx + w // 2 + 1, y + h, "fire", lambda a, b: np.where((a == w // 2) | (b % 6 == 5), .0, .56 + ((a // 3 + b // 3) % 2) * .14 - b * .012))

    def rose(self, cx, cy, R=8):
        """彩繪圓窗。"""
        for j in range(-R - 2, R + 3):
            for i in range(-R - 2, R + 3):
                d = np.hypot(i, j)
                if d > R + 1.6: continue
                if d > R - .4: self.dot(cx + i, cy + j, "stone", .75 if i + j < 0 else .4); continue
                k = int((np.arctan2(j, i) + np.pi) / (np.pi / 4)) % 4
                self.put(cx + i, cy + j, np.array([30, 19, 14.]) if d < 2 or abs(d - R * .55) < .6 or i == 0 or j == 0 else RAMP[("fire", "roofb", "gold", "cloth")[k]][4])

    def dormer(self, cx, by, name):
        for y in range(17):
            w = int(y * .62)
            for x in range(-w - 2, w + 3):
                if abs(x) >= w - 1: self.dot(cx + x, by - 17 + y, name, .92 if x < 0 else .30)
                elif y > 6: self.dot(cx + x, by - 17 + y, "wood", .04 if y < 15 and abs(x) > 0 else .6)
        for x in range(12, 17):  # 落在主屋頂上的影子
            for y in range(12): 
                if x - 12 < y / 3: self.img[by - 12 + y, cx + x - 2] *= SH(.7)

    def wing(self, cx, by, w, wh, rise, L, name, wood=False):
        """朝正面突出的翼樓。屋頂沿山牆斜邊整片往後推 L 像素。回傳山牆尖的 y。"""
        h = w // 2; top = by - wh - rise; o = 4
        edge = lambda ax: top + rise * ax / h
        for x in range(h + 1, h + 9):  # 右側落影：只落在後面的牆和屋頂上，地面的影子交給 cast
            for y in range(by - wh - L // 2, by + 1):
                X = min(cx + x, self.w - 1)
                if (self.img[y, X] != self.bare[y, X]).any(): self.img[y, X] *= SH(.74)
        self.wall(cx - h, cx + h, by - wh, by + 1, wood)
        for x in range(-h, h):
            for y in range(int(edge(abs(x))), by - wh):
                v = .74 - (x + h) / w * .14 - ((x % 5 == 0) * .3 if wood else 0)
                self.dot(cx + x, y, "thatch" if wood else "plaster", v)
        for x in range(-h - o, h + o + 1):
            ax = abs(x); f = edge(ax); base = .80 if x < 0 else .40
            for y in range(int(f) - L, int(f) + 9):
                d = int(f) - y
                if d >= 0:
                    v = self.shingle(ax + (0 if x < 0 else 3), d, base - d / L * (.02 if x < 0 else -.08))
                    if ax >= h + o - 1: v = base - .22
                    if d < 2: v = base + .20
                    if d > L - 3: v = base + .14
                    if ax < 2: v = .98
                    self.dot(cx + x, y, name, v)
                elif d >= -3: self.dot(cx + x, y, "wood", (.62, .34, .10)[-d - 1])
                elif ax < h: self.img[y, cx + x] *= .55 + .05 * -d
        return top

    def finial(self, cx, y):
        """屋脊飾：小銅球與風向旗。"""
        self.rect(cx - 1, y - 13, cx + 1, y, "stone", lambda a, b: .75 - a * .3)
        for j in range(-3, 4):
            for i in range(-3, 4):
                if i * i + j * j <= 10: self.dot(cx + i, y - 4 + j, "gold", .85 - (i + j) * .08)
        for j in range(7):
            for i in range(10 - abs(j - 3)): self.dot(cx + 1 + i, y - 14 + j, "gold", .75 - i * .03)

    def cast(self, before, dx=11, dy=7):
        """落影：把建築畫好後的實際輪廓往右下推，貼著牆腳，沒有懸空的長條。"""
        m = np.abs(self.img - before).sum(-1) > 0; s = np.zeros_like(m)
        for k in range(1, dx + 1):
            j = round(k * dy / dx); s[j:, k:] |= m[:self.h - j, :self.w - k]
        s &= ~m; self.img[s] *= SH(.56)

    def house(self, cx0, cy0, wt=4, name="roof"):
        """民宅，高 3 格：瓦頂主屋＋一座翼樓。翼樓與雨篷窗左右依位置交換。"""
        X0, X1, by = cx0 * T + 3, (cx0 + wt) * T - 3, (cy0 + 3) * T - 3
        flip = (cx0 + cy0) % 2; before = self.img.copy(); self.bare = before
        y1 = by - 42; self.slab(X0, X1, y1 - 58, y1, name); self.wall(X0 + 4, X1 - 4, y1, by - 3)
        for x in range(X0 + 4, X1 - 4): self.img[y1:y1 + 4, x] *= SH(.62)
        a, b = cx0 * T + 60, cx0 * T + wt * T - 34
        if flip: a, b = 2 * cx0 * T + wt * T - a, 2 * cx0 * T + wt * T - b
        self.rect(b - 7, y1 - 70, b + 8, y1 - 44, "stone", lambda p, q: np.where(q < 5, .9, .62 - p * .02 - ((q % 6 == 5) | ((p + q // 6 * 4) % 8 == 0)) * .25))
        self.rect(b - 4, y1 - 69, b + 5, y1 - 66, "stone", lambda p, q: 0. * p)
        self.awning(b, by - 34, name); self.planter(b, by - 13); self.dormer(b, y1 - 12, name)
        self.wing(a, by, 66, 44, 30, 38, name); self.arch(a, by - 1, 26, 40, door=(cx0 % 3 != 0))
        self.ivy(X0 + 9 if a > (X0 + X1) / 2 else X1 - 9, by - 5, 34)
        for k in (-1, 1): self.rect(a + k * 23 - 3, by - 36, a + k * 23 + 4, by - 22, "wood", lambda p, q: np.where((p < 1) | (p > 5) | (q < 1) | (q > 12), .55, .05))
        self.ink(before); self.cast(before)

    def manor(self, cx0, cy0, w, name, temple=False):
        """大型建築，高 4 格：公會、莊園（數座翼樓）；temple 是中央大殿。翼樓中心對齊格子中心，門口就是那一格。"""
        X0, X1, by = cx0 * T + 3, (cx0 + w) * T - 3, (cy0 + 4) * T - 3
        before = self.img.copy(); self.bare = before
        y1 = by - 56; self.slab(X0, X1, y1 - (74 if not temple else 48), y1, name); self.wall(X0 + 4, X1 - 4, y1, by - 8)
        self.img[y1:y1 + 5, X0 + 4:X1 - 4] *= SH(.62)
        c = cx0 * T + w * T // 2; mid = lambda i: cx0 * T + i * T + T // 2
        if temple:
            for i in range(w):
                x = mid(i)
                if abs(x - c) < 84: continue
                self.window(x, by - 44, 9, 22); self.dormer(x, y1 - 14, name)
            t = self.wing(c, by, 132, 66, 58, 40, name); self.arch(c, by - 1, 34, 52, door=True); self.rose(c, t + 48, 11)
            for k in (-1, 1): self.window(c + k * 44, by - 52, 9, 24)
            self.finial(c, t - 39)
        else:
            at = [1, (w - 1) // 2, w - 2]; m = 1
            for p, q in zip(at, at[1:]):
                if q - p < 3: continue
                x = (mid(p) + mid(q)) // 2; self.dormer(x, y1 - 16, name)
            for n, i in enumerate(at):
                if n == m: continue
                self.wing(mid(i), by - 3, 58, 48, 28, 50, name); self.awning(mid(i), by - 42, name); self.planter(mid(i), by - 21)
            t = self.wing(mid(at[m]), by, 66, 56, 34, 56, name); self.arch(mid(at[m]), by - 1, 28, 46); self.rose(mid(at[m]), t + 27, 6)
            self.finial(mid(at[m]), t - 54)
        self.ink(before); self.cast(before)

    def shed(self, cx0, cy0):
        """茅草木棚：同樣的斜頂做法，木板牆。"""
        X, by = (cx0 + 1) * T, (cy0 + 2) * T - 4
        b = self.img.copy(); self.bare = b
        self.wing(X, by, 58, 26, 26, 30, "thatch", wood=True)
        self.rect(X - 9, by - 27, X + 10, by, "wood", lambda p, q: np.where((p < 2) | (p > 16) | (q < 2), .6, .04))
        self.ink(b); self.cast(b, 9, 6)

    def logs(self, X, by):
        self.shadow(X + 44, by - 2, 38, 8)
        b = self.img.copy()
        for ox, oy in ((2, 0), (26, 0), (50, 0), (14, -13), (38, -13)):
            for j in range(-7, 8):
                for i in range(-13, 14):
                    if (i / 13) ** 2 + (j / 7.2) ** 2 <= 1:
                        end = i < -5
                        d = ((i + 9) / 4.) ** 2 + (j / 6.5) ** 2
                        v = (.96 if d < .12 else .66 if d < .30 else .88 if d < .55 else .60 if d < .8 else .80) if end and d < 1.1 else .60 - j / 7 * .34 - ((i * 5 + j * 3) % 13 == 0) * .20 - (abs(j) % 3 == 2) * .07
                        self.dot(X + 14 + ox + i, by - 8 + oy + j, "wood", v)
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
        self.img[by:by + 4, X:X + 40] *= SH(.65)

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
        self.ink(before); self.cast(before)
        for s in (-1, 1):
            for k in range(26):
                x = X + s * (3 + k * .62); y = Y - 30 + (k - 5) ** 2 * .075
                self.put(int(x), int(y), RAMP["water"][5]); self.put(int(x), int(y) + 1, np.array([214, 228, 240.]))

    def lamp(self, cx, by):
        self.lights.append([cx, by - 50, 74, "lamp"])
        self.shadow(cx + 4, by - 2, 9, 4)
        b = self.img.copy()
        self.rect(cx - 5, by - 5, cx + 5, by, "stone", lambda a, q: .5 - a * .03)
        self.rect(cx - 1, by - 44, cx + 2, by - 4, "stone", lambda a, q: .45 - a * .12)
        self.rect(cx - 6, by - 58, cx + 7, by - 43, "gold", lambda a, q: np.where((a == 0) | (a == 12) | (q == 0) | (q == 14), .1, .95 - np.abs(a - 6) * .05))
        self.rect(cx - 8, by - 61, cx + 9, by - 57, "stone", lambda a, q: .3 + 0 * a)
        self.ink(b)

    def bunting(self, x0, y0, x1, y1):
        """慶典彩旗：兩根路燈的燈頂之間拉一條下垂的繩子，掛三角旗。畫在前景，人從底下走過。"""
        ax, ay, bx, by = x0 * T + 28, y0 * T + 37 - 52, x1 * T + 12, y1 * T + 37 - 52
        b = self.img.copy(); n = int(bx - ax)
        yy = lambda i: int(ay + (by - ay) * i / n + np.sin(i / n * np.pi) * (5 + n * .035))
        for i in range(n + 1): self.put(ax + i, yy(i), RAMP["wood"][1])
        for k, i in enumerate(range(6, n - 10, 13)):
            r = RAMP[("cloth", "gold", "roofb", "canvasw", "leaf")[k % 5]]
            for j in range(9):
                w = 4 - j // 2
                for q in range(-w, w + 1): self.put(ax + i + 4 + q, yy(i + 4) + 1 + j, r[int(np.clip(len(r) - 2 - (q > 1) - j // 4, 0, len(r) - 1))])
        self.ink(b)
        for r in sorted({y0, y1}): self.own(r, b)

    def stall(self, X, by):
        self.shadow(X + 24, by - 2, 24, 8)
        b = self.img.copy()
        self.rect(X + 3, by - 22, X + 37, by - 2, "wood", lambda a, q: .5 - (a % 8 == 0) * .25 - q * .01)
        for i, n in enumerate(("cloth", "gold", "leaf", "cloth", "gold")):
            self.rect(X + 5 + i * 6, by - 27, X + 11 + i * 6, by - 20, n, lambda a, q: .75 - np.abs(a - 2) * .1 - q * .05)
        for k in (3, 34): self.rect(X + k, by - 46, X + k + 3, by - 20, "wood", lambda a, q: .5 - a * .1)
        self.rect(X, by - 58, X + 40, by - 42, "cloth", lambda a, q: np.where(a // 8 % 2 == 0, .62, .98) - q * .015 - (q > 12) * .2)
        self.ink(b)

    def signpost(self, cx, by, kind):
        """店家招牌：木柱、橫桿、吊著一塊漆成深色的木板，板上是浮雕金的圖案（和介面圖示同一套外形）。"""
        import icons
        self.shadow(cx + 4, by - 2, 9, 4); b = self.img.copy()
        self.rect(cx - 2, by - 62, cx + 3, by, "wood", lambda a, q: .72 - a * .13 - (q % 9 == 0) * .15)
        self.rect(cx - 4, by - 5, cx + 5, by, "stone", lambda a, q: .55 - a * .04)
        self.rect(cx - 3, by - 60, cx + 34, by - 56, "wood", lambda a, q: .80 - q * .16)
        for x in (cx + 9, cx + 29):
            for y in range(by - 56, by - 51): self.put(x, y, RAMP["stone"][1 + y % 2 * 2])
        x0, y0, W, H = cx + 4, by - 51, 30, 29
        self.rect(x0, y0, x0 + W, y0 + H, "wood", lambda a, q: np.where((a < 2) | (q < 2), .92, np.where((a > W - 3) | (q > H - 3), .30, .16 + (q % 7 == 0) * -.08)))
        p = icons.Pen(22); getattr(icons, kind)(p); v, c = icons.relief(np.asarray(p.im) > 128, 22)
        for y in range(22):
            for x in range(22):
                if c[y, x] > .46: self.put(x0 + 4 + x, y0 + 4 + y, icons.RAMP_G[int(np.clip(round(v[y, x] * 8), 1, 8))])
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

    def tent(self, X, by, name="canvasb"):
        """圓頂帳篷：直條紋帆布、荷葉邊、往兩側拉開的門簾，裡面全黑。"""
        X += 40; self.shadow(X + 8, by - 3, 44, 10); b = self.img.copy(); top = by - 74; rim = by - 42
        col = lambda t: name if int(np.floor((t + 1) * 3.5)) % 2 == 0 else "canvasw"  # 七條
        for y in range(rim - 2, by + 1):  # 下半：外撇的布簾
            k = (y - rim) / (by - rim); w = 25 + 12 * max(k, 0) ** 1.8; gap = 6 + 9 * max(k, 0) ** .7
            for x in range(int(-w), int(w) + 1):
                if abs(x) < gap: self.put(X + x, y, np.array([16, 13, 16.]) if y < by - 5 else np.array([38, 28, 22.])); continue
                t = (abs(x) - gap) / (w - gap); v = .74 - (x > 0) * .20 + np.sin(t * 9 + (x > 0)) * .13 - k * .08
                if abs(x) < gap + 1.5: v = .12
                self.dot(X + x, y, name if .30 < t < .68 else "canvasw", v)
        for y in range(top, rim + 5):  # 圓頂
            q = min(1, (rim - y) / (rim - top)); w = 29 * np.sqrt(max(0, 1 - max(q, 0) ** 2.2)) + 1
            for x in range(int(-w), int(w) + 1):
                t = np.clip(x / w, -.999, .999); s = np.arcsin(t) / (np.pi / 2)
                if y > rim + 1 + 3 * abs(np.cos((s + 1) * 3.5 * np.pi)): continue  # 荷葉邊
                v = .90 - (t + 1) * .27 - max(0, .5 - q) * .22
                if abs(((s + 1) * 3.5) % 1) < .07: v -= .22
                if y == rim - 2: v = .16
                self.dot(X + x, y, col(s), v)
        self.rect(X - 1, top - 12, X + 1, top + 1, "wood", lambda p, q: .7 - p * .3)
        for j in range(7):
            for i in range(11 - j): self.dot(X + 1 + i, top - 12 + j, name, .75 - i * .03)
        for k in (-1, 1):  # 拉繩與木樁
            for i in range(9): self.put(X + k * (37 + i), by - 14 + i + i // 2, RAMP["thatch"][3])
        self.ink(b)

    def campfire(self, X, by):
        m = ((self.x - X - 20) / 34) ** 2 + ((self.y - by + 12) / 20) ** 2 < 1 + (self.n3 - .5) * .5
        self.img[m] = ramp("dirt", .42 + (self.px - .5) * .3)[m]
        for k in range(10):
            a = k / 10 * 6.283
            self.pebble(int(X + 20 + np.cos(a) * 17), int(by - 11 + np.sin(a) * 9), 3)
        self.rect(X + 10, by - 14, X + 31, by - 10, "wood", lambda a, q: .4 - q * .08)
        self.rect(X + 13, by - 11, X + 28, by - 7, "wood", lambda a, q: .3 - q * .06)

    def swirl(self, cx, cy, r):
        """風的刻紋：一道往內捲的單線。"""
        for i in range(int(r * 22)):
            t = i / (r * 22); a = t * 2.6 * 2 * np.pi - .6; q = r * (1 - t * .86)
            x, y = cx + np.cos(a) * q, cy + np.sin(a) * q
            self.put(int(round(x)), int(round(y)), RAMP["wind"][2])
        for i in range(int(r * .8)): self.put(int(cx + r * .8 + i), int(cy - r * .52 - i * .1), RAMP["wind"][2])

    def rock(self, x0, x1, y0, y1, seed=0):
        """一塊粗鑿的石頭：左亮右暗，上緣受光，邊緣不規則。"""
        n = self.noise(9, 12); self.chip = self.noise(5)
        for y in range(y0, y1):
            q = (y - y0) / max(1, y1 - y0)
            a = x0 + max(0, 5 - (y - y0)) * .9 + (n[y % self.h, x0 % self.w] - .5) * 4
            b = x1 - max(0, 4 - (y - y0)) * 1.1 + (n[y % self.h, x1 % self.w] - .5) * 4
            for x in range(int(a), int(b)):
                t = (x - a) / max(1, b - a)
                k = self.chip[y % self.h, x % self.w]; v = .82 - t * .42 - q * .16 + (k - self.chip[(y + 1) % self.h, (x + 1) % self.w]) * .8 + (k - .5) * .10 + (self.px[y % self.h, x % self.w] - .5) * .07 - (abs(k - .5) < .02) * .14
                if y < y0 + 3: v += .16
                self.dot(x, y, "stone", v)

    def menhir(self, cx, by):
        self.shadow(cx + 9, by - 3, 18, 7); b = self.img.copy()
        self.rock(cx - 11, cx + 12, by - 56, by)
        self.ink(b); self.swirl(cx, by - 34, 7); self.lights.append([cx, by - 34, 30, "rune"])
        for k in range(9):  # 石腳的草
            x = cx - 12 + k * 3
            for j in range(self.rng.randint(2, 6)): self.put(x, by - j, RAMP["grass"][4 if j else 2])

    def windgate(self, cx0, cy0, w):
        """風門：嵌在岩壁裡的古石門，兩根立柱、一根橫樑，門扇是整塊石板。"""
        X0, X1, by = cx0 * T + 6, (cx0 + w) * T - 6, (cy0 + SIZE["gate5"]) * T - 4
        b = self.img.copy(); top = cy0 * T + 26; c = (X0 + X1) // 2
        self.blocks(X0 + 30, top + 26, X1 - 30, by - 6, "stone", 200, 400, .34)
        self.rect(c - 1, top + 30, c + 1, by - 6, "stone", lambda p, q: 0. * p)
        for x in (X0 + 30, X1 - 36): self.rect(x, top + 30, x + 6, by - 6, "stone", lambda p, q: 0. * p + .06)
        self.rect(X0 + 30, top + 30, X1 - 30, top + 38, "stone", lambda p, q: .02 + q * .02)
        for a in (X0, X1 - 32): self.rock(a, a + 32, top + 24, by)
        self.rock(X0 - 5, X1 + 5, top, top + 32)
        for k in range(3): self.rect(X0 + 22 - k * 6, by - 6 + k * 3, X1 - 22 + k * 6, by - 3 + k * 3, "stone", lambda p, q: .82 - q * .16)
        self.ink(b); self.cast(b, 7, 5)
        self.lights.append([c, (top + by) // 2 + 14, 80, "rune"]); self.swirl(c, (top + by) // 2 + 14, 24); self.swirl(X0 + 16, top + 60, 7); self.swirl(X1 - 16, top + 60, 7)
        for k in (-54, -27, 27, 54): self.swirl(c + k, top + 17, 6)

    def build(self, houses):
        full, self.g = self.g, self.base
        self.terrain()
        self.paving()
        self.g = full
        self.walls()
        if any("B" in r for r in self.g): pass
        self.ledge()
        obj = [((cy + SIZE[k]) * T, k, cx, cy, w, n) for k, cx, cy, w, n in houses]
        for y, r in enumerate(self.g):
            for x, c in enumerate(r):
                if c in "fpuoPUQlsbxCFLiS" or (c == "O" and r[x - 1] != "O" and self.g[y - 1][x] != "O"):
                    obj.append(((y + 1) * T - 3, c, x, y, 0, ""))
        obj += [((y + 1) * T - 3, "sign", x, y, 0, k) for x, y, k in getattr(self, "signs", [])]
        for o in sorted(obj, key=lambda o: (o[0], o[2])):
            by, c, x, y = o[:4]
            cx = x * T + T // 2
            w = self.local(cx - 100, by - 110, cx + 110, by + 24) if len(c) == 1 else (slice(None), slice(None))
            before = self.img[w].copy()
            if c == "house":
                self.house(x, y, o[4], o[5])
            elif c in ("manor", "temple"): self.manor(x, y, o[4], o[5], c == "temple")
            elif c == "shed": self.shed(x, y)
            elif c == "sign": self.signpost(cx, by, o[5])
            elif c == "gate5": self.windgate(x, y, o[4])
            elif c == "L": self.logs(x * T, by)
            elif c == "i": self.palisade(x * T, by)
            elif c in "PUQ": self.grove(cx, by, ("pine", "pineb", "pineo")["PUQ".index(c)])
            elif c == "f": self.leaf_tree(cx, by, self.rng.uniform(.84, .88))
            elif c in "puo": self.pine(cx, by, self.rng.uniform(.79, .83), ("pine", "pineb", "pineo")["puo".index(c)])
            elif c == "l": self.lamp(cx, by)
            elif c == "S": self.menhir(cx, by)
            elif c == "s": self.stall(x * T, by)
            elif c == "b": self.barrel(x * T, by)
            elif c == "x": self.crate(x * T, by)
            elif c == "C": self.tent(x * T, by, self.tentc)
            elif c == "F": self.campfire(x * T, by)
            elif c == "O": self.fountain(x, y)
            if c == "sign" or c in "fpuoPUQlsCiS": self.own(y, before, w)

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
    keep = dict(RAMP)
    for k, v in d.get("swap", {}).items(): RAMP[k] = RAMP[v]
    b = CBaker(rows, d["seed"]); b.lean = d.get("lean", 0); b.tentc = d.get("tent", "canvasb"); b.signs = d.get("signs", [])
    b.build(d["build"])
    for f in d.get("flags", []): b.bunting(*f)
    im = b.image(); RAMP.update(keep)
    im.save(f"{out}/{name}.png")
    # 遊戲裡會動的部分：灰階＝水面（值＝離岸距離×6）；燈光點另存
    clear = b.wet & (np.abs(b.img - b.water0).sum(-1) < 1)
    fx = np.zeros((b.h, b.w), "uint8"); fx[clear] = np.clip(b.shore[clear] * 6, 1, 255)
    if clear.any(): Image.fromarray(fx, "L").save(f"{out}/{name}_water.png")
    if name != "ch5n": json.dump([[int(p) if not isinstance(p, str) else p for p in l] for l in b.lights], open(f"{out}/{name}_lights.json", "w"))
    else: json.dump([[int(p) if not isinstance(p, str) else p for p in l] for l in b.lights if l[3] != "rune"], open(f"{out}/{name}_lights.json", "w"))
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
    for n in sys.argv[2:] or [n for n in MAPS if n != "t"]: make(n, out)  # t：試畫材質用的小地圖
