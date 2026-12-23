"""遊戲畫面用的雜項素材。用法：stage_assets.py [圖示資料夾 標題字型.ttc 標題]，不給參數只做戰鬥底圖
battle_bg/<場景>_{base,ped,blur}.webp：戰鬥底圖、加上我方圓台、弓箭橫移鏡頭用的拉線背景。
ui/：影子、指令圖示、營火四格、標題字。"""
import sys, os, glob, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/assets/"); U = G + "ui/"; os.makedirs(U, exist_ok=True)
K = 2  # 戰鬥底圖存 2 倍（原圖寬 1104，再大沒有意義）
for n, i in (("field", 10), ("forest", 1), ("city", 9), ("fort", 8)):
    # 色調沿用 640×260 的 <場景>.png：每張求一組線性轉換，套回高清原圖
    ref = np.asarray(Image.open(G + f"battle_bg/{n}.png").convert("RGB").resize((64, 26))).reshape(-1, 3).astype(float)
    hi = Image.open(G + f"battle_bg/source/battleback{i}.png").convert("RGB"); lo = np.asarray(hi.resize((640, 360)).crop((0, 40, 640, 300)).resize((64, 26))).reshape(-1, 3)
    M = np.linalg.lstsq(np.c_[lo, np.ones(len(lo))], ref, rcond=None)[0]; h = np.asarray(hi.resize((640 * K, 360 * K), Image.LANCZOS)).astype(float)
    src = Image.fromarray(np.clip(np.dstack([h, np.ones(h.shape[:2])]) @ M, 0, 255).astype("uint8")).crop((0, 40 * K, 640 * K, 300 * K))
    b = Image.new("RGB", (640 * K, 360 * K), (8, 7, 10)); b.paste(src.crop((0, 0, 640 * K, 250 * K)), (0, 50 * K)); b.save(G + f"battle_bg/{n}_base.webp", quality=92)
    def el(w, h):
        q = Image.new("L", (w * 4, h * 4), 0); ImageDraw.Draw(q).ellipse((0, 0, w * 4 - 1, h * 4 - 1), fill=255); return q.resize((w, h), Image.LANCZOS)
    p = b.copy(); q = el(300 * K, 64 * K); p.paste((44, 46, 24), (326 * K, 302 * K), q); p.paste(src.crop((180 * K, 180 * K, 480 * K, 244 * K)), (326 * K, 290 * K), q); p.save(G + f"battle_bg/{n}_ped.webp", quality=92)
    a = np.asarray(b.resize((640, 360), Image.LANCZOS)); W = np.concatenate([a, a[:, ::-1], a], 1)
    Image.fromarray(W).resize((80, 360), Image.BOX).resize((1920, 360), Image.BILINEAR).save(G + f"battle_bg/{n}_blur.webp", quality=90)
for n, rx, ry in (("shadow_ally", 112, 15), ("shadow_enemy", 98, 13)):
    y, x = np.mgrid[-ry * K:ry * K, -rx * K:rx * K] / K; d = np.sqrt((x / rx) ** 2 + (y / ry) ** 2); o = np.zeros((*d.shape, 4), "uint8"); o[..., :3] = (18, 18, 16); o[..., 3] = np.clip((1 - d) * 2.4, 0, 1) * 150
    Image.fromarray(o).save(U + n + ".png")
if len(sys.argv) < 4: sys.exit()
IC = dict(atk="W_Sword006", skill="W_Book02", item="P_Red01", wait="S_Wind07", end="I_Clock", goal="I_Map", save="W_Book06", config="I_Key03", potion="P_Red01", chest="I_Chest01", chest_open="I_Chest02",
          sword="W_Sword003", lance="W_Spear004", greatsword="W_Sword012", axe="W_Axe001", bow="W_Bow02", bigaxe="W_Axe014", shield="E_Wood03", boot="A_Shoes01", heart="S_Holy01")
for k, v in IC.items():
    im = Image.open(glob.glob(f"{sys.argv[1]}/**/{v}.png", recursive=True)[0]).convert("RGBA"); im.crop((1, 1, 33, 33)).save(U + f"ic_{k}.png")
# 營火：熱度往上擴散，四格循環
R = np.random.default_rng(4); C = [(0, 0, 0, 0), (122, 28, 8, 255), (184, 60, 12, 255), (228, 112, 26, 255), (246, 165, 44, 255), (251, 212, 92, 255), (255, 243, 180, 255)]
for i in range(4):
    o = np.zeros((30, 24, 4), "uint8")
    for y in range(30):
        t = (29 - y) / 29
        for x in range(24):
            s = math.sin(t * 7 - i * math.pi / 2) * 2.2 * t; w = 9.5 * (1 - t) ** .75 * (1 + .18 * math.sin(t * 11 - i * math.pi / 2 + 1)) + .4
            tong = max(w - abs(x - 11.5 - s), (4 * (1 - t / .62) - abs(x - 6 + s * .6)) if t < .62 else -1, (4 * (1 - t / .5) - abs(x - 17 + s * .5)) if t < .5 else -1)
            if tong > 0: o[y, x] = C[min(6, 1 + int(tong / 9.5 * 7.5 + (1 - t) * 1.6))]
    m = o[..., 3] > 0; Image.fromarray(o).save(U + f"fire_{i}.png")
def logo(txt, px, fn, gap=4):
    f = next(f for f in (ImageFont.truetype(sys.argv[2], px, index=i) for i in range(10)) if 'TC' in f.getname()[0])  # NotoSerifCJK-Black.ttc 的繁中字面
    w = sum(int(f.getlength(c)) + gap for c in txt) + 8; m = Image.new("L", (w, px + 26), 0); d = ImageDraw.Draw(m); x = 4
    for c in txt: d.text((x, 0), c, font=f, fill=255); x += int(f.getlength(c)) + gap
    m = np.asarray(m) > 110; ys = np.where(m.any(1))[0]; m = np.pad(m[ys[0]:ys[-1] + 1], ((3, 5), (0, 2)))
    H, W = m.shape; o = np.zeros((H, W, 4), "uint8"); ramp = [(255, 246, 206), (246, 222, 150), (224, 182, 92), (186, 134, 58), (138, 90, 40)]
    sh = lambda a, dy, dx: np.roll(np.roll(a, dy, 0), dx, 1)
    ol = np.zeros_like(m)
    for dy in (-1, 0, 1, 2, 3):
        for dx in (-1, 0, 1, 2): ol |= sh(m, dy, dx)
    o[ol] = (20, 14, 16, 255)
    for y in range(H): o[y, m[y]] = (*ramp[min(4, int((y - 3) / (H - 8) * 5))], 255)
    hi = m & ~sh(m, 1, 0); o[hi] = (255, 253, 236, 255); lo = m & ~sh(m, -1, 0); o[lo] = (96, 58, 30, 255)
    Image.fromarray(o).save(U + fn); print(fn, W, H)
logo(sys.argv[3], 58, "logo.png"); logo("第一章", 34, "ch1.png"); logo("完", 58, "fin.png")
