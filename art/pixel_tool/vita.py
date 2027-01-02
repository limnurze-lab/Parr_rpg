"""アニメ調モデル案。VRoid公式のCC0見本「Vita」を大人の体型に直し、黒・深紅・金に塗り替えて、大剣・一つ結び・垂れ布・リボンを付ける(デザインは未確定の比較用)
使い方: VITA=Vita.vrm UAL2=.. KK=.. MOTION=anim6 python3 vita.py three.min.js 作業フォルダ [コマ名_番号 ...] [--cine]
出力は bake.py と同じ(atlas_f/atlas_c/anim.json、--cine なら atlas_x/cine.json)"""
import sys,os,io,json,subprocess,importlib,numpy as np
from PIL import Image
from model import *
from model import sdf as mesh
from mocap import Glb
from model_cross import push,torn
HX=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],float)/255
BLACK,INK2,CRIM,RUBY,GOLD_,PALE,WHITE,GLOW=[HX(c) for c in('17131f','2c2438','8e1230','d3223f','e0a848','ffe9b0','f4f0fa','ff5a6e')]
class Bones:   # VRMを使わず、骨の位置だけで同じポーズ処理を使う時の入れ物
    def __init__(s,n,par):s.n=n;s.par=par;s.acc=None
G=Glb(os.environ['VITA']) if 'VITA' in os.environ else Bones([],{});_a=G.acc;_c={}
WD=dict(hip=1.12,th=1.17,sh=1.10,head=.95);IVORY=False;HAIRHI='b79ad8';RIM=V(.20,.13,.26);TRAIL=(1.36,.7,1.38,'ff4f86');TONE={}     # TONE=材質ごとの色味の差し替え {番号:(縁の光,影1,影2)}
def acc(i):
    if i not in _c:_c[i]=_a(i)
    return _c[i]
G.acc=acc;RP={x['name']:None for x in G.n}
def rest():
    from mocap import qm
    W={}
    def go(i):
        if i in W:return W[i]
        x=G.n[i];M=np.eye(4)
        if 'matrix' in x:M=np.array(x['matrix'],float).reshape(4,4).T
        else:M[:3,:3]=qm(x.get('rotation',[0,0,0,1]))*np.array(x.get('scale',[1,1,1]));M[:3,3]=x.get('translation',[0,0,0])
        W[i]=go(G.par[i])@M if i in G.par else M;return W[i]
    return {i:go(i) for i in range(len(G.n))}
W0=rest();O={G.n[i]['name']:W0[i][:3,3] for i in W0};bn=lambda n:O['J_Bip_'+n]
fr=lambda d,p:(lambda a:(lambda b:np.stack([a,b,np.cross(a,b)],1))(unit(p-a*(p@a))))(unit(d))
def aff(d0,p0,d1,p1,sl,sw):return fr(d1,p1)@np.diag([sl,sw,sw])@fr(d0,p0).T
def slerp(A,B_,u):
    from scipy.spatial.transform import Rotation as R;a=R.from_matrix(A);return (a*R.from_rotvec((a.inv()*R.from_matrix(B_)).as_rotvec()*u)).as_matrix()
