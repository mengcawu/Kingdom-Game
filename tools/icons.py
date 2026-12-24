"""介面圖示：金色剪影＋金框，裝備與戰鬥指令用深紅底、道具與其他指令用深藍底。全部用多邊形自己畫，縮到像素大小。
輸出 game/assets/ui/ic_*.png：清單用 28×24，指令選單用 44×44（檔名 m_ 開頭）。"""
import os
import numpy as np
from PIL import Image, ImageDraw
U = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/assets/ui/")
Q = 16  # 超取樣
RED, BLUE = ((172, 22, 22), (112, 8, 18)), ((44, 68, 146), (24, 38, 92))
GOLD = [(150, 84, 14), (244, 176, 40), (255, 232, 132)]


class Pen:
    """座標 0～24 的方格，中心 (12,12)。+ 畫實心，- 挖空。"""
    def __init__(self, n):
        self.k = n * Q / 24; self.im = Image.new("L", (n * Q, n * Q)); self.d = ImageDraw.Draw(self.im); self.n = n
    def poly(self, *p, on=1): self.d.polygon([(x * self.k, y * self.k) for x, y in p], fill=255 * on)
    def disc(self, x, y, r, on=1, ry=None): ry = ry or r; self.d.ellipse([(x - r) * self.k, (y - ry) * self.k, (x + r) * self.k, (y + ry) * self.k], fill=255 * on)
    def box(self, x0, y0, x1, y1, on=1): self.poly((x0, y0), (x1, y0), (x1, y1), (x0, y1), on=on)
    def line(self, x0, y0, x1, y1, w, on=1):
        v = np.array([x1 - x0, y1 - y0], float); v = np.array([-v[1], v[0]]) / np.hypot(*v) * w / 2
        self.poly((x0 + v[0], y0 + v[1]), (x1 + v[0], y1 + v[1]), (x1 - v[0], y1 - v[1]), (x0 - v[0], y0 - v[1]), on=on)
    def curve(self, f, w, on=1, n=40):
        p = [f(i / n) for i in range(n + 1)]
        for a, b in zip(p, p[1:]): self.line(*a, *b, w, on)
    def mask(self): return np.asarray(self.im).reshape(self.n, Q, self.n, Q).mean((1, 3)) > 118


def blade(p, w, tip=21.5, hilt=8.5, guard=4.2):  # 左下握柄、右上劍尖；沿對角線
    c = lambda t, s=0: (t + s * .707, 24 - t + s * .707)
    p.poly(c(hilt, -w), c(tip - w * 1.2, -w), c(tip), c(tip - w * 1.2, w), c(hilt, w))
    p.line(*c(hilt + 1), *c(tip - w * 2), .75, 0)
    p.line(*c(hilt, -guard), *c(hilt, guard), 1.9); p.line(*c(3.2), *c(hilt), 1.7); p.disc(*c(3), 1.5)
def sword(p): blade(p, 1.75)
def greatsword(p): blade(p, 2.6, 22.5, 8.8, 5.6)
def atk(p):
    blade(p, 1.75)
    for a, b, c, d in ((3, 5, 6.5, 8.5), (8.5, 2.5, 9.6, 6.5), (17.5, 14.5, 21.5, 15.5), (15.5, 17.5, 19, 21)): p.line(a, b, c, d, 1.5)
def lance(p):
    p.line(1.5, 22.5, 14, 10, 1.5); p.poly((23, 1), (20.6, 9), (16.6, 9.8), (14.2, 7.4), (15, 3.4)); p.line(11, 8.4, 15.6, 13, 1.7)
def axe(p):
    p.line(4, 21.5, 16.5, 5, 2); p.poly((12, 4), (15, 2), (21.5, 5.5), (22.2, 12), (20, 15), (18, 11.6), (14.6, 9.4)); p.disc(17, 16.6, 4.6, 0); p.line(14.4, 5, 17, 9, .7, 0)
def bigaxe(p):
    p.line(12, 1.5, 12, 22.5, 2.2)
    for s in (-1, 1): p.poly((12 + s * 1, 5), (12 + s * 5, 4.6), (12 + s * 10, 2), (12 + s * 10.8, 8.5), (12 + s * 10, 15), (12 + s * 5, 12), (12 + s * 1, 11.6))
    p.line(10.4, 4, 10.4, 13, .7, 0); p.line(13.6, 4, 13.6, 13, .7, 0)
