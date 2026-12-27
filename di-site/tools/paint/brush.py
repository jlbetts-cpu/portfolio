# A small brush: shapes laid down in real strokes, dark to light. Everything the reaction stickers are painted with.
import math,numpy as np
from PIL import Image,ImageDraw,ImageFilter
N=900
Z=[1.0]
def rgb(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def noise(n,cell,seed):
    r=np.random.RandomState(seed); k=max(2,n//cell); a=Image.fromarray((r.rand(k+2,k+2)*255).astype('uint8')).resize((n,n),Image.BICUBIC); a=np.asarray(a,float)/255; return (a-a.min())/(a.max()-a.min()+1e-6)
def mask(polys,holes=(),blur=0):
    im=Image.new('L',(N*2,N*2)); d=ImageDraw.Draw(im)
    for P in polys: d.polygon([((x/Z[0]+1)*N,(1-y/Z[0])*N) for x,y,*_ in P],fill=255)
    for P in holes: d.polygon([((x/Z[0]+1)*N,(1-y/Z[0])*N) for x,y,*_ in P],fill=0)
    im=im.resize((N,N),Image.LANCZOS)
    if blur: im=im.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im,float)/255
def ragged(m,much,seed):
    """The edge a loaded brush leaves: pushed in and out a little."""
    b=np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(much)),float)/255
    return np.clip((b+(noise(N,14,seed)-.5)*.55+(noise(N,5,seed+1)-.5)*.30-.5)*(much*.9)+.5,0,1)*np.clip((np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2)),float)/255)*2.2,0,1)
_st=[]
def stamps():
    if _st: return _st
    for s in range(20):
        r=np.random.RandomState(s+50); w,l=44,150; y=np.linspace(-1,1,w)[:,None]; x=np.linspace(0,1,l)[None]
        hair=np.repeat(np.asarray(Image.fromarray((r.rand(w//2,1)*255).astype('uint8')).resize((1,w),Image.BICUBIC),float)/255,l,1); along=np.asarray(Image.fromarray((r.rand(w,5)*255).astype('uint8')).resize((l,w),Image.BICUBIC),float)/255
        body=np.clip((1-np.abs(y)**2.6)*3.2,0,1)*np.clip(x*12,0,1)*np.clip((1-x+(hair-.5)*.42)*5,0,1); _st.append(Image.fromarray((np.clip(body*(.55+.75*hair)*(.75+.45*along),0,1)*255).astype('uint8')))
    return _st
def ramp(cols,t):
    c=np.array([rgb(h) for h in cols]); t=np.clip(t,0,1)*(len(c)-1); i=np.minimum(t.astype(int),len(c)-2); f=(t-i)[...,None]; return c[i]*(1-f)+c[i+1]*f
def lay(over,m,cols,light,way,size=(120,30),cover=2.6,seed=0,rough=5,vary=.16,layers=3):
    """Paint mask `m` onto RGBA float array `over` in strokes. light, way: arrays (0..1, angle in radians)."""
    r=np.random.RandomState(seed); e=ragged(m,rough,seed); L=np.broadcast_to(np.asarray(light,float),(N,N)); W=np.broadcast_to(np.asarray(way,float),(N,N)); n1=noise(N,60,seed+3)
    under=ramp(cols,L*.9+(n1-.5)*.22); im=Image.fromarray(np.dstack([under,np.full((N,N),255.)]).clip(0,255).astype('uint8'),'RGBA')
    ys,xs=np.nonzero(m>.35); S=stamps()
    if len(ys)==0: return over
    for k in range(layers):
        l,w=size[0]*(1-.24*k),size[1]*(1-.26*k); n=int(cover*len(ys)/(l*w)*(1+.5*k)); pick=r.randint(0,len(ys),n)
        for j in pick:
            y,x=ys[j],xs[j]; t=L[y,x]+r.normal()*vary+(.05*k); c=ramp(cols,np.array([t]))[0]*(1+r.normal()*.025); q=S[r.randint(len(S))].resize((max(4,int(l*r.uniform(.7,1.25))),max(3,int(w*r.uniform(.7,1.2)))),Image.BILINEAR).rotate(-math.degrees(W[y,x]+r.normal()*.16),expand=True,resample=Image.BILINEAR)
            im.paste(tuple(int(v) for v in c.clip(0,255)),(int(x-q.width/2),int(y-q.height/2)),q)
    col=np.asarray(im.convert('RGB'),float); a=e[...,None]; oa=over[...,3:]; na=a+oa*(1-a); out=np.zeros_like(over); out[...,:3]=np.where(na>0,(col*a+over[...,:3]*oa*(1-a))/np.maximum(na,1e-6),0); out[...,3:]=na; return out
def blank(): return np.zeros((N,N,4))
Y,X=np.mgrid[0:N,0:N]; PX=X/N*2-1; PY=1-Y/N*2
def away(cx=0,cy=0): return -np.arctan2(PY-cy,PX-cx)       # strokes running out from a point
def round_(cx=0,cy=0): return away(cx,cy)+math.pi/2
def dist(cx=0,cy=0): return np.hypot(PX-cx,PY-cy)
def img(a): return Image.fromarray(np.dstack([a[...,:3],a[...,3]*255]).clip(0,255).astype('uint8'),'RGBA')
