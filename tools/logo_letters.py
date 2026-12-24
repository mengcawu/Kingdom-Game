"""標題「灰鷹騎士團」排版底稿：象牙白字＋「士」字做成一把直立的劍，後面是盾和展翅灰鷹的大形，綠底，給 FLOW 當字形與排版參考。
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
put("灰", 700, 300, 330, 1.02); put("鷹", 1222, 292, 342)
put("騎", 672, 672, 262, 1.0); put("團", 1248, 672, 262, 1.0)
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
    r = np.vstack([bez((X, 190 - g), (X + 210 + g, 180 - g), (X + 265 + g, 330)), bez((X + 265 + g, 330), (X + 275 + g, 760), (X, 1050 + g * 1.5))])
    return np.vstack([r, np.c_[2 * X - r[::-1, 0], r[::-1, 1]]])
poly([shield(0)], IRON); poly([shield(-26)], NAVY, 9)
def feather(root, tip, w):    # 刀刃形羽毛
    a, b = np.float32(root), np.float32(tip); d = b - a; n = np.float32([-d[1], d[0]]) / np.hypot(*d) * w
    return np.vstack([bez(a - n * .5, a + d * .6 - n * 1.25, b), bez(b, a + d * .75 + n * .9, a + n * .5)])
for side in (-1, 1):
    m = lambda p: np.c_[X + side * (p[:, 0]), p[:, 1]]
    for i in range(8):        # 飛羽：由下往上疊
        t = i / 7; ang = np.radians(-6 + 57 * t); L = 560 + 90 * np.sin(np.pi * (t * .8 + .1)) - 150 * t; r0 = np.float32([150 + 40 * t, 440 - 120 * t])
        poly([m(feather(r0, r0 + L * np.float32([np.cos(ang), -np.sin(ang)]) * (1, .72), 44))], ASH if i % 2 else ASH2, 9)
    for i in range(5):        # 覆羽
        t = i / 4; ang = np.radians(0 + 50 * t); r0 = np.float32([90 + 40 * t, 440 - 110 * t])
        poly([m(feather(r0, r0 + 300 * np.float32([np.cos(ang), -np.sin(ang)]) * (1, .8), 40))], ASH, 9)
body = np.vstack([bez((X - 62, 170), (X - 175, 330), (X - 95, 560)), bez((X + 95, 560), (X + 175, 330), (X + 62, 170))]); poly([body], ASH, 11)
head = np.vstack([bez((X + 64, 215), (X + 78, 62), (X - 14, 60)), bez((X - 14, 60), (X - 84, 62), (X - 128, 118)), bez((X - 128, 118), (X - 146, 142), (X - 132, 176)), bez((X - 132, 176), (X - 112, 146), (X - 74, 150)), bez((X - 74, 150), (X - 62, 180), (X - 66, 215))]); poly([head], ASH, 11)
poly([np.vstack([bez((X - 84, 88), (X - 122, 100), (X - 138, 134)), bez((X - 138, 134), (X - 146, 150), (X - 132, 176)), bez((X - 132, 176), (X - 112, 146), (X - 74, 150))])], GOLD, 5)
poly([[(X - 66, 104), (X - 34, 98), (X - 40, 116), (X - 58, 117)]], GOLD, 5)
ink(np.clip(let, 0, 1), IV)
poly([[(X - 27, 755), (X + 27, 755), (X + 24, 985), (X, 1040), (X - 24, 985)]], (214, 206, 196))                       # 劍身＝士的直畫
poly([[(X, 765), (X + 27, 755), (X + 24, 985), (X, 1040)]], (150, 140, 130), 1)
poly([[(X - 92, 893), (X + 74, 893), (X + 93, 868), (X + 112, 893), (X + 112, 915), (X - 92, 915)]], IV)                # 士的下橫
poly([[(X - 17, 545), (X + 17, 545), (X + 19, 735), (X - 19, 735)]], (84, 138, 190))                                     # 握把
poly([[(X - 132, 728), (X + 98, 728), (X + 120, 697), (X + 142, 728), (X + 142, 758), (X - 132, 758)]], IV)             # 護手＝士的上橫
c = [(X + 30 * np.cos(a), 522 + 30 * np.sin(a)) for a in np.linspace(0, 6.283, 40)]; poly([c], (196, 188, 178))          # 劍首
cv2.imwrite(sys.argv[2], o)
