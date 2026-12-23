"""把 Gemini 三視圖原地踏步 GIF 還原成地圖小人物（一格一人，40×40）。

用法：python3 gif3view_to_walk.py <GIF> <輸出資料夾> <角色id>
GIF 由左到右為正面、側面、背面。AI 圖的「一個像素」不是正方形（例如洛恩是 5.60×6.86），
必須用各角色量到的格距還原，否則人物會被拉高、像素會糊。
步驟：去背 → 逐格線還原原生像素 → 壓進 40×40 → 選 4 個踏步影格 → 輸出正／左／背／右。
輸出還要再經過 sprite_harmonize.py。
"""
import os
import sys
import numpy as np
from PIL import Image, ImageSequence
from scipy import ndimage as nd

CELL = 40
MAXH = 39
# 角色: (橫向格距, 縱向格距, 是否整張鏡射, 側面原圖是否朝右)
CFG = {
    "lorn": (5.60, 6.86, True, True), "neo": (6.44, 7.10, False, False),
    "gray": (5.86, 6.82, False, False), "nicole": (6.20, 6.96, False, False),
    "chip": (7.14, 8.16, False, False), "serene": (6.16, 6.46, False, True),
    "vera": (6.48, 6.88, False, False), "brugg": (5.38, 6.76, False, False),
    "king": (5.42, 7.12, False, False), "dora": (6.42, 7.10, False, False),
    "ted": (6.44, 7.10, False, False),
    # 原生像素較粗（約 8.16），改用與其他人同密度取樣，人才不會變小
    "duke": (6.45, 7.10, False, False), "lucian": (6.30, 6.90, False, False),
    "masked": (6.30, 7.00, False, False),
}
# 手臂擺動時武器會被頭擋住的角色，側面另外指定看得到武器的影格
SIDE = {"neo": [13, 11, 17, 15], "serene": [14, 17, 20, 17], "ted": [18, 20, 29, 16]}
COARSE = {"duke", "lucian", "masked"}


def background(a):
    """近白且與畫面邊緣相連的區域。"""
    w = a.min(2) > 222
    lab, _ = nd.label(w)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    bg = np.isin(lab, edge[edge > 0])
    # 武器與身體之間被圍住的底色：純白，且四周幾乎全是深色外框（眼白旁有膚色、白衣旁有灰階）
    lab, _ = nd.label((a.min(2) > 236) & ~nd.binary_dilation(bg, iterations=2))
    dark = a.max(2) < 85
    for i, s in enumerate(nd.find_objects(lab), 1):
        s = tuple(slice(max(q.start - 5, 0), q.stop + 5) for q in s)
        m = lab[s] == i
        if m.sum() < 14:
            continue
        c = np.median(a[s][m], 0)
        ring = nd.binary_dilation(m, np.ones((3, 3)), 4) & ~nd.binary_dilation(m, np.ones((3, 3)), 3)
        if c.min() >= 243 and c.max() - c.min() <= 5 and dark[s][ring].mean() > .57:
            bg[s] |= nd.binary_dilation(m, iterations=1)
    return bg