def bow(p):
    f = lambda t: (6 + 12.6 * t + 4.6 * np.sin(np.pi * t), 3.6 + 13.6 * t - 5.6 * np.sin(np.pi * t)) 
    p.curve(f, 2.2); p.line(6, 3.6, 18.6, 17.2, .9); p.line(5, 19, 18.5, 5.5, 1.2); p.poly((21.5, 2.5), (20, 7.8), (16.2, 4)); p.line(3.4, 18.6, 5.8, 21, 1.4)
def dagger(p):  # 短刀：刃短、護手小
    c = lambda t, s=0: (t + s * .707, 24 - t + s * .707)
    p.poly(c(10, -2), c(17, -2), c(20.5), c(17, 2), c(10, 2)); p.line(*c(11), *c(17), .75, 0); p.line(*c(10, -4), *c(10, 4), 2); p.line(*c(4.4), *c(10), 2.2); p.disc(*c(4), 1.9)
def steal(p):  # 伸手取錢袋
    p.disc(15.6, 8.4, 6, ry=5); p.poly((12.6, 5.4), (14.4, 3.4), (12.8, .8), (18.6, .8), (17, 3.4), (18.8, 5.4)); p.line(13, 4.2, 18.4, 4.2, .9, 0); p.line(15.6, 6.6, 15.6, 11, 1.2, 0)
    p.poly((1.6, 16.4), (7, 14), (12, 15.4), (17.4, 15.4), (18.4, 17), (17, 18.2), (12, 18.4), (17.6, 19), (22, 16.2), (23, 17.8), (18, 22), (9, 22.4), (6, 21), (1.6, 22))
def armor(p):  # 胸甲＋肩甲
    p.poly((8.6, 3), (10, 5.6), (14, 5.6), (15.4, 3), (18, 4), (18.4, 12.5), (17, 16), (17.6, 21.5), (6.4, 21.5), (7, 16), (5.6, 12.5), (6, 4))
    for s in (-1, 1): p.disc(12 + s * 8, 7, 3.2, ry=3.8); p.line(12 + s * 5.4, 4, 12 + s * 5.6, 11, .8, 0)
    p.line(12, 7.5, 12, 15, .8, 0); p.line(6.5, 16, 17.5, 16, .9, 0); p.line(12, 17.5, 12, 22, .8, 0)
def potion(p):
    p.box(9.8, 2, 14.2, 4.6); p.box(10.4, 5.4, 13.6, 10); p.disc(12, 15.6, 6.4); p.disc(12, 15.6, 5, 0); p.poly((7.2, 15), (9.6, 14), (13, 15.6), (16.8, 14.6), (16.2, 18), (14, 20.3), (10, 20.3), (7.8, 18)); p.disc(9.6, 12.6, .9)
def item(p):  # 束口袋
    p.disc(12, 15.8, 8.4, ry=6.2); p.poly((7.4, 11), (9.6, 8), (6.8, 3.4), (10.4, 4.6), (12.4, 2.6), (14, 4.6), (17.6, 3.8), (14.6, 8), (16.6, 11)); p.line(8, 8.7, 16, 8.7, 1, 0)
    p.line(14, 8.7, 18.6, 12, 1.2); p.line(8.2, 13, 7, 17.6, .8, 0); p.line(12, 12.4, 12, 16.4, .8, 0); p.line(15.8, 13, 17, 17, .8, 0)
def magic(p):  # 法杖與星芒
    p.line(3, 22, 14, 9.5, 2); p.disc(16, 7.4, 4.4); p.disc(16, 7.4, 2.9, 0); p.disc(16, 7.4, 1.8)
    for a, b, c, d in ((22, 1.6, 20.2, 3.4), (9.6, 2, 11.2, 4), (21, 13.4, 19.4, 11.6)): p.line(a, b, c, d, 1.3)
    p.poly((19, 15), (20, 18), (23, 19), (20, 20), (19, 23), (18, 20), (15, 19), (18, 18))
def wait(p):  # 立盾防守
    p.poly((12, 1.8), (20.6, 4.6), (20, 13), (17, 18.6), (12, 22.4), (7, 18.6), (4, 13), (3.4, 4.6)); p.poly((12, 4), (18.6, 6.2), (18, 12.6), (15.6, 17.2), (12, 20), (8.4, 17.2), (6, 12.6), (5.4, 6.2), on=0)
    p.poly((12, 5.4), (17.2, 7.1), (16.8, 12.2), (14.7, 16.2), (12, 18.4), (9.3, 16.2), (7.2, 12.2), (6.8, 7.1)); p.line(12, 5, 12, 19, 1.1, 0); p.line(7, 10.4, 17, 10.4, 1.1, 0)
