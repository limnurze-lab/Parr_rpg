"""アニメ原画風の線画: 奥行き・材質・色・陰の境目から線を拾い、動いた向きへ線を流す。出力は540x844(本人は白く塗って下を隠し、外は線だけ)"""
import os,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G,maximum_filter as MX,shift as SH,binary_dilation as DI,binary_opening as OP
def lines(f):
    A,L,Z=[np.array(Image.open(f'{f}{i}.png').convert('RGB')).astype(float) for i in range(3)];c=A/255;ID=np.round(L[...,0]/20).astype(int);l=L[...,1]/255;z=Z[...,0]/255*8+1+Z[...,1]/255*8/255;on=ID>0;z=np.where(on,z,40.)
    def ed(a):x=np.abs(np.diff(a,axis=1,append=a[:,-1:]));y=np.abs(np.diff(a,axis=0,append=a[-1:]));return np.maximum(x,y)
    zz=np.minimum(ed(z)/np.minimum(z,20),1);out=DI(on,iterations=2)&~on;D=np.clip((zz-.012)/.03,0,1);I=(ed(ID.astype(float))>0)*1.;lum=G(c.mean(-1),1.0);E=ed(lum);fc=np.isin(ID,(1,7,9));cl=np.where(fc,np.clip((E-.020)/.05,0,1),np.clip((E-.055)/.09,0,1)*.75)
    q=G(l,2.2);sh=(ed((q<.46).astype(float))>0)*.38*np.isin(ID,(1,2,9));hr=(ID==4);cl=np.where(hr,np.clip((ed(G(l,1.2))-.018)/.05,0,1)*.45,cl)     # 髪は束の線だけ
    ink=np.maximum.reduce([MX(D,3)*.95,I*.8,cl,sh,MX(out*1.,3)]);dk=((ID==6)&(c.max(-1)<.45)|((ID==7)&(c.max(-1)<.13)))&on;ink=np.maximum(ink,dk*.92);return ink,on,ID
half=lambda a:a.reshape(844,2,540,2).mean((1,3))
def smear(k,a,rng,L,ang,amt):
    """線を動いた向きへ流す。帯ごとに長さを変えて、手描きの勢いを出す"""
    h,w=k.shape;y,x=np.mgrid[0:h,0:w];d=np.array([np.cos(ang),np.sin(ang)]);v=(-x*d[1]+y*d[0]);b=np.interp(v,np.arange(-1200,1400,1.5),(np.repeat(rng.random(289)**2,6)*rng.random(1734)**2.5)[:1734]*1.5);o=k.copy();r=k
    for s in range(2,L,1):r=SH(k,(d[1]*s,d[0]*s),order=1);o=np.maximum(o,r*amt*(1-s/L)*(b>s/L*.85)*np.clip(b*1.6,0,1))
    return o
def stroke(o,p,q,w,g):   # 先の細い一筆
    n=int(np.hypot(*(q-p)))+1;t=np.linspace(0,1,n);P=p+(q-p)*t[:,None];r=w*np.sin(np.pi*np.clip(t*.92+.04,0,1))**.7;h,W=o.shape
    e=(q-p)/n;m=np.array([-e[1],e[0]])
    for s in np.arange(-w,w+.5,.5):
        k=abs(s)<=r;X=np.round(P[k]+m*s).astype(int);k2=(X[:,0]>=0)&(X[:,0]<W)&(X[:,1]>=0)&(X[:,1]<h);X=X[k2];o[X[:,1],X[:,0]]=np.maximum(o[X[:,1],X[:,0]],g)
def put(ink,cov):
    ink=np.clip(ink,0,1);t=np.array([250,249,247.])*(1-ink[...,None])+np.array([26,24,30.])*ink[...,None];a=np.maximum(cov,ink);t=np.where(cov[...,None]>.5,t,np.array([26,24,30.]));return np.dstack([t,a*255]).clip(0,255).astype(np.uint8)
def face(f,k):
    rng=np.random.RandomState(20+k//2);ink,on,ID=lines(f);i,c=half(ink),half(on*1.);ang=-.10;keep=half(MX(np.isin(ID,(6,7))*1.,9));w=smear(i,ang,rng,60,ang,.55);i=np.maximum(i,np.where(keep>.3,i,w))
    s=np.zeros_like(i);d=np.array([np.cos(ang),np.sin(ang)])
    for _ in range(46):y=rng.uniform(-40,880);x=rng.choice([rng.uniform(-60,150),rng.uniform(330,560)]);L=rng.uniform(70,330);p=np.array([x,y]);stroke(s,p-d*L/2,p+d*L/2,rng.uniform(.5,2.0),rng.uniform(.18,.62))
    fc=half(np.isin(ID,(1,6,7,9))*1.);s*=np.where(fc>.3,.25,1);return put(np.maximum(i,s),c)
def hit(f,k):
    rng=np.random.RandomState(60+k);ink,on,ID=lines(f);i,c=half(ink),half(on*1.);ang=np.radians(154);i=np.maximum(i,smear(i,ang,rng,46,ang+np.pi,.5));s=np.zeros_like(i);O=np.array(HITP,float);d=np.array([np.cos(ang),np.sin(ang)]);m=np.array([-d[1],d[0]])
    for _ in range(60):v=rng.uniform(-520,520);u=rng.uniform(-420,420);L=rng.uniform(120,520);p=O+m*v+d*u;stroke(s,p-d*L/2,p+d*L/2,rng.uniform(.5,2.2),rng.uniform(.18,.6))
    for _ in range(38):a=rng.uniform(0,2*np.pi);r0=rng.uniform(26,60);r1=r0+rng.uniform(50,240);e=np.array([np.cos(a),np.sin(a)]);stroke(s,O+e*r0,O+e*r1,rng.uniform(1.0,3.4),rng.uniform(.6,1.))
    s*=np.where(c>.5,.3,1);return put(np.maximum(i,s),c)
HITP=(300,470)
def sheet(Q,f,cols=4):
    h,w=Q[0].shape[:2];o=np.zeros((h*((len(Q)+cols-1)//cols),w*cols,4),np.uint8)
    for i,q in enumerate(Q):o[i//cols*h:i//cols*h+h,i%cols*w:i%cols*w+w]=q
    Image.fromarray(o).save(f,optimize=True)
