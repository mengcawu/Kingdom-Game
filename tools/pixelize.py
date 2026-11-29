"""把 AI 生成的「假像素圖」整理成真正的像素 sprite。
用法: python3 tools/pixelize.py 輸入.png 輸出前綴 [角色高度px=48] [顏色數=24]
輸出: <前綴>.png (遊戲用原尺寸, 透明背景) 與 <前綴>_preview.png (放大 8 倍預覽)
"""
import sys
from collections import deque
from PIL import Image

def remove_bg(im, tol=40):
    """從四邊 flood fill 去掉接近白色的背景, 不會吃掉角色內部的白襯衫。"""
    im = im.convert("RGBA"); px = im.load(); W, H = im.size
    def is_bg(c): return all(v > 255 - tol for v in c[:3])
    seen = set(); q = deque()
    for x in range(W): q += [(x, 0), (x, H - 1)]
    for y in range(H): q += [(0, y), (W - 1, y)]
    while q:
        x, y = q.popleft()
        if (x, y) in seen or not (0 <= x < W and 0 <= y < H): continue
        seen.add((x, y))
        if not is_bg(px[x, y]): continue
        px[x, y] = (0, 0, 0, 0)
        q += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return im

def pixelize(src, out, height=48, colors=24):
    im = remove_bg(Image.open(src))
    im = im.crop(im.getbbox())
    w = max(1, round(im.width * height / im.height))
    # 來源沒有真正格線, 先用面積平均縮小再量化, 比直接最近鄰乾淨
    small = im.resize((w, height), Image.BOX)
    alpha = small.getchannel("A").point(lambda a: 255 if a > 128 else 0)
    rgb = small.convert("RGB")
    q = rgb.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    # 外框描一圈深色, 小尺寸下輪廓更清楚
    pad = 2
    res = Image.new("RGBA", (w + pad * 2, height + pad * 2), (0, 0, 0, 0))
    res.paste(q, (pad, pad), alpha)
    p = res.load(); RW, RH = res.size
    outline = []
    for y in range(RH):
        for x in range(RW):
            if p[x, y][3] == 0 and any(0 <= x+dx < RW and 0 <= y+dy < RH and p[x+dx, y+dy][3]
                                       for dx, dy in ((1,0),(-1,0),(0,1),(0,-1))):
                outline.append((x, y))
    for x, y in outline: p[x, y] = (24, 20, 28, 255)
    res.save(out + ".png")
    res.resize((RW * 8, RH * 8), Image.NEAREST).save(out + "_preview.png")
    print(out + ".png", res.size, "colors:", len(res.getcolors(1 << 16)))

if __name__ == "__main__":
    a = sys.argv
    pixelize(a[1], a[2], int(a[3]) if len(a) > 3 else 48, int(a[4]) if len(a) > 4 else 24)
