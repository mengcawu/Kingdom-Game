"""把乾淨插畫轉成 90 年代手繪點陣感：抹平 → 依色塊做體積明暗 → 壓暗降彩 → 縮小 → 限色 → 純黑細線。
用法：retro_battle.py <輸入圖> <輸出png> [角色高=132] [色數=30]"""
import sys
import cv2
import numpy as np
from scipy import ndimage as nd
from PIL import Image

def key(a):
    r,g,b = [a[...,i].astype(int) for i in range(3)]
    if a[4,4,1] > 180 and a[4,4,0] < 90: bg = g - np.maximum(r,b) > 40
    else: bg = np.minimum(r,b) - g > 60
    return nd.binary_opening(~bg, iterations=1)

def shade(a, height=128, box=None, volume=0.55, dark=0.92, sat=0.95):
    m = key(a); lab,n = nd.label(m); sz = nd.sum(m,lab,range(1,n+1)); m = np.isin(lab, 1+np.where(sz > sz.max()*0.002)[0])
    if box is None:
        ys,xs = np.where(m); box = (ys.min(),ys.max()+1,xs.min(),xs.max()+1)
    y0,y1,x0,x1 = box
    a,m = a[y0:y1,x0:x1].copy(), m[y0:y1,x0:x1]
    a[...,1] = np.where(a[...,1].astype(int) > np.maximum(a[...,0],a[...,2]).astype(int)+18, np.maximum(a[...,0],a[...,2]), a[...,1])
    a[~m] = 20
    k = max(1, a.shape[0]/height)
    s = cv2.pyrMeanShiftFiltering(a[...,::-1].copy(), int(3*k/2), 26)[...,::-1].astype(float)
    L = a.max(-1); ink = (L < 46) & m
    # 體積：離黑線越遠越亮，光從左上來
    d = nd.distance_transform_edt(m & ~ink); d = nd.gaussian_filter(np.minimum(d, 9*k), 1.6*k)
    gy,gx = np.gradient(d); f = np.clip((gx+gy)*0.9, -1, 1); f = nd.gaussian_filter(f, 1.2*k)
    v = d/(d[m].max()+1e-6)
    yy = np.linspace(1.08, 0.86, a.shape[0])[:,None]
    s = s*((1-volume*0.55) + volume*0.75*v + volume*0.55*f)[...,None]*yy[...,None]
    w,h = round(a.shape[1]/k), height
    sm = cv2.resize(s, (w,h), interpolation=cv2.INTER_AREA); mm = cv2.resize(m.astype(float),(w,h),interpolation=cv2.INTER_AREA) > .5
    ik = cv2.resize(ink.astype(float),(w,h),interpolation=cv2.INTER_AREA)
    g = sm.mean(-1,keepdims=True); sm = g + (sm-g)*sat*1.12
    sm = 255*np.clip(sm/255,0,1)**1.12*dark*1.12
    line = (ik > .52) & mm; edge = mm & ~nd.binary_erosion(mm)
    return np.clip(sm,0,255).astype(np.uint8), mm, line|edge

def palette(shaded, colors=30):
    p = np.concatenate([px[mm & ~ln] for px,mm,ln in shaded]); p = p[::max(1,len(p)//60000)]
    c = cv2.cvtColor(p[None], cv2.COLOR_RGB2LAB)[0].astype(np.float32); c[:,1:] *= 1.6
    cv2.setRNGSeed(7); return cv2.kmeans(c, colors-1, None, (3,40,.3), 3, cv2.KMEANS_PP_CENTERS)[2]

def finish(sh, cen):
    px,mm,ln = sh; body = mm & ~ln
    c = cv2.cvtColor(px[body][None], cv2.COLOR_RGB2LAB)[0].astype(np.float32); c[:,1:] *= 1.6
    idx = ((c[:,None]-cen[None])**2).sum(-1).argmin(1); e = cen.copy(); e[:,1:] /= 1.6
    pal = cv2.cvtColor(np.clip(e,0,255).astype(np.uint8)[None], cv2.COLOR_LAB2RGB)[0]
    out = np.zeros(mm.shape+(4,),np.uint8); out[body,:3] = pal[idx]; out[mm,3] = 255; out[ln,:3] = (6,5,8)
    return Image.fromarray(out)

def sequence(frames, char_px, height=128, colors=30):
    """frames：同尺寸影格；char_px：第一格角色高（原圖像素）。全部共用縮放、裁切框與色盤，避免閃爍。"""
    k = char_px/height; ms = [key(f) for f in frames]; u = np.any(ms,0); lab,n = nd.label(u); sz = nd.sum(u,lab,range(1,n+1)); u = lab == 1+int(np.argmax(sz))
    ys,xs = np.where(u); H = int(np.ceil((ys.max()+1-ys.min())/k)); y1 = ys.max()+1; box = (max(0,int(y1-H*k)),y1,xs.min(),xs.max()+1)
    sh = [shade(f, round((box[1]-box[0])/k), box) for f in frames]; cen = palette(sh, colors); return [finish(x,cen) for x in sh]

if __name__ == "__main__":
    sh = shade(np.asarray(Image.open(sys.argv[1]).convert("RGB")).copy(), int(sys.argv[3]) if len(sys.argv) > 3 else 128)
    finish(sh, palette([sh], int(sys.argv[4]) if len(sys.argv) > 4 else 30)).save(sys.argv[2])
