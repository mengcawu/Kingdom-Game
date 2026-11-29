"""把 AI 生成的一列 sprite sheet 切成單格: 去背、以腳底對齊、輸出 sheet 與預覽 GIF。
用法: python3 tools/slice_sheet.py 輸入圖 輸出前綴 [格數=4] [每格毫秒=160]
輸出: <前綴>_1.png..N.png、<前綴>_sheet.png (透明)、<前綴>_preview.gif
"""
import sys
from collections import deque
from PIL import Image
from pixelize import remove_bg

def components(im):
    a = im.getchannel("A").load(); W, H = im.size
    seen = bytearray(W * H); comps = []
    for y in range(H):
        for x in range(W):
            if a[x, y] and not seen[y * W + x]:
                q = deque([(x, y)]); seen[y * W + x] = 1; pts = []
                while q:
                    i, j = q.popleft(); pts.append((i, j))
                    for u, v in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
                        if 0 <= u < W and 0 <= v < H and a[u, v] and not seen[v * W + u]:
                            seen[v * W + u] = 1; q.append((u, v))
                comps.append(pts)
    return comps

def slice_sheet(src, out, n=4, ms=160):
    im = remove_bg(Image.open(src), tol=30); px = im.load()
    comps = sorted(components(im), key=len, reverse=True)
    mains = comps[:n]
    # 支援多列網格: 依垂直中心分列 (與上一個相差超過角色高度一半就換列), 列內由左到右
    cy = lambda c: sum(p[1] for p in c) / len(c)
    hgt = max(max(p[1] for p in c) - min(p[1] for p in c) for c in mains)
    mains.sort(key=cy); rows = [[mains[0]]]
    for c in mains[1:]:
        if cy(c) - cy(rows[-1][-1]) < hgt / 2: rows[-1].append(c)
        else: rows.append([c])
    mains = [c for r in rows for c in sorted(r, key=lambda c: min(p[0] for p in c))]
    boxes = [(min(p[0] for p in c), min(p[1] for p in c), max(p[0] for p in c) + 1, max(p[1] for p in c) + 1) for c in mains]
    frames = []
    for c, b in zip(mains, boxes):
        f = Image.new("RGBA", (b[2] - b[0], b[3] - b[1]), (0, 0, 0, 0)); fp = f.load()
        for x, y in c: fp[x - b[0], y - b[1]] = px[x, y]
        # 頭頂中心當水平錨點 (劍、大衣會左右飄, 頭最穩)
        top = [x for x, y in c if y < b[1] + (b[3] - b[1]) * 0.15]
        frames.append((f, (min(top) + max(top)) / 2 - b[0], b[3]))
    left = max(ax for f, ax, _ in frames); right = max(f.width - ax for f, ax, _ in frames)
    floor = max(bt for *_, bt in frames); height = max(bt - b[1] for (_, _, bt), b in zip(frames, boxes))
    W, H = int(left + right) + 4, height + 4
    cells = []
    for i, ((f, ax, bt), b) in enumerate(zip(frames, boxes)):
        cell = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cell.paste(f, (int(left - ax) + 2, H - 2 - f.height), f)  # 腳底貼齊底線
        cell.save(f"{out}_{i+1}.png"); cells.append(cell)
    sheet = Image.new("RGBA", (W * n, H), (0, 0, 0, 0))
    for i, c in enumerate(cells): sheet.paste(c, (i * W, 0))
    sheet.save(f"{out}_sheet.png")
    g = [Image.alpha_composite(Image.new("RGBA", (W, H), (230, 230, 230, 255)), c).convert("RGB").resize((W // 2, H // 2), Image.NEAREST) for c in cells]
    g[0].save(f"{out}_preview.gif", save_all=True, append_images=g[1:], duration=ms, loop=0)
    print(out, "cell", (W, H), "heads x", [round(ax + b[0]) for (_, ax, _), b in zip(frames, boxes)], "feet", [bt for *_, bt in frames])

if __name__ == "__main__":
    a = sys.argv
    slice_sheet(a[1], a[2], int(a[3]) if len(a) > 3 else 4, int(a[4]) if len(a) > 4 else 160)
