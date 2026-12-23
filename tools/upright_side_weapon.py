"""側面武器一律直立、放在臉的前方：從正面站姿取下武器與手，墊在左側面後方，右側面用鏡射。
用法：python3 upright_side_weapon.py <站姿資料夾> <兵種…>（會覆寫 *_west.png、*_east.png，每個兵種只跑一次）"""
import sys
import numpy as np
from PIL import Image

INK = (30, 19, 14, 255)
W = {  # 武器與手在正面圖的範圍：(起始列, 結束列, 最右欄)
    "bandit": [(20, 24, 9), (24, 27, 10), (27, 30, 13), (30, 34, 11)],
    "archer": [(10, 24, 8), (24, 28, 14), (28, 39, 9)],
    "guard": [(2, 23, 9), (23, 28, 14), (28, 39, 11)],
    "knight": [(4, 26, 9), (26, 29, 13), (29, 32, 9)],
    "merc": [(8, 23, 9), (23, 29, 13)],
    "heavy": [(12, 20, 9), (20, 25, 8), (25, 29, 13), (29, 33, 9)],
    "monk": [(9, 24, 10), (24, 28, 13), (28, 39, 9)],
    "mage": [(8, 17, 11), (17, 25, 10), (25, 28, 12), (28, 39, 10)],
}
TOP = {"mage"}  # 杖頭要蓋在帽簷前面
ARM = {
    "knight": {25: INK[:3], 26: (150, 150, 154), 27: (104, 104, 110), 28: INK[:3]},
    "heavy": {25: INK[:3], 26: (70, 68, 70), 27: (48, 46, 48), 28: INK[:3]},
}
src = sys.argv[1]
for n in sys.argv[2:]:
    boxes = W[n]
    f = np.asarray(Image.open(f"{src}/{n}_south.png").convert("RGBA"))
    s = np.asarray(Image.open(f"{src}/{n}_west.png").convert("RGBA")).copy()
    m = np.zeros((40, 40), bool)
    for y0, y1, x in boxes: m[y0:y1, :x + 1] = True
    m &= f[..., 3] > 0
    if n in TOP:  # 帽簷（暗紅）與頭髮（灰紫）不算法杖
        c = f[..., :3].astype(int); r, g, b = c[..., 0], c[..., 1], c[..., 2]
        hat = ((r > g + 25) & (b >= g) & (r < 150)) | ((b > g + 4) & (c.max(-1) > 90))
        m &= ~(hat & (np.arange(40)[:, None] < 24))
        m[:17, :7] = False  # 正面帽簷的輪廓
    o = np.zeros_like(s); o[m] = f[m]
    lit = m & (f[..., :3].max(-1) > 45)
    e = np.zeros_like(m)
    for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)): e |= np.roll(lit, d, ax)
    o[e & ~m] = INK
    for y, c in ARM.get(n, {}).items():  # 手和身體之間補前臂
        for x in range(8, 15):
            if o[y, x, 3] == 0 or tuple(o[y, x]) == INK: o[y, x] = c + (255,)
    b = s[..., 3] > 0
    if n in TOP: b &= o[..., 3] == 0
    o[b] = s[b]
    Image.fromarray(o).save(f"{src}/{n}_west.png")
    Image.fromarray(o[:, ::-1]).save(f"{src}/{n}_east.png")
