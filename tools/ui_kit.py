"""介面框飾：python3 tools/ui_kit.py → game/assets/ui/k_*.png。全部自己畫，九宮格拉伸用。
k_panel 大面板框、k_slim 細框、k_tile 底紋、k_btn[_on|_off] 選單鈕、k_band 對話帶上緣、k_name 名牌、k_cur 游標角、k_glow 光暈、k_arrow 指標"""
import os
import numpy as np
from PIL import Image
U = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/assets/ui/")
hx = lambda s: np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in s.split()], float)
G = hx("1a0f08 3c220c 63400f 8c6020 b4883a d8b058 f0d68a fff2c0")
N = hx("08080e 0f1220 161c30 1e2742 2a3658 3a4a74")


def save(im, n): Image.fromarray(np.clip(im, 0, 255).astype("uint8"), "RGBA").save(U + n + ".png"); print(n, im.shape[1], im.shape[0])
def new(w, h): return np.zeros((h, w, 4))
def px(im, y, x, c, a=255): im[y, x, :3] = c; im[y, x, 3] = a


def frame(w, h, prof):
    """倒角邊框：prof 由外往內，每層 (左上色階, 右下色階)。"""
    im = new(w, h); y, x = np.mgrid[0:h, 0:w]
    e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); tl = np.minimum(x, y) == e
    for k, (a, b) in enumerate(prof):
        m = e == k; im[m, :3] = np.where(tl[m][:, None], G[a], G[b]); im[m, 3] = 255
    return im


def stamp(im, rows, x0, y0, flipx=False, flipy=False):
    """字元圖：0～7 金色階、# 近黑、* 藍寶石亮、o 藍寶石、. 透明"""
    a = [list(r) for r in rows]
    if flipx: a = [r[::-1] for r in a]
    if flipy: a = a[::-1]
    for j, r in enumerate(a):
        for i, c in enumerate(r):
            if c == ".": continue
            px(im, y0 + j, x0 + i, {"#": np.array([10, 8, 12]), "*": np.array([176, 214, 250]), "o": np.array([54, 96, 184]), "q": np.array([26, 44, 104])}.get(c) if c in "#*oq" else G[int(c)])


