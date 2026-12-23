"""戰鬥回合模擬：讀 game/assets/battle 的關鍵格與 battle.json，輸出 GIF 與逐格縮圖。
用法：battle_sim.py 輸出資料夾 中文字型.ttf 場景:攻方:守方[:n 不反擊] ...   例：forest:gray:merc"""
import sys,json,math,glob,os; from PIL import Image,ImageDraw,ImageFont; import numpy as np
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../game/assets/")
O=sys.argv[1];ft=ImageFont.truetype(sys.argv[2],11);J=json.load(open(G+"battle/battle.json"))
NAME=dict(lorn='洛恩',gray='葛雷',nicole='妮可',chip='奇普',vera_back='薇拉',vera='薇拉',serene='瑟琳',neo='尼奧',bandit='山賊',brugg='布魯格',archer='山賊弓手',guard='城衛兵',knight='王國騎士',merc='私兵',heavy='重甲兵',lucian='盧西安',mage='法師',friar='僧侶',king='國王',dora='朵拉')
ALLY={'lorn','gray','nicole','chip','vera_back','serene','neo','king','dora'}
def bgd(n):
    b=Image.open(G+f'battle_bg/{n}.png').convert('RGB');c=Image.new('RGB',(640,360),(8,7,10));c.paste(b.crop((0,0,640,250)),(0,50));return b,c
def small(f): im=Image.open(f).convert("RGBA");return im.resize((round(im.width/3),round(im.height/3)),Image.LANCZOS)
class U:
    def __init__(s,n):
        s.n=n;s.f=[small(f'{G}battle/{n}/{i}.webp') for i in range(len(glob.glob(f'{G}battle/{n}/*.webp')))];s.al=n in ALLY
        s.x,s.y=(478,345) if s.al else (142,292);s.x-=J[n]['foot'][0];s.y-=J[n]['foot'][1]
    def pt(s,p): return (s.x+p[0],s.y+p[1])
def shadow(c,cx,cy,rx,ry):
    p=c.load()
    for y in range(max(0,cy-ry),min(360,cy+ry)):
        for x in range(max(0,cx-rx),min(640,cx+rx)):
            if ((x-cx)/rx)**2+((y-cy)/ry)**2<1 and (x+y)%2: p[x,y]=(30,28,26)
def panel(c,x,y,name,hp,mx):
    d=ImageDraw.Draw(c);d.rectangle((x,y,x+196,y+42),fill=(24,22,30),outline=(150,112,62));d.rectangle((x+2,y+2,x+194,y+40),outline=(70,54,38));d.fontmode='1'
    d.text((x+9,y+6),name,font=ft,fill=(240,228,200));d.text((x+160,y+6),'LV 1',font=ft,fill=(200,186,156));d.text((x+9,y+23),'HP',font=ft,fill=(200,186,156))
    d.rectangle((x+28,y+26,x+158,y+33),fill=(110,20,18));d.rectangle((x+28,y+26,x+28+round(130*hp/mx),y+33),fill=(238,186,62));d.text((x+165,y+23),str(hp),font=ft,fill=(240,228,200))
def red(s): r=Image.new('RGBA',s.size,(170,14,10,255));r.putalpha(s.getchannel('A'));return r
bez=lambda a,c,b,t: tuple((1-t)**2*a[z]+2*t*(1-t)*c[z]+t*t*b[z] for z in(0,1))
def fan(c,t0,t1,A,B,al):
    d=ImageDraw.Draw(c);M=((A[0]+B[0])/2,(A[1]+B[1])/2);L=math.dist(A,B);s=1 if not al else -1;n=((B[1]-A[1])/L*s,-(B[0]-A[0])/L*s)
    if n[1]>0 or (n[0]*s<0 and n[1]>-.2): n=(-n[0],-n[1])
    O=(M[0]+n[0]*L*.95,M[1]+n[1]*L*.95);I=(M[0]+n[0]*L*.35,M[1]+n[1]*L*.35);g=lambda v,w,e:tuple(v[z]+(w[z]-v[z])*e for z in(0,1))
    def cres(o_,i_):
        N=80;P=[bez(A,o_,B,t0+(t1-t0)*j/N) for j in range(N+1)];Q=[bez(A,i_,B,t0+(t1-t0)*j/N) for j in range(N+1)]
        f=[.75*math.sin(math.pi*(j/N)**1.25)**1.1 if 0<j<N else 0 for j in range(N+1)];return P+[tuple(P[j][z]+(Q[j][z]-P[j][z])*f[j] for z in(0,1)) for j in range(N+1)][::-1]
    d.polygon(cres(O,I),fill=(244,176,56));d.polygon(cres(g(O,I,.05),g(I,O,.06)),fill=(255,251,224))
