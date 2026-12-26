"""回合字：把 Cinzel Black（SIL OFL 1.1）畫成浮雕金字。輸出 game/assets/ui/ph_{player,enemy,phase}.png，存 2 倍。
用法：python3 tools/phase_text.py Cinzel_900Black.ttf"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
U = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/assets/ui/")
H, Q = 88, 4  # 成品高（2 倍圖）、超取樣
R = np.array([[74, 34, 10], [138, 72, 18], [196, 122, 30], [238, 176, 58], [255, 222, 120], [255, 246, 206]], float)


def word(s, ft):
    x0, y0, x1, y1 = ft.getbbox(s); pad = 9 * Q
    im = Image.new("L", (x1 - x0 + pad * 2, H * Q)); ImageDraw.Draw(im).text((pad - x0, (H * Q - (y1 - y0)) // 2 - y0), s, 255, font=ft)
    m = np.asarray(im) > 128; h, w = m.shape; w -= w % (Q * 2); m = m[:, :w]
    d = nd.distance_transform_edt(m) / Q
    z = nd.gaussian_filter(np.minimum(d, 4.2), 1.6); gy, gx = np.gradient(z, 1 / Q)
    lam = (gx * .46 + gy * .66 + .60) / np.sqrt(gx ** 2 + gy ** 2 + 1)
    yy = np.linspace(0, 1, h)[:, None]
    v = np.clip(.10 + lam * .80 + .10 * np.cos((yy - .42) * 14) * (d > 3), 0, 1)
    k = v * (len(R) - 1); i = np.clip(k.astype(int), 0, len(R) - 2); f = (k - i)[..., None]
    c = R[i] * (1 - f) + R[i + 1] * f
    o = np.zeros((h, w, 4)); out = nd.distance_transform_edt(~m) / Q
    sh = np.roll(out, (4 * Q, 3 * Q), (0, 1)); a = np.clip(3.2 - sh, 0, 1) * .55
    o[..., 3] = a * 255
    e = np.clip(4.0 - out, 0, 1); o[..., :3] = np.array([30, 12, 8]); o[..., 3] = np.maximum(o[..., 3], e * 255)
    g = np.clip(2.0 - out, 0, 1)[..., None]; o[..., :3] = o[..., :3] * (1 - g) + np.array([112, 30, 16]) * g  # 深紅內緣
    o[m, :3] = c[m]; o[m, 3] = 255
    A = o[..., 3:] / 255; p = np.concatenate([o[..., :3] * A, A], -1).reshape(H, Q, w // Q, Q, 4).mean((1, 3))
    rgb = p[..., :3] / np.maximum(p[..., 3:], 1e-3)
    return Image.fromarray(np.concatenate([rgb, p[..., 3:] * 255], -1).clip(0, 255).astype("uint8"))


ft = ImageFont.truetype(sys.argv[1], 56 * Q)
for s in ("PLAYER", "ENEMY", "PHASE"): im = word(s, ft); im.save(U + f"ph_{s.lower()}.png"); print(s, im.size)
