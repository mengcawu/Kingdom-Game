"""王國弓兵的戰鬥圖：由山賊弓手換色（兜帽、圍巾的綠布 → 王國藍），明暗不變。使用者 2026-12-23 定案不另外生成。"""
import os
import numpy as np
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/assets/battle/"); os.makedirs(A + "bowman", exist_ok=True)
for i in range(5):
    a = np.asarray(Image.open(A + f"archer/{i}.webp").convert("RGBA")).astype(np.float32) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx = a[..., :3].max(-1); d = mx - a[..., :3].min(-1) + 1e-6
    h = np.where(mx == g, 2 + (b - r) / d, np.where(mx == r, ((g - b) / d) % 6, 4 + (r - g) / d)) * 60
    w = np.clip((h - 78) / 14, 0, 1) * np.clip((215 - h) / 15, 0, 1) * np.clip((d / (mx + 1e-6) - .08) / .10, 0, 1)
    L = (.3 * r + .59 * g + .11 * b)[..., None]
    a[..., :3] = a[..., :3] * (1 - w[..., None]) + np.clip(np.array([.17, .31, .56]) * L / .33, 0, 1) * w[..., None]
    Image.fromarray((a * 255).round().astype("uint8")).save(A + f"bowman/{i}.webp", quality=92)
