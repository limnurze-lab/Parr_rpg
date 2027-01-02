"""アセットの動きを、そのまま主人公の骨格へ移す。剣の向きと刃の面は手の動きのまま(曲げない)。
KK=KayKit Adventurers (CC0, Kay Lousberg) の場所 / UAL2=Universal Animation Library 2 (CC0, Quaternius) の場所"""
import os,copy,numpy as np
from build import V,rot,unit
from poses import BODY as B
from mocap import Glb,euler
import anim2 as A2
I=A2.I;SOFT=A2.SOFT
nr=lambda M:M[:3,:3]/np.linalg.norm(M[:3,:3],axis=0)
class Src:
    def __init__(s,mot,body,bones,rest=None,stance=.8,sword=None):
        s.m,s.b,s.n,s.st,s.sw=mot,body,bones,stance,sword;s.W0=body.world(body.tracks(rest),0) if rest else body.world();p=lambda k:s.W0[bones[k]][:3,3];l=lambda a,b:np.linalg.norm(p(a)-p(b))
        s.s=2*B['leg']/(l('thR','caR')+l('caR','ftR'));s.k=.555/(l('uaR','laR')+l('laR','haR'));s.h0=p('hip')[1];s.f0=p('ftR')[1];s.c={}
    def world(s,n,t):
        if n not in s.c:s.c[n]=s.m.tracks(n)
        return s.b.world(s.c[n],t,None if s.m is s.b else s.m)
    def pose(s,n,t,x=.06,z=-.04,both=0.,reach=1.,yaw=0.,rise=0.,lift=0.,fix=False):
        """yaw=体ごと向きを変える rise=腰から上を剣ごと起こす(度) lift=高さ fix=横への移動を消す both=左手を柄に添える度合い"""
        W=s.world(n,t)
        if yaw:Y=np.eye(4);Y[:3,:3]=rot(yaw,0,0);W={k:Y@m for k,m in W.items()}
        p=lambda k:W[s.n[k]][:3,3];d=lambda k:nr(W[s.n[k]])@nr(s.W0[s.n[k]]).T;q=copy.deepcopy(I);q['waist']=(0,0,0)
        H=np.array([p('hip')[0]*s.s*s.st+x,1.09+(p('hip')[1]-s.h0)*s.s,p('hip')[2]*s.s*s.st+z]);q['hip']=tuple(H-[0,B['lift'],0])
        for c,k in(('hipR','hip'),('chestR','ch'),('headR','hd')):q[c]=tuple(euler(d(k)))
        Rc=rot(*q['chestR']);ch=unit(p('nk')-p('hip'))*.37;q['chest']=tuple(ch)
        for n_,sg in(('L',-1),('R',1)):
            sh=H+ch+Rc@V(sg*B['shoulder'],.115,0);a=[p(c+n_) for c in('ua','la','ha')];L1=np.linalg.norm(a[1]-a[0])+np.linalg.norm(a[2]-a[1]);h=sh+(a[2]-a[0])/L1*.555*reach;q['hand'+n_]=tuple(h-[0,B['lift'],0]);q['elb'+n_]=tuple(unit(a[1]-(a[0]+a[2])/2+1e-6))
            f=p('ft'+n_);q['foot'+n_]=(f[0]*s.s*s.st+x,max(.08,.08+(f[1]-s.f0)*s.s),f[2]*s.s*s.st+z);q['knee'+n_]=tuple(unit(p('ca'+n_)-(p('th'+n_)+f)/2+1e-6));q['toe'+n_]=tuple(unit(p('to'+n_)-f))
        dr,fl=s.sw(W);q['sword']=tuple(dr);q['flat']=tuple(fl);g=V(*q['handR']);q['grip']=tuple(g)
        if both:q['handL']=tuple(V(*q['handL'])*(1-both)+(g-dr*.13)*both)
        if rise:
            Fw=unit(Rc@V(0,0,-1)*[1,0,1]);ax=np.cross(V(0,1,0),Fw)*-1;a=np.radians(rise);c_,s_=np.cos(a),np.sin(a);Rz=lambda v:v*c_+np.cross(ax,v)*s_+ax*(ax@v)*(1-c_);H0=V(*q['hip'])
            for c in('handR','handL','grip'):q[c]=tuple(H0+Rz(V(*q[c])-H0))
            for c in('chest','sword','flat','elbR','elbL'):q[c]=tuple(Rz(V(*q[c])))
            M_=lambda R_:np.stack([Rz(R_[:,i]) for i in range(3)],1)
            for c in('hipR','chestR','headR'):q[c]=tuple(euler(M_(rot(*q[c]))))
        if fix:
            dx=(q['footR'][0]+q['footL'][0])/2-x;m=lambda p:(p[0]-dx,*p[1:])
            for c in('hip','handR','handL','grip','footR','footL'):q[c]=m(q[c])
        if lift:
            for c in('hip','handR','handL','grip','footR','footL'):q[c]=(q[c][0],q[c][1]+lift,q[c][2])
        t_=V(*q['hip'])+V(*q['chest'])-V(*I['hip'])-V(*I['chest']);e=V(*q['hip'])-V(*I['hip']);q['hair']=[tuple(V(*a)+t_) for a in I['hair']]
        for c in('clothL','clothR'):q[c]=[tuple(V(*a)+e*[1,.6,1]+V(0,.03*j,.015*j)) for j,a in enumerate(I[c])]
        return q
    def dur(s,n):return float(s.m.dur(n))