HOLD='R'
def pose(q):
    """ポーズ(辞書)から、骨ごとの(変形, 元の位置, 新しい位置)を作る。脚を長く、頭は少し小さく見えるようにして大人の頭身にする"""
    q=lift(dict(q));H=V(*q['hip']);Rh=rot(*q['hipR']);Ch=H+V(*q['chest']);Rc=rot(*q['chestR']);Rn=rot(*q['headR']);nb=Ch+Rc@V(0,.17,0);T={}
    k=np.linalg.norm(V(*q['chest']))+.17;s=k/np.linalg.norm(bn('C_Neck')-(bn('L_UpperLeg')+bn('R_UpperLeg'))/2)*.99
    ank=bn('L_Foot')[1]*s;dy=V(0,ank-.08-B['lift'],0)+V(0,.0,0);H=H+dy;Ch=Ch+dy;nb=nb+dy
    mid=(bn('L_UpperLeg')+bn('R_UpperLeg'))/2;hp=H+V(0,-.05,0)
    def put(n,A,t,o=None):T['J_Bip_'+n]=(A,bn(n) if o is None else o,t)
    Ah=Rh*s;T['J_Bip_C_Hips']=(Ah@np.diag([WD['hip'],1,WD['hip']]),bn('C_Hips'),hp+Ah@(bn('C_Hips')-mid))
    p0=hp+Ah@(bn('C_Hips')-mid);wa=(H+Rh@V(0,.12,0)+Ch+Rc@V(0,-.14,0))/2;c=[p0,wa,nb];L0=np.linalg.norm(bn('C_Neck')-bn('C_Hips'))
    bz=lambda u:(1-u)**2*p0+2*u*(1-u)*(wa*1.0)+u*u*nb
    for n,r in(('C_Spine',.25),('C_Chest',.6),('C_UpperChest',1.)):u=(bn(n)[1]-bn('C_Hips')[1])/(bn('C_Neck')[1]-bn('C_Hips')[1]);put(n,slerp(Rh,Rc,r)*s,bz(u)+slerp(Rh,Rc,r)@V(0,0,(bn(n)-bn('C_Hips'))[2]*s))
    A,o,t=T['J_Bip_C_UpperChest'];put('C_Neck',slerp(Rc,Rn,.4)*s,t+A@(bn('C_Neck')-o));A,o,t=T['J_Bip_C_Neck'];hs=s*WD['head'];put('C_Head',Rn*hs,t+A@(bn('C_Head')-o));cap=[]
    out=dict(H=H,Rh=Rh,Rc=Rc,Rn=Rn,s=s,hs=hs,nb=nb,Ch=Ch,dy=dy)
    d=unit(V(*q['sword']));gp=V(*q['grip'])+dy;cap+=[(hp+Rh@V(-.07,.03,.0),hp+Rh@V(.07,.03,.0),.135,.135,1),(hp+Rh@V(0,.12,0),wa,.115,.10,1)]
    for n,sg in(('R',1),('L',-1)):
        A,o,t=T['J_Bip_C_UpperChest'];up=V(*q.get('sh'+n,(0,0,0)))*.8;put(n+'_Shoulder',A,t+A@(bn(n+'_Shoulder')-o)+up*.4);sh=t+A@(bn(n+'_UpperArm')-o)+up
        l1,l2=[np.linalg.norm(bn(n+b)-bn(n+a)) for a,b in(('_UpperArm','_LowerArm'),('_LowerArm','_Hand'))];ka=.560/(l1+l2);ha=V(*q['hand'+n])+dy
        two=n=='L' and bool(q.get('two') or np.linalg.norm(ha-(V(*q['grip'])+dy-d*.13))<.04)
        if two:ha=ha+(gp-(V(*q['grip'])+dy))
        el=ik(sh,ha,l1*ka,l2*ka,q['elb'+n]);F=unit(ha-el);h1=el+F*l2*ka;ex=V(sg,0,0);bk=V(0,0,1);pl=unit(el-(sh+h1)/2+V(*q['elb'+n])*.02)
        put(n+'_UpperArm',aff(ex,bk,el-sh,pl,ka,s*1.0),sh);put(n+'_LowerArm',aff(ex,bk,h1-el,pl,ka,s*1.0),el)
        hold=n=='R' or two;sh_=s*1.0
        if hold:
            d=-unit(V(*q.get('dL',q['sword']))) if n=='L' and q.get('rev') else unit(V(*q['sword']));f=F-d*(F@d);f=unit(f) if np.linalg.norm(f)>.15 else unit(np.cross(d,pl));AH=np.stack([f,d,np.cross(f,d)],1)@fr(ex,V(0,0,-1)).T*sh_
        else:AH=aff(ex,bk,F,pl,sh_,sh_)
        put(n+'_Hand',AH,h1)
        pc=h1+AH@(ex*.075+V(0,-.026,0))
        if n=='R':gp=pc
        ang=(75,150,205) if hold else (34,85,115)
        for fi in('Index','Middle','Ring','Little'):
            t0=h1+AH@(bn(f'{n}_{fi}1')-bn(n+'_Hand'));
            for i in(1,2,3):
                a=np.radians(ang[i-1]*(1+.06*('IMRL'.index(fi[0]))))*(-sg);c_,s_=np.cos(a),np.sin(a);R_=np.array([[c_,-s_,0],[s_,c_,0],[0,0,1]]);put(f'{n}_{fi}{i}',AH@R_,t0)
                if i<3:t0=t0+AH@R_@(bn(f'{n}_{fi}{i+1}')-bn(f'{n}_{fi}{i}'))
        hj=hp+Ah@(bn(n+'_UpperLeg')-mid);an=V(*q['foot'+n])+dy;l1,l2=[np.linalg.norm(bn(n+b)-bn(n+a)) for a,b in(('_UpperLeg','_LowerLeg'),('_LowerLeg','_Foot'))];kl=2*B['leg']*1.02/(l1+l2)
        kn=ik(hj,an,l1*kl,l2*kl,q['knee'+n]);sh1=kn+unit(an-kn)*l2*kl;pl=unit(kn-(hj+an)/2+V(*q['knee'+n])*.02);dn=lambda a,b:bn(n+b)-bn(n+a)
        put(n+'_UpperLeg',aff(dn('_UpperLeg','_LowerLeg'),V(0,0,-1),kn-hj,pl,kl,s*WD['th']),hj);put(n+'_LowerLeg',aff(dn('_LowerLeg','_Foot'),V(0,0,-1),sh1-kn,pl,kl,s*WD['sh']),kn)
        to=V(*q['toe'+n]);put(n+'_Foot',aff(dn('_Foot','_ToeBase'),V(0,1,0),to,unit(kn-sh1),s,s),sh1);cap+=[(hj,kn,.095,.062,1),(kn,sh1,.062,.045,1)]
    d=unit(V(*q['sword']));out.update(grip=gp,d=d,flat=V(*q['flat']),cap=cap,T=T,q=q)
    # 服のすそ: 布の揺れの線に合わせて振る
    for n in 'LR':
        l=[V(*x) for x in q['cloth'+n]];w=unit(l[-1]-l[0])
        for k_ in('SkirtSide','SkirtBack'):
            nm=[f'J_Sec_{n}_{k_}{i}' for i in range(3)]
            if nm[0] not in O:continue
            r0=Rh@unit(O[nm[-1]]-O[nm[0]]);ax=np.cross(r0,w);an_=np.arcsin(np.clip(np.linalg.norm(ax),0,1))*.75;from scipy.spatial.transform import Rotation as R
            A,o,t=T['J_Bip_C_Hips'];tt=t+A@(O[nm[0]]-o)
            for i,x in enumerate(nm):
                Q=R.from_rotvec(unit(ax+1e-9)*an_*(i+1)/3).as_matrix()@A;T[x]=(Q,O[x],tt)
                if i<2:tt=tt+Q@(O[nm[i+1]]-O[x])
    ks={G.n[i]['name']:G.n[G.par[i]]['name'] for i in G.par}
    def get(n):
        if n in T:return T[n]
        if n not in ks:T[n]=(np.eye(3)*s,np.zeros(3),np.zeros(3));return T[n]
        A,o,t=get(ks[n]);T[n]=(A,O[n],t+A@(O[n]-o));return T[n]
    for n in O:get(n)
    return out
