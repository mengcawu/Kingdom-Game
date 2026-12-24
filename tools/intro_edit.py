"""把 11 段片頭影片和音樂剪成一支。用法：python3 tools/intro_edit.py <素材資料夾> <輸出.mp4> [字型.ttf]
素材：01…07、09…12.mp4、menu.mp4（720p 24fps）、music.mp3。
音樂 163.2 BPM，第一個小節線在 0.536 秒，一小節 1.4706 秒，第 15 小節後（22.594 秒）是最後一擊。
音樂前面加 9 拍（火把聲＋五聲鐘）讓五個符紋依序亮起，切到洛恩時正好落在第一個小節線。"""
import sys, subprocess, wave
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1].rstrip("/") + "/", sys.argv[2]
FONT = sys.argv[3] if len(sys.argv) > 3 else None
W, H, FPS = 1280, 720, 24
BEAT = 60 / 163.2; BAR = BEAT * 4; PRE = 9 * BEAT          # 前奏長度；洛恩在 PRE 秒切入
M0 = PRE - 0.536                                            # 音樂起點
TAIL = 3.4                                                  # 最後一擊之後
END = PRE + 15 * BAR + TAIL

# 鏡頭表：(檔名, 小節數, 素材起點, 素材終點, 推近量)；起點大於終點 = 倒著播
CUTS = [
    ("02", 2, 0.00, 2.80, 0),
    ("03", 1, 1.45, 3.05, 0),
    ("04", 1, 1.90, 3.70, 0),
    ("05", 1, 0.50, 2.10, 0),
    ("06", 1, 0.12, 1.55, 0),
    ("07", 1, 0.50, 1.90, .05),
    ("09", 2, 0.50, 3.50, 0),
    ("10", 1, 1.25, 2.85, .04),
    ("11", 2, 0.12, 3.05, .05),
    ("12", 3, 3.95, 0.00, 0),
]

def load(n):
    c = cv2.VideoCapture(D + n + ".mp4"); f = []
    while True:
        ok, x = c.read()
        if not ok: return f
        f.append(x)