def skill(p):  # 狀態：戴盔半身
    p.disc(12, 8, 5.2, ry=5.8); p.box(8.6, 7, 15.4, 9.2, 0); p.line(12, 8, 12, 13.6, 1.1, 0); p.line(12, .8, 12, 3, 1.6)
    p.poly((9.4, 14.6), (14.6, 14.6), (21, 17), (22, 22.6), (2, 22.6), (3, 17)); p.line(7.4, 17.4, 7.4, 23, .9, 0); p.line(16.6, 17.4, 16.6, 23, .9, 0)
def end(p):  # 沙漏
    for y in (1.8, 19.6): p.box(4.6, y, 19.4, y + 2.6)
    p.poly((6.4, 5), (17.6, 5), (17, 8.6), (13, 12), (17, 15.4), (17.6, 19), (6.4, 19), (7, 15.4), (11, 12), (7, 8.6)); p.poly((8, 5), (16, 5), (15.6, 7), (8.4, 7), on=0); p.poly((12, 13.4), (15, 15.8), (15.4, 17), (8.6, 17), (9, 15.8), on=0); p.line(12, 12, 12, 18, .9)
def goal(p):  # 軍旗
    p.line(5, 1.6, 5, 22.6, 1.9); p.poly((6.4, 3), (13, 4.4), (21.5, 3), (18, 8.4), (21.5, 14), (13, 15.2), (6.4, 13.8)); p.poly((8.6, 6.4), (11.6, 9), (16.4, 6.4), (12.6, 11.8), on=0)
def config(p):
    for i in range(8): a = i * np.pi / 4; p.line(12, 12, 12 + 10.4 * np.cos(a), 12 + 10.4 * np.sin(a), 4)
    p.disc(12, 12, 7.6); p.disc(12, 12, 3.4, 0)
def save(p):  # 闔上的書
    p.poly((4.4, 3), (18, 2), (20, 4), (20, 21), (6.4, 22.4), (4.4, 20.4)); p.line(6, 19.4, 20, 18.2, .9, 0); p.line(7.6, 3.4, 7.6, 19, .8, 0); p.poly((13.6, 6), (17, 10), (13.6, 14.4), (10.2, 10.6), on=0); p.disc(13.6, 10.2, 1.3)


def badge(fn, bg, w, h, n):
    im = np.zeros((h, w, 4), "uint8"); im[..., 3] = 255
    for c in ((0, 0), (0, -1), (-1, 0), (-1, -1)): im[c][3] = 0
    im[..., :3] = (20, 12, 10)
    im[1:-1, 1:-1, :3] = GOLD[1]; im[1, 1:-1, :3] = im[1:-1, 1, :3] = GOLD[2]; im[-2, 2:-1, :3] = im[2:-1, -2, :3] = GOLD[0]
    if n > 30: im[2:-2, 2:-2, :3] = GOLD[1]
    e = 3 if n > 30 else 2
    for y in range(e, h - e):
        t = (y - e) / (h - 2 * e - 1); im[y, e:w - e, :3] = np.array(bg[0]) * (1 - t) + np.array(bg[1]) * t
    im[e, e:w - e, :3] = im[e, e:w - e, :3] * .45; im[e:h - e, e, :3] = im[e:h - e, e, :3] * .45
    p = Pen(n); fn(p); m = p.mask(); oy, ox = (h - n) // 2, (w - n) // 2; M = np.zeros((h + 2, w + 2), bool); M[oy + 1:oy + 1 + n, ox + 1:ox + 1 + n] = m
    sh = np.roll(M, (1, 1), (0, 1)) & ~M; lit = M & ~np.roll(M, (1, 1), (0, 1)); dk = M & ~np.roll(M, (-1, -1), (0, 1)) & ~lit
    for q, c in ((sh, (24, 10, 14)), (M, GOLD[1]), (lit, GOLD[2]), (dk, (206, 128, 22))): im[q[1:-1, 1:-1], :3] = c
    return Image.fromarray(im)


if __name__ == "__main__":
    R = dict(sword=sword, greatsword=greatsword, lance=lance, axe=axe, bigaxe=bigaxe, bow=bow, armor=armor, dagger=dagger, magic=magic)
    for k, f in R.items(): badge(f, RED, 28, 24, 20).save(U + f"ic_{k}.png")
    badge(potion, BLUE, 28, 24, 20).save(U + "ic_potion.png")
    # 指令圖示：能用＝藍底，不能用＝紅底（檔名加 _x）
    for k, f in dict(atk=atk, magic=magic, steal=steal, item=item, wait=wait, skill=skill, end=end, goal=goal, config=config, save=save).items():
        badge(f, BLUE, 44, 44, 34).save(U + f"m_{k}.png")
        badge(f, RED, 44, 44, 34).save(U + f"m_{k}_x.png")
