# The skies: his painted cumulus (Some Wins, tools/sky/paint.py), on a wide canvas, in five hours of the day.
# python3 sky.py <hour> <out folder> [seed]   writes sky-<hour>.png (the sky and its far clouds) and cloud-<hour>.png (the near ones, cut out)
import numpy as np, sys
from PIL import Image, ImageFilter
W,H=2000,1250
def noise(w,h,cell,seed,octaves=4,stretch=1.0):
    r=np.random.default_rng(seed); out=np.zeros((h,w),np.float32); amp=1; tot=0
    for o in range(octaves):
        c=max(cell/2**o,2); gw,gh=int(w/(c*stretch))+3,int(h/c)+3
        g=Image.fromarray(r.random((gh,gw)).astype(np.float32))
        big=g.resize((int(gw*c*stretch),int(gh*c)),Image.BICUBIC); a=np.asarray(big)[:h,:w]
        out[:a.shape[0],:a.shape[1]]+=a*amp; tot+=amp; amp*=.52
    return out/tot
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class Canvas:
    def __init__(s,seed):
        s.tone=np.zeros((H,W),np.float32); s.a=np.zeros((H,W),np.float32)
        s.wx=(noise(W,H,60,seed,5)-.5)*2; s.wy=(noise(W,H,60,seed+1,5)-.5)*2
        s.fx=(noise(W,H,15,seed+2,3)-.5)*2; s.fy=(noise(W,H,15,seed+3,3)-.5)*2
        s.brush=(noise(W,H,26,seed+4,3,3.2)-.5)*2
        s.yy,s.xx=np.mgrid[0:H,0:W].astype(np.float32)
    def dab(s,x,y,r,light,L=(-.55,-.83),soft=.0,strength=1.0,melt=1.0):
        R=int(r*1.75)+4; x0,x1=max(0,int(x-R)),min(W,int(x+R)); y0,y1=max(0,int(y-R)),min(H,int(y+R))
        if x0>=x1 or y0>=y1: return
        q=np.s_[y0:y1,x0:x1]
        dx=(s.xx[q]-x)/r+s.wx[q]*.34+s.fx[q]*.13; dy=(s.yy[q]-y)/(r*.94)+s.wy[q]*.34+s.fy[q]*.13
        d=np.sqrt(dx*dx+dy*dy)
        crisp=2.2/r+soft; edge=1-ss(1-crisp,1+crisp*.4,d)
        # the foot of the dab is wet: it melts into what is under it
        a=edge*(1-melt*ss(.05,.95,dy))*strength
        n=dx*L[0]+dy*L[1]                       # -1..1, towards the light
        t=light+.36*n+.10*s.brush[q]
        # gouache: three mixed tones with a short wet join between them
        def step(v,at,w): return ss(at-w,at+w,v)
        t=.14+.27*step(t,.34,.10)+.30*step(t,.55,.075)+.29*step(t,.74,.05)
        s.tone[q]=s.tone[q]*(1-a)+t*a; s.a[q]=s.a[q]+(1-s.a[q])*a
def cumulus(c,rng,cx,base,w,h,lean=0.,L=(-.55,-.83),dens=1.0,big=.20):
    """A heap: broad at the foot, towers of its own, puffs smaller towards the top and the edge."""
    towers=[(rng.uniform(-.75,.75),rng.uniform(.45,.8),rng.uniform(.20,.34)) for _ in range(4)]+[(rng.uniform(-.2,.2),1.,.36)]
    def top(u):
        t=0
        for m,hh,ww in towers: t=np.maximum(t,hh*np.sqrt(np.maximum(0,1-((u-m)/ww/1.25)**2)))
        return np.maximum(t,.26*np.sqrt(max(0,1-u*u)))
    dabs=[]
    n=int(620*dens)
    for i in range(n):
        u=rng.uniform(-1,1); t=top(u); v=t*rng.random()**.62
        edge=v/max(t,.01)
        r=w*big*(1.02-.68*edge**1.7)*(1-.42*abs(u))*rng.uniform(.55,1.12)*(.52 if i%3==0 else 1)
        y=base-v*h; x=cx+u*w*.5+lean*v*h
        dabs.append((v+rng.uniform(-.10,.10),x,y,r,u,edge))
    dabs.sort(key=lambda d:-d[0])
    for v,x,y,r,u,e in dabs:
        light=.45+.26*(v-.35)+.17*(e-.5)+.24*(u*L[0]*1.5)+rng.uniform(-.07,.07)
        c.dab(x,y,r,light,L)
def mist(c,top,bottom):
    """The foot of the bank dissolves."""
    k=1-ss(top,bottom,c.yy+c.wy*70); c.a*=k
