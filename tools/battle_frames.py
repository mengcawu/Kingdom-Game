"""攻擊影片／站姿圖 → 戰鬥關鍵格。用法：battle_frames.py 影片資料夾 [角色 id ...]
資料夾放 <id>.mp4（720p、24fps）或 <id>.jpg（只會被打的角色）。輸出 game/assets/battle/<id>/N.webp（3 倍高清）與 battle.json（時間表、腳底錨點、特效起訖點）。
換影片時：先看拆格，再改下面 C 的關鍵格與 D 的格序；避開有白色拖影、武器出鏡、手臂糊掉的格子。"""
import sys; sys.dont_write_bytecode = True
import json, os, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from battle_sprite import *
from PIL import ImageDraw
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/assets/battle/")
C=dict(
 lorn=([1,9,26,36,46],638,200,909), gray=([1,19,31,43,51,59],506,200,650), nicole=([1,17,21,33,43,53],662,200,634),
 chip=([1,16,21,25,34,43],660,190,643), vera_back=([1,17,29,31,41,49],634,196,640), serene=([1,19,29,37,41,49],644,190,637),
 neo=([1,17,21,29,33,37,45],446,196,642),
 bandit=([1,13,26,36,46],611,198,374), brugg=([1,13,29,49,53],637,206,390), archer=([6,25,37,43,55],600,196,339),
 knight=([1,21,25,35,43],630,204,374), guard=([1,11,21,27,31,37,43],None,200,374), merc=([1,15,21,27,37,43],617,200,374),
 heavy=([1,21,31,37,51,57],655,214,410), lucian=([1,17,25,29,37,45],668,212,342), mage=([1,27,41,45,49,57],660,206,390),
 friar=([1,17,29,37,41,49],664,204,358), duke=([1,22,28,34,50,61],664,212,640), vera=([1,21,25,35,43],653,198,640), king=(None,1339,196,1341), dora=(None,1327,180,1348))
# 前置格(格,毫秒), 命中格, 停留格, 類型, 原圖座標：武器尖端起點／終點（magic：聚光點／光色）
D=dict(lorn=([(0,80),(1,60),(2,360)],3,4,'cut',(1210,240),(282,554)),
 gray=([(0,80),(1,80),(2,340),(3,50)],4,5,'cut',(874,186),(240,608)),
 chip=([(0,70),(1,60),(2,260)],4,5,'dash',(840,42),(368,412)),
 vera_back=([(0,80),(1,60),(2,330),(3,60)],4,5,'cut',(860,120),(200,608)),
 neo=([(0,80),(1,60),(2,240),(3,60)],4,5,'thrust',None,(245,410)),
 brugg=([(0,80),(1,60),(2,360)],3,4,'cut',(576,32),(985,600)),
 bandit=([(0,80),(1,60),(2,360)],3,4,'cut',(400,38),(800,640)),
 guard=([(0,80),(1,60),(2,240),(3,60),(4,60)],5,6,'thrust',None,(1140,345)),
 knight=([(0,80),(1,340),(2,60)],3,4,'cut',(464,38),(902,588)),
 merc=([(0,80),(1,60),(2,60),(3,320)],4,5,'cut',(536,186),(749,640)),
 heavy=([(0,80),(1,80),(2,420),(3,70)],4,5,'cut',(545,93),(831,650)),
 vera=([(0,80),(1,60),(2,340)],3,4,'cut',(500,90),(1066,553)),
 lucian=([(0,80),(1,60),(2,260),(3,70)],4,5,'thrust',None,(1064,666)),
 mage=([(0,80),(1,80),(2,380),(3,60)],4,5,'magic',(560,208),((252,240,255),(204,136,255),(112,44,190))),
 friar=([(0,80),(1,80),(2,380),(3,60)],4,5,'magic',(480,230),((255,254,236),(255,226,140),(206,150,56))),
 duke=([(0,120),(1,60),(2,60),(3,480)],4,5,'bolt',(530,44),(835,160)),
 serene=([(0,80),(1,80),(2,380),(3,60)],4,5,'magic',(742,35),((255,255,255),(228,216,255),(160,136,232))),
 nicole=([(0,120),(1,70),(2,70),(3,420)],4,5,'bow',None,(465,162)), archer=([(0,160),(1,120),(2,380)],3,4,'bow',None,(520,215)))

O=dict(lucian=(40,-6))   # 突刺時整個人往前的位移，預設 (16,12)
BOLT=((255,250,255),(206,150,255),(108,40,196))   # 公爵的紫色閃電：芯、中、外

