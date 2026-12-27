# The otter's hand, on anything: a finished picture painted again in single strokes, each its own colour, lying the way the thing under it runs.
# python3 hand.py in.png out.png [size=1] [seed=3]     size: how big the strokes are, 1 is the otter's own on a picture 1024 across
import sys,os,math,numpy as np
sys.path.append(os.path.dirname(os.path.abspath(__file__)))      # his brush, brush.py, beside it
from PIL import Image,ImageFilter
from brush import stamps
def blur(a,r):
    a=np.asarray(a,np.float32); n=max(1,int(round(r*.98)))
    for _ in range(3):
        for ax in(0,1): p=np.pad(a,[(n+1,n) if i==ax else (0,0) for i in range(a.ndim)],mode='edge'); c=np.cumsum(p,ax,dtype=np.float64); a=((np.take(c,range(2*n+1,c.shape[ax]),ax)-np.take(c,range(0,c.shape[ax]-2*n-1),ax))/(2*n+1)).astype(np.float32)
    return a
def noise(w,h,cell,r):
    g=r.rand(int(h/cell)+4,int(w/cell)+4).astype(np.float32); return np.asarray(Image.fromarray(g).resize((int(g.shape[1]*cell),int(g.shape[0]*cell)),Image.BICUBIC))[:h,:w]
def way(l,P,r):
    """Along the edges near by; where nothing is near, long slow sweeps."""
    h,w=l.shape; J=0
    for s,k in((2,1.),(5,1.),(12,.8)):
        gy,gx=np.gradient(blur(l,s*P)); q=[blur(v,s*2.6*P) for v in(gx*gx-gy*gy,2*gx*gy,gx*gx+gy*gy)]; m=1/(np.percentile(q[2],80)+1e-9); J=J+np.stack(q)*m*k
    a=.5*np.arctan2(J[1],J[0])+math.pi/2; co=np.clip(np.hypot(J[0],J[1])/(J[2]+1e-6)*1.5-.35,0,1)*np.clip(J[2]*3,0,1)
    low=np.clip((np.arange(h)[:,None]/h-.50)/.12,0,1); low=low*low*(3-2*low)                          # a table, a floor, the ground: laid level. Only a sky wanders
    b=(-.20+(noise(w,h,240*P,r)-.5)*1.1)*(1-low*.92)+(noise(w,h,70*P,r)-.5)*.35*(1-low*.75)
    x=np.cos(2*a)*co+np.cos(2*b)*(1-co)*.6; y=np.sin(2*a)*co+np.sin(2*b)*(1-co)*.6; return .5*np.arctan2(blur(y,2*P),blur(x,2*P))
_s=[]
def bristles():
    """The otter's stamps with their ends drawn out: a stroke lifts off, it is not cut off."""
    if not _s:
        for k,z in enumerate(stamps()):
            a=np.asarray(z,np.float32)/255; h,w=a.shape; x=np.linspace(0,1,w)[None]; y=np.linspace(-1,1,h)[:,None]; r=np.random.RandomState(k); e=np.interp(np.linspace(0,1,h),np.linspace(0,1,9),r.rand(9))[:,None]
            q=np.clip((1-np.abs(y)**2*np.clip((x-.55)*2.2,0,1)-np.abs(y)**2*np.clip((.18-x)*4,0,1)*.8),0,1)*np.clip((1-x-e*.22)*4.5,0,1); _s.append(Image.fromarray((np.clip(a*1.15*q**.7,0,1)*255).astype('uint8')))
    return _s
