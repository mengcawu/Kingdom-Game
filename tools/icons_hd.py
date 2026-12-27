"""高清介面圖示（取代舊的像素圖示）。輸出 game/assets/icons/。
指令 m_*：立體切面方形金框＋浮雕金徽記，藍底＝能用、紅底（_x）＝不能用。徽記剪影來自 game-icons.net（CC BY 3.0）。
裝備道具 ic_*：菱形金框底板，物品凸出框外。物品圖來自 Ravenmore Icon Pack（CC BY 3.0），素材在 docs/handoff/assets/icons/。
加新指令：把 512×512 白色剪影接在 emblems.png 後面（一列六個），名字加進 K；加新物品：圖放 items/，加進 I。
python3 tools/icons_hd.py [對照圖輸出路徑]"""
import os,sys,colorsys
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from multiprocessing import Pool
K="atk magic steal item wait skill end goal config save load buy sell give leave revive promo equip music anim".split()
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=HERE+"/../docs/handoff/assets/icons/"; OUT=HERE+"/../game/assets/icons/"
Q=3; hexc=lambda s:np.array([[int(c[i:i+2],16) for i in (0,2,4)] for c in s.split()],float)
GOLD=hexc("1c0d04 4a2408 7d470e b0701a d99a28 f0c040 fbdc6a fff0ae"); IRON=hexc("0a0a10 1c1c26 34343f 575763 85858f b9b7b6 e6e0d6 fffdf6")
STEEL=hexc("0c0c12 26262f 484854 6e6e7c 9694a0 bdbac0 e2dedc fbf8f2")
def ramp(v,P=GOLD): v=np.clip(v,0,1)*7; return np.stack([np.interp(v,range(8),P[:,i]) for i in range(3)],-1)
def poly(W,H,cx,cy,R,ang):   # 正多邊形：內側距離與所在的面
    y,x=np.mgrid[0:H,0:W]+.5; d=np.stack([(x-cx)*np.cos(a)+(y-cy)*np.sin(a) for a in ang]); return R-d.max(0),d.argmax(0)
mix=lambda im,c,a:im*(1-a[...,None])+c*a[...,None]
cl=lambda a:np.clip(a,0,1)
rng=np.random.default_rng(3)
def brushed(W,H): n=nd.gaussian_filter(rng.standard_normal((H,W)),(1.,16)); return n/n.std()
RX="atk magic steal item wait skill".split()   # 只有戰鬥指令會用到紅底
def frame(W,H,cx,cy,R,ang,f,thick,pal,bg,shade):
    y,x=np.mgrid[0:H,0:W]+.5; im=np.zeros((H,W,3)); al=np.zeros((H,W)); br=brushed(W,H)
    A=np.array(ang)
    # 底座厚度
    d0,s0=poly(W,H,cx,cy,R,ang); body=np.zeros((H,W)); 
    for t in range(0,int(thick)+1,2): body=np.maximum(body,cl(poly(W,H,cx,cy+t,R,ang)[0]+.5))
    im=mix(im,ramp(.24+.24*cl((x-cx)/R*.5+.35)+br*.006,IRON),body); al=np.maximum(al,body)
    dl,_=poly(W,H,cx,cy+thick,R,ang); rim=cl(1-np.abs(dl-1.8*Q/3)/(1.6*Q/3))*body*(y>cy); im=mix(im,ramp(np.full((H,W),.80),pal),rim*.95*cl((x-cx)/R*.6+.55))
    # 框：每一面一個亮度
    a=cl(d0+.5); L=np.array([shade(t) for t in A])[s0]; u=d0/f
    v=L+.05*np.sin(u*np.pi)+br*.012+.10*(.5-(y-cy)/(2*R))
    fr=ramp(v,pal); im=mix(im,fr,a); al=np.maximum(al,a)
    e=cl(1-np.abs(d0-1.6*Q)/(1.1*Q)); im=mix(im,ramp(cl(v+.32),pal),e*a*.85)             # 外緣亮線
    e=cl(1-np.abs(d0-.2*Q)/(1.*Q)); im=mix(im,ramp(np.full((H,W),.1),pal),e*a*.8)
    # 接角的稜線
    dd=np.sort(np.stack([(x-cx)*np.cos(t)+(y-cy)*np.sin(t) for t in A]),0); m=cl(1-(dd[-1]-dd[-2])/(1.5*Q)); im=mix(im,ramp(cl(v+.22),pal),m*a*.55)
    # 內面
    din=d0-f; ia=cl(din+.5); r=np.hypot((x-cx)/R,(y-cy+R*.1)/R); b=np.array(bg[0])*(1-cl(r*1.05))[...,None]+np.array(bg[1])*cl(r*1.05)[...,None]
    top=np.array([ -np.sin(t)*.7-np.cos(t)*.5 for t in A])[s0]   # 上方的框往下投影
    b=b*(1-cl(1-din/(f*(.35+.75*cl(top))))*.72)[...,None]
    ln=cl(1-np.abs(din-f*.42)/(.8*Q)); b=b+ln[...,None]*np.array(bg[2])*.55
    im=mix(im,b,ia); e=cl(1-np.abs(din)/(1.3*Q)); im=mix(im,np.zeros(3)+6,e*.8)
    e=cl(1-np.abs(din+2.2*Q)/(1.*Q)); lo=np.array([np.sin(t) for t in A])[s0]; im=mix(im,ramp(cl(v+.28*lo+.12),pal),e*a*.7)
    return im,al,ia