TEX={}
def recolor(i,kind):
    """水色と紺の服を、黒から深紅、縁は金へ。肌はそのまま"""
    if i in TEX:return TEX[i]
    v=G.j['bufferViews'][G.j['images'][i]['bufferView']];o=v.get('byteOffset',0);a=np.array(Image.open(io.BytesIO(G.b[o:o+v['byteLength']])).convert('RGBA'),float)/255;c=a[...,:3]
    if kind=='hair':
        y=c.mean(-1,keepdims=True);c=BLACK*.9+(HX('30263e')-BLACK*.9)*np.clip((y-.74)/.26,0,1)
    elif kind=='cloth':
        y=c@V(.3,.59,.11);R_,G_,B_=[c[...,k] for k in range(3)];cool=((B_>R_+.03)|(G_>R_+.005)).astype(float)[...,None]   # 肌は赤が一番強いので残る
        g=np.clip((G_-.15)/.45,0,1)[...,None];d=BLACK+(CRIM-BLACK)*np.clip(g*1.25-.05,0,1);d=d+(RUBY-d)*np.clip((y-.60)/.15,0,1)[...,None];gd=(np.clip((y-.62)/.12,0,1)*np.clip((G_-B_)/.05,0,1))[...,None]
        d=d+(GOLD_-d)*gd;d=d+(PALE-d)*(np.clip((y-.95)/.04,0,1)[...,None]*gd);c=c*(1-cool)+d*cool
    elif kind=='eye':c=np.stack([np.clip(c[...,1]*1.05,0,1),c[...,0]*.35,c[...,2]*.35],-1)
    a[...,:3]=c;TEX[i]=a;return a
def tidy(v):
    c=bn('C_Head')+V(0,.09,0);p=v-c;b=np.clip((p[:,2]+.035)/.05,0,1);lo=p[:,1]<0;p[:,1]=np.where(lo,p[:,1]*(1-.62*b),p[:,1]);k=1-(.13+.16*np.clip(-(v[:,1]-c[1])/.12,0,1))*b;p[:,0]*=k;p[:,2]*=np.where(p[:,2]>0,.90*k/.87,1);p[:,1]=np.where(p[:,1]>0,p[:,1]*.93,p[:,1]);return p+c
def body(P):
    """三角形を(位置,法線,模様の座標,模様番号)で返す"""
    T=P['T'];out=[];MP={m['name']:m['textureProperties'].get('_MainTex') for m in G.j['extensions']['VRM']['materialProperties']}
    for i,x in enumerate(G.n):
        if 'mesh' not in x:continue
        J=[G.n[j]['name'] for j in G.j['skins'][x['skin']]['joints']];A=np.array([T[n][0] for n in J]);b=np.array([T[n][2]-T[n][0]@T[n][1] for n in J]);cache={}
        for p in G.j['meshes'][x['mesh']]['primitives']:
            mt=G.j['materials'][p['material']]['name'];t=MP[mt];a=p['attributes']
            if 'HAIR_03' in mt or 'EyeExtra' in mt:continue      # 機械の耳は使わない
            if a['POSITION'] not in cache:
                v=tidy(G.acc(a['POSITION']).astype(float)) if 'HAIR' in mt else G.acc(a['POSITION']).astype(float);n=G.acc(a['NORMAL']).astype(float);j=G.acc(a['JOINTS_0']).astype(int);w=G.acc(a['WEIGHTS_0']).astype(float);w/=w.sum(1,keepdims=True)
                M=np.einsum('vk,vkij->vij',w,A[j]);cache[a['POSITION']]=(np.einsum('vij,vj->vi',M,v)+np.einsum('vk,vki->vi',w,b[j]),np.einsum('vij,vj->vi',np.linalg.inv(M).transpose(0,2,1),n),G.acc(a['TEXCOORD_0']).astype(float))
            v,n,uv=cache[a['POSITION']];ix=G.acc(p['indices'])[:,0].astype(int)
            kind='hair' if 'HAIR' in mt else 'cloth' if 'Body' in mt or 'CLOTH' in mt else 'eye' if 'Iris' in mt else 'raw';recolor(t,kind)
            n=n/(np.linalg.norm(n,axis=1)[:,None]+1e-9);out.append((v[ix],n[ix],uv[ix],t,4 if kind=='hair' else 1 if 'SKIN' in mt else 9 if 'EYE' in mt or 'FACE' in mt else 2))
    return out