def thrust(c,T,H,ph):  # T 刀尖, H 目標點
    d=ImageDraw.Draw(c);L=math.dist(T,H);u=((H[0]-T[0])/L,(H[1]-T[1])/L);v=(-u[1],u[0]);a={0:-46,1:-10,2:L*.45}[ph];b={0:L*.6,1:L+34,2:L+34}[ph]
    for w,col in((12,(244,176,56)),(7,(255,251,224))):
        w*=(.5 if ph==2 else 1);m=b-(b-a)*.35;P=lambda t,h:(T[0]+u[0]*t+v[0]*h,T[1]+u[1]*t+v[1]*h);d.polygon([P(a,0),P(m,-w),P(b,0),P(m,w)],fill=col)
    if ph==1:
        for an in range(0,360,45):
            r=32 if an%90==0 else 18;q=math.radians(an);t=q+1.57;d.polygon([(H[0]+r*math.cos(q),H[1]+r*math.sin(q)),(H[0]+4*math.cos(t),H[1]+4*math.sin(t)),(H[0]-4*math.cos(t),H[1]-4*math.sin(t))],fill=(255,251,224))
def orb(c,p,r,C):
    q=c.load();x0,y0=map(round,p)
    for y in range(-r-4,r+5):
        for x in range(-r-4,r+5):
            e=math.hypot(x,y);X,Y=x0+x,y0+y
            if not(0<=X<640 and 0<=Y<360):continue
            if e<r*.5:q[X,Y]=C[0]
            elif e<r*.8:q[X,Y]=C[1]
            elif e<r:q[X,Y]=C[2]
            elif e<r+4 and (X+Y)%2:q[X,Y]=C[2]
def beam(c,x0,y1,w,C):  # 光柱落在腳邊，邊緣網點，不噴碎片
    q=c.load()
    for y in range(0,min(360,y1+10)):
        W=w*(1 if y<y1-14 else 1+.55*(y-y1+14)/24);
        if y>y1: W*=max(0,1-((y-y1)/10)**2)**.5
        for x in range(int(-W),int(W)+1):
            X=x0+x;e=abs(x)/max(W,1)
            if not 0<=X<640:continue
            if e<.38:q[X,y]=C[0]
            elif e<.66:q[X,y]=C[1]
            elif e<.84:q[X,y]=C[1] if (X+y)%2 else C[2]
            elif (X+y)%2:q[X,y]=C[2]
def arrow(c,p,ang,L=44):
    d=ImageDraw.Draw(c);u=(math.cos(ang),math.sin(ang));v=(-u[1],u[0]);P=lambda t,h:(p[0]-u[0]*t+v[0]*h,p[1]-u[1]*t+v[1]*h)
    d.line((*P(4,0),*P(L,0)),fill=(24,14,10),width=4);d.line((*P(4,0),*P(L,0)),fill=(150,98,56),width=2);d.polygon([P(-4,0),P(7,-4),P(7,4)],fill=(222,224,232),outline=(20,18,24))
    for h in(-3,3): d.line((*P(L-10,0),*P(L+3,h)),fill=(236,230,214),width=2)
