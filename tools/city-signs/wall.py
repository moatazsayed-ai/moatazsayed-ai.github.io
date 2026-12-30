import numpy as np, json, sys
from PIL import Image, ImageFilter, ImageChops, ImageOps, ImageEnhance
SRC='/home/claude/moatazsayed-ai.github.io/new/city/p/city-real.jpg'
LG='/home/claude/moatazsayed-ai.github.io/new/city/p/logos/'
base=Image.open(SRC).convert('RGB'); K=base.width/1280
def coeffs(dst,src):
    A=[];B=[]
    for (x,y),(u,v) in zip(dst,src):
        A+= [[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];B+=[u,v]
    return np.linalg.solve(np.array(A,float),np.array(B,float)).tolist()
def place(img,logo,quad,glow=.55,alpha=.92,tint=None,inset=.12):
    q=[(x*K,y*K) for x,y in quad]
    # fit logo inside quad keeping aspect: build a canvas the aspect of the quad
    qw=np.hypot(q[1][0]-q[0][0],q[1][1]-q[0][1]);qh=np.hypot(q[3][0]-q[0][0],q[3][1]-q[0][1])
    S=8;cw,ch=int(qw*S),int(qh*S);c=Image.new('RGBA',(cw,ch),(0,0,0,0))
    lo=logo.copy();f=min(cw*(1-2*inset)/lo.width,ch*(1-2*inset)/lo.height);lo=lo.resize((max(1,int(lo.width*f)),max(1,int(lo.height*f))),Image.LANCZOS)
    if tint:
        r,g,b,a=lo.split();lo=Image.merge('RGBA',(*Image.new('RGB',lo.size,tint).split(),a))
    c.paste(lo,((cw-lo.width)//2,(ch-lo.height)//2),lo)
    src=[(0,0),(cw,0),(cw,ch),(0,ch)]
    W,H=img.size
    w=c.transform((W,H),Image.PERSPECTIVE,coeffs(q,src),Image.BICUBIC)
    a=w.getchannel('A').point(lambda v:int(v*alpha))
    rgb=w.convert('RGB')
    out=Image.composite(rgb,img,a)
    if glow:
        g=Image.composite(rgb,Image.new('RGB',img.size,0),a).filter(ImageFilter.GaussianBlur(3*K))
        out=ImageChops.screen(out,ImageEnhance.Brightness(g).enhance(glow))
    return out
L=lambda n:Image.open(LG+n).convert('RGBA')
spec=json.load(open('/tmp/wall/spec.json'))
img=base
for s in spec:
    img=place(img,L(s['logo']),s['quad'],s.get('glow',.55),s.get('alpha',.92),tuple(s['tint']) if s.get('tint') else None,s.get('inset',.12))
img.save('/tmp/wall/city.jpg',quality=92)
for s in spec:
    xs=[p[0] for p in s['quad']];ys=[p[1] for p in s['quad']]
    cx,cy=sum(xs)/4*K,sum(ys)/4*K;R=110*K
    img.crop((int(cx-R),int(cy-R*.8),int(cx+R),int(cy+R*.8))).resize((660,528),Image.LANCZOS).save(f"/tmp/wall/z_{s['logo'].split('.')[0]}_{s.get('tag','')}.png")
