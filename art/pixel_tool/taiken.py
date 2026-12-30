"""大剣の子: 購入キャラの動きを組み合わせ、マント・腰布(遅れて揺れる)・割れた後光を足して、試作ページ用の画像にする
CG=素材フォルダ python3 taiken.py three.min.js 出力先 [動き:番号 ... だけ確認する時]"""
from cgbake import *
from multiprocessing import Pool
from scipy.ndimage import zoom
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
    def __init__(s,bone,top,bot,rows,col,lin,hem=0.):
        """top/bot: 列ごとの上端・下端の位置(cm・基準の姿勢)"""
        s.bone=bone;s.col=col;s.lin=lin;top,bot=np.array(top,float),np.array(bot,float);n=len(top);u=np.linspace(0,1,rows)[:,None,None];s.g=top*(1-u)+bot*u;s.nr,s.nc=rows,n
        s.loc=np.c_[top,np.ones(n)]@np.linalg.inv(BODY.bind[bone]).T;id=np.arange(rows*n).reshape(rows,n);E=[(id[1:],id[:-1],1.),(id[:,1:],id[:,:-1],.9),(id[1:,1:],id[:-1,:-1],.5),(id[1:,:-1],id[:-1,1:],.5),(id[2:],id[:-2],.25),(id[:,2:],id[:,:-2],.35)]
        P=s.g.reshape(-1,3);s.E=[(a.ravel(),b.ravel(),np.linalg.norm(P[a.ravel()]-P[b.ravel()],axis=1),k) for a,b,k in E];s.p=None
    def step(s,W,Wp,wind,ph):
        a=(s.loc@W[s.bone].T)[:,:3];n=s.nc
        if s.p is None:s.p=(s.g.reshape(-1,3)-s.g[0].mean(0)+a.mean(0));s.q=s.p.copy()
        r=np.repeat(np.arange(s.nr),n)/(s.nr-1);v=(s.p-s.q)*.972;v*=np.minimum(1,8/np.maximum(np.linalg.norm(v,axis=1),1e-6))[:,None]
        sway=np.sin(ph*TAU+r*3+np.tile(np.arange(n),s.nr)*.5)[:,None]*[30,0,18]*r[:,None];s.q=s.p.copy();s.p=s.p+v+(np.array([0,-980,0])+wind*r[:,None]+sway)*DT*DT;s.p[:n]=a
        C=[(W[i][:3,3],W[j][:3,3],R) for i,j,R in CAP]
        for it in range(14):
            for i,j,L,k in s.E:
                d=s.p[i]-s.p[j];l=np.linalg.norm(d,axis=1)+1e-9;w=(d*((l-L)/l*k*.5)[:,None]);c=np.zeros_like(s.p);m=np.zeros(len(s.p));np.add.at(c,i,-w);np.add.at(c,j,w);np.add.at(m,i,1);np.add.at(m,j,1);s.p+=c/np.maximum(m,1)[:,None]*1.7;s.p[:n]=a
            if it%3==1 or it==13:
                for A,B,R in C:
                    ab=B-A;h=np.clip(((s.p-A)@ab)/(ab@ab),0,1)[:,None];d=s.p-A-ab*h;l=np.linalg.norm(d,axis=1)[:,None]+1e-9;s.p+=np.where(l<R,d/l*(R-l),0)
                s.p[:,1]=np.maximum(s.p[:,1],1.5);s.p[:n]=a
        fl=s.p[:,1]<2;s.q[fl]=s.p[fl]-(s.p[fl]-s.q[fl])*.4
    def out(s):
        z=4;q=zoom(s.p.reshape(s.nr,s.nc,3),(((s.nr-1)*z+1)/s.nr,((s.nc-1)*z+1)/s.nc,1),order=2,grid_mode=False);h,w=q.shape[:2];du=np.gradient(q,axis=1);dv=np.gradient(q,axis=0);n=np.cross(du,dv);n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
        id=np.arange(h*w).reshape(h,w);a,b,c,d=id[:-1,:-1],id[:-1,1:],id[1:,:-1],id[1:,1:];f=np.stack([a,c,b,b,c,d],-1).reshape(-1,6);u=np.arange(w-1)/(w-2);v=np.arange(h-1)/(h-2);uu,vv=np.meshgrid(u,v);cut=vv>1-.07*(np.sin(uu*17+s.nr)+1)*(uu>.02);k=~cut.ravel();f=f[k]
        tr=((uu<.07)|(uu>.93)|((vv>.86)&(vv<.90))).ravel()[k];o=[]
        for sg,c0 in((1,s.col),(-1,s.lin)):
            p=q.reshape(-1,3)+n.reshape(-1,3)*.5*sg;col=np.where(tr[:,None],GOLD,c0);o.append((p[f].reshape(-1,3),(n.reshape(-1,3)*sg)[f].reshape(-1,3),np.repeat(col,6,0),-1,2))
        return o
