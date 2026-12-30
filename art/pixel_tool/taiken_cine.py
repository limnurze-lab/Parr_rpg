"""大剣の子の決め技の構図(静止画の検討用): 掲げる → 敵の目線から見上げる頂点 → カメラごと落ちる → 叩きつけ → 余韻
短いスカートなので、見上げる時は敵の目線の高さから上半身と剣だけを入れ、腰より下は画面の外に置く
CG=素材 HAIR=.. HEAD=.. python3 taiken_cine.py three.min.js 出力先 [番号 ...]   出力は atlas_x.png と cine.json"""
from taiken import *
import taiken as T
C_=lambda px,py,pz,lx,ly,lz,f,r=0:dict(p=[px,py,pz],l=[lx,ly,lz],f=f,r=r)
UPW=np.array([0,2300,60.])     # 落ちる間、髪とマントを上へ流す風
# (名前, 素材, 秒, 体の向き, 高さの足し, 布の風, 地面の割れ, カメラ, 暗さ, 敵, 画面のブレ)
SHOT=[('溜め','Attack_2',1.70,0,0,np.array([0,60,-260.]),0,C_(.58,.80,3.85,.00,1.98,.6,56,.0),.45,1,[0,0]),
 ('頂点','Sp_Skill_3',.655,8,(0,1.15,0),np.array([0,900,-250.]),0,C_(-.30,1.0,-1.55,.02,2.78,1.0,40,.04),.62,0,[0,0]),
 ('落下','Sp_Skill_3',.675,8,(0,1.75,.1),UPW,0,C_(.30,4.95,3.35,-.12,1.85,-.35,54,.08),.35,1,[0,.014]),
 ('叩きつけ','Sp_Skill_3',2.42,-14,0,UPW*.7,1,C_(-1.35,2.75,-3.1,.05,.70,.15,46,-.04),.50,0,[0,0]),
 ('余韻','Attack_3',1.90,47,(.50,0,.05),np.array([0,-60,-120.]),.8,C_(1.05,2.05,4.70,.15,1.25,-.60,50,0),.25,1,[0,0])]
def quake(c,k,seed=3):
    """床の割れ目(金の光)と、浮いた床板のかけら。c=当たった点(cm)"""
    g=np.random.RandomState(seed);o=[];d=[]
    def tri(P,n,col,L):L.append((np.array(P,float),np.tile(np.array(n,float),(len(P),1)),np.tile(col,(len(P),1))))
    for j in range(13):
        a=j/13*TAU+g.uniform(-.2,.2);p=np.array([c[0],c[2]]);L=g.uniform(70,190)*k;w=g.uniform(1.6,4.2)
        for i in range(7):
            q=p+np.array([np.cos(a),np.sin(a)])*L/7;s=np.array([-np.sin(a),np.cos(a)]);w1=w*.80 if i<6 else 0;A,B,D,E_=p+s*w,p-s*w,q+s*w1,q-s*w1;tri([[x[0],.8,x[1]] for x in(A,B,D,B,E_,D)],[0,1,0],M.GLOW,o)
            if i==3 and j%2:a2=a+g.choice([-1,1])*.8;q2=q+np.array([np.cos(a2),np.sin(a2)])*L*.25;tri([[x[0],.8,x[1]] for x in(q+s*w*.5,q-s*w*.5,q2)],[0,1,0],M.GLOW,o)
            p,w=q,w1;a+=g.uniform(-.42,.42)
    for j in range(26):
        a=g.uniform(0,TAU);r=g.uniform(25,150)*k;h=g.uniform(4,95)*k*(1-r/260);z=g.uniform(3,10.);R=Ro.random(random_state=seed*100+j).as_matrix();v=np.array([[x,y*.55,q] for x in(-1,1) for y in(-1,1) for q in(-1,1)],float)*z@R.T+[c[0]+np.cos(a)*r,h+4,c[2]+np.sin(a)*r]
        for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):
            q=v[list(f)];n=np.cross(q[1]-q[0],q[2]-q[0]);n/=np.linalg.norm(n);tri(q[[0,1,2,0,2,3]],n,(.30,.27,.40),d)
    J=lambda L,i:(np.concatenate([x[0] for x in L]),np.concatenate([x[1] for x in L]),np.concatenate([x[2] for x in L]),-1,i);return [J(o,3),J(d,2)]