def emboss(im,al,M,pal,cy,R,bev,lo,hi,ink=.9):
    H,W=M.shape; y,x=np.mgrid[0:H,0:W]
    s=nd.gaussian_filter(np.roll(M,(int(5*Q),int(1.5*Q)),(0,1)),2.4*Q); im=im*(1-s*.75)[...,None]
    d=nd.distance_transform_edt(M<.5); im=mix(im,np.array([12,6,4.]),cl(1.5*Q+.5-d)*ink)
    side=nd.gaussian_filter(np.roll(M,(int(1.6*Q),0),(0,1)),.5*Q); im=mix(im,ramp(np.full((H,W),.20),pal),cl(side)*(1-M))   # 徽記的厚度
    di=nd.distance_transform_edt(M>.5); h=nd.gaussian_filter(np.minimum(di,bev),.45*Q); gy,gx=np.gradient(h)
    t=cl((y-(cy-R*.75))/(R*1.5)); v=hi*(1-t)+lo*t+brushed(W,H)*.010+.05*np.sin((x+y)/R*3.2)
    v=v+(-gy*.24-gx*.12); return mix(im,ramp(v,pal),M)
def place(m,W,H,cx,cy,bw,bh):
    ys,xs=np.where(m>.5); m=m[ys.min():ys.max()+1,xs.min():xs.max()+1]; s=min(bw/m.shape[1],bh/m.shape[0]); a=np.asarray(Image.fromarray((m*255).astype('uint8')).resize((int(m.shape[1]*s),int(m.shape[0]*s)),Image.LANCZOS),float)/255
    M=np.zeros((H,W)); oy,ox=int(cy-a.shape[0]/2),int(cx-a.shape[1]/2); M[oy:oy+a.shape[0],ox:ox+a.shape[1]]=a; return M