HP=dict(heavy=60,lucian=70,knight=48,king=30,dora=24)
class Fight:
    def __init__(s,a,b,bg='forest'):
        s.src,s.b0=bgd(bg);s.u={n:U(n) for n in(a,b)};s.hp={n:HP.get(n,36) for n in(a,b)};s.mx=dict(s.hp);s.Q=[]
        s.ped=s.b0.copy();q=Image.new('L',(300,64),0);ImageDraw.Draw(q).ellipse((0,0,299,63),fill=255);ImageDraw.Draw(s.ped).ellipse((326,302,626,366),fill=(44,46,24));s.ped.paste(s.src.crop((180,180,480,244)),(326,290),q)
    def shot(s,st,ms,fx=None,k=1,only=None):
        T=[n for n in s.u if not only or n==only];al=[n for n in T if s.u[n].al];c=(s.ped if al else s.b0).copy()
        for n in T: o=st.get(n,(0,(0,0),0))[1];(shadow(c,478+o[0],328+o[1],112,15) if s.u[n].al else shadow(c,142+o[0],282+o[1],98,13))
        for n in sorted(T,key=lambda n:s.u[n].al):
            f,o,r=(st.get(n,(0,))+((0,0),0))[:3] if len(st.get(n,(0,)))<3 else st[n];im=s.u[n].f[f];im=red(im) if r else im;c.paste(im,(s.u[n].x+o[0],s.u[n].y+o[1]),im)
        if fx: fx(c)
        for n in T: panel(c,*((438,4) if s.u[n].al else (6,310)),NAME[n],s.hp[n],s.mx[n])
        s.Q.append((ms,c if k==1 else c.point(lambda v:int(v*k))))
    def hit(s,a,t,dmg,af,ao,fx1=None,fx2=None,only=None,post=290):
        sg=1 if s.u[t].al else -1;s.hp[t]=max(0,s.hp[t]-dmg);K=[(44*sg,16*sg),(34*sg,12*sg),(22*sg,8*sg),(10*sg,3*sg)];A=lambda o,r:{t:(0,o,r),**({a:(af[0],ao,0)} if not only else {})}
        s.shot(A(K[0],1),60,fx1,only=only);s.shot(A(K[0],0),50,fx2,only=only);s.shot(A(K[1],0),60,only=only);s.shot(A(K[2],0),60,only=only)
        z={t:(0,K[3],0)};z.update({} if only else {a:(af[1],ao,0)});s.shot(z,50,only=only);z[t]=(0,(0,0),0);s.shot(z,post,only=only)
    def melee(s,a,t,dmg=12,first=True):
        pre,h,st,kind,P,E=[J[a].get(q) for q in('pre','hit','hold','kind','a','b')];E=E or [tuple(q) for q in J[a]['colors']];u,v=s.u[a],s.u[t];sg=-1 if u.al else 1
        for i,(f,ms) in enumerate(pre): s.shot({a:(f,(0,0),0)},ms,(lambda c,ms=ms:orb(c,u.pt(P),9 if ms>200 else 6,E)) if kind=='magic' and ms>50 and i>=2 else None)
        if kind=='magic':
            x,y=(478,336) if v.al else (142,286)
            s.shot({a:(h,(0,0),0)},60,lambda c:beam(c,x,y,8,E));s.shot({a:(h,(0,0),0)},60,lambda c:beam(c,x,y,26,E));s.hit(a,t,dmg,(h,st),(0,0),lambda c:beam(c,x+44*sg,y+16*sg,24,E),lambda c:beam(c,x+44*sg,y+16*sg,16,E));return
        if kind=='thrust':
            o=(40,-6) if a=='lucian' else (16*sg,12*sg);T=u.pt(E);T=(T[0]+o[0],T[1]+o[1]);H=(470,235) if v.al else (150,194)
            if a=='lucian': H=(T[0]+34,T[1]+20)
            s.shot({a:(h,o,0)},50,lambda c:thrust(c,T,H,0));s.hit(a,t,dmg,(h,st),o,lambda c:thrust(c,T,H,1),lambda c:thrust(c,T,H,2));return
        o=(0,0) if kind=='cut' else (-56,-12);A,B=u.pt(P),u.pt(E);A,B=[(p[0]+o[0],p[1]+o[1]) for p in(A,B)]
        if kind=='dash': s.shot({a:(3,(-28,-6),0)},50)
        s.shot({a:(h,o,0)},50,lambda c:fan(c,0,.62,A,B,u.al));s.hit(a,t,dmg,(h,st),o,lambda c:fan(c,.12,1,A,B,u.al),lambda c:fan(c,.6,1,A,B,u.al))
    def bow(s,a,t,dmg=11):
        pre,h,st,E=[J[a][q] for q in('pre','hit','hold','b')];u,v=s.u[a],s.u[t];sg=-1 if u.al else 1;an=math.radians(189 if u.al else 9);p=u.pt(E);w=(math.cos(an),math.sin(an))
        for f,ms in pre: s.shot({a:(f,(0,0),0)},ms,only=a)
        for i,r in enumerate((30,130,250)): s.shot({a:(h if i<2 else st,(0,0),0)},50,lambda c,r=r:arrow(c,(p[0]+w[0]*r,p[1]+w[1]*r),an),only=a)
        s.shot({a:(st,(0,0),0)},120,only=a)
        S0=np.asarray(s.b0).copy();W=np.concatenate([S0,S0[:,::-1],S0],1)  # 第二鏡：背景橫向拉線
        B=np.asarray(Image.fromarray(W).resize((1920//24,360),Image.BOX).resize((1920,360),Image.BILINEAR))
        for i in range(5):
            x=[80,300,560,840,1120][i];x=1200-x if u.al else x;c=Image.fromarray(B[:,x:x+640].copy());arrow(c,(320+sg*(30-i*6),180+(4-i)*sg*-2),an,58);s.Q.append((50,c))
        H=(478,235) if v.al else (142,190)
        for r in(260,140,40): s.shot({t:(0,(0,0),0)},50,lambda c,r=r:arrow(c,(H[0]-w[0]*r,H[1]-w[1]*r),an),only=t)
        s.hit(a,t,dmg,(h,st),(0,0),lambda c:arrow(c,(H[0]+44*sg,H[1]+16*sg),an),lambda c:arrow(c,(H[0]+44*sg,H[1]+16*sg),an),only=t,post=420)
    def run(s,out,*seq):
        s.shot({},70,k=.35,only=seq[0][0] if J[seq[0][0]]['kind']=='bow' else None);s.shot({},60,k=.7,only=seq[0][0] if J[seq[0][0]]['kind']=='bow' else None)
        for a,t in seq: (s.bow if J[a]['kind']=='bow' else s.melee)(a,t)
        bow=J[seq[-1][0]]['kind']=='bow';o=seq[-1][1] if bow else None;s.shot({},370,only=o);s.shot({},60,k=.7,only=o);s.shot({},70,k=.35,only=o)
        im=[q.resize((1280,720),0) for _,q in s.Q];L=[i for i in range(2,len(im)-2)][::max(1,len(im)//8)];pl=Image.new('RGB',(640,360*len(L)));[pl.paste(s.Q[i][1],(0,j*360)) for j,i in enumerate(L)];pl=pl.quantize(256)
        g=[q.quantize(palette=pl,dither=0) for q in im];g[0].save(f'{O}/{out}.gif',save_all=True,append_images=g[1:],duration=[a for a,_ in s.Q],loop=0);print(out,sum(a for a,_ in s.Q),len(s.Q))
        n=len(s.Q);W=Image.new('RGB',(320*7,180*math.ceil(n/7)))
        for i,(ms,q) in enumerate(s.Q): q=q.resize((320,180),0);ImageDraw.Draw(q).text((2,52),f'{i}:{ms}',fill=(255,255,0));W.paste(q,(i%7*320,i//7*180))
        W.save(f'{O}/{out}.png')
def one(q):
    b,x,y,*r=q.split(':');Fight(x,y,b).run(f'{x}_{y}',(x,y),*([] if r else [(y,x)]))
if __name__=='__main__':
    from multiprocessing import Pool
    os.makedirs(O,exist_ok=True)
    with Pool(min(8,os.cpu_count())) as p: p.map(one,sys.argv[3:])
