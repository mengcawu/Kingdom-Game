"""第 01 鏡：把五個圓盤裡的彩色圖案換成古老的單線刻紋（空、火、水、地、風）。
用法：python3 tools/intro_runes.py <原圖> <輸出資料夾>　→ intro_01.webp、runes.png（刻紋遮罩，供遊戲端點亮）"""
import sys
import cv2, numpy as np
from math import cos, sin, pi
src, out = sys.argv[1:3]
from PIL import Image
a = cv2.cvtColor(np.array(Image.open(src).convert("RGB").resize((2000, 1125), Image.LANCZOS)), cv2.COLOR_RGB2BGR).astype(np.float32)
H, W = a.shape[:2]
C = {"void": (1001, 178), "fire": (1389, 446), "water": (1253, 890), "earth": (749, 890), "wind": (610, 446)}  # 順時針
R = 126

def arc(cx, cy, r0, r1, t0, t1, n=70): return [(cx + (r0 + (r1 - r0) * i / n) * cos(t0 + (t1 - t0) * i / n), cy + (r0 + (r1 - r0) * i / n) * sin(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]
def bz(*p, n=50):
    q = []
    for i in range(n + 1):
        t = i / n; b = [np.array(x, float) for x in p]
        while len(b) > 1: b = [b[k] * (1 - t) + b[k + 1] * t for k in range(len(b) - 1)]
        q.append(tuple(b[0]))
    return q
mir = lambda p: [(-x, y) for x, y in p]
d = pi / 180
fr = bz((.06, .88), (.92, .62), (.78, .02), (.56, -.46)) + bz((.56, -.46), (.46, -.12), (.24, -.06), (.17, -.34)) + bz((.17, -.34), (.12, -.62), (.02, -.78), (-.16, -.98))
G = {
    "void": [arc(0, 0, .80, .80, -68 * d, 68 * d), arc(0, 0, .80, .80, 112 * d, 248 * d), arc(0, 0, .40, .40, 0, 2 * pi), [(0, -.98), (0, -.60)], [(0, .60), (0, .98)]],
    "fire": [bz((-.10, .88), (-.86, .60), (-.44, -.14), (-.16, -.98)), fr, arc(.06, .40, .04, .27, -.2 * pi, 2.3 * pi), bz((-.52, .84), (-1.02, .50), (-.92, .02), (-.70, -.36))],
    "water": [[(x / 40 * .88, .11 * sin(x / 40 * pi * 2.0) + y) for x in range(-40, 41)] for y in (.36, .70)] + [bz((-.90, .04), (-.50, .06), (-.24, .02), (-.24, -.36)) + arc(.18, -.36, .42, .05, -pi, 1.6 * pi), bz((.34, .10), (.50, .14), (.72, .10), (.90, -.06))],
    "earth": [[(-.80, .56), (-.80, -.72), (.80, -.72), (.80, .40), (-.44, .40), (-.44, -.36), (.44, -.36), (.44, .06), (-.08, .06)], [(-.62, .82), (.62, .82)]],
    "wind": [arc(.36, -.30, .04, .46, -.4 * pi, 2.75 * pi)[::-1], arc(-.36, .30, .04, .46, .6 * pi, 3.75 * pi)[::-1], bz((.36 + .46 * cos(2.75 * pi), -.30 + .46 * sin(2.75 * pi)), (-.10, .12), (.10, -.12), (-.36 + .46 * cos(3.75 * pi), .30 + .46 * sin(3.75 * pi))), bz((-.84, -.30), (-.70, -.66), (-.42, -.80), (-.16, -.84)), bz((.84, .30), (.70, .66), (.42, .80), (.16, .84))],
}
rng = np.random.RandomState(4)
SS = 3  # 超取樣
def glyph(n):
    s = 2 * R * SS; m = np.zeros((s, s), np.uint8)
    for p in G[n]:
        q = np.array(p) * R * .92 * SS + s / 2
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.arange(0, L[-1], 2.0)
        x = np.interp(t, L, q[:, 0]); y = np.interp(t, L, q[:, 1])
        wob = np.interp(t, np.arange(0, L[-1] + 60, 45), rng.uniform(-1, 1, len(np.arange(0, L[-1] + 60, 45))))
        closed = np.hypot(*(q[0] - q[-1])) < 3
        for i in range(len(t)):  # 兩端收尖，粗細不勻，像鑿出來的
            e = 1 if closed else min(1, .45 + min(t[i], L[-1] - t[i]) / (26 * SS))
            cv2.circle(m, (int(x[i] + wob[i] * 2.2), int(y[i] + wob[::-1][i] * 2.2)), max(1, int((6.4 + wob[i] * .9) * e * SS)), 255, -1)
    nz = cv2.GaussianBlur(rng.randn(s, s).astype(np.float32), (0, 0), 5); nz /= nz.std()
    f = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 3) + nz * .10  # 風化的毛邊
    return cv2.resize(((f > .5) * 255).astype(np.uint8), (2 * R, 2 * R), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

M = np.zeros((H, W), np.float32); hole = np.zeros((H, W), np.uint8)
for n, (x, y) in C.items():
    cv2.circle(hole, (x, y), 143, 255, -1); M[y - R:y + R, x - R:x + R] = np.maximum(M[y - R:y + R, x - R:x + R], glyph(n))
# 石面：明暗取自圓盤邊緣，質感取自中央的空白石盤
low = a.copy(); sm = cv2.resize(a, (500, 281)).astype(np.uint8); hm = cv2.resize(hole, (500, 281), interpolation=cv2.INTER_NEAREST)
fill = cv2.resize(cv2.GaussianBlur(cv2.inpaint(sm, cv2.dilate(hm, np.ones((3, 3))), 9, cv2.INPAINT_TELEA), (0, 0), 9), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
hi = a - cv2.GaussianBlur(a, (0, 0), 14)
k = cv2.GaussianBlur((hole > 0).astype(np.float32), (0, 0), 2.0)
for i, (n, (x, y)) in enumerate(C.items()):
    r = 150; yy, xx = np.mgrid[-r:r, -r:r]
    t = np.roll(hi[565 - r:565 + r, 985 - r:985 + r], (0, 0), (0, 1)); t = np.rot90(t, i % 4).copy()
    t = np.clip(t, -26, 22)
    blk = fill[y - r:y + r, x - r:x + r] * .93 + t * .75
    w = k[y - r:y + r, x - r:x + r, None]; a[y - r:y + r, x - r:x + r] = a[y - r:y + r, x - r:x + r] * (1 - w) + blk * w
for x, y in C.values():  # 內圈的輪廓線重描一次
    ln = np.zeros((H * 2, W * 2), np.uint8); cv2.circle(ln, (x * 2, y * 2), 283, 255, 6, cv2.LINE_AA); ln = cv2.resize(ln, (W, H), interpolation=cv2.INTER_AREA)[..., None] / 255 * .85
    a = a * (1 - ln) + np.array([18, 24, 34], np.float32) * ln
# 刻痕：靠近火把那一側的槽壁在陰影裡，另一側邊緣受光；硬邊兩階
yy, xx = np.mgrid[:H, :W].astype(np.float32); vx, vy = 1625 - xx, 640 - yy; l = np.hypot(vx, vy) + 1; vx /= l; vy /= l
sh = lambda s: cv2.remap(M, xx + vx * s, yy + vy * s, cv2.INTER_LINEAR)
deep = np.clip(M - sh(5.0), 0, 1); rim = np.clip(cv2.remap(M, xx + vx * 3.2, yy + vy * 3.2, cv2.INTER_LINEAR) - M, 0, 1)
o = a * (1 - M[..., None] * .42)
o = o * (1 - deep[..., None] * .48)
edge = np.clip(cv2.dilate(M, np.ones((3, 3))) - cv2.erode(M, np.ones((3, 3))), 0, 1)[..., None]
o = o * (1 - edge * .35) + np.array([14, 20, 30], np.float32) * edge * .35
near = np.clip(1.5 - l / 900, .35, 1)[..., None]
o = o + rim[..., None] * near * np.array([46, 74, 92], np.float32)
o = np.clip(o, 0, 255).astype(np.uint8)
Image.fromarray(cv2.cvtColor(o, cv2.COLOR_BGR2RGB)).save(out + "/intro_01.webp", quality=95)
Image.fromarray((M * 255).astype(np.uint8)).save(out + "/runes.png", optimize=True)
