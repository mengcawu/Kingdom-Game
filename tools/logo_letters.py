"""標題字「灰鷹騎士團」的字形底稿：正確筆畫＋斜切＋橫畫加粗。用法：python3 tools/logo_letters.py <NotoSerifTC.ttf> <輸出.png>
輸出綠底金字，給 FLOW 當字形參考，也能直接去背使用。"""
import sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080; SS = 2
def F(px):
    f = ImageFont.truetype(sys.argv[1], px * SS); f.set_variation_by_axes([900]); return f
im = Image.new("L", (W * SS, H * SS), 0); d = ImageDraw.Draw(im)
def put(ch, x, y, px, sx=1.0):   # 以字的實際外框對位
    f = F(px); b = d.textbbox((0, 0), ch, font=f); t = Image.new("L", (b[2] - b[0] + 8, b[3] - b[1] + 8), 0)
    ImageDraw.Draw(t).text((4 - b[0], 4 - b[1]), ch, font=f, fill=255)
    t = t.resize((int(t.width * sx), t.height), Image.LANCZOS); im.paste(255, (int(x * SS), int(y * SS)), t); return t.width / SS, t.height / SS
put("灰", 300, 130, 470); put("鷹", 800, 110, 500)
x = 560
for ch in "騎士團": w, h = put(ch, x, 640, 330); x += w + 26
m = np.array(im).astype(np.float32) / 255
yy, xx = np.mgrid[:H * SS, :W * SS].astype(np.float32)
sh = -.10                                                     # 往右斜，帶速度感
m = cv2.warpAffine(m, np.float32([[1, sh, -sh * H * SS / 2], [0, 1, 0]]), (W * SS, H * SS))
rng = np.random.RandomState(11); b = (m > .5).astype(np.uint8)
b = cv2.dilate(b, np.ones((13, 1), np.uint8))   # 明體橫畫太細，壓在畫面上會看不到，加粗
m = cv2.resize(cv2.GaussianBlur(b.astype(np.float32), (0, 0), 1.2), (W, H), interpolation=cv2.INTER_AREA); m = np.clip((m - .5) * 3 + .5, 0, 1)
# 金屬：斜面打光＋金箔顆粒
dist = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5); bev = cv2.GaussianBlur(np.minimum(dist, 9), (0, 0), 1.2)
gy, gx = np.gradient(bev); light = np.clip(-(gx * .55 + gy * .85), -1, 1)
nz = sum(cv2.resize(rng.rand(H // k, W // k).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * w for k, w in ((90, .5), (28, .3), (7, .2))) - .5
ys = np.where(m.max(1) > .5)[0]; t = (np.mgrid[:H, :W][0] - ys[0]) / (ys[-1] - ys[0])
v = np.clip(.60 - .16 * t + nz * .55 + light * .42, 0, 1)[..., None]
A, B, C = (np.array(c, np.float32) for c in ((18, 60, 104), (74, 164, 222), (190, 238, 255)))
g = np.where(v < .55, A + (B - A) * v / .55, B + (C - B) * (v - .55) / .45)
ol = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))); ol = cv2.GaussianBlur(ol, (0, 0), .8)[..., None]; m = m[..., None]
o = np.full((H, W, 3), (0, 255, 0), np.float32); o = o * (1 - ol) + np.array([30, 18, 14], np.float32) * ol; o = o * (1 - m) + g * m
cv2.imwrite(sys.argv[2], np.clip(o, 0, 255).astype(np.uint8))