def kaykit(d):
    g=Glb(d+'/Barbarian.glb');n=dict(hip='hips',ch='chest',nk='head',hd='head');[n.update({a+u:b+v}) for a,b in(('th','upperleg'),('ca','lowerleg'),('ft','foot'),('to','toes'),('ua','upperarm'),('la','lowerarm'),('ha','wrist')) for u,v in(('L','.l'),('R','.r'))]
    return Src(g,g,n,'T-Pose',.62,lambda W:(nr(W['handslot.r'])[:,1],nr(W['handslot.r'])[:,2]))
def ual2(d):
    n=dict(hip='pelvis',ch='spine_03',nk='neck_01',hd='Head');[n.update({a+u:b+v}) for a,b in(('th','thigh'),('ca','calf'),('ft','foot'),('to','ball'),('ua','upperarm'),('la','lowerarm'),('ha','hand')) for u,v in(('L','_l'),('R','_r'))]
    return Src(Glb(d+'/Unreal-Godot/UAL2_Standard.glb'),Glb(d+'/Female Mannequin/Unreal-Godot/Mannequin_F.glb'),n,None,.75,lambda W:(nr(W['hand_r'])[:,2],nr(W['hand_r'])[:,1]))

def seg(src,n,a,b,t0,t1,step=1/50,**k):
    """クリップの a〜b 秒を、t0〜t1 秒に流す。kの値は(始,終)で変化させられる"""
    m=max(2,int((t1-t0)/step)+1);o=[]
    for u in np.linspace(0,1,m):o.append((t0+(t1-t0)*u,src.pose(n,a+(b-a)*u,**{c:(v[0]+(v[1]-v[0])*u if isinstance(v,tuple) else v) for c,v in k.items()})))
    return o
def upper(q,u):
    """q の下半身と胴の傾きに、u の腕と剣を付ける"""
    q=copy.deepcopy(q);Ru,Rq=rot(*u['chestR']),rot(*q['chestR']);T=Rq@Ru.T;cu=V(*u['hip'])+V(*u['chest']);cq=V(*q['hip'])+V(*q['chest'])
    for c in('handR','handL','grip'):q[c]=tuple(cq+T@(V(*u[c])-cu))
    for c in('elbR','elbL','sword','flat'):q[c]=tuple(T@V(*u[c]))
    return q

class Fbx:     # FBXの動きを Src の入れ物に合わせる。元は z が上・前が -y → y が上・前が -z
    C=np.array([[-1.,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]])
    def __init__(s,d,ref):s.d=d;s.c={};s.ref=ref
    def scene(s,n):
        import glob;from cgfbx import Scene
        if n not in s.c:s.c[n]=Scene(next(f for f in glob.glob(glob.escape(s.d)+'/**/*.fbx',recursive=True) if os.path.basename(f)==f'HumanF@{n}.fbx'))
        return s.c[n]
    def tracks(s,n):return n
    def dur(s,n):return s.scene(n).end
    def world(s,n=None,t=None,_=None):return {k:s.C@m for k,m in s.scene(n or s.ref).world(None if n is None else t).items()}
def fem(d):
    """Human Melee Animations FREE (Kevin Iglesias)。女性用の片手剣・盾の動き"""
    n=dict(hip='B-hips',ch='B-chest',nk='B-neck',hd='B-head');[n.update({a+u:f'B-{b}.{u}'}) for a,b in(('th','thigh'),('ca','shin'),('ft','foot'),('to','toe'),('ua','upperArm'),('la','forearm'),('ha','hand')) for u in 'LR']
    g=Fbx(d,'Attack1H01_R');return Src(g,g,n,None,.8,lambda W:(nr(W['B-handProp.R'])[:,1],nr(W['B-handProp.R'])[:,0]))
class Cg:     # 購入素材(UE式の骨のFBX)。元は前が +z・cm → 前が -z。中身の数値はリポジトリに入れない
    C=np.diag([-1.,1,-1,1])
    def __init__(s,d):
        import glob;from cgfbx import Scene,Model
        s.d=d;s.c={};s.S=Scene;s.g=glob;s.B=Model(glob.glob(d+'/**/CombatGirl_GreatSword.fbx',recursive=True)[0]).bind
    def scene(s,n):
        if n not in s.c:s.c[n]=s.S(s.g.glob(s.d+f'/**/GS_{n}.fbx',recursive=True)[0])
        return s.c[n]
    def tracks(s,n):return n
    def dur(s,n):return s.scene(n).end
    def world(s,n=None,t=None,_=None):
        W=s.B if n is None else dict(s.scene(n).world(t))
        if n is not None:     # 前へ進む分は消して、その場の動きにする
            o=W['pelvis'][:3,3]*[1,0,1];T=np.eye(4);T[:3,3]=-o;W={k:T@m for k,m in W.items()}
        return {k:s.C@m for k,m in W.items()}
def cgirl(d):
    n=dict(hip='pelvis',ch='spine_03',nk='neck_01',hd='head');[n.update({a+u:b+v}) for a,b in(('th','thigh'),('ca','calf'),('ft','foot'),('to','ball'),('ua','upperarm'),('la','lowerarm'),('ha','hand')) for u,v in(('L','_l'),('R','_r'))]
    g=Cg(d);return Src(g,g,n,None,.8,lambda W:(nr(W['add_weapon_r'])[:,2],nr(W['add_weapon_r'])[:,1]))
