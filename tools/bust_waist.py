"""對話人像（腰部以上的新圖）：去背，以洛恩眼睛到下巴的長度為準讓全員的臉一樣大，切在同一個身體位置。
用法：bust_waist.py 原圖資料夾(2048 的 id.jpg) isnet-anime.onnx id... A|B　（A 切在肚臍上方，B 切在上腹）
新角色在 C 補一行。輸出到原圖資料夾的 out/。其餘說明見 bust.py。"""
import os, sys
import numpy as np, onnxruntime as ort
from PIL import Image, ImageDraw
from scipy import ndimage as nd
# 原圖（2048）上的眼睛 y、下巴 y（有鬍子的抓鬍子裡的下巴）、最高點 y、大小微調（帽兜高、臉短的略縮，壯漢略大，切線才會落在同一個身體位置）
C = {'lorn':(626,903,233,1), 'neo':(583,899,200,1), 'gray':(446,721,157,1.04), 'nicole':(477,682,101,.85), 'chip':(479,694,109,.925), 'serene':(530,797,150,1), 'vera':(488,702,178,.9),
     'brugg':(432,763,117,1.08), 'lucian':(514,821,141,1.04), 'duke':(415,676,130,1), 'king':(449,694,167,1.02), 'masked':(445,700,111,.97), 'dora':(678,975,217,1.03), 'ted':(512,755,178,.97),
     'shop_weapon':(456,774,146,.92), 'shop_item':(643,991,119,1), 'shop_church':(551,861,122,1)}
K = 3.5  # 圖檔像素／畫面單位
# 頭髮區（原圖座標 x0,y0,x1,y1）：髮絲之間、馬尾後面殘留的藍底只在這裡用顏色挖掉；眼睛、衣服不在區內，不會被誤挖
ALL = (0, 0, 2048, 2048)
HAIR = {'lorn':[(0,0,2048,880)], 'neo':[(0,0,2048,800),(1430,1660,1540,2048)], 'gray':[(0,0,2048,640),(1330,1200,1450,1640),(620,1360,710,1640)], 'masked':[(1270,1350,1410,1640)], 'nicole':[ALL], 'chip':[ALL], 'dora':[ALL], 'brugg':[ALL], 'shop_weapon':[ALL],
        'serene':[(0,0,2048,1000),(1270,1480,2048,1720)], 'vera':[(0,0,2048,740)], 'lucian':[(0,0,2048,680)], 'duke':[(0,0,2048,680),(1330,1290,1420,1750)], 'king':[(0,0,2048,760)],
        'ted':[(0,0,1100,740),(1290,0,2048,740),(1100,340,1290,740)], 'shop_item':[(0,0,2048,1450)]}
MAGENTA = ('shop_church',)


WARM = ('lorn', 'neo', 'gray', 'nicole', 'dora', 'vera', 'chip', 'brugg', 'shop_weapon')  # 棕、黑、紅髮本身沒有藍：帶一點藍就是沾到底色，門檻收緊並去藍


def magenta(a, m):  # 洋紅底：紅藍同時高過綠就是底色
    f = lambda q: np.minimum(q[..., 0], q[..., 2]) - q[..., 1]
    b = np.clip((f(a) - 28) / 150, 0, 1); m = np.where(nd.binary_dilation(b > .9, iterations=5), 1 - b, np.maximum(m, .0))
    e = nd.binary_dilation(b > .9, iterations=9); c = np.maximum(f(a), 0) * e
    a[..., 0] -= c * (b < .95); a[..., 2] -= c * (b < .95)
    return m


# 模型把暗色披風當成背景刪掉的：這些區塊改用「和底色不同」判斷，整片補回來
CAPE = {'lucian':[(100,1240,760,2048),(1260,1195,2048,2048)]}

# 披風和底色同色、分不出來的：直接描出外形
POLY = {'lorn':[(1690,1290),(1706,1290),(1717,1340),(1725,1390),(1735,1440),(1744,1490),(1755,1540),(1772,1590),(1791,1640),(1814,1700),(1690,1700)]}