def hand(im,size=1.,seed=3,vary=1.,up=1.3,edge=1.,leave=None,lay=()):
    """leave: a picture's own mask of what no brush touches (a photograph). lay: (x0,y0,x1,y1,degrees) in the picture's own points, where the thing's grain is known: boards are painted along, never across."""
    im=im.convert('RGBA'); w0,h0=im.size; K=up; W,H=round(w0*K),round(h0*K); P=w0/1024*K*size; r=np.random.RandomState(seed); S=bristles()
    q=np.asarray(im.resize((W,H),Image.LANCZOS),np.float32); al=q[...,3]/255; c=q[...,:3]
    if al.min()<.99: f=al[...,None]; far=blur(c*f,14*P)/(blur(al,14*P)[...,None]+1e-3); c=np.where(f>.6,c,far)
    l=c@np.array([.3,.59,.11],np.float32)/255; A=way(l,P,r); wood=np.zeros((H,W),bool); solid=al>.5; area=solid.sum()
    for x0,y0,x1,y1,g in lay: A[int(y0*K):int(y1*K),int(x0*K):int(x1*K)]=math.radians(g); wood[int(y0*K):int(y1*K),int(x0*K):int(x1*K)]=True
    med=np.asarray(Image.fromarray(c.clip(0,255).astype('uint8')).filter(ImageFilter.MedianFilter(max(3,int(3.4*P)|1))),np.float32)     # without the old brush's scratches
    det=np.abs(blur(med,.8*P)-blur(med,4.5*P)).mean(-1)/255; det=np.clip((blur(det,1.6*P)-.0075)/.020,0,1); near=np.clip(blur(det,7*P)*2.4,0,1)      # something small to say; and an edge close by
    fine=np.abs(c-blur(c,1.6*P)).mean(-1)/255; fine=np.clip((blur(fine,1.0*P)-.007)/.016,0,1)*np.clip(.35+det,0,1)
    pal=[blur(med,5*P),blur(med,3*P),blur(med,2.4*P),blur(med,1.4*P),blur(c,.8*P),blur(c,.4*P)]; base=Image.fromarray(med.clip(0,255).astype('uint8'),'RGB'); warm=noise(W,H,46*P,r)-.5
    for n_,(L,B,cover,v,keep) in enumerate(((190,50,3.4,.020,0),(112,28,2.6,.024,0),(68,15.5,3.8,.040,0),(38,8.8,4.4,.040,.10),(19,4.4,4.2,.038,.26),(9.5,2.1,3.8,.022,.36))):
        L,B=L*P,B*P; n=int(cover*W*H/(L*B)); U=r.rand(n,8); V=r.normal(size=(n,4)); D=det if n_<5 else fine; X=(U[:,0]*W).astype(int); Y=(U[:,1]*H).astype(int)
        ok=solid[Y,X]
        if n_<2: ok&=near[Y,X]<(.30 if n_==0 else .55)*(.5+U[:,2])                                               # a broad brush keeps off the small things
        elif n_==2: ok&=(near[Y,X]>.10+.25*U[:,2])&(near[Y,X]<.85*(.5+U[:,2]))|(U[:,2]>.96)
        else: ok&=((near if n_==3 else D)[Y,X]*edge>keep*(.35+U[:,2]*.9))    # open ground stays broad: small strokes there read as grain from arm's length
        X,Y,U,V=X[ok],Y[ok],U[ok],V[ok]; C=pal[n_][Y,X]
        # A stroke stops at an edge: looked at along both ends and to both sides, and made shorter, thinner, or not made at all.
        t_=A[Y,X]; own=med[Y,X]; ll=L*(.7+.6*U[:,5]); bb=B*(.7+.6*U[:,6]); far=lambda dx,dy: np.abs(med[(Y+dy).clip(0,H-1).astype(int),(X+dx).clip(0,W-1).astype(int)]-own).max(-1)
        lim=(30,30,30,34,44,70)[n_]; fit=np.full(len(X),.28); thin=np.full(len(X),.40)
        for f_ in(.5,.75,1.):
            g_=np.ones(len(X),bool)
            for q_ in(.5,1.):
                for sg in(-1,1): g_&=far(np.cos(t_)*ll*.5*f_*q_*sg,np.sin(t_)*ll*.5*f_*q_*sg)<lim
            fit=np.where(g_&((fit>=f_-.26)),f_,fit)
            g_=np.ones(len(X),bool)
            for sg in(-1,1): g_&=far(-np.sin(t_)*bb*.5*f_*sg,np.cos(t_)*bb*.5*f_*sg)<lim
            thin=np.where(g_&(thin>=f_-.26),f_,thin)
        ll,bb=ll*fit,bb*thin; go=((fit>.3)&(thin>.45))|(n_>3); X,Y,U,V,C,ll,bb=X[go],Y[go],U[go],V[go],C[go],ll[go],bb[go]
        lum=(C@np.array([.3,.59,.11],np.float32))/255; mid=.45+.75*np.sin(np.clip(lum,.06,.94)*math.pi)
        d=V[:,0].clip(-1.8,1.8)*v*vary*mid*255*1.15*(.55+.45*np.clip(near[Y,X]*2,0,1) if n_<4 else 1); turn=np.radians((V[:,1]*4.5+warm[Y,X]*16)*vary*(v/.05))   # lighter or darker, and a step round the wheel to a neighbour: never grey, never one flat colour
        sat=1+.10*vary+V[:,2]*.12*vary; m=(C@np.array([.3,.59,.11],np.float32))[:,None]; I=C@np.array([.596,-.274,-.322],np.float32); Q=C@np.array([.211,-.523,.312],np.float32); I,Q=(I*np.cos(turn)-Q*np.sin(turn))*sat,(I*np.sin(turn)+Q*np.cos(turn))*sat; m=m[:,0]+d; C=np.stack([m+.956*I+.621*Q,m-.272*I-.647*Q,m-1.106*I+1.703*Q],-1)
        ang=np.degrees(A[Y,X]+V[:,3]*.15); C=C.clip(0,255).astype('uint8')
        for i in range(len(X)):
            z=S[int(U[i,4]*len(S))].resize((max(4,int(ll[i])),max(2,int(bb[i]))),Image.BILINEAR).rotate(-ang[i],expand=True,resample=Image.BILINEAR)
            base.paste(tuple(map(int,C[i])),(int(X[i]-z.width/2),int(Y[i]-z.height/2)),z)
    big=np.asarray(Image.fromarray(c.clip(0,255).astype('uint8')).filter(ImageFilter.MedianFilter(max(5,int(15*P)|1))),np.float32); dot=np.clip((np.abs(med*.5+c*.5-big).max(-1)-11)/16,0,1)
    dot=blur(dot,.5*P)*np.clip(1.6-blur(dot,17*P)*11,0,1)                                         # a star, a petal, a bulb: a small thing standing alone is one touch of the brush, left as it is
    seam=np.clip((blur(l,7*P)-blur(l,.7*P))*255/9-.35,0,1)*wood; dot=np.maximum(dot,seam)          # the dark line between two boards stays
    o=np.asarray(base,np.float32); o=o+(blur(c,26*P)-blur(o,26*P))*.8; o=o*(1-dot[...,None])+c*dot[...,None]      # its light and colour, broadly, are what they were
    out=Image.fromarray(np.dstack([o,al*255]).clip(0,255).astype('uint8'),'RGBA').resize((w0,h0),Image.LANCZOS)
    if leave is not None: out.paste(im,(0,0),leave.convert('L').resize((w0,h0)))
    return out
if __name__=='__main__':
    a=sys.argv; im=Image.open(a[1]); hand(im,float(a[3]) if len(a)>3 else 1.,int(a[4]) if len(a)>4 else 3).save(a[2])