def splits(bg):
    """三個人物之間最空的兩條直線（逐格計算，武器擺動也不會被切到）。"""
    n = (~bg).sum(0).astype(float)
    c = []
    for lo, hi, mid in ((185, 270, 228), (370, 455, 415)):
        lab, k = nd.label(n[lo:hi] <= n[lo:hi].min() + 1)
        runs = [(r[0].stop - r[0].start, lo + (r[0].start + r[0].stop) // 2) for r in nd.find_objects(lab)]
        c.append(max(runs, key=lambda r: r[0] - .05 * abs(r[1] - mid))[1])
    return [(0, c[0]), (c[0], c[1]), (c[1], bg.shape[1])]


def gridlines(energy, p, uniform):
    """動態規劃找格線：間距接近 p，且落在顏色邊界上。"""
    n = len(energy)
    if uniform:
        k = int(round(n / p))
        return np.round(np.linspace(0, n, k + 1)).astype(int)
    e = energy / (energy.mean() + 1e-6)
    lo, hi = int(np.floor(p - 1)), int(np.ceil(p + 1))
    best = np.full(n + 1, -1e9); prev = np.zeros(n + 1, int)
    best[:3] = 0
    for i in range(lo, n + 1):
        for d in range(lo, hi + 1):
            if i - d >= 0:
                v = best[i - d] + (e[i - 1] if i <= n - 1 else 0) - 1.1 * (d - p) ** 2
                if v > best[i]:
                    best[i], prev[i] = v, i - d
    i = n - 3 + int(np.argmax(best[n - 3:]))
    L = [i]
    while i > 2:
        i = prev[i]; L.append(i)
    return np.array(L[::-1])


def restore(a, bg, px, py, uniform):
    """單一人物、單一影格 → 原生像素 RGBA。"""
    lab, n = nd.label(nd.binary_opening(~bg, np.ones((2, 2))), np.ones((3, 3)))
    size = nd.sum(lab > 0, lab, range(1, n + 1))
    keep = np.isin(lab, [i + 1 for i, v in enumerate(size) if v >= 250])  # 去掉飛散雜點
    bg = ~keep
    ys, xs = np.where(nd.binary_opening(~bg, np.ones((3, 3))))
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    a, bg = a[y0:y1, x0:x1], bg[y0:y1, x0:x1]
    dx = np.minimum(np.abs(np.diff(a, axis=1)).max(2), 90); dx[dx < 25] = 0
    dy = np.minimum(np.abs(np.diff(a, axis=0)).max(2), 90); dy[dy < 25] = 0
    gx = gridlines(np.append(dx.sum(0), 0), px, uniform)
    gy = gridlines(np.append(dy.sum(1), 0), py, uniform)
    near = nd.binary_dilation(bg, np.ones((3, 3)), iterations=2)
    out = np.zeros((len(gy) - 1, len(gx) - 1, 4))
    for j in range(len(gy) - 1):
        for i in range(len(gx) - 1):
            t, b, l, r = gy[j], gy[j + 1], gx[i], gx[i + 1]
            if bg[t:b, l:r].mean() > .45:
                continue
            inner = ~near[t + 1:b - 1, l + 1:r - 1]
            if inner.sum() < 4:  # 緊貼底色的格子：取最深的一半，避免混到白底
                c = a[t:b, l:r][~bg[t:b, l:r]]
                c = c[np.argsort(c.sum(1))[:max(3, len(c) // 2)]]
            else:
                c = a[t + 1:b - 1, l + 1:r - 1][inner]
            out[j, i, :3] = np.median(c, 0); out[j, i, 3] = 255
    m = out[..., 3] > 0
    return out[m.any(1)][:, m.any(0)]


def feet(m):
    """左右腳離地高度（正面）。"""
    h, w = m.shape
    f = lambda s: h - 1 - max(np.where(s.any(1))[0], default=0)
    c = w // 2
    return f(m[:, c - 9:c]), f(m[:, c + 1:c + 10])


def pick(BG, span):
    """選 4 格：左腳抬、落地、右腳抬、落地。"""
    x0, x1 = span
    d = []
    for b in BG:
        bg = b[:, x0:x1]
        m = nd.binary_opening(~bg, np.ones((3, 3)))
        body = np.where(m[:300].sum(0) > 60)[0]
        c = int(body.mean())
        low = lambda s: np.where(s.sum(1) > 6)[0].max()
        d.append(low(m[:, c - 55:c - 4]) - low(m[:, c + 4:c + 55]))
    d = np.array(d)
    seq = range(4, len(BG))
    A = max(seq, key=lambda i: (d[i], -i))
    near = [i for i in seq if 3 <= abs(i - A) <= 9]
    B = min(near, key=lambda i: d[i])
    lo, hi = min(A, B), max(A, B)
    mid = min(range(lo + 1, hi), key=lambda i: abs(d[i]) + .1 * abs(i - (lo + hi) / 2))
    return [lo, mid, hi, mid], d


def squash(L, limit, axis):
    """超過上限時抽掉與鄰列最像的列（頭髮或衣身），不縮放，避免變形與糊化。避開眼睛一帶。"""
    out = []
    for a in L:
        while a.shape[axis] > limit:
            b = np.moveaxis(a, axis, 0)
            n = len(b)
            cost = np.abs(np.diff(b, axis=0)).sum((1, 2))
            if axis == 0:
                cost[int(n * .36):int(n * .66)] = 1e9
                cost[int(n * .88):] = 1e9
            cost[:2] = 1e9; cost[-2:] = 1e9
            k = int(cost.argmin())
            a = np.moveaxis(np.delete(b, k, 0), 0, axis)
        out.append(a)
    return out


def main(gif, dst, uid):
    px, py, flip, side_right = CFG[uid]
    fr = [np.asarray(f.convert("RGB")).astype(float) for f in ImageSequence.Iterator(Image.open(gif))]
    BG = [background(a) for a in fr]
    SP = [splits(b) for b in BG]
    idx, d = pick(BG, SP[6][0])
    os.makedirs(dst, exist_ok=True)
    size = {}
    for v, name in enumerate(("front", "side", "back")):
        got = {}
        use = SIDE.get(uid, idx) if name == "side" else idx
        for i in sorted(set(use)):
            x0, x1 = SP[i][v]
            got[i] = restore(fr[i][:, x0:x1], BG[i][:, x0:x1], px, py, uid in COARSE)
        L = [got[i] for i in use]
        size[name] = [g.shape[:2][::-1] for g in got.values()]
        L = squash(squash(L, MAXH - 1, 0), CELL - 2, 1)
        for k, a in enumerate(L):
            im = Image.fromarray(a.astype("uint8"), "RGBA")
            if (name == "side" and side_right) or (name != "side" and flip):
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            c = Image.new("RGBA", (CELL, CELL))
            # 以頭部中心對齊，武器不會把身體推離格子中央
            m = np.array(im)[..., 3] > 0
            hx = np.where(m[:int(m.shape[0] * .5)].sum(0) > 9)[0].mean()
            ox = int(round(CELL / 2 - .5 - hx)); ox = max(1, min(ox, CELL - 1 - im.width))
            c.paste(im, (ox, CELL - 1 - im.height))
            c.save(f"{dst}/{uid}_walk_{name}_{k}.png")
            if name == "side":
                c.transpose(Image.FLIP_LEFT_RIGHT).save(f"{dst}/{uid}_walk_right_{k}.png")
    print(uid, "影格", idx, "原生尺寸", size)


if __name__ == "__main__":
    main(*sys.argv[1:4])
