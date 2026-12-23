"""產生敵方正面的身體比例模板（灰色人偶）與標尺圖。用法：body_template.py；量圖：body_template.py 圖片 頭頂y 腳底y 輸出.png"""
import os, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../docs/handoff/battle_art/ref/")
# 佔身高百分比（頭頂 0、最低腳底 100），量自使用者的 FLOW 洛恩：5.5 頭身
SPEC = [("頭頂",0),("下巴",18),("肩線",21),("腰帶",44),("胯下",59),("膝蓋",73),("腳底",100)]
S = 3

def limb(p, r): return [cv2.convexHull(np.concatenate([circ(p[i],r[i]),circ(p[i+1],r[i+1])])) for i in range(len(p)-1)]
def circ(c, r, ry=None): t = np.linspace(0,2*np.pi,60); return np.stack([c[0]+r*np.cos(t), c[1]+(ry or r)*np.sin(t)],1).astype(np.float32)

def figure(b=1.0, height=562, W=1920, H=1080, cx=.40, sole=.96):
    """b＝體寬倍率；座標單位＝身高的百分比，x 以身體中線為 0"""
    a = np.zeros((H*S,W*S,3),np.uint8); a[:] = (0,255,0); k = height/100*S; ox,oy = cx*W*S, sole*H*S-100*k
    def part(shapes, tone, lw=.55):
        m = np.zeros(a.shape[:2],np.uint8)
        for s in shapes: cv2.fillPoly(m,[np.int32(s*k+[ox,oy])],255)
        r = int(lw*k); e = cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))); a[e>0] = (40,40,44); a[m>0] = tone
    P = lambda *q: np.float32(q); g1,g2,g3 = (176,176,180),(156,156,162),(196,196,200); w = 13.5*b
    part(limb([(w-1,25),(w+8,38),(w+7,51)],[4.6*b,3.6*b,2.6*b])+[circ((w+7.5,54),2.8,3.4)],g2)           # 遠側（畫面右）手
    part(limb([(-5*b,56),(-14,73),(-15,89)],[7.6*b,5.2*b,3.4*b]),g2); part([cv2.convexHull(np.concatenate([circ((-15,90.5),3.2),circ((-21,92.2),2.4)]))],g3)
    part(limb([(5*b,57),(12,75),(15.5,94)],[7.8*b,5.4*b,3.6*b]),g1); part([cv2.convexHull(np.concatenate([circ((15.5,95.5),3.4),circ((20,97.4),2.6)]))],g3)
    part([P((-9.5*b,43),(9.5*b,43),(11.5*b,54),(3,60),(-2,60),(-11*b,54))],g2)
    part([P((-w,20.5),(-4,18.5),(5,18.5),(w,21.5),(w-1,31),(9.5*b,44.5),(-9.5*b,44.5),(-w+.5,31))],g1)
    part(limb([(-w+.5,24.5),(-w-9,37),(-w-7,50)],[4.8*b,3.8*b,2.7*b])+[circ((-w-6.5,53),2.8,3.4)],g1)
    part(limb([(0.8,15),(0.4,20)],[3.6*b,4*b]),g2); part([cv2.convexHull(np.concatenate([circ((.8,7.4),7.2,7.4),circ((2.6,14.4),3.6,3.6)]))],g3)
    return Image.fromarray(a).resize((W,H),Image.LANCZOS)

def ruler(im, top, bot, out):
    im = im.convert("RGB"); d = ImageDraw.Draw(im); f = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",24) if os.path.exists("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc") else ImageFont.load_default(24)
    for n,p in SPEC: y = top+(bot-top)*p/100; d.line((0,y,im.width,y),fill=(255,0,0),width=2); d.text((8,y+2),f"{n} {p}%",fill=(0,0,0),font=f)
    im.save(out)

if __name__ == "__main__":
    if len(sys.argv) > 4: ruler(Image.open(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4])
    else: figure(1.0).save(O+"body_front.png"); figure(1.25).save(O+"body_front_heavy.png")