def tube(L,r,cf):  # 先の尖った平たい束
    L=np.array(L);n=len(L);v=[];col=[];f=[];K=7
    for i in range(n):
        t=unit(L[min(i+1,n-1)]-L[max(i-1,0)]);a=unit(np.cross(t,V(.3,.2,1)));b_=np.cross(t,a);u=i/(n-1)
        for j in range(K):an=j/K*2*np.pi;v.append(L[i]+(a*np.cos(an)*1.25+b_*np.sin(an)*.7)*r(u));col.append(cf(u))
    for i in range(n-1):
        for j in range(K):p,q=i*K+j,i*K+(j+1)%K;f+=[[p,q,p+K],[q,q+K,p+K]]
    return smooth(v,f,col)
def smooth(v,f,col,flat=False):
    v=np.array(v);f=np.array(f);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);nn=np.zeros_like(v)
    for i in range(3):np.add.at(nn,f[:,i],fn)
    nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;c=np.array(col);return v[f].reshape(-1,3),nn[f].reshape(-1,3),c[f].reshape(-1,3)
def panel(line,side,w0,w1,L,cap,seed,ph,cross_=False,NT=46,NU=25,gem=False):
    """長い垂れ布: 黒から深紅へ変わり、金の縁。先は燕尾に割れる"""
    l=spline([V(*x) for x in line],14);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))];l=np.stack([np.interp(np.linspace(0,min(L,t[-1]),NT),t,l[:,i]) for i in range(3)],1);U=np.linspace(-1,1,NU);g=np.zeros((NT,NU,3))
    for i in range(NT):
        u=i/(NT-1);dn=unit(l[min(i+1,NT-1)]-l[max(i-1,0)]);s=unit(side-dn*(side@dn));nn=np.cross(s,dn);nn=nn if nn[2]>0 else -nn;g[i]=l[i]+U[:,None]*s*(w0+(w1-w0)*u)+nn*(.018*np.sin(U*4+ph+u*4)*(.2+u))[:,None]
    g=push(cap,g.reshape(-1,3),.02).reshape(NT,NU,3);v=g.reshape(-1,3);f=[];C=[];T=np.linspace(0,1,NT);end=.80+.20*np.abs(U+.25*seed)**1.2/(1+.25)**1.2
    for i in range(NT-1):
        for j in range(NU-1):
            a=abs((U[j]+U[j+1])/2);tt=T[i];e=min(end[j],end[j+1])
            if tt>e:continue
            c=INK2*.85+(CRIM-INK2*.85)*np.clip((tt-.25)/.5,0,1);c=c+(RUBY-c)*np.clip((tt-.72)/.25,0,1)*.8
            if a>.86 or e-tt<.035:c=GOLD_
            elif .70<a<.76:c=GOLD_*.9
            if cross_:
                y=tt-.42
                if a<.13 and -.09<y<.17 or a<.46 and -.02<y<.028:c=PALE*.55+GOLD_*.45
            k=len(v)+len(C)*0;q=i*NU+j;f+=[[q,q+1,q+NU],[q+1,q+NU+1,q+NU]];C+=[c,c]
    fn=smooth(v,f,np.zeros((len(v),3)));return fn[0],fn[1],np.repeat(np.array(C),3,0)
def ribbon(line,w,c0,c1,ph,side):
    l=spline([V(*x) for x in line],10);n=len(l);v=[];col=[];f=[]
    for i in range(n):
        u=i/(n-1);dn=unit(l[min(i+1,n-1)]-l[max(i-1,0)]);s=unit(side*np.cos(u*2.6+ph)+V(0,.3,1)*np.sin(u*2.6+ph));s=unit(s-dn*(s@dn));ww=w*(1 if u<.82 else (1-u)/.18+.05);v+=[l[i]-s*ww,l[i],l[i]+s*ww];col+=[c0+(c1-c0)*u]*3
    for i in range(n-1):
        for j in(0,1):q=i*3+j;f+=[[q,q+1,q+3],[q+1,q+4,q+3]]
    return smooth(v,f,col)
