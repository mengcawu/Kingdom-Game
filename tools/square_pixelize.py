"""把高解析的「假像素」影格轉成正方形像素的真像素圖。
與 proper-pixel-art 不同: 橫向與直向固定用同一個區塊大小, 保證寬高比不變形。
每個輸出像素取該區塊裡出現最多的顏色 (先粗量化再取眾數), 不做混色。"""
import numpy as np
from PIL import Image

def _is_skin(c):
    import colorsys
    h, s, v = colorsys.rgb_to_hsv(*(c / 255))
    return (h < 0.11 or h > 0.97) and 0.15 < s < 0.65 and v > 0.5


def square_pixelize(img, block, keep_features=True, dark_ratio=0.85, min_frac=0.12):
    a = np.asarray(img.convert('RGBA')).astype(np.int32)
    H, W = a.shape[:2]
    oh, ow = int(round(H / block)), int(round(W / block))
    out = np.zeros((oh, ow, 4), np.uint8)
    rows = np.where((a[:, :, 3] > 127).any(1))[0]
    head_end = rows[0] + (rows[-1] - rows[0]) * 0.3 if len(rows) else 0
    W_LUM = np.array([0.299, 0.587, 0.114])
    for j in range(oh):
        y0, y1 = int(j * block), max(int(j * block) + 1, int((j + 1) * block))
        for i in range(ow):
            x0, x1 = int(i * block), max(int(i * block) + 1, int((i + 1) * block))
            blk = a[y0:y1, x0:x1].reshape(-1, 4)
            op = blk[blk[:, 3] > 127]
            if len(op) * 2 < len(blk):
                continue  # 透明
            key = (op[:, 0] >> 4) * 256 + (op[:, 1] >> 4) * 16 + (op[:, 2] >> 4)
            vals, cnt = np.unique(key, return_counts=True)
            sel = op[key == vals[cnt.argmax()]]
            col = sel[:, :3].mean(0)
            if keep_features and _is_skin(col):
                # 臉部: 區塊內若有一定比例明顯較深的像素 (鼻影、嘴、眼), 改用那個顏色, 避免被膚色吃掉
                lum = op[:, :3] @ np.array([0.299, 0.587, 0.114])
                dark = op[lum < (col @ np.array([0.299, 0.587, 0.114])) * dark_ratio]
                if len(dark) >= max(3, min_frac * len(op)):
                    col = dark[:, :3].mean(0)
            if keep_features and y0 < head_end and col @ W_LUM < 90:
                # 頭部的深色區塊 (眼睛): 保留瞳孔顏色與反光點
                lum = op[:, :3] @ W_LUM
                bright = op[lum > 190]
                if len(bright) >= max(3, 0.22 * len(op)):
                    col = bright[:, :3].mean(0)
                else:
                    import colorsys
                    hsv = np.array([colorsys.rgb_to_hsv(*(p[:3] / 255)) for p in op])
                    iris = op[(hsv[:, 1] > 0.22) & (hsv[:, 0] > 0.6) & (hsv[:, 0] < 0.9) & (hsv[:, 2] > 0.25)]
                    if len(iris) >= 0.25 * len(op):
                        col = iris[:, :3].mean(0)
            out[j, i, :3] = col
            out[j, i, 3] = 255
    return Image.fromarray(out, 'RGBA')
