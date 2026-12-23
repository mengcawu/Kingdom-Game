"""在圖上疊身體比例標尺線。用法：body_ruler.py 圖片 頭頂y 腳底y 輸出.png"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
# 佔身高百分比（頭頂 0、最低腳底 100），量自使用者的 FLOW 洛恩：5.5 頭身
SPEC = [("頭頂",0),("下巴",18),("肩線",21),("腰帶",44),("胯下",59),("膝蓋",73),("腳底",100)]
def ruler(im, top, bot, out):
    im = im.convert("RGB"); d = ImageDraw.Draw(im); f = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",24) if os.path.exists("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc") else ImageFont.load_default(24)
    for n,p in SPEC: y = top+(bot-top)*p/100; d.line((0,y,im.width,y),fill=(255,0,0),width=2); d.text((8,y+2),f"{n} {p}%",fill=(0,0,0),font=f)
    im.save(out)

if __name__ == "__main__":
    ruler(Image.open(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4])
