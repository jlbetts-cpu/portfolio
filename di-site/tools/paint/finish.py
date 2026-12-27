# His round brush, from Some Wins (tools/scenes/finish.py): edges stay, light gathers, shade pools.
import numpy as np, math
def gauss(a,r):
    k=int(max(1,r*3)); x=np.arange(-k,k+1); g=np.exp(-x*x/(2*r*r)); g/=g.sum(); g=g.astype(np.float32); p=np.pad(a,((k,k),(0,0)),'edge'); a=sum(g[i]*p[i:i+a.shape[0]] for i in range(2*k+1)); p=np.pad(a,((0,0),(k,k)),'edge'); return sum(g[i]*p[:,i:i+a.shape[1]] for i in range(2*k+1))
def brush(c,R_,q=9.,n=8):
    """A round brush: each point mixed from the calmest of the eight strokes that meet there, so edges stay and no dab is square."""
    h_,w_=c.shape[:2]; p=R_*2; b=np.pad(c/255,((p,p),(p,p),(0,0)),'reflect').astype(np.float32); H_,W2=b.shape[:2]; y,x=np.mgrid[-p:p+1,-p:p+1].astype(np.float32); g=np.exp(-(x*x+y*y)/(2*(R_*.62)**2)); th=np.arctan2(y,x); num=0; den=0; fc=np.fft.rfft2(np.dstack([b,b*b]),axes=(0,1))
    for k in range(n):
        d=np.angle(np.exp(1j*(th-k*2*math.pi/n))); w=g*np.exp(-(d/(math.pi/n*1.05))**2*1.2); w[p,p]=g[p,p]/n; w/=w.sum(); K=np.zeros((H_,W2),np.float32); K[:2*p+1,:2*p+1]=w; K=np.roll(K,(-p,-p),(0,1)); o=np.fft.irfft2(fc*np.conj(np.fft.rfft2(K))[...,None],s=(H_,W2),axes=(0,1)).astype(np.float32); m=o[...,:3]; v=np.clip(o[...,3:]-m*m,0,None).sum(-1); q_=1/(1+(np.sqrt(v)*255/6)**q*.02+1e-9); num=num+m*q_[...,None]; den=den+q_
    return (num/den[...,None])[p:-p,p:-p]*255
def finish(a):
    a=np.clip(a,0,255).astype(np.float32); b=brush(a,2); b=b*.62+a*.38; l=(b*[.30,.59,.11]).sum(-1); d=l-gauss(l,26); b=b*(1+np.clip(d,-40,40)*.0030)[...,None]            # light gathers, shade pools
    glow=np.dstack([gauss(b[...,i],9) for i in range(3)]); hi=np.clip((l-150)/90,0,1)[...,None]; b=255-(255-b)*(255-glow*hi*.12)/255; return b
