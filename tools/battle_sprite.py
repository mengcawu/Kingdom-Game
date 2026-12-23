"""戰鬥圖後製：只做去背、縮小、統一加深彩度、限色、1px 外框。禁止在這裡重畫明暗或線條（會糊）。
單張：battle_sprite.py 輸入 輸出 [角色高=222]；動畫用 sequence()，全段共用縮放與色盤。"""
import sys
import cv2
import numpy as np
from scipy import ndimage as nd
from PIL import Image

def key(a):
    r,g,b = [a[...,i].astype(int) for i in range(3)]
    bg = (g - np.maximum(r,b) > 40) if a[4,4,1] > 180 and a[4,4,0] < 90 else (np.minimum(r,b) - g > 60)
    m = nd.binary_opening(~bg); lab,n = nd.label(m); sz = nd.sum(m,lab,range(1,n+1))
    return np.isin(lab, 1+np.where(sz > sz.max()*.002)[0])

def shrink(a, box, k):
    green = a[4,4,1] > 180; m = key(a); y0,y1,x0,x1 = box; a,m = a[y0:y1,x0:x1].copy(), m[y0:y1,x0:x1]
    if green: mx = np.maximum(a[...,0],a[...,2]); a[...,1] = np.minimum(a[...,1], mx)
    else: rim = m & ~nd.binary_erosion(m, iterations=3); lim = a[...,1].astype(int)+30; [a.__setitem__((rim,i), np.minimum(a[rim,i],lim[rim])) for i in (0,2)]
    if not green: ex = np.maximum(np.minimum(a[...,0],a[...,2]).astype(int)-a[...,1]-10,0)[...,None]*[1,0,1]; a = np.clip(a-ex,0,255).astype(np.uint8)  # 洋紅幕的角色本身沒有紫色，紫的都是沾色
    a[~m] = 0; w,h = round((x1-x0)/k),round((y1-y0)/k); S = lambda v: cv2.resize(v.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)
    al = S(m); c = S(a)/np.maximum(al,.05)[...,None]; c = c+(c-cv2.GaussianBlur(c,(0,0),.9))*.4
    y = c.mean(-1,keepdims=True); c = (y+(c-y)*1.3-12)*1.05  # 全角色同一組調色，讓敵我色調一致
    return np.clip(c,0,255).astype(np.uint8), al > .5

def _lab(p): return cv2.cvtColor(p.reshape(1,-1,3), cv2.COLOR_RGB2LAB)[0].astype(np.float32)*np.float32([1,1.5,1.5])

def sequence(frames, char_px, height=222, colors=40):
    k = char_px/height; ys,xs = np.where(np.any([key(f) for f in frames],0)); box = (ys.min(),ys.max()+1,xs.min(),xs.max()+1)
    lo = [shrink(f,box,k) for f in frames]; p = np.concatenate([c[m] for c,m in lo]); p = p[::max(1,len(p)//60000)]; cv2.setRNGSeed(3)
    cen = cv2.kmeans(_lab(p), colors, None, (3,50,.2), 4, cv2.KMEANS_PP_CENTERS)[2]
    pal = cv2.cvtColor(np.clip(cen/np.float32([1,1.5,1.5]),0,255).astype(np.uint8)[None], cv2.COLOR_LAB2RGB)[0]; out = []
    for c,m in lo:
        o = np.zeros(m.shape+(4,),np.uint8); q = _lab(c[m]); o[m,:3] = pal[((q[:,None]-cen[None])**2).sum(-1).argmin(1)]
        o[m,3] = 255; fat = nd.binary_opening(m,np.ones((4,4))); o[fat & ~nd.binary_erosion(m),:3] = (8,6,10)  # 3px 以下的細物（刃尖、箭桿）不描邊，否則整條變黑
        out.append(Image.fromarray(o))
    return out

if __name__ == "__main__":
    a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).copy(); ys,_ = np.where(key(a))
    sequence([a], ys.max()+1-ys.min(), int(sys.argv[3]) if len(sys.argv) > 3 else 222)[0].save(sys.argv[2])
