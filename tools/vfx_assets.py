#!/usr/bin/env python3
"""法術光影貼圖：Kenney Particle Pack ＋ 4 summoning circles（兩者都是 CC0）→ game/assets/vfx/*.webp
白色圖、亮度放在透明度，顏色在遊戲裡上。用法：vfx_assets.py <kenney 的 PNG 資料夾> <summoning circles 資料夾>"""
import os, sys
import numpy as np
from PIL import Image, ImageOps
K, C = sys.argv[1:3]
O = os.path.join(os.path.dirname(__file__), "../game/assets/vfx/")
os.makedirs(O, exist_ok=True)

def save(n, a, s=256):
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")).resize((s, s), Image.LANCZOS)
    Image.merge("RGBA", [Image.new("L", im.size, 255)] * 3 + [im]).save(O + n + ".webp", quality=88, alpha_quality=90, exact=True)

for n in "spark_01 spark_02 spark_03 spark_04 spark_05 spark_06 light_02 magic_02 circle_02 circle_05 flare_01 star_06 star_07 scorch_01 scorch_02 muzzle_01 muzzle_04 twirl_02 twirl_03 fire_01 flame_01 flame_02 flame_04 trace_01 trace_05".split():
    im = Image.open(f"{K}/{n}.png").convert("RGBA")
    a = np.asarray(im).astype(float)
    save(n, a[..., :3].max(2) * a[..., 3] / 255, 512 if n in ("spark_05", "spark_06") else 256)
for i, n in enumerate(("circle5", "circle6", "circle7")):  # 白底黑線 → 線條發亮
    im = Image.open(f"{C}/{n}.png").convert("RGBA")
    im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im).convert("L").resize((512, 512), Image.LANCZOS)
    save(f"rune_{i}", 255 - np.asarray(ImageOps.autocontrast(im)).astype(float), 512)
y = np.abs(np.linspace(-1, 1, 64))  # 光帶的橫切面：中間亮、兩側柔
Image.fromarray((np.tile(((1 - y) ** 2.2 * 255)[:, None], (1, 8))).astype("uint8")).save("/tmp/_r.png")
r = Image.open("/tmp/_r.png"); os.remove("/tmp/_r.png")
Image.merge("RGBA", [Image.new("L", r.size, 255)] * 3 + [r]).save(O + "ribbon.webp", lossless=True, exact=True)
