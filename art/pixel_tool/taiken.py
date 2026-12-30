"""大剣の子: 購入キャラの動きを組み合わせ、マント・腰布(遅れて揺れる)・割れた後光を足して、試作ページ用の画像にする
CG=素材フォルダ HAIR=髪のVRM python3 taiken.py three.min.js 出力先 [動き:番号 ... だけ確認する時]"""
from cgbake import *
from multiprocessing import Pool
from scipy.ndimage import zoom
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
K=1.06;DT=1/120;TAU=2*np.pi
GOLD=(.80,.60,.28);BLACK=(.13,.11,.15);RED=(.52,.05,.10);M.GLOW=np.array((1.,.80,.40))
# ---- 動き: (再生の秒, 素材, 素材の秒)。素材が変わる所はなめらかに混ぜる
I0=('Sp_Idle',0.)
DUR=dict(charge=[.05,.06,.06,.06,.08,.1,.1],strike=[.034]*3+[.1]+[.06]*11,parry=[.05]*3+[.055]*7+[.06]*3,dodgeR=[.045,.045]+[.055]*5+[.06]*2,hit=[.06]+[.07]*8,leap=[.05,.06,.06,9],land=[.034]*3+[.08]+[.06]*5+[.07]*4+[.3,.06,.06],landHold=13)
DUR['parryB']=DUR['parry'];DUR['dodgeL']=DUR['dodgeR']
sk1,sk2=(lambda *a:[(u,'Sp_Skill_1',t) for u,t in a]),(lambda *a:[(u,'Sp_Skill_2',t) for u,t in a])
end=lambda u:[(u,*I0)]
qs=lambda s:[(u,'Quickshift_'+s,t) for u,t in((0,.06),(.09,.2),(.25,.45),(.49,.88))]
KEY=dict(idle=[(0,'Sp_Idle',0.),(2.5,'Sp_Idle',3.)],charge=sk1((0,.04),(.51,.40),(.66,.40),(.81,.40)),
 strike=sk1((0,.55),(.034,.63),(.068,.70),(.102,.755),(.20,.79),(.55,1.25))+end(.86),
 parry=sk1((0,.69),(.05,.735),(.10,.755),(.20,.768),(.34,.778))+end(.72),
 parryB=sk2((0,1.20),(.05,1.26),(.10,1.285),(.20,1.297),(.34,1.305))+end(.72),
 dodgeR=qs('R'),dodgeL=qs('L'),hit=[(u,'Hit_L',t) for u,t in((0,.07),(.06,.14),(.30,.45),(.38,.6))]+end(.62),
 leap=sk2((0,1.62),(.05,1.74),(.11,1.85),(.17,2.0),(.6,2.15)),land=sk2((0,2.34),(.034,2.41),(.068,2.46),(.102,2.50),(.18,2.56),(.48,2.80),(1.06,3.05))+end(1.2))
PREV=dict(strike='charge',land='leap');TRAIL=dict(strike=(0,6),parry=(0,4),parryB=(0,4),land=(0,4),leap=(0,3))
YAW=dict(parry=[(0,-22),(.36,-22),(.72,0)])     # 弾いた剣が画面の外へ出ないよう、体ごと正面へ向ける
UP={}
def raw(n,t):
    s=clip(n);W=s.world(min(t,s.end));r=W['root'][:3,3]*[1,0,1]
    if not UP:UP.update({s.name[i]:(s.name[u] if u is not None else None) for i,u in s.up.items()})
    for b in W:W[b]=W[b].copy();W[b][:3,3]-=r
    return W
def blend(A,B,k):
    W={}
    def g(b):
        if b in W:return W[b]
        u=UP.get(b);a,c=[X[b] if u is None else np.linalg.inv(X[u])@X[b] for X in(A,B)];m=a.copy();m[:3,3]=a[:3,3]*(1-k)+c[:3,3]*k
        q=Ro.from_matrix(np.stack([a[:3,:3],c[:3,:3]]));m[:3,:3]=(q[0]*Ro.from_rotvec((q[0].inv()*q[1]).as_rotvec()*k)).as_matrix();W[b]=m if u is None else g(u)@m;return W[b]
    for b in A:
        if b in B:g(b)
    return W