def corner(im, fx, fy):
    """L 形金牌，中間嵌一顆藍寶石；亮面固定在左上。"""
    n = 13; W = im.shape[1]
    for j in range(n):
        for i in range(n):
            if i > 6 and j > 6 and i + j > 14 or i + j > 18: continue
            edge = i == 0 or j == 0 or i + j in (17, 18) and (i > 9 or j > 9) or (i > 6 and j > 6 and i + j == 14) or (i == n - 1 or j == n - 1)
            if (i > 8 and j > 5) or (j > 8 and i > 5):
                continue
            if (i > 8 and j == 5) or (j > 8 and i == 5) or (i in (8,) and j > 5 and j > 7) or (j == 8 and i > 7): edge = True
            X, Y = (W - 1 - i if fx else i), (W - 1 - j if fy else j)
            up = (j <= 2 and not fy) or (i <= 2 and not fx) or (fy and 4 <= j <= 7 and i > 8)
            d = abs(i - 4.5) + abs(j - 4.5)
            if edge: c = G[0]
            elif d <= 3: sh = (X % W - (W - 5.5 if fx else 4.5)) + (Y % W - (W - 5.5 if fy else 4.5)); c = np.array([[206, 230, 255], [104, 154, 232], [50, 90, 180], [24, 42, 108]][int(np.clip((sh + 3) // 2, 0, 3))])
            elif d <= 4: c = G[1]
            else: c = G[6 if up else 3 if (fx and i <= 1) or (fy and j <= 1) else 4]
            px(im, Y, X, c)


im = frame(48, 48, [(0, 0), (6, 4), (4, 2), (1, 1), (0, 0)])
for fx in (0, 1):
    for fy in (0, 1): corner(im, fx, fy)
save(im, "k_panel")
im = frame(24, 24, [(0, 0), (5, 3), (2, 1), (0, 0)])
for y, x in ((1, 1), (1, 20), (20, 1), (20, 20)):
    for j in range(-1, 3):
        for i in range(-1, 3):
            if (j in (-1, 2)) and (i in (-1, 2)): continue
            px(im, y + j, x + i, G[0] if j in (-1, 2) or i in (-1, 2) else G[7 - i - j - (y > 9)])
save(im, "k_slim")
# 底紋：菱格織錦，節點一朵小花
im = new(24, 24)
for y in range(24):
    for x in range(24):
        a, b = (x + y) % 24, (x - y) % 24
        if a == 0 or b == 0: px(im, y, x, (150, 176, 232), 16)
        if a == 1 or b == 23: px(im, y, x, (0, 0, 0), 34)
        d = min(abs(x - 12) + abs(y - 12), abs(x % 24) + abs(y % 24), abs(24 - x) + abs(24 - y), abs(24 - x) + y, x + abs(24 - y))
        if d == 3: px(im, y, x, (170, 194, 240), 26)
        if d == 1: px(im, y, x, (190, 160, 100), 34)
save(im, "k_tile")


def button(name, a, b, rim):
    """選單鈕：兩端收成菱形尖，中間一顆寶石。"""
    w, h = 64, 28; im = new(w, h); y, x = np.mgrid[0:h, 0:w]
    dx = np.minimum(x, w - 1 - x); cy = np.abs(y - (h - 1) / 2)
    e = np.minimum(np.minimum(y, h - 1 - y), np.floor(dx - np.clip(cy - 6, 0, 99) * .8 - 5)); top = y < h / 2  # 左右斜切
    ins = e >= 0; t = y / (h - 1)
    im[ins, :3] = (np.array(a) * (1 - t)[..., None] + np.array(b) * t[..., None])[ins]; im[ins, 3] = 255
    g = ins & (e >= 3) & (y < h * .46); im[g, :3] = im[g, :3] * .90 + 255 * .10 * np.array([1, .96, .86])
    for k, (p, q) in enumerate(((0, 0), rim, (rim[0] - 2, max(rim[1] - 2, 0)), (0, 0))):
        m = ins & (e == k); im[m, :3] = np.where(top[m][:, None], G[p], G[q])
    save(im, name)


def gem(name, on):
    im = new(13, 13); rim = (5, 3) if on else (3, 2)
    for j in range(-6, 7):
        for i in range(-6, 7):
            d = abs(i) + abs(j)
            if d > 6: continue
            c = G[0] if d == 6 else G[rim[0] + on] if d >= 4 and j < 0 else G[rim[1]] if d >= 4 else None
            if c is None: c = np.array([[210, 232, 255], [96, 146, 226], [44, 82, 168], [22, 40, 100]][min(3, d + (j + i > 0) + (j + i > -2))]) if on else np.array([60, 62, 72])
            px(im, 6 + j, 6 + i, c)
    save(im, name)


gem("k_gem", 1); gem("k_gem_off", 0)
button("k_btn", (38, 46, 78), (14, 17, 32), (5, 3))
button("k_btn_on", (150, 84, 34), (74, 34, 16), (7, 5))
button("k_btn_off", (38, 38, 46), (20, 20, 26), (3, 2))
# 對話帶上緣：連續的捲草紋，32px 循環
im = new(32, 9)
for x in range(32):
    for y, c in ((0, 0), (1, 6), (2, 4), (3, 1), (7, 3), (8, 0)): px(im, y, x, G[c])
    for y in (4, 5, 6): px(im, y, x, (20, 14, 24))
    yy = 5 + np.sin(x / 32 * 4 * np.pi) * 1.25; px(im, int(round(yy)), x, G[4])
    if x % 16 == 4: px(im, 4, x, G[6]); px(im, 6, x, G[3])
    if x % 16 == 12: px(im, 6, x, G[5]); px(im, 4, x, G[3])
for i, j in ((0, 5), (15, 5), (16, 5), (31, 5)): px(im, j, i, G[6])
save(im, "k_band")
# 名牌：左右收尖的飾板
w, h = 96, 26; im = new(w, h); y, x = np.mgrid[0:h, 0:w]; cy = np.abs(y - 12.5); dx = np.minimum(x, w - 1 - x)
e = np.minimum(np.minimum(y, h - 1 - y), np.floor(dx - cy * .9 - 2)); ins = e >= 0; t = (y / h)[..., None]
im[ins, :3] = (np.array([72, 28, 44]) * (1 - t) + np.array([26, 12, 24]) * t)[ins]; im[ins, 3] = 255
for k, p, q in ((0, 0, 0), (1, 6, 4), (2, 3, 2), (3, 0, 0), (5, 2, 1)): m = ins & (e == k); im[m, :3] = np.where((y < 13)[m][:, None], G[p], G[q])
save(im, "k_name")
# 游標：一角（左上），其餘鏡射
rows = """#########...
#777766553#.
#76######3#.
#7#4#...##..
#7##........
#6#.........
#6#.........
#5#.........
#53#........
#3#.........
.#..........
............""".split("\n")
im = new(12, 12); stamp(im, rows, 0, 0); save(im, "k_cur")
# 光暈（選取鈕背後）與指標箭頭
n = 72; y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2; d = np.maximum(np.abs(x), np.abs(y)) * .55 + np.hypot(x, y) * .45
im = new(n, n); im[..., :3] = (255, 214, 120); im[..., 3] = np.round(np.clip((36 - d) / 16, 0, 1) ** 1.6 * 10) / 10 * 235; save(im, "k_glow")
im = new(12, 13)
for j in range(13):
    q = 6 - abs(j - 6)
    for i in range(q + 4):
        ed = i == q + 3 or i == 0 or j in (0, 12); px(im, j, i, G[0] if ed or i == q + 2 and j > 6 else G[7 if j < 5 else 6 if j < 7 else 4])
save(im, "k_arrow")
