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
def paint(o,p,q,w,g,rng):   # 太い筆の一筆。入りは丸く、抜きはかすれる
    n=np.hypot(*(q-p));e=(q-p)/n;h,W=o.shape;y,x=np.mgrid[0:h,0:W];X,Y=x-p[0],y-p[1];u=(X*e[0]+Y*e[1])/n;v=-X*e[1]+Y*e[0]+w*.5*np.sin(np.clip(u,0,1)*2.6);r=w*np.clip(u*9,0,1)**.5*np.clip((1-u)*1.5,0,1)**.55
    hair=G(rng.random(int(2*w)+12),.8);hair=(hair-hair.min())/np.ptp(hair);b=hair[np.clip((v+w+5).astype(int),0,len(hair)-1)];wob=G(rng.normal(0,1,512),16)*12;r=r+wob[np.clip((u*511).astype(int),0,511)]*(r>1)
    a=((u>0)&(u<1)&(abs(v)<r)&(b>np.clip((u-.35)*1.25,0,.93)))*g;o[:]=np.maximum(o,a)
def face(f,k,n=15):
    """顔の線画。迫る間は顔へ集まる線、右腕へ移る間は横へ流れる線。線は毎コマ進む"""
    ink,on,ID=lines(f);i,c=half(ink),half(on*1.);t=k/(n-1);w=np.clip((t-.45)/.35,0,1);w=w*w*(3-2*w);ang=-.10-.10*t;keep=half(MX(np.isin(ID,(6,7))*1.,9));fc=half(np.isin(ID,(1,6,7,9))*1.);rng=np.random.RandomState(20+k//2)
    m=smear(i,ang,rng,int(26+48*w),ang,.32+.26*w);i=np.maximum(i,np.where(keep>.3,i,m));s=np.zeros_like(i);sk=half((ID==1)*1.);yy,xx=np.where((fc>.4)&(np.arange(844)[:,None]<620));O=np.array([np.clip(xx.mean(),150,520),np.clip(yy.mean(),300,560)]) if len(xx)>50 else np.array([400.,430.])
    R=np.random.RandomState(7);d=np.array([np.cos(ang),np.sin(ang)])
    for j in range(64):     # 迫る線: 画面の外から顔へ。1コマごとに外へ流れる
        a=R.uniform(0,TAU);ph=(R.random()+k*.17)%1;L=R.uniform(90,260);g=R.uniform(.35,.8);wd=R.uniform(.8,3.2);e=np.array([np.cos(a),np.sin(a)*1.35]);r0=235+ph*330
        if w<.98:stroke(s,O+e*r0,O+e*(r0+L*(.5+ph)),wd,g*(1-w))
    for j in range(54):     # 流れる線: 右から左へ
        y=R.uniform(-30,880);v=R.uniform(70,130);x=(R.uniform(0,900)+k*v)%900-150;L=R.uniform(90,340);wd=R.uniform(.6,2.6);g=R.uniform(.25,.7)
        if w>.02:p=np.array([x,y]);stroke(s,p-d*L/2,p+d*L/2,wd,g*w)
    s*=np.where(fc>.3,.18,1);return put(np.maximum(i,s),c)
TAU=2*np.pi;HITP=(286,486);COLS=5
def hit(f,k):
    """直撃の線画。体と剣は止まったまま、筆線と衝撃線だけが少しずつ伸びて散る"""
    ink,on,ID=lines(f);i,c=half(ink),half(on*1.);ang=np.radians(150);d=np.array([np.cos(ang),np.sin(ang)]);m=np.array([-d[1],d[0]]);O=np.array(HITP,float);s=np.zeros_like(i);t=k/4
    i=np.maximum(i,smear(i,ang,np.random.RandomState(3),40,ang+np.pi,.4))
    for j,(o,a,b,w) in enumerate([(0,-430,330,17),(-44,-330,210,7),(38,-250,390,9),(82,-120,300,4.5)]):paint(s,O+m*o+d*(a+t*70),O+m*o+d*(b+t*46),w*(1-.28*t),.97,np.random.RandomState(40+j))
    R=np.random.RandomState(61)
    for _ in range(46):
        a=R.uniform(0,TAU);r0=R.uniform(34,74)+t*R.uniform(26,60);r1=r0+R.uniform(70,300)*(1-.35*t);e=np.array([np.cos(a),np.sin(a)]);stroke(s,O+e*r0,O+e*r1,R.uniform(1.4,5.2)*(1-.35*t),R.uniform(.65,1.))
    for _ in range(34):v=R.uniform(-560,560);u=R.uniform(-420,420)+t*90;L=R.uniform(120,460);p=O+m*v+d*u;stroke(s,p-d*L/2,p+d*L/2,R.uniform(.5,1.8),R.uniform(.18,.5))
    s*=np.where(c>.5,.35,1);return put(np.maximum(i,s),c)
def _r(a):return (face if a[0] else hit)(*a[1:])
def run(D,fi,h,nh):
    from multiprocessing import Pool
    with Pool(4) as P:return P.map(_r,[(1,f'{D}/i_{i:03d}_i',k) for k,i in enumerate(fi)]+[(0,f'{D}/i_{h:03d}_i',k) for k in range(nh)],chunksize=1)
def sheet(Q,f,cols=COLS):   # 白・黒・灰だけなので色数を減らして軽くする
    h,w=Q[0].shape[:2];o=np.zeros((h*((len(Q)+cols-1)//cols),w*cols,4),np.uint8)
    for i,q in enumerate(Q):o[i//cols*h:i//cols*h+h,i%cols*w:i%cols*w+w]=q
    Image.fromarray(o).quantize(64,method=Image.Quantize.FASTOCTREE,dither=0).save(f,optimize=True)