def at(n,u):
    W=at0(n,u)
    if n in YAW:
        a=np.radians(np.interp(u,*zip(*YAW[n])));R=np.eye(4);R[0,0]=R[2,2]=np.cos(a);R[0,2]=np.sin(a);R[2,0]=-np.sin(a);W={b:R@m for b,m in W.items()}
    return W
def at0(n,u):
    Q=KEY[n];u=min(max(u,Q[0][0]),Q[-1][0]);i=next((i for i in range(len(Q)-1) if u<=Q[i+1][0]),len(Q)-2);(a,ca,ta),(b,cb,tb)=Q[i],Q[i+1];k=(u-a)/(b-a)
    return raw(ca,ta+(tb-ta)*k) if ca==cb else blend(raw(ca,ta),raw(cb,tb),k*k*(3-2*k))
# ---- 布
V0=np.concatenate([BODY.skin(n) for n in PARTS[:2]])
def surf(y,x,sgn):   # 体の表面の奥行き(sgn=-1で背中側)
    k=(abs(V0[:,1]-y)<4)&(abs(V0[:,0]-x)<3.5);return (V0[k,2]*sgn).max()*sgn if k.any() else sgn*6
CAP=[('pelvis','spine_01',14),('spine_01','spine_03',13),('spine_03','neck_01',12),('thigh_l','calf_l',10),('thigh_r','calf_r',10),('calf_l','foot_l',7),('calf_r','foot_r',7),('upperarm_l','lowerarm_l',6),('upperarm_r','lowerarm_r',6)]
class Cloth:
    def skin(s):
        q=s.p.reshape(s.nr,s.nc,3);n=np.cross(np.gradient(q,axis=1),np.gradient(q,axis=0));n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9;return n.reshape(-1,3),s.p
    over=();bk=True;gap=1.6;gm=1.2;dmp=.955;near=11;ramp=False;rev=False;pad=0;slit=None;vm=8
    def __init__(s,bone,top,bot,rows,col,lin,slit=None):
        """top/bot: 列ごとの上端・下端の位置(cm・基準の姿勢)"""
        s.bone=bone;s.col=col;s.lin=lin;top,bot=np.array(top,float),np.array(bot,float);n=len(top);u=np.linspace(0,1,rows)[:,None,None];s.g=top*(1-u)+bot*u;s.nr,s.nc=rows,n;s.m=n
        s.loc=np.c_[top,np.ones(n)]@np.linalg.inv(BODY.bind[bone]).T;id=np.arange(rows*n).reshape(rows,n);E=[(id[1:],id[:-1],1.),(id[:,1:],id[:,:-1],.9),(id[1:,1:],id[:-1,:-1],.5),(id[1:,:-1],id[:-1,1:],.5),(id[2:],id[:-2],.25),(id[:,2:],id[:,:-2],.35)]
        P=s.g.reshape(-1,3);s.E=[(a.ravel(),b.ravel(),np.linalg.norm(P[a.ravel()]-P[b.ravel()],axis=1),k) for a,b,k in E];s.p=None
        if slit:   # スリット: 列slit[0]とその隣を、割合slit[1]より下で切り離す
            s.slit=slit;R=slit[1]*(rows-1);t=lambda i,j:~((np.maximum(i//n,j//n)>R)&((np.minimum(i%n,j%n)<=slit[0])&(np.maximum(i%n,j%n)>slit[0])));s.E=[(i[m],j[m],L[m],k) for i,j,L,k in s.E for m in [t(i,j)]]
    def step(s,W,Wp,wind,ph):
        a=(s.loc@W[s.bone].T)[:,:3];n=s.nc
        if s.p is None:s.p=(s.g.reshape(-1,3)-s.g.reshape(-1,3)[:s.m].mean(0)+a.mean(0));s.q=s.p.copy()
        r=np.repeat(np.arange(s.nr),n)/(s.nr-1);v=(s.p-s.q)*s.dmp;v*=np.minimum(1,s.vm/np.maximum(np.linalg.norm(v,axis=1),1e-6))[:,None]
        sway=np.sin(ph*TAU+r*3+np.tile(np.arange(n),s.nr)*.5)[:,None]*[30,0,18]*r[:,None];s.q=s.p.copy();s.p=s.p+v+(np.array([0,-980,0])+wind*r[:,None]+sway+s.pull(W))*DT*DT;s.p[:s.m]=a
        C=[(W[i][:3,3],W[j][:3,3],R+s.pad) for i,j,R in CAP]
        if s.pad:h=W['head'];C.append(((h@[6,1,0,1])[:3],(h@[11,1,0,1])[:3],7.))
        for it in range(14):
            for i,j,L,k in s.E:
                d=s.p[i]-s.p[j];l=np.linalg.norm(d,axis=1)+1e-9;w=(d*((l-L)/l*k*.5)[:,None]);c=np.zeros_like(s.p);m=np.zeros(len(s.p));np.add.at(c,i,-w);np.add.at(c,j,w);np.add.at(m,i,1);np.add.at(m,j,1);s.p+=c/np.maximum(m,1)[:,None]*1.7;s.p[:s.m]=a
            if it%3==1 or it==13:
                for A,B,R in C:
                    ab=B-A;h=np.clip(((s.p-A)@ab)/(ab@ab),0,1)[:,None];d=s.p-A-ab*h;l=np.linalg.norm(d,axis=1)[:,None]+1e-9;s.p+=np.where(l<R,d/l*(R-l),0)
                for O in s.over:   # 髪はマントの外側に乗せる
                    N,Q=O;d,i=cKDTree(Q).query(s.p,distance_upper_bound=s.near);k=(d<s.near)&s.bk;N=((W['spine_03']@np.linalg.inv(BODY.bind['spine_03']))[:3,:3]@[0,0,-1.])[None] if N is None else N[i[k]];h=((s.p[k]-Q[i[k]])*N).sum(1);s.p[k]+=N*np.clip(s.gap-h,0,s.gm*(np.clip(r[k]*2-.4,0,1) if s.ramp else 1))[:,None]
                s.p[:,1]=np.maximum(s.p[:,1],1.5);s.p[:s.m]=a
        fl=s.p[:,1]<2;s.q[fl]=s.p[fl]-(s.p[fl]-s.q[fl])*.4
    def pull(s,W):return 0
    def out(s):
        z=6;q=zoom(s.p.reshape(s.nr,s.nc,3),(((s.nr-1)*z+1)/s.nr,((s.nc-1)*z+1)/s.nc,1),order=2);h,w=q.shape[:2];nm=lambda q:(lambda n:n/(np.linalg.norm(n,axis=-1,keepdims=True)+1e-9))(np.cross(np.gradient(q,axis=1),np.gradient(q,axis=0)))
        v,u=np.mgrid[0:h,0:w].astype(float);u/=w-1;v/=h-1;fu=1-u if s.rev else u;n=nm(q);q=q+n*(fabric.fold(fu,v,*s.ple)*s.amp*(.35+.65*np.minimum(1,v*2.5)))[...,None];n=nm(q)
        id=np.arange(h*w).reshape(h,w);a,b,c,d=id[:-1,:-1],id[:-1,1:],id[1:,:-1],id[1:,1:];f=np.stack([a,c,b,b,c,d],-1).reshape(-1);uv=np.dstack([fu,v]).reshape(-1,2)[f]
        return [((q+n*.45*sg).reshape(-1,3)[f],(n*sg).reshape(-1,3)[f],uv,s.tex+k,2) for k,sg in((0,1),(1,-1))]
import vrmhair,fabric
LOCKS,HIMG=vrmhair.load(os.environ['HAIR'])
class Hair(Cloth):
    """素材の長い髪。束ごとに芯の線を1本通して揺らし、束の形は芯に沿わせて曲げる。根元は頭に固定、毛先ほど柔らかい"""
    pad=4;vm=9;dmp=.972;ramp=True
    def __init__(s,rows=13,fix=4):
        s.mv=[];G=[]
        for v,f,uv in LOCKS:
            v=(v-[0,1.32,.01])*[-88,88,-88];t=np.clip((v[:,1].max()-v[:,1])/np.ptp(v[:,1]),0,1);v[:,0]*=.80*(1-.45*t);v[:,2]=v[:,2]*(1-.25*t)-.6;v[:,1]=np.where(v[:,1]<0,v[:,1]*1.28,v[:,1]);v+=[0,150.3,2.1]
            k=np.linspace(0,1,rows);g=np.array([v[np.argsort(abs(t-x))[:max(6,len(v)//rows)]].mean(0) for x in k]);g[:,1]=v[:,1].max()-k*np.ptp(v[:,1]);G.append(g);s.mv.append((v,f,uv,t*(rows-1)))
        s.g=np.stack(G,1);s.nr,s.nc=rows,len(G);n=s.nc;s.bone='head';s.m=fix*n;P=s.g.reshape(-1,3);s.loc=np.c_[P[:s.m],np.ones(s.m)]@np.linalg.inv(BODY.bind['head']).T
        id=np.arange(rows*n).reshape(rows,n);E=[(id[1:],id[:-1],1.),(id[2:],id[:-2],.45),(id[3:],id[:-3],.35),(id[5:],id[:-5],.22)];od=np.argsort(s.g[rows//2,:,0]);E+=[(id[fix:,od[1:]],id[fix:,od[:-1]],.06)]
        s.E=[(i.ravel(),j.ravel(),np.linalg.norm(P[i.ravel()]-P[j.ravel()],axis=1),k) for i,j,k in E];s.p=None
        q=P+np.array([0,0,-3])*np.repeat(np.linspace(0,1,rows),n)[:,None];s.rest=np.c_[q,np.ones(len(q))]@np.linalg.inv(BODY.bind['spine_03']).T
    def pull(s,W):   # 肩から前へ落ちないよう、背中側へごくゆるく引き戻す
        s.H=W['head'][:3,:3]@BODY.bind['head'][:3,:3].T;d=(s.rest@W['spine_03'].T)[:,:3]-s.p;l=np.linalg.norm(d,axis=1)[:,None]+1e-6;return d/l*np.minimum(l*32,650)
    def out(s):
        P=s.p.reshape(s.nr,s.nc,3);o=[];un=lambda x:x/(np.linalg.norm(x,axis=-1,keepdims=True)+1e-9)
        for j,(v,f,uv,t) in enumerate(s.mv):
            k=np.arange(s.nr);at=lambda c:np.stack([np.interp(t,k,c[:,i]) for i in range(3)],1);g0,g1=s.g[:,j],P[:,j];d0=un(at(np.gradient(g0,axis=0))@s.H.T);d1=un(at(np.gradient(g1,axis=0)));e=(v-at(g0))@s.H.T
            x=np.cross(d0,d1);c=(d0*d1).sum(1)[:,None];e=e+np.cross(x,e)+np.cross(x,np.cross(x,e))/np.maximum(1+c,.15);q=at(g1)+e;o.append((q[f].reshape(-1,3),normals(q,f),uv[f].reshape(-1,2),7,4))
        return o
HD=None
if os.environ.get('HEAD'):    # 自作の頭に入れ替える
    import vrmhead,cgbake
    _e=BODY.mesh['Face_06'];_v=BODY.skin('Face_06');_i=_v[np.unique(_e.f[_e.fm==_e.mats.index('Material #0')])];HD=vrmhead.load(os.environ['HEAD'],_i[:,1].mean(),_i[:,2].mean(),_v[(abs(_v[:,0])<1.5)&(_v[:,2]>6)][:,1].min())
    cgbake.PARTS=tuple(x for x in PARTS if x!='GreatSword_Hair')
class Hair2(Hair):
    """自作の巻き髪。形は変えず、首より上は頭に固定、下だけ束ごとに揺らす"""
    def __init__(s,rows=8,y0=149.):
        s.mv=[];G=[];s.hair=HD[3] and HD[2][0][3]
        for v,f,uv,ti in HD[2]:
            v=v.copy();lo=v[:,1]<y0;H=y0-v[:,1].min();k=np.linspace(-3/H,1,rows);t=(y0-v[:,1])/H;g=np.array([v[np.argsort(abs(t-x))[:max(8,int(lo.sum())//rows)]].mean(0) for x in k]);g[:,1]=y0-k*H;c=g.copy()
            for q in(0,2):c[1:-1,q]=(g[:-2,q]+g[1:-1,q]*2+g[2:,q])/4
            G.append(c);s.mv.append((v,f,uv,np.clip((t-k[0])/(1-k[0]),0,1)*(rows-1)))
        s.link(np.stack(G,1),2)
    def link(s,g,fix):
        s.g=g;rows,n=g.shape[:2];s.nr,s.nc=rows,n;s.bone='head';s.m=fix*n;P=g.reshape(-1,3);s.loc=np.c_[P[:s.m],np.ones(s.m)]@np.linalg.inv(BODY.bind['head']).T;id=np.arange(rows*n).reshape(rows,n);E=[(id[1:],id[:-1],1.),(id[2:],id[:-2],.42),(id[3:],id[:-3],.32),(id[5:],id[:-5],.2)]
        nb=cKDTree(g[rows//2]).query(g[rows//2],k=3)[1];a=np.repeat(np.arange(n),2);b=nb[:,1:].ravel();E+=[(id[fix:,a],id[fix:,b],.05)]
        s.E=[(i.ravel(),j.ravel(),np.linalg.norm(P[i.ravel()]-P[j.ravel()],axis=1),k) for i,j,k in E];s.p=None;s.bk=np.tile(g[rows//2,:,2]<0,rows);s.rest=np.c_[P,np.ones(len(P))]@np.linalg.inv(BODY.bind['spine_03']).T
    pad=-1;gap=.8;gm=.8
    def pull(s,W):   # 作った髪型の形に戻ろうとする力(半分は頭、半分は背中の向きに合わせる)
        super().pull(W);P=np.c_[s.g.reshape(-1,3),np.ones(s.nr*s.nc)];h=(P@(W['head']@np.linalg.inv(BODY.bind['head'])).T)[:,:3];b=(s.rest@W['spine_03'].T)[:,:3];r=np.repeat(np.linspace(0,1,s.nr),s.nc)[:,None]*.5;d=h*(1-r)+b*r-s.p;l=np.linalg.norm(d,axis=1)[:,None]+1e-6;return d/l*np.minimum(l*55,650)
    def out(s):return [(q,n,uv,20+s.hair,4) for q,n,uv,_,_ in super().out()]
def head(W):
    A=W['head']@np.linalg.inv(BODY.bind['head']);o=[]
    for v,f,uv,ti,i in [(*x[:4],dict(skin=1,line=6,eye=7,face=9)[x[4]]) for x in HD[0]]+[(*x,4) for x in HD[1]]:
        q=(np.c_[v,np.ones(len(v))]@A.T)[:,:3];o.append((q[f].reshape(-1,3),normals(q,f) if i!=1 else np.tile(A[:3,:3]@[0,-1.,0],(f.size,1)),uv[f].reshape(-1,2),20+ti,i))     # 首は、あごの影にする
    return o
_m=BODY.mesh['GreatSword_Cloth_B'];_v=BODY.skin('GreatSword_Cloth_B');_k=np.where((_v[:,1]>71)&(_v[:,1]<105)&(abs(_v[:,0])<24)&(np.hypot(_v[:,0],_v[:,2])>9))[0];_h=(np.c_[_m.v,np.ones(len(_m.v))]@_m.geo.T)[_k];_cl=[]
for _b,_i,_x,_T in _m.cl:
    _w=np.zeros(len(_m.v));_w[_i]=_x;_w=_w[_k]
    if _w.any():_cl.append((_b,_w,_T))
def skirt(W):
    """スカートの表面(外向きの向きと位置)。腰布とマントが突き抜けないように使う"""
    q=sum(w[:,None]*(_h@(W[b]@T).T)[:,:3] for b,w,T in _cl)/sum(w for _,w,_ in _cl)[:,None];o=W['pelvis'][:3,3];ax=W['spine_01'][:3,3]-o;ax=ax/np.linalg.norm(ax);d=q-o;d-=np.outer(d@ax,ax);return d/(np.linalg.norm(d,axis=1)[:,None]+1e-9),q
def clasp(W):
    """マントを留める肩の金具と、背中に渡した鎖"""
    A=W['spine_03']@np.linalg.inv(BODY.bind['spine_03']);o=[];Z=surf(136,15,-1)-5
    def tri(P,n):P=(np.c_[np.array(P,float),np.ones(len(P))]@A.T)[:,:3];n=np.array(n,float)@A[:3,:3].T;o.append((P,np.tile(n,(len(P),1)) if n.ndim==1 else n))
    for sd in(1,-1):
        c=np.array([sd*16.3,138.5,Z]);t=np.linspace(0,TAU,17);P=lambda r,a,z:c+[np.cos(a)*r,np.sin(a)*r,z]
        for a,b in zip(t[:-1],t[1:]):
            m=(a+b)/2;nn=np.array([np.cos(m)*.7,np.sin(m)*.7,-.7]);tri([P(2.1,a,-1.),P(2.1,b,-1.),P(3.3,b,.3),P(2.1,a,-1.),P(3.3,b,.3),P(3.3,a,.3)],nn);tri([P(0,a,-.4),P(2.1,a,-1.),P(2.1,b,-1.)],-nn*[1,1,-1]);tri([P(3.3,a,.3),P(3.3,b,.3),P(0,a,1.2)],[0,0,1.])
        for a in np.linspace(0,TAU,8,False):tri([P(3.0,a-.16,0),P(3.0,a+.16,0),P(5.0 if round(a/TAU*8)%2 else 6.2,a,-.2)],[0,.3,-.95])
    for dy,y0 in((7.5,137),(11.5,136)):
        for i,x in enumerate(np.linspace(-15,15,27)):
            c=np.array([x,y0-dy*(1-(x/15.5)**2),Z-2.4-2.2*(1-(x/16)**2)]);r=.75 if i%2 else .5
            for s1,s2 in((1,1),(1,-1),(-1,1),(-1,-1)):tri([c+[s1*r*1.25,0,0],c+[0,s2*r,0],c+[0,0,-r]],[s1*.5,s2*.5,-.7])
    return [(P,n,np.tile(GOLD,(len(P),1)),-1,3) for P,n in o]
def cloths():
    L=[Hair2() if HD else Hair()]
    def add(c,tex,ple,amp,rev):c.tex,c.ple,c.amp,c.rev=tex,ple,amp,rev;L.append(c)
    for sd in(1,-1):     # マント: 両肩の金具で留め、背中の真ん中で割れた二枚
        xs=np.linspace(.6,17.5,7);y=lambda x:138.5-5.5*(1-(x/17.5)**2);top=[(sd*x,y(x),surf(min(136,y(x)),sd*min(x,15),-1)-2.6) for x in xs];bot=[(sd*(9+x*2.1),12+x*.3,-30-x*.3) for x in xs];add(Cloth('spine_03',top[::sd],bot[::sd],17,0,0,(3 if sd>0 else 2,.55)),50 if sd>0 else 52,(2.5,.10 if sd>0 else .40),1.5,False)
    for z,ln in((-1,82),(1,68)):   # 腰布: ベルトの下から出す
        xs=np.linspace(-14.5,14.5,9)*-z;top=[(x,105.5,surf(105,x,z)-z*.5) for x in xs];bot=[(x*1.3,105.5-ln,surf(100,x,z)+z*9) for x in xs];add(Cloth('pelvis',top,bot,13,0,0,(5 if z<0 else 2,.42)),54 if z<0 else 56,(3.5,.2 if z<0 else .55),.9,False)
    return L
def halo(W,c):
    """割れた後光。頭の後ろに浮く"""
    o=[];rng=np.random.RandomState(4);R0=[(-.05,1.35,0),(1.55,1.9,1.5),(2.1,3.55,0),(3.72,4.3,2.),(4.5,5.95,0)]
    def quad(a):a=np.array(a,float)+c;o.append(a[[0,1,2,0,2,3]])
    for r0,r1 in((23,25.6),(18.6,19.6)):
        for a,b,off in R0:
            t=np.linspace(a,b,max(3,int((b-a)*9)))
            for x,y in zip(t[:-1],t[1:]):
                m=(a+b)/2;d=np.array([np.cos(m),np.sin(m),0])*off;quad([d+[np.cos(q)*r,np.sin(q)*r,0] for q,r in((x,r0),(y,r0),(y,r1),(x,r1))])
    for a in np.linspace(0,TAU,16,False):
        if any(x<=a<=y or x<=a+TAU<=y for x,y,_ in R0):
            l=8 if int(round(a/TAU*16))%2==0 else 4.5;quad([[np.cos(a+e)*r,np.sin(a+e)*r,0] for e,r in((-.05,25),(.05,25),(.004,26+l),(-.004,26+l))])
    p=np.concatenate(o);return (p,np.tile([0.,0,-1],(len(p),1)),np.tile(M.GLOW,(len(p),1)),-1,3)
BLADE=np.array([[0,0,45,1],[0,0,148,1.]])
def trail(n,u0,u1):
    q=np.array([(BLADE@at(n,u)['add_weapon_r'].T)[:,:3] for u in np.linspace(max(0,u0),u1,14)]);o=[];c=[]
    for i in range(13):
        k=i/12;A,B=q[i],q[i+1];a0=A[1]+(A[0]-A[1])*k*.75;b0=B[1]+(B[0]-B[1])*k*.75;o+=[a0,A[1],B[1],a0,B[1],b0];h=np.array([1,.90,.66])*k+np.array([.62,.08,.12])*(1-k);c+=[h]*6
    o=np.array(o);return (o,np.tile([0.,1,0],(len(o),1)),np.array(c),-1,8)
# ---- 色替え: 銀→くすんだ金
def recolor(D):
    for i in(0,1):
        a=np.array(Image.open(f'{D}/tex{i}.png')).astype(float)/255;c=a[...,:3];l=c.mean(-1);s=c.max(-1)-c.min(-1);k=np.clip((l-.26)/.16,0,1)*np.clip((.17-s)/.07,0,1);g=np.stack([np.interp(l,[0,.3,.6,1],x) for x in((.06,.34,.74,1.),(.04,.22,.54,.93),(.05,.10,.24,.70))],-1);a[...,:3]=c*(1-k[...,None])+g*k[...,None];Image.fromarray((a*255).astype(np.uint8)).save(f'{D}/tex{i}.png')
YR=BODY.skin('Body_GreatSword_Cloth_B')
VS=BODY.skin('GreatSword_Cloth_B')
def finish(W,extra):
    global T_;o=[]
    B=BODY.mesh['Body_GreatSword_Cloth_B'];y=YR[B.f].mean(1);ink=((y[:,1]>82)&(y[:,1]<106)&(abs(y[:,0])<21))
    for v,n,uv,t,i in frame({**W,'root':np.eye(4)},T_):
        if t==4:   # 腰まわりの肌は黒い短いインナーにする
            j=np.repeat(ink[B.fm==B.mats.index('Body')],3);o.append((v[j]*K,n[j],np.tile([.10,.09,.12],(j.sum(),1)),-1,2));j=~j;v,n,uv=v[j],n[j],uv[j]
        if t in(0,1):   # 短いスカートの両脇にスリット(中は黒いインナー)
            m=BODY.mesh['GreatSword_Cloth_B'];y=VS[m.f].mean(1);c=((y[:,1]>74)&(y[:,1]<91)&(abs(y[:,2]-1)<1.2+(91-y[:,1])*.16)&(abs(y[:,0])>12)&(abs(y[:,0])<30));j=np.repeat(~c[m.fm==m.mats.index('GreatSword_Cloth_'+'AB'[t])],3);v,n,uv=v[j],n[j],uv[j]
        o.append((v*K,n,uv,t,i))
    return o+[(p*FLIP*K,n*[-1,1,-1],c,t,i) for p,n,c,t,i in extra]
def writes(g,f):
    J=[];B=[]
    for v,n,uv,t,i in g:
        if len(v):J.append(dict(n=len(v),tex=t,id=i));B.append(np.concatenate([v.ravel(),n.ravel(),(uv if uv.shape[1]==3 else np.c_[uv,np.zeros(len(uv))]).ravel()]))
    np.concatenate(B).astype('f4').tofile(f+'.vbin');json.dump(J,open(f+'.vjson','w'))
def advance(C,W,wind,ph):   # 内側から順に: 腰布→マント→髪
    sk=skirt(W);B=(W['pelvis']@np.linalg.inv(BODY.bind['pelvis']))[:3,:3]@[0,0,-1.]*.5+[0,0,-1.];B[1]=0;B/=np.linalg.norm(B)   # マントは体から見て後ろ・手前へだけ押す
    for c in C[3:]:c.over=[sk];c.step(W,None,wind,ph)
    for c in C[1:3]:Q=np.r_[sk[1][sk[0]@B>.2],C[3].p];c.over=[(np.tile(B,(len(Q),1)),Q)];c.gap=2.4;c.gm=.6;c.near=7;c.step(W,None,wind,ph)
    C[0].over=[(None,c.p) for c in C[1:3]];C[0].step(W,None,wind,ph)
def sim(a):
    """一つの動きを通しで布を計算しながら、各コマを書き出す"""
    global T_;n,D,T_,want=a;C=cloths();H=[None];ph=[0.];F=[]
    def run(W,wind=np.zeros(3)):
        advance(C,W,wind,ph[0])
        h=W['head'][:3,3]*.7+W['spine_03'][:3,3]*.3+[0,17,-17];H[0]=h if H[0] is None else H[0]+(h-H[0])*.22;ph[0]=(ph[0]+DT/2.5)%1
    def play(m,end,cb=None,w=np.zeros(3)):
        k=int(round(end/DT));last=None
        for i in range(k):
            if i%2==0 or cb:last=at(m,i*DT)
            run(last,w);cb and cb((i+1)*DT,last)
    play('idle',2.5)
    if n in PREV:play(PREV[n],.66 if PREV[n]=='charge' else .45)
    if n=='idle':t=[(i+.5)*2.5/12 for i in range(12)]
    else:
        d=DUR[n][:];d+=[.075]*4 if n=='charge' else [];d=[min(x,.3) for x in d];e=np.cumsum(d);t=list(e-np.array(d)*(.15 if n in('strike','land','parry','parryB') else .5))
    ix=[0]
    def cb(u,W):
        while ix[0]<len(t) and u>=t[ix[0]]-DT/2:
            i=ix[0];ix[0]+=1
            if want and str(i) not in want:F.append(None);continue
            P=W;tn=u-DT;ex=[q for c in C for q in c.out()]+clasp(P)+[halo(P,H[0])]+(head(P) if HD else []);a,b=TRAIL.get(n,(0,0))
            if a<=i<b:ex.append(trail(n,tn-(.075 if i<3 else .11),tn))
            writes(finish(P,ex),f'{D}/{n}_{i:02d}');F.append(f'{n}_{i:02d}')
    wd=np.array([0,0,-260.]);wd[0]={'dodgeR':900,'dodgeL':-900}.get(n,0);play(n,t[-1]+DT*2,cb,wd);return [x for x in F if x]
def ps(a):return M.post(*a)
if __name__=='__main__':
    T3,D,*only=sys.argv[1:];os.makedirs(D,exist_ok=True);T_=textures(D,1);Image.open(find('GreatSword_Hair_5.png')).convert('RGBA').resize((1024,1024),Image.LANCZOS).save(D+'/tex2.png');Image.open(find('Face.png')).convert('RGBA').resize((1024,1024),Image.LANCZOS).save(D+'/tex5.png');recolor(D);fabric.make(D,Image.open(D+'/tex1.png'));fabric.shoes(Image.open(D+'/tex1.png')).save(D+'/tex1.png')
    def white(im):
        a=np.array(im.resize((1024,1024),Image.LANCZOS)).astype(float)/255;l=a[...,:3].mean(-1);q=np.percentile(l[a[...,3]>.5],[3,97]);l=np.clip((l-q[0])/(q[1]-q[0]),0,1)[...,None];a[...,:3]=np.array([.80,.76,.83])*(1-l)+np.array([.97,.95,.92])*l;return Image.fromarray((a*255).astype(np.uint8))
    white(HIMG).save(D+'/tex7.png')
    if HD:
        for i,im in HD[3].items():(white(im) if i==HD[2][0][3] else im.resize((1024,1024),Image.LANCZOS)).save(f'{D}/tex{20+i}.png')
        T_={k:v for k,v in T_.items() if k not in('Face','Eye')}
    O=['idle','charge','strike','parry','parryB','dodgeR','dodgeL','hit','land','leap'];w={}
    for x in only:k,_,i=x.partition(':');w.setdefault(k,[]).append(i)
    with Pool(4) as P:
        N=P.map(sim,[(n,D,T_,w.get(n)) for n in(w or O)],chunksize=1);names=sum(N,[]);sz=[['f',1280,1536],['c',800,960]][:1 if w else 2]
        json.dump([[n,sz,None] for n in names],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS);subprocess.run(['node',D+'/r.js',T3,D],check=True)
        for t,_,_ in sz:M.atlas(P.map(ps,[(f'{D}/{n}',t) for n in names]),f'{D}/atlas_{t}.png')
    j={}
    for i,n in enumerate(names):j.setdefault(n.rsplit('_',1)[0],[]).append(i)
    json.dump(j,open(D+'/anim.json','w'));json.dump(DUR,open(D+'/dur.json','w'))