def zoom(im, z, cx=.5, cy=.5):
    if abs(z - 1) < 1e-4: return im
    A = np.float32([[z, 0, W * cx * (1 - z)], [0, z, H * cy * (1 - z)]])
    return cv2.warpAffine(im, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

# ---- 01：符紋遮罩直接從使用者的影片抓刻痕 ----
C = [(640, 107), (895, 284), (805, 577), (476, 577), (385, 284)]  # 空 火 水 地 風
yy, xx = np.mgrid[:H, :W].astype(np.float32)
# 每個圓盤 380×380 座標（實際的 2 倍）：保留區、要剔除的裂縫
KEEP = [[(88, 55), (295, 55), (295, 322), (88, 322)],
        [(170, 30), (215, 50), (236, 128), (292, 108), (310, 210), (290, 300), (200, 345), (110, 310), (62, 220), (90, 112), (142, 128)],
        [(18, 55), (362, 55), (362, 312), (18, 312)],
        [(78, 58), (297, 58), (297, 275), (308, 275), (308, 312), (70, 312), (70, 275), (78, 275)],
        [(30, 30), (350, 30), (350, 235), (285, 240), (270, 350), (30, 350)]]
CUT = [[], [], [[(263, 0), (300, 0), (300, 88), (273, 70)], [(280, 293), (330, 270), (330, 380), (276, 380)]], [], [[(20, 30), (100, 30), (134, 92), (134, 128), (20, 100)]]]
def runes(fr):
    med = np.median(np.array(fr[::4]), 0).astype(np.uint8); g = cv2.cvtColor(med, cv2.COLOR_BGR2GRAY)
    bh = cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    out = []
    for (x, y), keep, cut in zip(C, KEEP, CUT):
        o = np.array([x - 95, max(0, y - 95)]); z = np.zeros((H, W), np.uint8)
        P = lambda q: (np.array(q) / 2 + o).round().astype(np.int32)
        cv2.fillPoly(z, [P(keep)], 1)
        for q in cut: cv2.fillPoly(z, [P(q)], 0)
        m = ((bh > (38 if y != 284 or x < 640 else 26) - (12 if (x, y) == (805, 577) else 0)) & (z > 0) & (np.hypot(xx - x, yy - y) < 89)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        n, l, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); k = np.zeros((H, W), np.float32)
        for i in range(1, n):
            if st[i, 4] > 24: k[l == i] = 1
        out.append(cv2.GaussianBlur(k, (0, 0), .8))
    return out

def shot01(fr):
    R = runes(fr); gl = [np.clip(m * 1.15 + cv2.GaussianBlur(m, (0, 0), 4) * .42 + cv2.GaussianBlur(m, (0, 0), 22) * 1.0, 0, 1.7) for m in R]
    d = np.hypot(xx - 640, yy - 370); ring = np.exp(-((d - 270) / 7) ** 2)
    for x, y in C: ring *= np.clip((np.hypot(xx - x, yy - y) - 112) / 5, 0, 1)
    ring = ring + cv2.GaussianBlur(ring, (0, 0), 16) * .9
    col = np.array([205, 238, 255], np.float32)
    for i in range(round(PRE * FPS)):
        s = i / FPS; f = fr[min(i, len(fr) - 1)].astype(np.float32)
        near = np.exp(-np.hypot(xx - 1030, yy - 420) / 620)
        e = min(1, s / .55); e = e * e * (3 - 2 * e); f *= (e * (.62 + .38 * near))[..., None]
        g = np.zeros((H, W), np.float32)
        for k, G in enumerate(gl):
            u = s - (1.6 + k) * BEAT
            if u >= 0: g += G * min(1, u / .08) * (.9 + .9 * np.exp(-u * 7))
        u = s - 6.7 * BEAT
        if u >= 0: g += ring * min(1, u / .3) + sum(gl) * .5 * np.exp(-u * 4)
        o = 255 - (255 - f) * np.exp(-np.clip(g, 0, 1.8)[..., None] * col / 255 * 1.3)
        u = (s - (PRE - .42)) / .42
        if u > 0: o = o + (255 - o) * min(1, u) ** 1.6
        yield zoom(np.clip(o, 0, 255).astype(np.uint8), 1 + .07 * s / PRE, .5, .5)

# ---- 標題 ----
def logo():
    big = ImageFont.truetype(FONT, 104)
    try: big.set_variation_by_axes([900])
    except Exception: pass
    a = Image.new("L", (W, H), 0); d = ImageDraw.Draw(a); x = 84
    for ch in "灰鷹傭兵團": d.text((x, 150), ch, font=big, fill=255); x += 108
    m = np.array(a).astype(np.float32) / 255
    ed = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    ed = cv2.GaussianBlur(ed, (0, 0), .8); sh = cv2.GaussianBlur(ed, (0, 0), 14)
    ys = np.where(m.max(1) > .5)[0]; t = np.clip((yy - ys[0]) / (ys[-1] - ys[0]), 0, 1)[..., None]
    top, mid, bot = (np.array(c, np.float32) for c in ((235, 250, 255), (150, 208, 240), (92, 140, 190)))
    c = np.where(t < .5, top + (mid - top) * t * 2, mid + (bot - mid) * (t * 2 - 1))
    dark = np.array([46, 28, 20], np.float32)
    y0 = ys[-1] + 34; ln = np.exp(-((yy - y0) / 1.3) ** 2) * np.clip((xx - 84) / 60, 0, 1) * np.clip((84 + 540 - xx) / 60, 0, 1) * (xx > 84)
    return m[..., None], ed[..., None], sh[..., None], c, dark, ln[..., None], (ys[0], ys[-1])

def put_logo(f, L, u):
    m, ed, sh, c, dark, ln, _ = L; f = f.astype(np.float32); a = min(1, u / .10)
    f = f * (1 - sh * .55 * a) + dark * sh * .55 * a
    f = f * (1 - ed * .92 * a) + dark * ed * .92 * a
    sw = np.exp(-((xx + (yy - 200) * .5 - (40 + 900 * (u - .35) / .8)) / 34) ** 2)[..., None]
    cc = np.clip(c + 160 * np.exp(-u * 5) + 150 * sw, 0, 255)
    f = f * (1 - m * a) + cc * m * a
    w = np.clip((u - .15) / .4, 0, 1); f = f + (np.array([190, 228, 246], np.float32) - f) * ln * w
    f = f + (255 - f) * (.75 * np.exp(-u * 9))
    return np.clip(f, 0, 255).astype(np.uint8)

def frames():
    yield from shot01(load("01")); n = round(PRE * FPS); b = 0
    for name, bars, a, z, push in CUTS:
        fr = load(name); t0 = PRE + b * BAR; b += bars; e = round((PRE + b * BAR) * FPS); N = e - n
        for i in range(N):
            u = i / max(1, N - 1); q = a + (z - a) * u; f = fr[int(np.clip(round(q * FPS), 0, len(fr) - 1))]
            s = i / FPS; k = 1 + push * u
            if name not in ("09", "10", "12"): k += .035 * np.exp(-s * 14)          # 切點輕微一震
            if name == "11": k += .03 * np.exp(-((s % BEAT)) * 12)
            f = zoom(f, k)
            w = {"02": .95 * np.exp(-s * 6), "11": .8 * np.exp(-s * 12), "12": np.exp(-s * 5)}.get(name, 0)
            if w > .01: f = cv2.addWeighted(f, 1 - w, np.full_like(f, 255), w, 0)
            if name == "09" and s < .2: f = (f * (s / .2)).astype(np.uint8)          # 由黑切入，和前面的主角群隔開
            if name == "10" and s < .12: f = (f * (s / .12)).astype(np.uint8)
            yield f
        n = e
    fr = load("menu"); L = logo() if FONT else None
    for i in range(round(END * FPS) - n):
        f = fr[i % len(fr)]; yield put_logo(f, L, i / FPS) if L else f

# ---- 聲音 ----
SR = 48000
def snd(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
def audio():
    A = np.zeros((int(END * SR) + SR, 2), np.float32)
    def add(x, t, g):
        i = int(t * SR); x = x[:len(A) - i]; A[i:i + len(x)] += x * g
    def fade(x, a, b):
        a, b = int(a * SR), int(b * SR); x = x.copy(); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]; return x
    add(snd(D + "music.mp3"), M0, .92)
    add(fade(snd(D + "01.mp4")[:int((PRE + .1) * SR)], .4, .3), 0, 1.6)              # 火把聲
    for k, nt in enumerate((62, 65, 69, 72, 74)):                                     # 五聲鐘：D F A C D，和音樂同調
        t = np.arange(int(3.2 * SR)) / SR; f0 = 440 * 2 ** ((nt - 69) / 12); x = np.zeros_like(t)
        for r, g, dc in ((.5, .5, 1.1), (1, 1, 1.6), (1.19, .35, 2.4), (1.5, .3, 2.6), (2, .55, 2.6), (2.74, .22, 4), (4.1, .12, 7)): x += g * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * dc)
        x *= np.minimum(1, t / .003); p = .5 + (.0, .25, .15, -.15, -.25)[k]
        add(np.stack([x * (1 - p), x * p], 1).astype(np.float32), (1.6 + k) * BEAT, .13)
    t = np.arange(int(1.5 * SR)) / SR; n = np.random.RandomState(1).randn(len(t)); n = np.convolve(n, np.ones(5) / 5, "same") * (t / 1.5) ** 3.2  # 吸氣般的上揚
    add(np.stack([n, n[::-1] * 0 + n], 1).astype(np.float32), PRE - 1.5, .045)
    b = 0
    for name, bars, a, z, _ in CUTS:   # 影片自帶的音效墊在音樂下面
        g = {"07": .8, "09": .55, "10": .30, "11": .35}.get(name, 0)
        if g:
            x = snd(D + name + ".mp4")[int(a * SR):int((a + bars * BAR + .25) * SR)]; add(fade(x, .02, .25), PRE + b * BAR, g)
        b += bars
    A = A[:int(END * SR)]; k = int(.9 * SR); A[-k:] *= np.linspace(1, 0, k)[:, None]
    A = np.tanh(A * 1.0); A *= .93 / np.abs(A).max(); return A

if __name__ == "__main__":
    w = wave.open(OUT + ".wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((audio() * 32767).astype("<i2").tobytes()); w.close()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", OUT + ".wav",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
    c = 0
    import itertools
    lim = float(sys.argv[4]) if len(sys.argv) > 4 else END      # 第 4 個參數：只輸出前幾秒（試看用）
    for f in itertools.islice(frames(), round(lim * FPS)): p.stdin.write(f.tobytes()); c += 1
    p.stdin.close(); p.wait(); print(c, "格", c / FPS, "秒")
