"""把一般插畫轉成 90 年代 DOS / VGA 戰棋風格的像素頭像。
做法: 裁切 → 對比與飽和度強化 → 縮到低解析 (預設 128px) → 限制色數 (預設 40 色) 並加有序抖動網點 → 補深色外框。
用法: python3 dos_portrait.py 輸入圖 輸出.png [邊長=128] [色數=40] [抖動強度=0.6]
"""
import sys
import numpy as np
from PIL import Image, ImageEnhance

BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.5

def convert(src, size=128, colors=40, dither=0.6):
    im = Image.open(src).convert('RGB')
    w, h = im.size; s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2))
    im = ImageEnhance.Contrast(im).enhance(1.25)
    im = ImageEnhance.Color(im).enhance(1.15)
    small = im.resize((size, size), Image.LANCZOS)
    # 用調色盤先量化出代表色
    pal_img = small.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(pal_img.getpalette()[:colors * 3]).reshape(-1, 3).astype(float)
    a = np.asarray(small).astype(float)
    # 有序抖動: 加上 Bayer 偏移後再找最近色, 產生 VGA 時代的網點質感
    step = 255.0 / max(2, colors ** (1 / 3))
    off = np.tile(BAYER4, (size // 4 + 1, size // 4 + 1))[:size, :size, None] * step * dither
    b = np.clip(a + off, 0, 255)
    idx = ((b[:, :, None, :] - pal[None, None, :, :]) ** 2).sum(-1).argmin(-1)
    out = pal[idx].astype(np.uint8)
    # 深色外框: 亮度落差大的邊界壓暗一階
    lum = out @ np.array([0.299, 0.587, 0.114])
    edge = (np.abs(np.diff(lum, axis=0, prepend=lum[:1])) > 70) | (np.abs(np.diff(lum, axis=1, prepend=lum[:, :1])) > 70)
    out[edge] = (out[edge] * 0.55).astype(np.uint8)
    return Image.fromarray(out)

if __name__ == '__main__':
    a = sys.argv
    img = convert(a[1], int(a[3]) if len(a) > 3 else 128, int(a[4]) if len(a) > 4 else 40, float(a[5]) if len(a) > 5 else 0.6)
    img.save(a[2])
    img.resize((img.width * 4, img.height * 4), Image.NEAREST).save(a[2].replace('.png', '_x4.png'))
