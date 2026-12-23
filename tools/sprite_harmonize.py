"""把地圖小人物處理成與 mapbaker 場景同一套像素規格。

用法：python3 sprite_harmonize.py <來源資料夾> <輸出資料夾> <角色id> [色數]
步驟：清掉去背殘留的灰白邊 → 補滿深色外框 → 全部影格共用一組少量色盤
      → 套場景色調（暖光、左上亮右下暗）→ VGA 6 位元色階。
"""
import glob
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.cluster.vq import kmeans2

INK = np.array([30, 19, 14.0])  # 與場景最深色一致的暖黑
C4 = nd.generate_binary_structure(2, 1)


def lum(c):
    return c @ np.array([.30, .59, .11])


def sat(c):
    mx, mn = c.max(-1), c.min(-1)
    return (mx - mn) / np.maximum(mx, 1)


def clean(rgb, m):
    """剝掉深色外框外側的亮點（去背殘邊），並去掉孤點；銀甲、白髮在外框內側，不受影響。"""
    rgb = rgb.copy()
    for _ in range(3):
        rim = m & nd.binary_dilation(~m, C4, border_value=1)
        grey = (sat(rgb) < .30) & (lum(rgb) > 62)
        dark = m & (lum(rgb) < 62)
        solid = nd.convolve(m.astype(int), np.ones((3, 3), int), mode="constant") - m
        kill = rim & grey & nd.binary_dilation(dark, C4) & (solid <= 5)
        if not kill.any():
            break
        m = m & ~kill
    nb = nd.convolve(m.astype(int), np.ones((3, 3), int), mode="constant") - m
    m = m & (nb > 1)
    lab, n = nd.label(m, np.ones((3, 3)))
    if n > 1:
        size = nd.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, [i + 1 for i, v in enumerate(size) if v >= 12])
    return rgb, m


def outline(rgb, m):
    """外緣不是深色的地方，往外補 1px 深框；補不下（貼邊）就把該像素壓暗。"""
    bright = m & (lum(rgb) > 48)
    grow = nd.binary_dilation(bright, C4) & ~m
    rgb = rgb.copy()
    rgb[grow] = INK
    grow[-1] = False  # 最底列留空，腳底亮的地方直接壓暗
    m2 = m | grow
    rgb[-2][m2[-2] & (lum(rgb[-2]) > 48)] *= .4
    b = np.zeros_like(m); b[0], b[:, 0], b[:, -1] = True, True, True
    rgb[m2 & b & (lum(rgb) > 48)] *= .4
    return rgb, m2


def main(src, dst, uid, k=26):
    files = sorted(glob.glob(f"{src}/{uid}_walk_*_[0-3].png"))
    data = []
    for f in files:
        a = np.array(Image.open(f).convert("RGBA")).astype(float)
        rgb, m = a[..., :3], a[..., 3] > 127
        rgb, m = clean(rgb, m)
        rgb, m = outline(rgb, m)
        data.append((f, rgb, m))
    # 共用色盤：外框固定一色，其餘分群
    px = np.concatenate([r[m & (lum(r) >= 30)] for _, r, m in data])
    np.random.seed(1)
    w = np.array([.55, .85, .40])
    pal, _ = kmeans2(px * w, k, iter=40, minit="++", seed=1)
    pal = np.vstack([pal / w, [240, 236, 222], [150, 148, 144], [205, 200, 188]])  # 固定色：眼白、金屬兩階
    tone = pal * np.array([1.0, .965, .90])  # 場景暖光
    g = lum(tone)[:, None]
    tone = g + (tone - g) * .97
    pal_out = np.clip(tone, 0, 255)
    os.makedirs(dst, exist_ok=True)
    for f, rgb, m in data:
        d = ((rgb[..., None, :] - pal) * w)
        i = (d ** 2).sum(-1).argmin(-1)
        out = pal_out[i]
        out[lum(rgb) < 30] = INK
        rim = m & nd.binary_dilation(~m, C4, border_value=1)
        out[rim & (lum(out) < 48)] = INK
        diag = m & nd.binary_dilation(~m, np.ones((3, 3)), border_value=1)
        out[diag & (sat(out) < .32) & (lum(out) > 55)] = INK  # 斜角碰到透明區的灰點也收進外框
        # 體積光：右下緣內側壓一階
        h, wd = m.shape
        s = np.zeros_like(m); s[:-2, :-1] = ~m[2:, 1:]
        shade = m & s & (lum(out) > 45)
        out[shade] *= .80
        v = np.clip(out, 0, 255).astype("uint8") >> 2
        v = (v << 2) | (v >> 4)
        Image.fromarray(np.dstack([v, (m * 255).astype("uint8")])).save(f"{dst}/{os.path.basename(f)}")
    print(len(files), "張完成，色盤", len(pal) + 1, "色")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 26)