def convert(src, n):
    ids,px,H,cx = C[n]
    if ids is None: F=[np.asarray(Image.open(f"{src}/{n}.jpg").convert("RGB")).copy()]
    else:
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(["ffmpeg","-v","error","-i",f"{src}/{n}.mp4",t+"/%03d.png"],check=True)
            F=[np.asarray(Image.open(f"{t}/{i:03d}.png").convert("RGB")).copy() for i in ids]
    if n in('nicole','archer'):   # 射出的箭由程式畫：清掉影片裡已離弦的箭
        for t,i in zip(F,ids):
            if i>=41: t[(slice(None),slice(0,395) if n=='nicole' else slice(590,None))]=t[4,4]
    if n=='brugg':   # 影片裡變成雙刃斧，切掉上刃
        for t,i in zip(F,ids):
            if i in(49,53):
                Y,X=np.mgrid[0:720,0:1280];t[(X>825)&(X<1010)&(Y>440)&(Y<536+.29*(X-900))&(Y<575)]=(0,255,0);q=Image.fromarray(t);d=ImageDraw.Draw(q)
                d.line((899,538,957,554),fill=(12,10,12),width=5);d.line((903,543,953,557),fill=(214,212,212),width=3);t[:]=np.asarray(q)
    if px is None: ys=np.where(key(F[0]))[0];px=ys.max()+1-ys.min()
    S,(X0,Y0,k)=hd(F,px,H);os.makedirs(OUT+n,exist_ok=True)
    ST=dict(nicole={1:[(450,212),(655,490)],17:[(440,160),(520,300),(589,484)],21:[(437,80),(535,215),(556,455)],33:[(505,10),(606,150),None,(600,215),(512,360)],43:[(484,12),(484,408)],53:[(484,12),(484,408)]},
      archer={6:[(398,48),(285,218),(396,470)],25:[(411,60),(290,220),(428,470)],37:[(406,75),(285,220),(420,458)],43:[(452,62),(451,505)],55:[(448,60),(448,500)]}).get(n,{})
    AR=dict(nicole={17:((342,360),(452,308)),21:((328,287),(425,258))}).get(n,{})
    M=lambda p:(round((p[0]-X0)/k),round((p[1]-Y0)/k));L=lambda q,a,b,c,w: cv2.line(q,M(a),M(b),(*c,255),w,cv2.LINE_AA)
    for q,i in zip(S,ids or []):   # 影片裡會抖動或消失的弓弦與箭改用程式畫
        if i in AR: L(q,*AR[i],(120,74,44),4);x,y=M(AR[i][0]);cv2.fillConvexPoly(q,np.array([(x-6,y-2),(x+8,y-5),(x+8,y+5)]),(206,206,212,255),cv2.LINE_AA)
        P=ST.get(i,[])
        for a,b in zip(P,P[1:]):
            if a and b: L(q,a,b,(222,214,196),2)
    if n=='chip':   # 洋紅底滲進邊線與手臂：奇普身上沒有紫紅色，直接扣掉
        for q in S:
            v=q[...,:3].astype(int);m=np.clip(np.minimum(v[...,0],v[...,2])-v[...,1],0,None);v[...,0]-=m;v[...,2]-=m;q[...,:3]=v.clip(0,255)
    for i,q in enumerate(S): Image.fromarray(q).save(f'{OUT}{n}/{i}.webp',quality=92,method=6)
    foot=np.where(key(F[0]))[0].max()+1
    M=lambda p:[round((p[0]-X0)/k/HD),round((p[1]-Y0)/k/HD)] if p else None   # json 一律用 640×360 的座標
    r=dict(foot=M((cx,foot)))
    if n in D:
        pre,hit,hold,kind,a,b=D[n]; r.update(pre=pre,hit=hit,hold=hold,kind=kind,a=M(a),**(dict(colors=b) if kind=='magic' else dict(b=M(b))))
        if kind=='bolt': r['colors']=BOLT
        if n in O: r['o']=O[n]
    return n,r

if __name__ == "__main__":
    from multiprocessing import Pool
    L=sys.argv[2:] or list(C); J=json.load(open(OUT+"battle.json")) if os.path.exists(OUT+"battle.json") else {}
    with Pool(min(8,os.cpu_count())) as p: J.update(p.starmap(convert,[(sys.argv[1],n) for n in L]))
    with open(OUT+"battle.json","w") as f: f.write("{\n"+",\n".join(f'"{k}": '+json.dumps(J[k]) for k in sorted(J))+"\n}\n")
    print(len(L),"個角色完成")