def blade(g,d,flat):
    """装飾の大きい大剣: 黒い刀身・白い刃・光る深紅の線・翼の形の金の鍔"""
    s=unit(flat-d*(flat@d));n=np.cross(d,s);o=[]
    def slab(P,th,c,z=0):   # 平面の輪郭(横,縦)を厚みのある板に
        P=np.array(P,float);m=P.mean(0);v=[];f=[];K=len(P)
        for sg in(1,-1):v+=[g+s*a+d*b+n*sg*(th*.35+z) for a,b in P]+[g+s*m[0]+d*m[1]+n*sg*(th+z)]
        for i in range(K):j=(i+1)%K;f+=[[i,j,K],[K+1+j,K+1+i,2*K+1],[i,K+1+i,j],[j,K+1+i,K+1+j]]
        p,q,_=tri(v,f,1);o.append((p,q,np.tile(c,(len(p),1))))
    bl=[(-.075,.20),(-.105,.42),(-.078,.55),(-.086,.98),(-.112,1.07),(0,1.40),(.112,1.07),(.086,.98),(.078,.55),(.105,.42),(.075,.20)]
    for k in(0,1):
        half=[(x if (x<=0)==(k==0) or x==0 else 0,y) for x,y in bl];half=[p for i,p in enumerate(half) if i==0 or p!=half[i-1]]
        slab([p for p in half if p[0]!=0 or p[1]>1.3]+[(0,.20)] if k==0 else [(0,.20)]+[p for p in half if p[0]!=0 or p[1]>1.3],.016,WHITE if k==0 else HX('c9c6e6'))
    slab([(-.046,.22),(-.062,.42),(-.046,.56),(-.050,1.0),(0,1.20),(.050,1.0),(.046,.56),(.062,.42),(.046,.22)],.022,BLACK*1.3)
    slab([(-.011,.26),(-.011,1.02),(0,1.12),(.011,1.02),(.011,.26)],.027,GLOW);slab([(-.040,.44),(0,.475),(.040,.44),(0,.405)],.030,GOLD_);slab([(-.018,.44),(0,.458),(.018,.44),(0,.422)],.034,GLOW)
    for k in(-1,1):slab([(0,.12),(k*.10,.13),(k*.24,.24),(k*.20,.145),(k*.26,.13),(k*.16,.085),(0,.075)][::k],.024,GOLD_)
    slab([(-.05,.08),(-.065,.15),(0,.25),(.065,.15),(.05,.08)],.032,GOLD_);slab([(-.022,.14),(0,.175),(.022,.14),(0,.105)],.038,GLOW)
    o.append(tube([g-d*.24,g-d*.1,g+d*.09],lambda u:.017,lambda u:BLACK));slab([(-.035,-.25),(0,-.215),(.035,-.25),(0,-.33)],.022,GOLD_);return o
def extras(P,ph):
    q=P['q'];s=P['s'];T=P['T'];H,Rh,Rn,dy=P['H'],P['Rh'],P['Rn'],P['dy'];A,o,t=T['J_Bip_C_Head'];hh=lambda x,y,z:t+A@V(x,y,z);out=[]
    out+=[(p,n,c,3) for p,n,c in blade(P['grip'],P['d'],P['flat'])]
    # 高い位置の一つ結び: 細く尖った束。毛先は深紅
    root=hh(0,.185,.075);KP=[root+(V(*x)+dy-(V(*q['hair'][0])+dy))*V(.72,.95,.85)+V(0,-.02,.05) for x in q['hair']];KP=KP[1:];KP.append(KP[-1]+(KP[-1]-KP[-2])*.8);sd=unit(np.cross(KP[-1]-root,V(0,.3,1)))
    hc=lambda u,i=0:(BLACK*.9+HX('2a2038')*(.0,.45,.9)[i%3]+(HX('b48ad0')-BLACK)*(.75*np.exp(-((u-.27-.03*(i%2))/.040)**2)))*(1-np.clip((u-.6)/.35,0,1))+RUBY*np.clip((u-.6)/.35,0,1)
    for i in range(24):
        a=i*2.4;le=[1,.7,.9,.62,.96,.8,.86,.68,1.04,.74,.92,.6,.84,.99,.72][i%15];r_=(.25+.75*(i%5)/4);L=[root+(sd*np.cos(a)*.02)]
        L.append(root+unit(root-hh(0,.05,.0))*.05+sd*np.cos(a)*.02*r_+V(0,0,.02))
        for j,x in enumerate(KP):tt=(j+1)/len(KP);L.append(x+(sd*np.cos(a)*1.1+V(0,.3,.9)*np.sin(a)*.7)*(.034+.105*tt*(1-.40*tt))*r_+sd*.022*np.sin(ph+j*1.6+i)*tt)
        L=spline(L,6);L=L[:max(6,int(len(L)*le))];out.append((*tube(L,lambda u,m=.034 if i%3 else .024:m*np.sin(np.pi*min(1,.22+u*.78))**.8+.0012,lambda u,i=i:hc(u,i)),4))
    p,n,m=mesh([(root-unit(root-t)*.02,root+unit(root-t)*.02,.038,.034,1)],.002);out.append((p,n,np.tile(GOLD_,(len(p),1)),3))
    u_=unit(root-t);b_=root+u_*.0;xa=A@V(1,0,0);xa=unit(xa);za=unit(np.cross(xa,u_))   # 金の髪飾り: 左右に開く翼と短いリボン
    for k in(-1,1):
        for a0,le,w in((.9,.15,.016),(.45,.12,.014),(.05,.085,.012)):dr=unit(xa*k*np.cos(a0)+u_*np.sin(a0)+za*.15);p,n,c=tube([b_+dr*.03,b_+dr*le*.6,b_+dr*le],lambda u,w=w:w*(1-u)**.6+.002,lambda u:GOLD_*(1-u*.0)+(PALE-GOLD_)*u);out.append((p,n,c,3))
    h=lambda x,y,z:H+Rh@V(x,y-.05,z);cl={k:[V(*x)+dy for x in q['cloth'+k]] for k in 'LR'};mid=[(a+b)/2 for a,b in zip(cl['L'],cl['R'])];X=Rh@V(1,0,0);ex=lambda l,k:l+[l[-1]+(l[-1]-l[-2])*k]
    tl=lambda x,k,m:ex([h(x*.6,.10,.115),h(x,.0,.155)]+[a*(1-m)+b*m+Rh@V(x*.35,0,.03) for a,b in zip(cl[k],mid)],2.2)
    out.append((*panel(tl(.0,'L',1.),X,.125,.150,.96,P['cap'],0.,ph,True),2))
    out.append((*panel(tl(-.12,'L',.45),X,.050,.080,1.02,P['cap'],.9,ph+1),2));out.append((*panel(tl(.13,'R',.1),X,.050,.075,.74,P['cap'],-.9,ph+2),2))
    k0=[h(.05,.10,.14)]+[a+Rh@V(.10,.05,.10)+V(.05*i,.035*i,.05*i) for i,a in enumerate(ex(cl['R'],1.6))];out.append((*ribbon(k0,.017,RUBY,GLOW,ph,X),2))
    k1=[h(-.05,.10,.14)]+[a+Rh@V(-.02,.03,.12)+V(-.015*i,.0,.05*i) for i,a in enumerate(ex(cl['L'],1.2))];out.append((*ribbon(k1,.014,RUBY,CRIM,ph+2,X),2))
    k2=[root]+[x+V(.05,.05,.05)+sd*(.05+.05*i) for i,x in enumerate(KP[:-1])];out.append((*ribbon(k2,.012,RUBY,GLOW,ph+1,X),2))
    p,n,m=mesh([(h(-.045,.10,.150),h(.045,.10,.150),.022,.022,1)],.002);out.append((p,n,np.tile(GOLD_,(len(p),1)),3));return out
