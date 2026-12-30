"""大剣の子の布の模様: ひだの陰、金の縁、買ったスカートと同じ刺繍、破れた裾とスリット(透明で抜く)"""
import numpy as np
from PIL import Image
W,H=512,1024
def fold(u,v,n,ph):return np.sin((u*n+ph+.10*np.sin(v*4))*2*np.pi)      # taiken.py の立体のひだと同じ並び
def emb(src):   # 刺繍の1単位を切り出し、金の所だけ残す
    a=np.array(src.convert('RGB').crop([int(x*src.width/768) for x in(374,592,643,747)])).astype(float)/255;k=np.clip((a[...,0]-a[...,2]-.10)/.10,0,1);return np.dstack([a,k])
def cloth(base,art,cm,slit,n,ph,seed,damask,gold=(.86,.66,.32),hem=True):
    """cm=(幅,長さ), slit=(左,右,始まり)"""
    v,u=np.mgrid[0:H,0:W].astype(float);u/=W-1;v/=H-1;c=np.array(base)[None,None]*np.ones((H,W,1));f=fold(u,v,n,ph);px,py=W/cm[0],H/cm[1]
    def paste(cx,top,w,al,tint=None,flip=False):
        w_,h_=int(w*px),int(w*art.shape[0]/art.shape[1]*py);im=np.array(Image.fromarray((np.clip(art,0,1)*255).astype(np.uint8)).resize((w_,h_),Image.LANCZOS)).astype(float)/255
        if flip:im=im[::-1]
        x,y=int(cx*px-w_/2),int(top*py);a,b=max(0,-x),min(w_,W-x);d=min(h_,H-y)
        if b<=a or d<=0:return
        s=im[:d,a:b];k=s[...,3:]*al;c[y:y+d,x+a:x+b]=c[y:y+d,x+a:x+b]*(1-k)+(s[...,:3]*1.15 if tint is None else np.array(tint))*k
    if damask is not None:    # 地模様: 刺繍を薄く並べる
        w=cm[0]*.46
        for j in range(int(cm[1]/(w*.75))):
            for i in range(-1,3):paste((i+.5*(j%2)+.25)*w*1.08,j*w*.75+3,w*.9,.55,damask)
    tw=.045*cm[0]/29*29/cm[0]*1.0;ex=np.minimum(u,1-u)*cm[0];hv=cm[1]*(.90 if hem else .93)
    if hem:paste(cm[0]/2,hv-cm[0]*.60,cm[0]*.96,1.)
    y=v*cm[1];sx=np.full_like(u,99.);gap=np.zeros_like(u,bool)
    if slit:
        l,r,s0=slit;m=(l+r)/2;hw=(r-l)/2*np.clip((v-s0)/.05,0,1)**.5;sx=np.where(v>s0-.012,(abs(u-m)-hw)*cm[0],99);gap=(v>s0)&(abs(u-m)<hw)
    e=np.minimum(np.minimum(ex,np.maximum(sx,0)),99);g=((e>.35)&(e<1.25))|((e>1.75)&(e<2.05))|((abs(y-hv)<.55)|(abs(y-hv+1.5)<.18));g&=y<hv+.55
    c=np.where(g[...,None],np.array(gold)*(1+.12*np.sin(v*160))[...,None],c);c*=(1.02+.20*f-.16*np.clip(-f-.3,0,1))[...,None]
    rng=np.random.RandomState(seed);k=np.interp(np.arange(W),np.linspace(0,W,15),rng.uniform(.0,1,15));t=np.interp(np.arange(W),np.linspace(0,W,60),rng.uniform(-.2,.2,60));edge=hv+.6+(cm[1]-hv-.6)*np.clip(k+t,0.05,1);al=(y<edge[None])&~gap
    c=np.where((y>hv+.55)[...,None],c*.72,c);return Image.fromarray((np.dstack([np.clip(c,0,1),al.astype(float)])*255).astype(np.uint8))
def make(D,src):
    a=emb(src);q=(.52,.05,.10);k=(.135,.115,.155)
    for i,(cm,sl,n,ph,sd) in enumerate((((26,125),(.5,.667,.55),2.5,.10,3),((26,125),(.333,.5,.55),2.5,.40,5),((32,80),(.625,.75,.42),3.5,.2,7),((32,66),(.25,.375,.42),3.5,.55,9))):
        o,l=(k,q) if i<2 else (q,k);cloth(o,a,cm,sl,n,ph,sd,(.20,.165,.215) if i<2 else (.40,.03,.075)).save(f'{D}/tex{50+i*2}.png');cloth(l,a,cm,sl,n,ph,sd,None,hem=False).save(f'{D}/tex{51+i*2}.png')
def shoes(im):   # 茶の靴→黒に金の縁。黒いストッキングのつやは金にしない
    a=np.array(im).astype(float)/255;h,w=a.shape[:2];v,u=np.mgrid[0:h,0:w];u=u/w;v=v/h;c=a[...,:3];l=c.mean(-1);R=((v<.337)&(u>.10)&(u<.915))
    c=np.where(R[...,None],l[...,None]*np.array([.80,.76,.92]),c);S=((v<.575)&(u>.285)&~R)|((v<.337)&(u>=.915));red=(c[...,0]-c[...,1])>.28;S&=~red;q=np.clip((l-.10)/.32,0,1)[...,None];d=np.array([.05,.045,.065])*(1-q)+np.array([.36,.33,.42])*q;d=np.where((l>.40)[...,None],np.array([.80,.60,.28]),d);a[...,:3]=np.where(S[...,None],d,c);return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
