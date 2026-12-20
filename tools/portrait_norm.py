from PIL import Image, ImageDraw
import numpy as np
S=1.06
# displayed coords: (head top, chin, face centre x)
M={'01_lorn':(235,1395,945),'02_neo':(120,1450,960),'03_gray':(150,1400,945),
   '04_nicole':(150,1265,875),'05_chip':(150,1270,860),'06_serene':(150,1225,915),
   '50_vera':(95,1230,950),'51_brugg':(110,1370,945),'52_lucian':(135,1420,910),
   '90_duke':(150,1370,945),'91_king':(160,1180,910),'92_masked':(200,1480,855),'93_dora':(250,1290,955),'94_ted':(330,1360,910)}
ref=M['02_neo']; RH=(ref[1]-ref[0])*S; RC=ref[1]*S; RX=ref[2]*S
OUT=1024
for k,(t,c,x) in M.items():
    im=Image.open(f'src/{k}.jpg').convert('RGB'); W=im.width
    t,c,x=t*S,c*S,x*S
    s=RH/(c-t)              # scale factor
    # source box that maps to the 2048 reference frame
    x0=x-RX/s; y0=c-RC/s; side=W/s
    bg=tuple(int(v) for v in np.median(np.asarray(im)[5:60,5:60].reshape(-1,3),0))
    pad=Image.new('RGB',(W*2,W*2),bg); pad.paste(im,(W//2,W//2))
    box=(x0+W/2,y0+W/2,x0+W/2+side,y0+W/2+side)
    o=pad.resize((OUT,OUT),Image.LANCZOS,box=box)
    o.save(f'out/{k}.png'); print(k,'scale %.2f'%s)
# contact sheet with guide lines
cs=Image.new('RGB',(256*7,256*2),'black'); d=ImageDraw.Draw(cs)
for i,k in enumerate(M):
    im=Image.open(f'out/{k}.png').resize((256,256)); cs.paste(im,((i%7)*256,(i//7)*256))
for r in range(2):
    for fy in (ref[0]*S/2048, RC/2048):
        y=int(r*256+fy*256); d.line([(0,y),(256*7,y)],fill='yellow')
cs.save('sheet.png')