def fin(im,al,w,h): return Image.fromarray(np.dstack([np.clip(im,0,255),al*255]).astype('uint8'),'RGBA').resize((w,h),Image.LANCZOS)
BLUE=((44,78,168),(8,13,44),(90,130,220)); RED=((150,32,30),(38,5,10),(220,90,70)); BROWN=((104,40,34),(34,10,14),(170,90,70)); NAVY=((46,72,140),(12,18,48),(110,140,210))
SQ=[k*np.pi/2 for k in range(4)]; DM=[np.pi/4+k*np.pi/2 for k in range(4)]
def shade(t): return .56-.33*np.sin(t)-.12*np.cos(t)
def cmd(a):
    k,x=a; N=192*Q; cx=N/2; R=N*.415; cy=N*.465; im,al,ia=frame(N,N,cx,cy,R,SQ,N*.072,N*.062,GOLD,RED if x else BLUE,shade)
    i=K.index(k); m=np.asarray(Image.open(SRC+'emblems.png').crop((i%6*512,i//6*512,i%6*512+512,i//6*512+512)),float)/255
    b=N*.575; M=place(m,N,N,cx,cy,b,b)
    if x: im=emboss(im,al,M,GOLD,cy,R,2.2*Q,.30,.58)
    else: im=emboss(im,al,M,GOLD,cy,R,2.2*Q,.42,.92)
    sh=nd.gaussian_filter(np.roll(al,(6*Q,0),(0,1)),4*Q)*.55; im=im*np.where(al>0,1,0)[...,None]; al=np.maximum(al,sh)
    fin(im,al,192,192).save(f"{OUT}m_{k}{'_x' if x else ''}.png")
def item(a):
    k,f,bg,fx=a; N=128*Q; c=N/2; R=N*.325; im,al,ia=frame(N,N,c,c-N*.01,R,DM,N*.050,N*.028,STEEL,bg,shade)
    p=Image.open(SRC+'items/%s.png'%f).convert('RGBA')
    lb,n=nd.label(np.asarray(p)[...,3]>20); sz=nd.sum(lb>0,lb,range(1,n+1)); q=np.asarray(p).copy(); q[lb!=1+int(np.argmax(sz))]=0; p=Image.fromarray(q)   # 去掉零星雜點
    p=fx(p) if fx else p; p=p.crop(p.getchannel('A').point(lambda v:255*(v>20)).getbbox())
    B=N*(.90 if k[:5] not in('armor','leath','potio','ether') else .76); s=B/max(p.size); p=p.resize((int(p.width*s),int(p.height*s)),Image.LANCZOS); z=Image.new('RGBA',(N,N)); z.paste(p,((N-p.width)//2,(N-p.height)//2),p)
    q=np.asarray(z,float); m=q[...,3]/255; col=np.clip((q[...,:3]-128)*1.12+142,0,255)
    s=nd.gaussian_filter(np.roll(m,(5*Q,2*Q),(0,1)),2.2*Q); im=im*(1-s*.7)[...,None]; al=np.maximum(al,s*.45)
    ol=cl(1.7*Q+.5-nd.distance_transform_edt(m<.5)); im=mix(im,np.array([14,8,8.]),ol); al=np.maximum(al,ol); im=mix(im,col,m)
    fin(im,al,128,128).save(f'{OUT}ic_{k}.png')
def slim(w,l=1.):   # 沿刃身方向把兵器壓瘦：同一把劍畫出長劍與巨劍的差別
    def g(p):
        n=int(max(p.size)*1.5); z=Image.new('RGBA',(n,n)); z.paste(p,((n-p.width)//2,(n-p.height)//2)); z=z.rotate(-45,Image.BICUBIC)
        return z.resize((int(n*w),int(n*l)),Image.LANCZOS).rotate(45,Image.BICUBIC,expand=True)
    return g
def tint(h,s,v,keep=.0):   # 換色：藥水、皮甲
    def g(p):
        a=np.asarray(p.convert('RGBA'),float); l=a[...,:3].max(2)/255; b=np.array(colorsys.hsv_to_rgb(h,s,1)); m=(a[...,:3].max(2)-a[...,:3].min(2))/255
        t=np.stack([l*v*(b[i]+(1-b[i])*l**2) for i in range(3)],-1)*255; w=np.ones_like(l) if keep==0 else cl((m-keep)*6)
        o=a.copy(); o[...,:3]=a[...,:3]*(1-w[...,None])+t*w[...,None]; return Image.fromarray(np.clip(o,0,255).astype('uint8'),'RGBA')
    return g
I=[("sword","sword",BROWN,slim(.62)),("sword2","upg_sword",BROWN,slim(.62)),("greatsword","sword",BROWN,slim(.95)),("greatsword2","upg_sword",BROWN,slim(.95)),
   ("lance","upg_spear",BROWN,tint(.60,.10,1.0)),("lance2","upg_spear",BROWN,None),("bow","bow",BROWN,None),("bow2","upg_bow",BROWN,None),("dagger","dagger",BROWN,slim(.85)),("dagger2","upg_dagger",BROWN,slim(.85)),
   ("magic","wand",BROWN,None),("magic2","upg_wand",BROWN,None),("axe","axe",BROWN,None),("bigaxe","axeDouble",BROWN,None),("hammer","hammer",BROWN,None),
   ("armor","armor",BROWN,None),("armor2","upg_armor",BROWN,None),("leather","armor",BROWN,tint(.07,.62,.95)),
   ("potion","potionRed",NAVY,None),("potion2","potionGreen",NAVY,None),("potion3","potionRed",NAVY,tint(.78,.70,1.0,.25)),("ether","potionBlue",NAVY,None)]
def glow():   # 選中時背後的方形金光
    N=256; d,_=poly(N,N,N/2,N/2,N*.285,SQ); a=np.where(d>0,1,np.exp(np.minimum(d,0)/(N*.055))); y,x=np.mgrid[0:N,0:N]; a=a*cl((N/2-np.hypot(x-N/2,y-N/2))/(N*.12))
    col=np.stack([np.full((N,N),255.),170+70*a**2,50+110*a**3],-1); fin(col,a*.95,N,N).save(OUT+'glow.png')
if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True); glow()
    with Pool(4) as p: p.map(cmd,[(k,x) for k in K for x in (0,1) if not x or k in RX]); [item(i) for i in I]
    if len(sys.argv)>1:
        s=Image.new('RGB',(10*200,2*200+200+300),(24,22,34))
        for i,k in enumerate(K): a=Image.open(f'{OUT}m_{k}.png'); s.paste(a,(i%10*200+4,i//10*200+4),a)
        for i,k in enumerate(["atk","magic","item","steal","wait"]): a=Image.open(f'{OUT}m_{k}_x.png'); s.paste(a,(i*200+4,404),a)
        for i,k in enumerate(I): a=Image.open(f'{OUT}ic_{k[0]}.png'); s.paste(a,(i%11*150+8,610+i//11*140),a)
        s.save(sys.argv[1])
