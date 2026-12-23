"""把 Gemini 三視圖原地踏步 GIF 還原成地圖小人物（一格一人，40×40）。

用法：python3 gif3view_to_walk.py <GIF> <輸出資料夾> <角色id>
GIF 由左到右為正面、側面、背面。AI 圖的「一個像素」不是正方形（例如洛恩是 5.60×6.86），
必須用各角色量到的格距還原，否則人物會被拉高、像素會糊。
步驟：去背 → 逐格線還原原生像素 → 壓進 40×40 → 以站立格為底做踏步（上半身鎖定，只動腳）→ 輸出正／左／背／右。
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
BASE = 1  # GIF 開頭的站立格：最乾淨，武器也都看得到
# 腿長（像素）：以下是可動的部分，長袍類只露出腳掌
LEG = {"lorn": 7, "neo": 5, "gray": 7, "nicole": 7, "chip": 7, "serene": 4, "vera": 6, "brugg": 6,
       "king": 3, "dora": 4, "ted": 4, "duke": 5, "lucian": 5, "masked": 5}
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
        cy, cx = (s[0].start + s[0].stop) / 2, (s[1].start + s[1].stop) / 2
        if m.sum() < 130 and 148 < cy < 202 and (70 < cx < 160 or 283 < cx < 352):
            continue  # 眼白的位置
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


def stride(BG, SP, v):
    """側面：找兩個跨步最開的影格（相隔約半個週期）。"""
    w = []
    for bg, sp in zip(BG, SP):
        m = nd.binary_opening(~bg[:, sp[v][0]:sp[v][1]], np.ones((3, 3)))
        y = np.where(m.sum(1) > 6)[0].max()
        x = np.where(m[y - 14:y].any(0))[0]
        w.append(np.ptp(x))
    w = np.array(w[4:], float)
    A = int(w.argmax())
    far = [i for i in range(len(w)) if 4 <= abs(i - A) <= 8]
    B = max(far, key=lambda i: w[i])
    return A + 4, B + 4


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


def canvas(a, flip):
    """放進 40×40：底部留 1px，以頭部中心左右置中。"""
    if flip:
        a = a[:, ::-1]
    h, w = a.shape[:2]
    m = a[..., 3] > 0
    hx = np.where(m[:h // 2].sum(0) > 9)[0].mean()
    ox = max(1, min(int(round(CELL / 2 - .5 - hx)), CELL - 1 - w))
    c = np.zeros((CELL, CELL, 4))
    c[CELL - 1 - h:CELL - 1, ox:ox + w] = a
    return c


def up(a, n):
    o = np.zeros_like(a)
    o[:CELL - n] = a[n:]
    return o


def leg_span(a):
    """腳掌的左右範圍與兩腳分界（排除杖尖、披風）。"""
    m = a[..., 3] > 0
    foot = m[CELL - 4:CELL - 1].sum(0) >= 2
    lab, n = nd.label(foot)
    cx = np.where(m[4:20].sum(0) > 9)[0].mean()
    runs = [(r[0].start, r[0].stop) for r in nd.find_objects(lab)]
    runs = [r for r in runs if r[1] - r[0] >= 4 and abs((r[0] + r[1]) / 2 - cx) < 11] or [(int(cx) - 7, int(cx) + 8)]
    x0, x1 = runs[0][0], runs[-1][1]
    if len(runs) >= 2:
        g = max(range(len(runs) - 1), key=lambda i: runs[i + 1][0] - runs[i][1])
        c = (runs[g][1] + runs[g + 1][0]) // 2
    else:
        c = (x0 + x1) // 2
    return x0, c, x1


def step(a, side, legh):
    """原地踏步：全身上提 1px，支撐腳留在地面，另一腳再抬 1px。"""
    x0, c, x1 = leg_span(a)
    hip = CELL - 1 - legh
    o = up(a, 1)
    stay, lift = ((c, x1), (x0, c)) if side == 0 else ((x0, c), (c, x1))
    o[hip:, stay[0]:stay[1]] = a[hip:, stay[0]:stay[1]]
    o[hip - 1:CELL - 2, lift[0]:lift[1]] = 0
    src = a[hip + 1:CELL - 1, lift[0]:lift[1]]
    o[hip - 1:hip - 1 + len(src), lift[0]:lift[1]] = src
    return o


def side_step(a, g, legh):
    """側面跨步：上半身鎖定站立格並上提 1px，只換上 GIF 的跨步雙腳。"""
    ma, mg = a[..., 3] > 0, g[..., 3] > 0
    best = max(range(-4, 5), key=lambda d: (ma[4:26] & np.roll(mg, d, 1)[4:26]).sum() - np.abs(a[4:26] - np.roll(g, d, 1)[4:26]).sum() / 900)
    g = np.roll(g, best, 1)
    hip = CELL - 1 - legh
    x0, _, x1 = leg_span(a)
    c = (x0 + x1) // 2
    l, r = max(0, c - 11), min(CELL, c + 12)
    o = up(a, 1)
    leg = np.zeros((CELL, CELL), bool)
    lab, _ = nd.label(g[hip:, l:r, 3] > 0)  # 只取碰得到地面的部分，不帶進披風殘片
    leg[hip:, l:r] = np.isin(lab, [i for i in np.unique(lab[-4:]) if i])
    o[hip:, l:r] = 0
    o[leg] = g[leg]
    gap = (o[hip - 1, :, 3] == 0) & (o[hip - 2, :, 3] > 0) & (o[hip, :, 3] > 0)
    o[hip - 1, gap] = o[hip, gap]
    return o


def main(gif, dst, uid):
    px, py, flip, side_right = CFG[uid]
    fr = [np.asarray(f.convert("RGB")).astype(float) for f in ImageSequence.Iterator(Image.open(gif))]
    BG = [background(a) for a in fr]
    SP = [splits(b) for b in BG]
    os.makedirs(dst, exist_ok=True)
    legh = LEG[uid]

    def get(i, v):
        x0, x1 = SP[i][v]
        a = restore(fr[i][:, x0:x1], BG[i][:, x0:x1], px, py, uid in COARSE)
        a = squash(squash([a], MAXH - 2, 0), CELL - 2, 1)[0]
        return canvas(a, side_right if v == 1 else flip)

    for v, name in enumerate(("front", "side", "back")):
        base = get(BASE, v)
        if name == "side":
            A, B = stride(BG, SP, v)
            L = [side_step(base, get(A, v), legh), base, side_step(base, get(B, v), legh), base]
        else:
            L = [step(base, 0, legh), base, step(base, 1, legh), base]
        for k, a in enumerate(L):
            im = Image.fromarray(a.astype("uint8"), "RGBA")
            im.save(f"{dst}/{uid}_walk_{name}_{k}.png")
            if name == "side":
                im.transpose(Image.FLIP_LEFT_RIGHT).save(f"{dst}/{uid}_walk_right_{k}.png")
    print(uid, "側面跨步影格", A, B)


if __name__ == "__main__":
    main(*sys.argv[1:4])
