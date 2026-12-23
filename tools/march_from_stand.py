"""由四方向站姿做原地踏步四拍（0 抬左腳、1 站、2 抬右腳、3 站）。
抬腳拍上半身整塊上提 1px、像素不變，只有腳會動。
用法：python3 march_from_stand.py <站姿資料夾> <game/assets/units>"""
import os, sys
import numpy as np
from PIL import Image

INK = np.array([30, 19, 14])
UNITS = {  # 腿的起始列（正背面, 側面）, 提亮倍率；資料夾裡沒有的會略過
    "lorn": (35, 35, 1.0),
    "bandit": (35, 35, 1.0), "archer": (35, 35, 1.0), "guard": (36, 36, 1.0),
    "knight": (36, 36, 1.0), "merc": (35, 35, 1.12), "heavy": (35, 35, 1.45),
    "mage": (35, 36, 1.0), "monk": (35, 36, 1.0), "bowman": (35, 35, 1.0), "friar": (36, 37, 1.0),
}


def clean(im, gain, dark=34):
    a = np.asarray(im.convert("RGBA")).astype(float).copy()
    a[a[..., 3] < 128] = 0; a[a[..., 3] > 0, 3] = 255
    c = a[..., :3]; al = a[..., 3] > 0
    ink = al & (c.max(-1) < dark)
    if gain != 1: c[al & ~ink] = np.minimum(c[al & ~ink] * gain + (gain - 1) * 14, 255)
    c[ink] = INK
    ys = np.where(al.any(1))[0]
    return np.roll(a, 38 - ys.max(), 0)  # 腳底固定在第 38 列


def march(a, hip, side, k):
    al = a[..., 3] > 0
    foot = np.where(al[37:39, 9:31].any(0))[0] + 9  # 不含貼邊的長槍
    runs = np.split(foot, np.where(np.diff(foot) > 1)[0] + 1)
    foot = np.concatenate([r for r in runs if len(r) >= 4])
    x0, x1 = foot.min(), foot.max() + 1
    leg = np.zeros((40, 40), bool); leg[hip:, x0:x1] = True; leg &= al
    up = a.copy(); up[leg] = 0
    o = np.zeros_like(a)
    if side:
        near, far = (-2, 2) if k == 0 else (2, -2)
        def paste(dx, dy, dark):
            for y, x in zip(*np.where(leg)):
                if y + dy < 40 and 0 <= x + dx < 40:
                    p = a[y, x].copy()
                    if dark and p[:3].max() > 40: p[:3] *= .72
                    o[y + dy, x + dx] = p
        paste(far, -1 if k == 2 else 0, True); paste(near, -1 if k == 0 else 0, False)
    else:
        mid = (x0 + x1) // 2
        for y, x in zip(*np.where(leg)):
            o[y - 2 if (x < mid) == (k == 0) else y, x] = a[y, x]
    for x in range(x0, x1):  # 上半身上提後，髖部補一列
        if al[hip - 1, x] and o[hip - 1, x, 3] == 0: o[hip - 1, x] = a[hip - 1, x]
    s = np.zeros_like(a); s[:39] = up[1:]
    m = s[..., 3] > 0; o[m] = s[m]
    return o


if __name__ == "__main__":
    src, out = sys.argv[1:3]
    for n, (hf, hs, gain) in UNITS.items():
        if not os.path.exists(f"{src}/{n}_south.png"): continue
        os.makedirs(f"{out}/{n}", exist_ok=True)
        for d, v in (("south", "front"), ("west", "side"), ("north", "back"), ("east", "right")):
            a = clean(Image.open(f"{src}/{n}_{d}.png"), gain, 20 if n == "heavy" else 34)
            for k in range(4):
                o = a if k % 2 else march(a, hs if v in ("side", "right") else hf, v in ("side", "right"), k)
                Image.fromarray(o.astype("uint8"), "RGBA").save(f"{out}/{n}/{n}_walk_{v}_{k}.png")
