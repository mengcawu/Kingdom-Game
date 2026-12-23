"""戰鬥圖驗收：圖片或影片。不合格就退回生成端，不用後製補救。用法：check_battle_art.py 檔案 [back|front]"""
import subprocess, sys, tempfile, glob, os
import cv2
import numpy as np
from scipy import ndimage as nd
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from battle_sprite import key

def measure(a):
    m = key(a); ys,xs = np.where(m); H,W = m.shape; h = ys.max()+1-ys.min()
    bg = a[~nd.binary_dilation(m,iterations=6)].astype(float); k = h/130
    s = cv2.resize(a,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA); ms = cv2.resize(m.astype(np.float32),(s.shape[1],s.shape[0]),interpolation=cv2.INTER_AREA) > .98
    hsv = cv2.cvtColor(s,cv2.COLOR_RGB2HSV).astype(float); V = hsv[...,2]; ink = ms & (V < 55); away = ms & ~nd.binary_dilation(ink)
    # 紋理：在原圖尺度、離開墨線的平塗區內量高頻殘差
    G = cv2.cvtColor(a,cv2.COLOR_RGB2GRAY).astype(np.float32); hp = np.abs(G-cv2.GaussianBlur(G,(0,0),k*.5)); far = m & ~nd.binary_dilation((G < 60)&m, iterations=max(2,int(k*.8)))
    far = nd.binary_erosion(far, iterations=2); col = away & (V > 60); S = hsv[...,1][col]/2.55
    return dict(紋理=float(hp[far].mean()), 主色飽和=float(np.percentile(S,75)), 內部墨線=float((ink & nd.binary_erosion(ms,iterations=3)).sum()/max(1,ms.sum())*100),
      背景不均=float(bg.std(0).max()), 人物高=h/H*100, 上方留白=ys.min()/H*100, 左留白=xs.min()/W*100, 右留白=(W-1-xs.max())/W*100, 下緣=(H-1-ys.max())/H*100, 腳x=float(xs[ys > ys.max()-h*.05].mean()/W*100))

# 紋理、飽和、墨線只列出供比較，不當退件條件：畫風以使用者的 FLOW 圖為準（洛恩首格：紋理 5.1、飽和 50、墨線 17）
RULE = {"背景不均":(0,6),"上方留白":(8,60),"左留白":(8,80),"右留白":(8,80),"下緣":(1,12)}
def report(r):
    bad = [k for k,(lo,hi) in RULE.items() if not lo <= r[k] <= hi]
    for k,v in r.items(): print(f"  {'✗' if k in bad else '✓' if k in RULE else '·'} {k:<5} {v:6.1f}" + (f"   標準 {RULE[k][0]}～{RULE[k][1]}" if k in RULE else ""))
    print("  結論：", "合格" if not bad else "退回：" + "、".join(bad)); return not bad

if __name__ == "__main__":
    f = sys.argv[1]
    if f.lower().endswith((".mp4",".mov",".webm")):
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(["ffmpeg","-loglevel","error","-i",f,"-vf","fps=8",t+"/%03d.png"],check=True)
            R = [measure(np.asarray(Image.open(p).convert("RGB")).copy()) for p in sorted(glob.glob(t+"/*.png"))]
        ok = [n for n,r in enumerate(R) if min(r["上方留白"],r["左留白"],r["右留白"]) > .3 and r["背景不均"] < 6]; ft = [r["腳x"] for r in R]
        print("  可用關鍵格（秒）", " ".join(f"{n/8:.2f}" for n in ok))
        T = [("可用格比例 %",len(ok)/len(R)*100,len(ok) >= len(R)*.6),("腳底橫移 %",max(ft)-min(ft),max(ft)-min(ft) < 6)]
        for n,v,o in T: print(f"  {'✓' if o else '✗'} {n} {v:.1f}")
        sys.exit(0 if all(o for *_,o in T) else 1)
    sys.exit(0 if report(measure(np.asarray(Image.open(f).convert("RGB")).copy())) else 1)
