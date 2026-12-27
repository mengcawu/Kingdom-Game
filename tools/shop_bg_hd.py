"""把四間店的 FLOW 背景（bg 資料夾內 weapon/item/church/inn.jpg，2720×1530）裁成遊戲的橫條。
python3 tools/shop_bg_hd.py <來源資料夾> [輸出資料夾]
K：上緣裁切位置（佔圖高）、亮度、飽和度。店主立繪疊在中間，背景要比人物暗，亮的圖（教堂、旅店）壓多一點。"""
import os, sys
import numpy as np
from scipy import ndimage as nd
from PIL import Image
W, H = 1536, 528  # 遊戲內 512×176，三倍
K = {"weapon": (.19, 1.0, 1.0), "item": (.185, .92, 1.0), "church": (.165, .80, .95), "inn": (.215, .84, 1.0)}
LIT = {"inn": [(1795, 435, 2085, 825), (385, 860, 605, 1105)], "church": [(400, 370, 572, 885), (2005, 370, 2180, 885), (355, 905, 540, 1010)], "item": [(390, 415, 640, 760), (1695, 470, 1785, 585)]}  # 窗、火、燈維持原亮度（座標以 2576 寬的圖為準）


def make(src, k):
    y0, lum, sat = K[k]; im = Image.open(src).convert("RGB"); w, h = im.size; ch = w * H / W
    a = np.asarray(im.crop((0, int(h * y0), w, int(h * y0 + ch))).resize((W, H), Image.LANCZOS), float) / 255
    g = a.mean(2, keepdims=True); a = g + (a - g) * sat
    y, x = np.mgrid[0:H, 0:W]; u, v = (x / W - .5) / .5, y / H
    m = lum * (1 - .16 * np.clip(np.abs(u) - .55, 0, 1) / .45) * (1 - .30 * np.clip((v - .72) / .28, 0, 1) ** 1.4)  # 四周與下緣漸暗，接到對話框
    m *= 1 - .20 * np.exp(-(u / .34) ** 2 - ((v - .72) / .5) ** 2)  # 店主身後一層柔和的暗影，人物才站得進去
    q = np.zeros((H, W)); s = W / 2576
    for x0, t, x1, b in LIT.get(k, []): q[max(0, int(t * s - h * y0 * W / w)):max(0, int(b * s - h * y0 * W / w)), int(x0 * s):int(x1 * s)] = 1
    q = nd.gaussian_filter(q, 9); m = m * (1 - q) + np.maximum(m, 1.02) * q
    return Image.fromarray(np.clip(a * m[..., None] * 255, 0, 255).astype("uint8"))


if __name__ == "__main__":
    o = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/assets/shops"); os.makedirs(o, exist_ok=True)
    for k in K: make("%s/%s.jpg" % (sys.argv[1], k), k).save("%s/%s.webp" % (o, k), quality=88, method=6)