def export(q,ph,f,trail=None):
    P=pose(q);bd=body(P);ex=extras(P,ph)
    if trail:
        g=[(V(a[0],a[1]+B['lift'],a[2])+P['dy'],unit(V(*b))) for a,b in trail][::-1];g[0]=(P['grip'],P['d']);n=len(g);v=[];ff=[];c=[]
        for i,(a,b) in enumerate(g):u=i/(n-1);a=a-b*q.get('slide',0);v+=[a+b*(TRAIL[0]-TRAIL[1]*u**1.2),a+b*TRAIL[2]];c+=[(WHITE*max(0,1-u*2.2)+HX(TRAIL[3])*min(1,u*2.2))]*2
        for i in range(n-1):ff+=[[2*i,2*i+1,2*i+3],[2*i,2*i+3,2*i+2]]
        ex.append((*smooth(v,ff,c),8))
    grp=[];buf=[]
    for v,n,uv,t,i in bd:grp.append(dict(n=len(v),tex=t,id=i));buf.append(np.concatenate([v.ravel(),n.ravel(),np.c_[uv,np.zeros(len(uv))].ravel()]))
    for v,n,c,i in ex:grp.append(dict(n=len(v),tex=-1,id=i));buf.append(np.concatenate([v.ravel(),n.ravel(),c.ravel()]))
    np.concatenate(buf).astype('f4').tofile(f+'.vbin');json.dump(grp,open(f+'.vjson','w'))