def turn(W,a):a=np.radians(a);R=np.eye(4);R[0,0]=R[2,2]=np.cos(a);R[0,2]=np.sin(a);R[2,0]=-np.sin(a);return {b:R@m for b,m in W.items()}
def one(a):
    i,D,T_=a;T.T_=T_;nm,cl,t,yaw,dy,wind,ck,cam,*_=SHOT[i];key=f'_c{i}';KEY[key]=[(0,'Sp_Idle',0.),(.55,cl,max(0,t-.12)),(1.0,cl,t),(1.5,cl,t)];C=cloths();H=None;n=int(1.45/DT);W=None
    for k in range(n):
        if k%2==0 and (k*DT<1.02 or W is None):W=turn(at0(key,k*DT),yaw)
        advance(C,W,wind*min(1,k*DT),k*DT/2.5%1);h=W['head'][:3,3]*.7+W['spine_03'][:3,3]*.3+[0,17,-17];H=h if H is None else H+(h-H)*.22
    if i==0:W=dict(W);W['add_weapon_r']=W['add_weapon_r']@np.array([[0,-1,0,0],[1,0,0,0],[0,0,1,0],[0,0,0,1.]])   # 刃の広い面をこちらへ向ける
    ex=[q for c in C for q in c.out()]+clasp(W)+[halo(W,H)]+(head(W) if HD else []);g=finish(W,ex)
    g=[(v+(dy if np.ndim(dy) else [0,dy,0]),*r) for v,*r in g]
    if ck:
        tip=(BLADE@W['add_weapon_r'].T)[1,:3];g+=[(p*FLIP*K+(np.array(dy)*[1,0,1] if np.ndim(dy) else 0),n*[-1,1,-1],c,t,i) for p,n,c,t,i in quake(tip,ck)]
    writes(g,f'{D}/cine_{i:02d}');return i,np.round((BLADE@W['add_weapon_r'].T)[1,:3])
def setup(D):
    """taiken.py と同じ模様の用意"""
    T_=textures(D,1);op=lambda n:Image.open(find(n)).convert('RGBA').resize((1024,1024),Image.LANCZOS);op('GreatSword_Hair_5.png').save(D+'/tex2.png');op('Face.png').save(D+'/tex5.png');recolor(D);fabric.make(D,Image.open(D+'/tex1.png'));fabric.shoes(Image.open(D+'/tex1.png')).save(D+'/tex1.png')
    def white(im):
        a=np.array(im.resize((1024,1024),Image.LANCZOS)).astype(float)/255;l=a[...,:3].mean(-1);q=np.percentile(l[a[...,3]>.5],[3,97]);l=np.clip((l-q[0])/(q[1]-q[0]),0,1)[...,None];a[...,:3]=np.array([.80,.76,.83])*(1-l)+np.array([.97,.95,.92])*l;return Image.fromarray((a*255).astype(np.uint8))
    white(HIMG).save(D+'/tex7.png')
    if HD:
        for i,im in HD[3].items():(white(im) if i==HD[2][0][3] else im.resize((1024,1024),Image.LANCZOS)).save(f'{D}/tex{20+i}.png')
        T_={k:v for k,v in T_.items() if k not in('Face','Eye')}
    return T_
if __name__=='__main__':
    T3,D,*N=sys.argv[1:];os.makedirs(D,exist_ok=True);T_=setup(D);ix=[int(x) for x in N] or list(range(len(SHOT)));fr=[f'cine_{i:02d}' for i in ix]
    with Pool(4) as P:
        for r in P.imap(one,[(i,D,T_) for i in ix]):print(*r)
        json.dump([[f,[['x',1080,1688]],SHOT[i][7]] for f,i in zip(fr,ix)],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS);subprocess.run(['node',D+'/r.js',T3,D],check=True);M.atlas(P.map(ps,[(f'{D}/{f}','x') for f in fr]),f'{D}/atlas_x.png')
    S_=[SHOT[i] for i in ix];n=len(S_)
    json.dump(dict(cam=[s[7] for s in S_],dur=[.2]*n,hit=n+9,short=99,join=99,step=-9,x=None,solo=1,n=n,dark=[s[8] for s in S_],blur=[s[10] for s in S_],en=[s[9] for s in S_],pre=0),open(D+'/cine.json','w'))
