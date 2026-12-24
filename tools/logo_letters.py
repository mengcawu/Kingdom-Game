"""標題「灰鷹騎士團」橫式排版底稿：象牙白字＋「士」字做成一把直立的劍，後面是盾和展翅灰鷹的大形，綠底，給 FLOW 當字形與排版參考。
用法：python3 tools/logo_letters.py <NotoSerifTC.ttf> <輸出.png>"""
import sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, SS = 1920, 1080, 2
im = Image.new("L", (W * SS, H * SS), 0)
def put(ch, cx, top, h, sx=1.0):   # 依字的實際外框：置中於 cx、上緣 top、高度 h
    f = ImageFont.truetype(sys.argv[1], 900); f.set_variation_by_axes([900]); b = f.getbbox(ch)
    t = Image.new("L", (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(t).text((-b[0], -b[1]), ch, font=f, fill=255)
    k = h * SS / t.height; t = t.resize((int(t.width * k * sx), int(h * SS)), Image.LANCZOS); im.paste(255, (int(cx * SS - t.width / 2), int(top * SS)), t)
Y, CH = 500, 300                       # 一整排：上緣、字高
for ch, cx in (("灰", 300), ("鷹", 632), ("騎", 966), ("團", 1632)): put(ch, cx, Y, CH, 1.02)
b = (np.array(im) > 127).astype(np.uint8); b = cv2.dilate(b, np.ones((9, 1), np.uint8))   # 橫畫加粗
let = cv2.resize(cv2.GaussianBlur(b.astype(np.float32), (0, 0), 1.4), (W, H), interpolation=cv2.INTER_AREA)
o = np.full((H, W, 3), (0, 255, 0), np.uint8); K, IV = (30, 20, 16), (206, 236, 246)
def ink(m, c, w=13):
    global o
    e = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (w, w)))[..., None]; m = m[..., None]
    f = o * (1 - e) + np.array(K) * e; o = (f * (1 - m) + np.array(c) * m).astype(np.uint8)
def poly(ps, c, w=13):
    m = np.zeros((H * 4, W * 4), np.uint8)
    for p in ps: cv2.fillPoly(m, [(np.array(p, np.float32) * 4).round().astype(np.int32)], 255)
    ink(cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, c, w)
X = 960
NAVY, IRON, ASH, ASH2, GOLD = (86, 44, 24), (120, 112, 106), (178, 168, 158), (138, 126, 116), (70, 160, 214)
def bez(a, b, c, n=24): t = np.linspace(0, 1, n)[:, None]; a, b, c = map(np.float32, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c
def shield(g):
    r = np.vstack([bez((X, 330 - g), (X + 215 + g, 320 - g), (X + 270 + g, 440)), bez((X + 270 + g, 440), (X + 270 + g, 800), (X, 990 + g * 1.5))])
    return np.vstack([r, np.c_[2 * X - r[::-1, 0], r[::-1, 1]]])
poly([shield(0)], IRON); poly([shield(-26)], NAVY, 9)
def feather(root, tip, w):    # 刀刃形羽毛
    a, b = np.float32(root), np.float32(tip); d = b - a; n = np.float32([-d[1], d[0]]) / np.hypot(*d) * w
    return np.vstack([bez(a - n * .5, a + d * .6 - n * 1.25, b), bez(b, a + d * .75 + n * .9, a + n * .5)])
for side in (-1, 1):
    m = lambda p: np.c_[X + side * (p[:, 0]), p[:, 1]]
    for i in range(8):        # 飛羽：往左右拉長，配合一整排字
        t = i / 7; ang = np.radians(1 + 37 * t); L = 700 - 250 * t ** 1.5 + 40 * np.sin(np.pi * t); r0 = np.float32([130 + 40 * t, 500 - 130 * t])
        poly([m(feather(r0, r0 + L * np.float32([np.cos(ang), -np.sin(ang)]), 46))], ASH if i % 2 else ASH2, 9)
    for i in range(5):        # 覆羽
        t = i / 4; ang = np.radians(4 + 40 * t); r0 = np.float32([90 + 40 * t, 490 - 120 * t])
        poly([m(feather(r0, r0 + (380 - 120 * t) * np.float32([np.cos(ang), -np.sin(ang)]), 40))], ASH, 9)
body = np.vstack([bez((X - 62, 295), (X - 175, 455), (X - 95, 685)), bez((X + 95, 685), (X + 175, 455), (X + 62, 295))]); poly([body], ASH, 11)
head = np.vstack([bez((X + 64, 340), (X + 78, 187), (X - 14, 185)), bez((X - 14, 185), (X - 84, 187), (X - 128, 243)), bez((X - 128, 243), (X - 146, 267), (X - 132, 301)), bez((X - 132, 301), (X - 112, 271), (X - 74, 275)), bez((X - 74, 275), (X - 62, 305), (X - 66, 340))]); poly([head], ASH, 11)
poly([np.vstack([bez((X - 84, 213), (X - 122, 225), (X - 138, 259)), bez((X - 138, 259), (X - 146, 275), (X - 132, 301)), bez((X - 132, 301), (X - 112, 271), (X - 74, 275))])], GOLD, 5)
poly([[(X - 66, 229), (X - 34, 223), (X - 40, 241), (X - 58, 242)]], GOLD, 5)
ink(np.clip(let, 0, 1), IV)
X = 1300                               # 劍＝士
poly([[(X - 30, 590), (X + 30, 590), (X + 26, 900), (X, 965), (X - 26, 900)]], (214, 206, 196))                          # 劍身＝士的直畫
poly([[(X, 600), (X + 30, 590), (X + 26, 900), (X, 965)]], (150, 140, 130), 1)
poly([[(X - 104, 768), (X + 84, 768), (X + 106, 738), (X + 128, 768), (X + 128, 794), (X - 104, 794)]], IV)               # 士的下橫
poly([[(X - 18, 335), (X + 18, 335), (X + 20, 570), (X - 20, 570)]], (48, 82, 128))                                      # 握把
poly([[(X - 142, 566), (X + 106, 566), (X + 130, 532), (X + 154, 566), (X + 154, 598), (X - 142, 598)]], IV)              # 護手＝士的上橫
c = [(X + 33 * np.cos(a), 312 + 33 * np.sin(a)) for a in np.linspace(0, 6.283, 40)]; poly([c], (196, 188, 178))           # 劍首
cv2.imwrite(sys.argv[2], o)