JS=r'''const {chromium}=require('playwright'),fs=require('fs');const[,,THREEJS,DIR]=process.argv;(async()=>{const J=JSON.parse(fs.readFileSync(DIR+'/jobs.json')),b=await chromium.launch();await Promise.all([0,1,2].map(async w=>{const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()=='error')console.log(m.text().slice(0,400))});
await p.route('http://x/**',r=>{const f=r.request().url().slice(9);f?r.fulfill({body:fs.readFileSync(DIR+'/'+f),contentType:f.endsWith('png')?'image/png':'application/octet-stream'}):r.fulfill({body:'<body>',contentType:'text/html'})});await p.goto('http://x/');await p.addScriptTag({path:THREEJS});
await p.evaluate(()=>{window.R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setClearColor(0);window.C=new THREE.PerspectiveCamera(50,780/1688,1,12);C.position.set(1.05,2.05,4.7);C.lookAt(.15,1.25,-.6);C.updateMatrixWorld();const q=new THREE.Vector3(0,0,1).project(C),F=[(q.x+1)/2*780,(1-q.y)/2*1688];C.setViewOffset(780,1688,F[0]-656,F[1]-1330,1280,1536);window.tx={};
window.go=async(n,sz,cm)=>{if(cm){C.clearViewOffset();C.near=.05;C.aspect=sz[0][1]/sz[0][2];C.fov=cm.f;C.updateProjectionMatrix();C.position.set(...cm.p);C.lookAt(...cm.l);C.rotateZ(cm.r);C.updateMatrixWorld()}const g=await(await fetch('/'+n+'.vjson')).json(),a=await(await fetch('/'+n+'.vbin')).arrayBuffer(),S=new THREE.Scene(),ms=[];let o=0;for(const k of g){const G=new THREE.BufferGeometry();['position','normal','uv3'].forEach((s,i)=>G.setAttribute(s,new THREE.BufferAttribute(new Float32Array(a,o+i*k.n*12,k.n*3),3)));o+=k.n*36;
if(k.tex>=0&&!tx[k.tex]){const t=tx[k.tex]=await new THREE.TextureLoader().loadAsync('/tex'+k.tex+'.png');t.flipY=false;t.anisotropy=8;t.wrapS=t.wrapT=THREE.RepeatWrapping}
const M=new THREE.ShaderMaterial({side:2,uniforms:{D:{value:0},id:{value:k.id},T:{value:tx[k.tex]||null},u:{value:k.tex>=0?1:0}},vertexShader:`attribute vec3 uv3;varying vec3 N,P,c;varying float z;void main(){c=uv3;N=normal;vec4 w=modelMatrix*vec4(position,1.);P=w.xyz;vec4 v=viewMatrix*w;z=-v.z;gl_Position=projectionMatrix*v;}`,
fragmentShader:`uniform float D,id,u;uniform sampler2D T;varying vec3 N,P,c;varying float z;void main(){vec4 a=u>.5?texture2D(T,c.xy):vec4(c,1.);if(a.a<.5)discard;if(D<.5){gl_FragColor=vec4(a.rgb,1.);return;}if(D>1.5){float d=clamp((z-1.)/8.,0.,1.)*255.;gl_FragColor=vec4(floor(d)/255.,fract(d),0.,1.);return;}
vec3 V=normalize(cameraPosition-P),n=normalize(N);if(dot(n,V)<0.)n=-n;vec3 L=normalize(vec3(-.55,.72,.62)),H=normalize(L+V);float l=dot(n,L)*.5+.5,sp=pow(max(dot(n,H),0.),id==3.?18.:40.),r=pow(1.-max(dot(n,V),0.),2.4)*smoothstep(.0,.5,dot(n,normalize(vec3(.85,.35,-.35))));gl_FragColor=vec4(id*20./255.,clamp(l,0.,1.),clamp(r*1.6,0.,.49)+(sp>.45?.5:0.),1.);}`});const m=new THREE.Mesh(G,M);m.frustumCulled=false;m.position.z=1;S.add(m);ms.push(M)}
const r=[];for(const[t,W,H]of sz){R.setSize(W,H);for(const d of[0,1,2]){ms.forEach(m=>m.uniforms.D.value=d);R.render(S,C);r.push([t+d,R.domElement.toDataURL()])}}S.children.forEach(m=>{m.geometry.dispose();m.material.dispose()});return r}});
for(let i=w;i<J.length;i+=3){const o=await p.evaluate(a=>go(...a),J[i]),n=J[i][0];o.forEach(([t,u])=>fs.writeFileSync(`${DIR}/${n}_${t}.png`,Buffer.from(u.split(',')[1],'base64')));fs.unlinkSync(DIR+'/'+n+'.vbin')}}));await b.close()})()'''
if os.environ.get('FRONT'):     # 武器選び用に前から写す(カメラと光を前へ回す)。足の位置と大きさは背面と同じ。値は真正面からの角度(度)
    th=np.radians(float(os.environ['FRONT']));turn=lambda x,y,z:f'{x*np.cos(th)-z*np.sin(th):.3f},{y},{x*np.sin(th)+z*np.cos(th):.3f}';p_=turn(0,1.45,-3.95).split(',')
    for a_,b_ in(('C.position.set(1.05,2.05,4.7);C.lookAt(.15,1.25,-.6)',f'C.position.set({p_[0]},1.45,{float(p_[2])+1:.3f});C.lookAt(0,1.25,1)'),('vec3(-.55,.72,.62)',f"vec3({turn(-.40,.60,-.80)})"),('vec3(.85,.35,-.35)',f"vec3({turn(.85,.35,.35)})")):assert JS.count(a_)==1,a_;JS=JS.replace(a_,b_)
def post(f,t):
    """影は2段、影色は赤紫寄り。ドットは材質ごとの平均色でぼかさずに作る"""
    A,L,Z=[np.array(Image.open(f'{f}_{t}{i}.png').convert('RGB')).astype(float) for i in range(3)];h,w=A.shape[0]//4,A.shape[1]//4;bk=lambda x:x.reshape(h,4,w,4,-1).transpose(0,2,1,3,4).reshape(h,w,16,-1)
    ID=np.round(L[...,0]/20).astype(int);l=L[...,1]/255;sp=L[...,2]>=127;r=np.where(sp,0,L[...,2]/255);c=A/255;sh=l<np.choose(np.clip(ID,0,9),[0,.50,.55,.45,.52,0,0,0,0,.25]);dk=(l<.27)&(ID<6)
    sk=(ID==1)&(c[...,0]>.6)&(c[...,1]>.45);t1=np.where(sk[...,None],[.90,.66,.72],[.60,.46,.66]);t2=np.where(sk[...,None],[.74,.48,.60],[.42,.30,.52]);k=np.where(dk[...,None],t2,np.where(sh[...,None],t1,1.));iv=((ID==2)&(c.min(-1)>.62)&IVORY)[...,None];k=np.where(iv&dk[...,None],[.60,.50,.62],np.where(iv&sh[...,None],[.84,.76,.80],k));k=np.where((ID==8)[...,None],1.,np.where((ID==3)[...,None],k*.55+.45,k));
    for i,(_,a,b) in TONE.items():
        m=ID==i;k=np.where(m[...,None],np.where(dk[...,None],b,np.where(sh[...,None],a,1.)),k)
    c=c*k
    glow=(np.abs(A/255-GLOW).sum(-1)<.12)&(ID==3);c=np.where(glow[...,None],GLOW,c);c=np.where((sp&(ID==3)&~glow)[...,None],c*.45+.55,c);c=np.where((sp&(ID==4))[...,None],c*.6+HX(HAIRHI)*.4,c);R_=np.tile(RIM,(10,1)).astype(float)
    for i,(a,_,_) in TONE.items():R_[i]=a
    c=c+(r>.30)[...,None]*R_[np.clip(ID,0,9)]*(ID!=8)[...,None]
    I=bk(ID)[...,0];cnt=np.stack([(I==i).sum(-1) for i in range(10)],-1).astype(float);on=cnt[...,1:].sum(-1)>=7;cnt[...,0]=0;cnt[...,3]*=1.4;K=cnt.argmax(-1);m=(I==K[...,None])[...,None];C=(bk(c)*m).sum(2)/np.maximum(m.sum(2),1)
    # 材質内で一番近い実際の色を拾い、線をくっきり残す
    df=np.abs(bk(c)-C[:,:,None]).sum(-1)+(~m[...,0])*9;C=np.take_along_axis(bk(c),df.argmin(-1)[...,None,None],2)[:,:,0]*.7+C*.3
    z=bk(Z[...,0]+Z[...,1]/255)[...,0];z=np.where(on,(z*m[...,0]).sum(-1)/np.maximum(m[...,0].sum(-1),1),99);dz=np.zeros((h,w))
    for s in((0,1),(0,-1),(1,0),(-1,0)):dz=np.maximum(dz,np.where(on,z-np.roll(z,s,(0,1)),0))
    C=np.where(((dz>1.3)&(K!=8))[...,None],C*[.55,.42,.60],C);from scipy.ndimage import binary_dilation;C=(np.clip(C,0,1)*255).astype(np.uint8);al=np.where(on,255,0).astype(np.uint8)
    tail=(K==8)&(C[...,1]<100)&((np.arange(h)[:,None]+np.arange(w))%2==0);al[tail]=0   # 剣の跡の尾は市松で抜く
    out=binary_dilation(on&(K!=8))&~on;C[out]=(14,9,30);al[out]=255
    for i in range(3):os.remove(f'{f}_{t}{i}.png')
    return np.dstack([C,al])
