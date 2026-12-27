"""對話人像（腰部以上的新圖）：去背，以洛恩眼睛到下巴的長度為準讓全員的臉一樣大，切在同一個身體位置。
用法：bust_waist.py 原圖資料夾(2048 的 NN_id.jpg) isnet-anime.onnx id... A|B　（A 切在肚臍上方，B 切在上腹）
新角色要補 M、F（眼睛 y、下巴 y）、T（最高點 y）。輸出到原圖資料夾的 out/。其餘說明見 bust.py。"""
import os, sys
import numpy as np, onnxruntime as ort
from PIL import Image
from scipy import ndimage as nd
# 原圖上的頭頂 y、下巴 y、臉中心 x（同 portrait_norm.py）
M = {'01_lorn':(255,903,1030),'02_neo':(200,899,1000),'03_gray':(150,1400,945),'04_nicole':(150,1265,875),'05_chip':(150,1270,830),'06_serene':(150,1225,915),
     '50_vera':(95,1230,950),'51_brugg':(110,1370,945),'52_lucian':(135,1420,910),'90_duke':(150,1370,945),'91_king':(160,1180,910),'92_masked':(200,1480,855),'93_dora':(250,1290,955),'94_ted':(330,1360,910)}
K = 3.5; FACE = 72  # 臉高上限；太高的（帽兜、長髮）縮到整張半身剛好放進對話框上方 196 單位
# 頭髮區（原圖座標 x0,y0,x1,y1）：髮絲之間、馬尾後面殘留的藍底只在這裡用顏色挖掉；眼睛、衣服不在區內，不會被誤挖
ALL = (0, 0, 2048, 2048)
HAIR = {'chip':[ALL], 'lorn':[(0,0,2048,880)], 'neo':[(0,0,2048,800),(1430,1660,1540,2048)], 'gray':[(0,0,2048,1200)], 'nicole':[ALL], 'dora':[ALL],
        'serene':[(0,0,2048,770),(0,770,570,1990),(1130,770,2048,1990),(570,1340,870,1770)], 'vera':[(0,0,2048,640),(0,640,550,1400),(1210,640,2048,1470),(1690,1400,1890,1530)],
        'duke':[(0,0,2048,700),(0,700,460,1450),(1570,700,2048,1440)], 'king':[(0,0,2048,340),(0,340,520,1500),(1290,560,2048,1400)], 'lucian':[(0,0,2048,730),(1400,760,2048,1230)]}


WARM = ('lorn', 'neo', 'gray', 'nicole', 'dora', 'vera')  # 棕、黑、紅髮本身沒有藍：帶一點藍就是沾到底色，門檻收緊並去藍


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
    t, c, x = M[k]
    im = Image.open(f"{sys.argv[1]}/{k}.jpg").convert("RGB").resize((1024, 1024), Image.LANCZOS); a = np.asarray(im).astype(np.float32)
    q = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32); q = q / q.max() - np.float32([.485, .456, .406])
    c0 = f"{sys.argv[1]}/{k}.npy"  # 模型結果暫存，調整邊緣時不必重跑
    m = np.load(c0) if os.path.exists(c0) else run(None, q.transpose(2, 0, 1)[None].astype(np.float32))[0][0, 0]; np.save(c0, m); m = (m - m.min()) / (m.max() - m.min())
    m = np.asarray(Image.fromarray((m * 255).astype("uint8")).resize(im.size, Image.LANCZOS)).astype(np.float32) / 255
    m = np.clip((m - .12) / .76, 0, 1); solid = nd.binary_fill_holes(m > .6); m[solid & nd.binary_erosion(solid, iterations=3)] = 1
    m = hair(k[3:], a, m)
    lb, n = nd.label(m > .3); z = nd.sum(m > .3, lb, range(1, n + 1)); m[(lb > 0) & (lb != 1 + int(np.argmax(z)))] = 0
    m[~nd.binary_dilation(m > .3, iterations=3)] = 0
    m[-3:] = m[-4]; m[:, -3:] = m[:, -4:-3]
    bg = np.median(a[5:80, 5:80].reshape(-1, 3), 0); e = (m > .02) & (m < .98)
    a[e] = np.clip((a[e] - (1 - m[e])[:, None] * bg) / np.maximum(m[e], .3)[:, None], 0, 255)  # 邊緣去掉藍底
    top = {"chip": 0, "ted": 80, "dora": 100, "nicole": 65}.get(k[3:], t - 20)  # 帽兜、帽子、髮髻比頭頂高
    v = sys.argv[-1]; CUT = {"A": .80, "B": .72}[v]
    F = {"lorn": (626, 903), "neo": (583, 899), "chip": (479, 694)}[k[3:]]; T = {"lorn": 233, "neo": 200, "chip": 109}[k[3:]]  # 眼睛、下巴；最高點
    base = K * 194 / (2048 * CUT - 233); s = base * 277 / (F[1] - F[0]) * {'chip': .925}.get(k[3:], 1)  # 以洛恩的臉為準，全員同大（帽兜高的略縮，切線才會落在同一個身體位置）
    h = round(T * s + K * 194); w = round(2048 * s); P = Image.fromarray((np.dstack([a * m[..., None], m * 255])).astype("uint8"), "RGBA").resize((w, w), Image.LANCZOS)
    p = np.asarray(P).astype(np.float32); p = p[:h]; al = p[..., 3:] / 255; p[..., :3] = np.clip(p[..., :3] / np.maximum(al, .02), 0, 255); p[p[..., 3] < 6] = 0
    Image.fromarray(p.astype("uint8"), "RGBA").save(f"{out}/{k[3:]}{v}.webp", quality=92)


def run(_, feed):
    net = ort.InferenceSession(sys.argv[2], providers=["CPUExecutionProvider"])
    return net.run(None, {net.get_inputs()[0].name: feed})


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as p: p.map(one, [k for k in M if len(sys.argv) < 4 or k[3:] in sys.argv[3:-1]])