def cloths():
    L=[]
    for sd in(1,-1):     # マント: 背中の真ん中で割れた二枚。間から腰布と脚が見える
        xs=np.linspace(1,17,7);top=[(sd*x,137-x*.12,surf(135-x*.1,sd*x,-1)-2.5) for x in xs];bot=[(sd*(9+x*2.1),12+x*.3,-30-x*.3) for x in xs];L.append(Cloth('spine_03',top[::sd],bot[::sd],17,BLACK,RED))
    for z,ln in((-1,80),(1,66)):   # 腰布: 後ろと前
        xs=np.linspace(-11,11,7)*-z;top=[(x,101,surf(100,x,z)+z*2) for x in xs];bot=[(x*1.35,101-ln,surf(100,x,z)+z*9) for x in xs];L.append(Cloth('pelvis',top,bot,11,RED,BLACK))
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
def finish(W,extra):
    global T_;o=[]
    B=BODY.mesh['Body_GreatSword_Cloth_B'];y=YR[B.f].mean(1);ink=((y[:,1]>82)&(y[:,1]<106)&(abs(y[:,0])<21))
    for v,n,uv,t,i in frame({**W,'root':np.eye(4)},T_):
        if t==4:   # 腰まわりの肌は黒い短いインナーにする
            j=np.repeat(ink[B.fm==B.mats.index('Body')],3);o.append((v[j]*K,n[j],np.tile([.10,.09,.12],(j.sum(),1)),-1,2));j=~j;v,n,uv=v[j],n[j],uv[j]
        o.append((v*K,n,uv,t,i))
    return o+[(p*FLIP*K,n*[-1,1,-1],c,-1,i) for p,n,c,_,i in extra]
def writes(g,f):
    J=[];B=[]
    for v,n,uv,t,i in g:
        if len(v):J.append(dict(n=len(v),tex=t,id=i));B.append(np.concatenate([v.ravel(),n.ravel(),(uv if uv.shape[1]==3 else np.c_[uv,np.zeros(len(uv))]).ravel()]))
    np.concatenate(B).astype('f4').tofile(f+'.vbin');json.dump(J,open(f+'.vjson','w'))
def sim(a):
    """一つの動きを通しで布を計算しながら、各コマを書き出す"""
    global T_;n,D,T_,want=a;C=cloths();H=[None];ph=[0.];F=[]
    def run(W,wind=np.zeros(3)):
        for c in C:c.step(W,None,wind,ph[0])
        h=W['head'][:3,3]*.7+W['spine_03'][:3,3]*.3+[0,17,-17];H[0]=h if H[0] is None else H[0]+(h-H[0])*.22;ph[0]=(ph[0]+DT/2.5)%1
    def play(m,end,cb=None,w=np.zeros(3)):
        k=int(round(end/DT));last=None
        for i in range(k):
            if i%2==0:last=at(m,i*DT)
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
            P=at(n,t[i]);ex=[q for c in C for q in c.out()]+[halo(P,H[0])];a,b=TRAIL.get(n,(0,0))
            if a<=i<b:ex.append(trail(n,t[i]-(.075 if i<3 else .11),t[i]))
            writes(finish(P,ex),f'{D}/{n}_{i:02d}');F.append(f'{n}_{i:02d}')
    wd=np.array([0,0,-260.]);wd[0]={'dodgeR':900,'dodgeL':-900}.get(n,0);play(n,t[-1]+DT*2,cb,wd);return [x for x in F if x]
def ps(a):return M.post(*a)
if __name__=='__main__':
    T3,D,*only=sys.argv[1:];os.makedirs(D,exist_ok=True);T_=textures(D,1);Image.open(find('GreatSword_Hair_5.png')).convert('RGBA').resize((1024,1024),Image.LANCZOS).save(D+'/tex2.png');Image.open(find('Face.png')).convert('RGBA').resize((1024,1024),Image.LANCZOS).save(D+'/tex5.png');recolor(D)
    O=['idle','charge','strike','parry','parryB','dodgeR','dodgeL','hit','land','leap'];w={}
    for x in only:k,_,i=x.partition(':');w.setdefault(k,[]).append(i)
    with Pool(4) as P:
        N=P.map(sim,[(n,D,T_,w.get(n)) for n in(w or O)],chunksize=1);names=sum(N,[]);sz=[['f',1280,1536],['c',800,960]][:1 if w else 2]
        json.dump([[n,sz,None] for n in names],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS);subprocess.run(['node',D+'/r.js',T3,D],check=True)
        for t,_,_ in sz:M.atlas(P.map(ps,[(f'{D}/{n}',t) for n in names]),f'{D}/atlas_{t}.png')
    j={}
    for i,n in enumerate(names):j.setdefault(n.rsplit('_',1)[0],[]).append(i)
    json.dump(j,open(D+'/anim.json','w'));json.dump(DUR,open(D+'/dur.json','w'))