def ex1(a):export(*a)
def ps1(a):return post(*a)
def atlas(F,f):
    """全コマ共通の色数にそろえて、ちらつきを防ぐ"""
    from bake import save;from scipy.spatial import cKDTree;px=np.concatenate([x[x[...,3]>0][:,:3][::7] for x in F]);px=px[:len(px)//512*512].reshape(-1,512,3);pal=np.array(Image.fromarray(px).quantize(150,method=Image.Quantize.MEDIANCUT,dither=0).getpalette()[:450]).reshape(-1,3);pal=np.vstack([pal,[[14,9,30]]]);T=cKDTree(pal);h,w=F[0].shape[:2];o=np.zeros((h*((len(F)+7)//8),w*8,4),np.uint8)
    for i,x in enumerate(F):y=x.copy();m=x[...,3]>0;y[m,:3]=pal[T.query(x[m][:,:3])[1]];o[i//8*h:i//8*h+h,i%8*w:i%8*w+w]=y
    save(o,f)
def main():
    from multiprocessing import Pool
    T3,D,*N=[a for a in sys.argv[1:] if a[:2]!='--'];CN='--cine' in sys.argv;os.makedirs(D,exist_ok=True);an=importlib.import_module(os.environ.get('MOTION','anim6'))
    FR=[(f'cine_{i:02d}',*c[:3]) for i,c in enumerate(an.CINE)] if CN else [(f'{f[0]}_{f[1]:02d}',*f[2:]) for f in an.FR]
    ix=[i for i,f in enumerate(FR) if not N or f[0] in N];FR=[FR[i] for i in ix]
    body(pose(FR[0][1]))
    for i,a in TEX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{i}.png')
    json.dump([[f[0],[['x',1080,1688]] if CN else [['f',1280,1536],['c',800,960]],an.CINE[i][3] if CN else None] for i,f in zip(ix,FR)],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(JS)
    with Pool(4) as P:
        P.map(ex1,[(q,ph,f'{D}/{n}',t) for n,q,ph,t in FR],chunksize=2);subprocess.run(['node',D+'/r.js',T3,D],check=True)
        for t in('x' if CN else 'fc'):atlas(P.map(ps1,[(f'{D}/{f[0]}',t) for f in FR]),f'{D}/atlas_{t}.png')
    if CN:
        for c in an.CINE:P=pose(c[0]);c[3]['g']=[round(float(x),3) for x in P['grip']+P['d']*(.10+c[0].get('out',0)*.5)+V(0,0,1)]   # 鍔元(光を置く所)
        json.dump({'cam':[c[3] for c in an.CINE],'dur':[c[4] for c in an.CINE],'hit':an.CINE_HIT,'short':an.CINE_SHORT,'join':an.CINE_JOIN,'step':an.CINE_STEP,'x':getattr(an,'CINE_X',None)},open(D+'/cine.json','w'))
    else:
        j={}
        for i,f in enumerate(FR):j.setdefault(f[0].rsplit('_',1)[0],[]).append(i)
        json.dump(j,open(D+'/anim.json','w'));json.dump(an.DUR,open(D+'/dur.json','w'))
    print(len(FR),[os.path.getsize(f'{D}/atlas_{t}.png')//1024 for t in('x' if CN else 'fc')],'KB')
if __name__=='__main__':main()
