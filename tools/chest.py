"""寶箱（關、開）：手繪像素，36×30。矮寬箱身、弧面箱蓋、藍漆面板、黃銅包角與鎖片。輸出 game/assets/ui/ic_chest*.png"""
import os
import numpy as np
from PIL import Image
U = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/assets/ui/")
H = lambda s: [tuple(bytes.fromhex(c)) + (255,) for c in s.split()]
INK = H("140e12")[0]; B = H("141c44 20326c 2f4a96 4568b8 6c8ed6"); G = H("4a2c10 805018 bc8428 e6b84c fbe69a"); W = H("24140c 3c2412 5a381c 7a5028")
def new(): return np.zeros((32, 36, 4), "uint8")
def box(o, x0, y0, x1, y1, c): o[y0:y1, x0:x1] = c
def base(o, y0):
    box(o, 1, y0, 35, 31, INK); box(o, 2, y0 + 1, 34, 30, B[1])
    for y in range(y0 + 1, 30): o[y, 6:30] = B[2] if y < y0 + 4 else B[1]
    o[y0 + 1, 6:30] = B[3]; o[y0 + 5, 6:30] = B[0]
    box(o, 2, 28, 34, 30, G[2]); o[28, 2:34] = G[3]; o[29, 2:34] = G[1]                       # 底邊銅條
    for x in (2, 30):
        box(o, x, y0 + 1, x + 4, 30, G[2]); o[y0 + 1:30, x] = G[3 if x == 2 else 2]; o[y0 + 1:30, x + 3] = G[1]  # 包角
        o[y0 + 3, x + 1] = o[26, x + 1] = G[4]
def lid(o, y0, h, shut):
    for y in range(h):  # 上窄下寬的弧面
        i = max(0, 3 - y); box(o, 1 + i, y0 + y, 35 - i, y0 + y + 1, INK)
        if 0 < y < h - 1:
            v = 4 if y in (2, 3) else 3 if y < h * .5 else 2 if y < h * .8 else 1
            o[y0 + y, 2 + i:34 - i] = B[v]; o[y0 + y, 9:15] = B[min(4, v + 1)]
            o[y0 + y, 2 + i:6 + i // 2] = G[3 if y < h * .5 else 2]; o[y0 + y, 30 - i // 2:34 - i] = G[2 if y < h * .5 else 1]
    o[y0 + 1, 5:31] = G[3]; o[y0 + h - 2, 2:34] = G[2]; o[y0 + h - 3, 2:34] = G[4] if shut else G[3]
c = new(); base(c, 17); lid(c, 4, 15, True)
box(c, 14, 15, 22, 24, INK); box(c, 15, 16, 21, 23, G[2]); c[16, 15:21] = G[4]; c[16:23, 15] = G[3]; c[22, 15:21] = G[1]; box(c, 17, 18, 19, 21, INK)
Image.fromarray(c).save(U + "ic_chest.png")
o = new(); lid(o, 0, 12, False); box(o, 3, 11, 33, 19, INK); box(o, 4, 12, 32, 19, W[0]); o[12, 4:32] = W[1]
for x, y in ((8, 16), (11, 15), (15, 16), (19, 15), (23, 16), (27, 16), (13, 17), (21, 17)): box(o, x - 1, y, x + 2, 19, G[2]); o[y, x - 1:x + 2] = G[4]
base(o, 18); Image.fromarray(o).save(U + "ic_chest_open.png")
