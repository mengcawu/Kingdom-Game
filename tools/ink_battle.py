"""把高解析插畫轉成 90 年代戰棋的「墨線＋純色」點陣：
1 找出黑色墨線並細化成 1px；2 每種材質收斂成一個飽和底色；3 只在靠近墨線處壓暗，形成體積；4 不留紋理。
單張：ink_battle.py 輸入 輸出 [角色高] [材質數]；動畫請用 sequence()，全段共用材質色。"""
import sys
import cv2
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize, remove_small_objects
from PIL import Image

INK = (8, 6, 10)

def key(a):
    r,g,b = [a[...,i].astype(int) for i in range(3)]
    bg = (g - np.maximum(r,b) > 40) if a[4,4,1] > 180 and a[4,4,0] < 90 else (np.minimum(r,b) - g > 60)
    m = nd.binary_opening(~bg, iterations=1); lab,n = nd.label(m); sz = nd.sum(m,lab,range(1,n+1))
    return np.isin(lab, 1+np.where(sz > sz.max()*.002)[0])

def prep(a, m, k):
    a = a.copy(); mx = np.maximum(a[...,0],a[...,2]); g = a[...,1].astype(int) > mx.astype(int)+14; a[g & m,1] = mx[g & m]; a[~m] = 0
    L = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY); r = max(3,int(k*1.1))|1
    hat = cv2.morphologyEx(cv2.GaussianBlur(L,(0,0),k*.18), cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))
    ink = (hat > 26) & (L < 78) & m
    ink = remove_small_objects(ink, max_size=int(k*k*2.2))
    s = cv2.pyrMeanShiftFiltering(a[...,::-1].copy(), max(4,int(k*1.6)), 34)[...,::-1]
    return s, ink

def low(a, box, k, thr=.27):
    m = key(a); y0,y1,x0,x1 = box; a,m = a[y0:y1,x0:x1],m[y0:y1,x0:x1]; s,ink = prep(a,m,k)
    h,w = round((y1-y0)/k),round((x1-x0)/k); S = lambda v: cv2.resize(v.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)
    mm = S(m) > .5; cov = S(ink); keep = m & ~nd.binary_dilation(ink,iterations=max(1,int(k*.25)))
    wt = S(keep)[...,None]; col = cv2.resize(s.astype(np.float32)*keep[...,None],(w,h),interpolation=cv2.INTER_AREA)/np.maximum(wt,1e-3)
    bad = (wt[...,0] < .12) & mm; ok = (wt[...,0] >= .12) & mm
    if bad.any(): i = nd.distance_transform_edt(~ok, return_indices=True)[1]; col = col[i[0],i[1]]
    line = skeletonize((cov > thr) & mm); line = remove_small_objects(line, max_size=4, connectivity=2)
    solid = nd.binary_opening((cov > .85) & mm, np.ones((2,2)))
    edge = mm & ~nd.binary_erosion(mm)
    return np.clip(col,0,255).astype(np.uint8), mm, line|solid|edge

def lab(c): v = cv2.cvtColor(c.reshape(1,-1,3), cv2.COLOR_RGB2LAB)[0].astype(np.float32); v[:,0] *= .55; v[:,1:] = (v[:,1:]-128)*1.7; return v

def materials(lows, n):
    p = np.concatenate([c[m & ~l] for c,m,l in lows]); p = p[::max(1,len(p)//50000)]; cv2.setRNGSeed(5)
    _,i,cen = cv2.kmeans(lab(p), n, None, (3,60,.2), 6, cv2.KMEANS_PP_CENTERS)
    base = np.array([np.percentile(p[i[:,0]==j],60,axis=0) for j in range(n)]); return cen, base

def vivid(base, sat=1.45, gain=1.06):
    g = base.mean(-1,keepdims=True); grey = (base.max(-1)-base.min(-1) < 22)[:,None]; return np.clip(g + (base-g)*np.where(grey,1.0,sat),0,255)*gain

def finish(lo, mat, colour, scale=1.0):
    c,mm,ln = lo; cen,_ = mat; n = len(cen); body = mm & ~ln; idx = np.full(mm.shape,-1)
    idx[body] = ((lab(c[body])[:,None]-cen[None])**2).sum(-1).argmin(1)
    # 消除孤立色點：同一墨線框內以周圍多數決
    for _ in range(2):
        votes = np.stack([nd.uniform_filter((idx==j).astype(np.float32),3) for j in range(n)]); idx = np.where(body, votes.argmax(0), -1)
    d = nd.distance_transform_edt(body)/scale; gy,gx = np.gradient(nd.gaussian_filter(np.minimum(d,6),1.1*scale))
    v = np.clip((d-.6)/3.6,0,1)*.62 + np.clip((gx+gy)*.9,-.3,.3) + .12
    tone = np.array([.42,.60,.78,.94,1.10])[np.clip((v*5).astype(int),0,4)]
    out = np.zeros(mm.shape+(4,),np.uint8); out[body,:3] = np.clip(colour[idx[body]]*tone[body][:,None],0,255); out[mm,3] = 255; out[ln & mm,:3] = INK
    return Image.fromarray(out)

def sequence(frames, char_px, height=220, n=8, seeds=None):
    """seeds：[(原圖顏色, 塗上的顏色), …] 按材質指定；不給就自動分 n 種。"""
    k = char_px/height; u = np.any([key(f) for f in frames],0); ys,xs = np.where(u); H = int((ys.max()+1-ys.min())/k)
    box = (int(ys.max()+1-H*k),ys.max()+1,xs.min(),xs.max()+1); lows = [low(f,box,k) for f in frames]; 
    if seeds: mat = (lab(np.array([a for a,_ in seeds],np.uint8)),None); col = np.array([b for _,b in seeds],float)
    else: mat = materials(lows,n); col = vivid(mat[1])
    return [finish(l,mat,col,height/128) for l in lows], col

if __name__ == "__main__":
    a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).copy(); ys,_ = np.where(key(a)); h = int(sys.argv[3]) if len(sys.argv)>3 else 220
    o,c = sequence([a], ys.max()+1-ys.min(), h, int(sys.argv[4]) if len(sys.argv)>4 else 8); o[0].save(sys.argv[2]); print(o[0].size, c.astype(int).tolist())