def cape(k, a, m):
    out = nd.binary_erosion(m < .02, iterations=4) & (a[..., 0] < a[..., 1])
    w = nd.gaussian_filter(out.astype(np.float32), 40) + 1e-4; bg = np.dstack([nd.gaussian_filter(a[..., c] * out, 40) / w for c in range(3)])
    d = nd.gaussian_filter(a, (1.2, 1.2, 0)); f = ((d[..., 0] - d[..., 1]) - (bg[..., 0] - bg[..., 1]) > 9) | (d.sum(-1) < bg.sum(-1) * .55)
    f = nd.binary_fill_holes(nd.binary_closing(f | (m > .6), iterations=4)); f = nd.binary_opening(f, iterations=2)
    z = np.zeros(m.shape, bool)
    for x0, y0, x1, y1 in CAPE[k]: z[y0 // 2:y1 // 2, x0 // 2:x1 // 2] = True
    return np.where(z, np.maximum(m, nd.gaussian_filter(f.astype(np.float32), .8)), m)


def hair(k, a, m):
    if k not in HAIR: return m
    out = nd.binary_erosion(m < .02, iterations=4).astype(np.float32)  # 只用確定是背景的地方估藍底，畫框內有明暗也跟得上
    w = nd.gaussian_filter(out, 30) + 1e-4
    bg = np.dstack([nd.gaussian_filter(a[..., c] * out, 30) / w for c in range(3)])
    far = w < .01; bg[far] = np.median(a[out > 0], 0)
    d = nd.gaussian_filter(a, (.6, .6, 0)); blue = (d[..., 2] - d[..., 0]) / np.maximum(bg[..., 2] - bg[..., 0], 8)  # 1 = 純底色，0 = 頭髮
    b = np.clip((blue - (.14 if k in WARM else .3)) / (.34 if k in WARM else .4), 0, 1) * np.clip((1.9 - d.sum(-1) / bg.sum(-1)) / .4, 0, 1)  # 比底色亮很多的是髮色反光，留著
    z = np.zeros(m.shape, bool)
    for x0, y0, x1, y1 in HAIR[k]: z[y0 // 2:y1 // 2, x0 // 2:x1 // 2] = True
    core = nd.binary_opening(b > .8, iterations=1); lb, n = nd.label(b > .15)
    keep = np.isin(lb, np.unique(lb[core & z]))  # 從確定的藍底往外長，頭髮裡的零星藍點不動
    m = np.where(z & keep, np.minimum(m, 1 - b), m)
    # 細髮絲、髮緣整條染到藍底的：換成最近一塊實心頭髮的顏色（略暗）
    solid = nd.binary_erosion(m > .95, iterations=3)
    e = z & (m > .02) & ~nd.binary_dilation(solid, iterations=2) & (np.clip(blue, 0, 9) > (.1 if k in WARM else .55)) & (d.sum(-1) < 480)
    iy, ix = nd.distance_transform_edt(~(solid & (blue < (.1 if k in WARM else .7))), return_distances=False, return_indices=True)
    near = nd.gaussian_filter(a, (2, 2, 0))[iy, ix] * .85
    a[e] = near[e]
    if k in WARM:
        e = z & (nd.minimum_filter(m, 7) < .9)
        a[..., 2] = np.where(e, np.minimum(a[..., 2], np.maximum(a[..., 0], a[..., 1] * .9)), a[..., 2])
        a[..., 1] = np.where(e, np.minimum(a[..., 1], a[..., 0] * 1.05 + 4), a[..., 1])
    return m


out = sys.argv[1] + "/out"; os.makedirs(out, exist_ok=True)


def one(k):
    im = Image.open(f"{sys.argv[1]}/{k}.jpg").convert("RGB").resize((1024, 1024), Image.LANCZOS); a = np.asarray(im).astype(np.float32); o = a.copy()
    q = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32); q = q / q.max() - np.float32([.485, .456, .406])
    c0 = f"{sys.argv[1]}/{k}.npy"  # 模型結果暫存，調整邊緣時不必重跑
    m = np.load(c0) if os.path.exists(c0) else run(None, q.transpose(2, 0, 1)[None].astype(np.float32))[0][0, 0]; np.save(c0, m); m = (m - m.min()) / (m.max() - m.min())
    m = np.asarray(Image.fromarray((m * 255).astype("uint8")).resize(im.size, Image.LANCZOS)).astype(np.float32) / 255
    m = np.clip((m - .12) / .76, 0, 1); solid = nd.binary_fill_holes(m > .6); m[solid & nd.binary_erosion(solid, iterations=3)] = 1
    if k in CAPE: m = cape(k, a, m)
    if k in POLY:
        q = Image.new("L", (4096, 4096)); ImageDraw.Draw(q).polygon([(x * 2, y * 2) for x, y in POLY[k]], fill=255)
        m = np.maximum(m, np.asarray(q.resize(im.size, Image.LANCZOS)).astype(np.float32) / 255)
    m = magenta(a, m) if k in MAGENTA else hair(k, a, m)
    lb, n = nd.label(m > .3); z = nd.sum(m > .3, lb, range(1, n + 1)); m[(lb > 0) & (lb != 1 + int(np.argmax(z)))] = 0
    m[~nd.binary_dilation(m > .3, iterations=3)] = 0
    m[-3:] = m[-4]; m[:, -3:] = m[:, -4:-3]
    bg = np.median(o[5:80, 5:80].reshape(-1, 3), 0); e = (m > .02) & (m < .98)
    if k not in MAGENTA: a[e] = np.clip((a[e] - (1 - m[e])[:, None] * bg) / np.maximum(m[e], .3)[:, None], 0, 255)  # 邊緣去掉藍底
    v = sys.argv[-1]; CUT = {"A": .80, "B": .72}[v]
    eye, chin, T, f = C[k]
    base = K * 194 / (2048 * CUT - 233); s = base * 277 / (chin - eye) * f  # 以洛恩的臉為準，全員同大
    h = round(T * s + K * 194); w = round(2048 * s); P = Image.fromarray((np.dstack([a * m[..., None], m * 255])).astype("uint8"), "RGBA").resize((w, w), Image.LANCZOS)
    p = np.asarray(P).astype(np.float32); p = p[:h]; al = p[..., 3:] / 255; p[..., :3] = np.clip(p[..., :3] / np.maximum(al, .02), 0, 255); p[p[..., 3] < 6] = 0
    lb, n = nd.label(p[..., 3] > 0); z = nd.sum(lb > 0, lb, range(1, n + 1)); p[(lb > 0) & (lb != 1 + int(np.argmax(z)))] = 0  # 裁切後懸空的（弓尖）拿掉
    Image.fromarray(p.astype("uint8"), "RGBA").save(f"{out}/{k}{v}.webp", quality=92)


def run(_, feed):
    net = ort.InferenceSession(sys.argv[2], providers=["CPUExecutionProvider"])
    return net.run(None, {net.get_inputs()[0].name: feed})


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as p: p.map(one, [k for k in C if k in sys.argv[3:-1]])