def scraps(c,rng,cx,cy,spread,n,size):
    """Torn scraps: a dry brush dragged once along the wind, frayed at its ends."""
    fray=noise(W,H,34,int(rng.integers(1e6)),5,3.6); fine=noise(W,H,9,int(rng.integers(1e6)),3,3.0)
    for _ in range(n):
        x=cx+rng.normal()*spread; y=cy+rng.normal()*spread*.40; l=size*rng.uniform(1.6,3.6); t=size*rng.uniform(.30,.55)
        R=int(l*1.5); x0,x1=max(0,int(x-R)),min(W,int(x+R)); y0,y1=max(0,int(y-R*.6)),min(H,int(y+R*.6))
        if x0>=x1 or y0>=y1: continue
        q=np.s_[y0:y1,x0:x1]
        dx=(c.xx[q]-x)/l; dy=(c.yy[q]-y+c.wy[q]*t*1.1-14*dx*dx)/t
        body=1-dx*dx*1.0-dy*dy*.8
        k=body*.55+(fray[q]-.5)*2.1+(fine[q]-.5)*.55
        a=ss(.16,.40,k)*ss(-.05,.35,body)*.92
        tone=np.clip(.93-.34*ss(-.1,.9,dy)+.08*c.brush[q],.3,1)
        c.tone[q]=c.tone[q]*(1-a)+tone*a; c.a[q]=c.a[q]+(1-c.a[q])*a

def hexs(*h): return np.array([[(x>>16)&255,(x>>8)&255,x&255] for x in h],np.float32)
# sky from the top to the horizon; cloud inks (shade, body, half, light); the haze
HOURS={
'morning':((0x6C8FDB,0x9DB4EA,0xE3C4DC,0xFFE6CF),(0xA3A0D8,0xCDBCE0,0xF8DAD8,0xFFF7EA),0xF2D6DA),
'noon':((0x2F7BD8,0x5AA2EA,0x9ED0F4,0xDCF0F4),(0x8FAEDD,0xBFD2EE,0xEEF4F7,0xFFFDF5),0xB9DCEF),
'golden':((0x9A92E0,0xCFA2D4,0xF9B09A,0xFFD894),(0x8E68A8,0xCC86A2,0xFCBA92,0xFFF0C8),0xF9B48E),
'dusk':((0x231F6B,0x573A98,0xC45A96,0xFDA184),(0x4C3A8A,0x8A529C,0xDE8298,0xFFCDAE),0xC86A92),
'night':((0x17144A,0x322A78,0x7A4A9E,0xE88FA6),(0x3A2F78,0x5C4A92,0x9A6AA6,0xE8A8B4),0x8A5AA0)}
def tint(tone,inks): k=hexs(*inks); return np.stack([np.interp(tone,[.14,.41,.71,1.],k[:,i]) for i in range(3)],-1)
def over(b,c,a): return b*(1-a[...,None])+c*a[...,None]
def sky(hour,seed=4,foot=.94):
    top,ink,haze=HOURS[hour]; yy=np.mgrid[0:H,0:W][0].astype(np.float32); h0=H*foot; k=hexs(*top); y=np.clip(yy/h0+(noise(W,H,120,seed,4,5.)-.5)*.17,0,1)
    im=np.stack([np.interp(y,[0,.36,.76,1],k[:,i]) for i in range(3)],-1)+(noise(W,H,26,seed+1,3,7.)-.5)[...,None]*13
    a=Canvas(seed+3); r=np.random.default_rng(seed+3)
    for x,f,w,t,n,g in((.10,-10,900,300,.8,.12),(.42,20,760,150,.6,.11),(.66,24,820,170,.6,.11),(.93,-20,820,340,.8,.12)): cumulus(a,r,x*W,h0+f,w,t,dens=n,big=g)
    im=over(im,tint(a.tone,ink)*.60+hexs(haze)[0]*.40,a.a)
    b=Canvas(seed+7); r=np.random.default_rng(seed+7)
    for x,f,w,t,n,g in((.02,70,1000,560,1.3,.125),(.27,90,560,230,.7,.12),(.80,90,620,270,.8,.12),(1.0,70,1050,660,1.4,.125)): cumulus(b,r,x*W,h0+f,w,t,dens=n,big=g)
    return im.clip(0,255).astype('uint8'),np.dstack([tint(b.tone,ink),b.a*255]).clip(0,255).astype('uint8')
if __name__=='__main__':
    from hand import hand
    h,out=sys.argv[1:3]; s,c=sky(h,int(sys.argv[3]) if len(sys.argv)>3 else 4)
    hand(Image.fromarray(s),.34,up=1.).convert('RGB').save(f'{out}/sky-{h}.png'); hand(Image.fromarray(c,'RGBA'),.36,up=1.).save(f'{out}/cloud-{h}.png'); print(h,'done')
