"""動きが付いた素材を、騎士(UE式の骨)の体へそのまま移す。姿勢は作らず、時刻ごとの骨の向き・腰の位置・武器の向きを書き出すだけ
素材は 'G:'=購入した大剣の動き(CG) 'U:'=Universal Animation Library 2(UAL2、CC0) 'K:'=KayKit(KK、CC0) 'M:'=Meshyで体に付けた動き(MM=そのGLB) 'N:'=騎士の素材に元から付いている動き(KN=Knight.glb)。 at('U:Sword_Regular_A', 秒)
mix('動き|秒', '動き|秒', 割合) は、別の動きへ移る間だけのなめらかなつなぎ"""
import os,glob,json,struct,numpy as np
from scipy.spatial.transform import Rotation as Ro
from mocap import Glb,qm
u_=lambda v:v/(np.linalg.norm(v)+1e-9);nr=lambda m:m[:3,:3]/np.linalg.norm(m[:3,:3],axis=0);F=np.diag([-1,1,-1,1.])
CH=dict(clavicle='upperarm',upperarm='lowerarm',lowerarm='hand',thigh='calf',calf='foot',foot='ball')
BN=['pelvis','spine_01','spine_02','spine_03','neck_01','head']+[f'{b}_{s}' for s in 'lr' for b in('clavicle','upperarm','lowerarm','hand','thigh','calf','foot','ball')]
KK_=dict(pelvis='hips',spine_01='spine',spine_02='spine',spine_03='chest',neck_01='chest',head='head');KK_.update({f'{a}_{s}':f'{b}.{s}' for s in 'lr' for a,b in(('upperarm','upperarm'),('lowerarm','lowerarm'),('hand','wrist'),('thigh','upperleg'),('calf','lowerleg'),('foot','foot'),('ball','toes'))})
def MXM(t):
    d={b:t+x for b,x in dict(pelvis='Hips',spine_01='Spine',spine_02='Spine1',spine_03='Spine2',neck_01='Neck',head='Head').items()};d.update({f'{b}_{e}':t+A+x for e,A in(('l','Left'),('r','Right')) for b,x in(('clavicle','Shoulder'),('upperarm','Arm'),('lowerarm','ForeArm'),('hand','Hand'),('thigh','UpLeg'),('calf','Leg'),('foot','Foot'),('ball','ToeBase'))});return d
class S_:     # 素材1つ: bind=基本の姿勢 world(動き,秒) nm=騎士の骨→素材の骨 wp=武器の向き(刃,刃の面)を取る骨
    def __init__(s,k):
        s.k=k;s.c={}
        if k=='G':
            from cgfbx import Scene,Model;s.S=Scene;d=os.environ['CG'];s.pat=d+'/**/GS_{}.fbx';s.bind=Model(glob.glob(d+'/**/CombatGirl_GreatSword.fbx',recursive=True)[0]).bind;s.nm={b:b for b in BN};s.wp={'r':('add_weapon_r',2,1)}
        elif k=='U':
            d=os.environ['UAL2'];s.m=Glb(d+'/Unreal-Godot/UAL2_Standard.glb');s.b=Glb(d+'/Female Mannequin/Unreal-Godot/Mannequin_F.glb');s.bind=s.raw(s.b.world());s.nm={b:'Head' if b=='head' else b for b in BN};s.wp={'r':('hand_r',2,1)}
        elif k=='X':     # Mixamo の動き(FBX)。MX=そのフォルダ。X:za なら MX/za.fbx
            from cgfbx import Scene,Model;s.S=Scene;s.pat=os.environ['MX']+'/{}.fbx';s.bind=Model(sorted(glob.glob(os.environ['MX']+'/*.fbx'))[0]).bind;t=next(n for n in s.bind if n.endswith('Hips'))[:-4]
            s.nm=MXM(t);s.wp={}
        elif k in'MY':     # Meshyで体に付けた動き(mixamorigの骨)。MM=そのGLB。Y: は別の体に付けた動きも一緒に使う時(MY=そのGLB)
            s.m=s.b=Glb(os.environ['M'+('M' if k=='M' else 'Y')]);sk=s.b.j['skins'][0];I=np.linalg.inv(s.b.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1));s.bind={s.b.n[j]['name']:I[i] for i,j in enumerate(sk['joints'])};t=next(n for n in s.bind if n.endswith('Hips'))[:-4]
            s.nm={b:t+x for b,x in dict(pelvis='Hips',spine_01='Spine',spine_02='Spine1',spine_03='Spine2',neck_01='Neck',head='Head').items()};s.nm.update({f'{b}_{e}':t+A+x for e,A in(('l','Left'),('r','Right')) for b,x in(('clavicle','Shoulder'),('upperarm','Arm'),('lowerarm','ForeArm'),('hand','Hand'),('thigh','UpLeg'),('calf','Leg'),('foot','Foot'),('ball','ToeBase'))});s.wp={}
        elif k=='N':s.m=s.b=Glb(os.environ['KN']);sk=s.b.j['skins'][0];I=np.linalg.inv(s.b.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1));s.bind={s.b.n[j]['name']:I[i] for i,j in enumerate(sk['joints'])};s.nm={b:b for b in BN};s.wp={}
        else:s.m=s.b=Glb(os.environ['KK']+'/Barbarian.glb');s.bind=s.raw(s.b.world(s.b.tracks('T-Pose'),0));s.nm=KK_;s.wp={'r':('handslot.r',1,2),'l':('handslot.l',1,2)}
    def raw(s,W):return {k:F@m for k,m in W.items()}
    def world(s,n,t):
        if n not in s.c:s.c[n]=s.S(glob.glob(s.pat.format(n),recursive=True)[0]) if s.k in'GX' else s.m.tracks(n)
        return s.c[n].world(t) if s.k in'GX' else s.raw(s.b.world(s.c[n],t,None if s.k in'KNMY' else s.m))
class Knight:
    def __init__(s,glb):
        g=Glb(glb);sk=g.j['skins'][0];B=np.linalg.inv(g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1));s.P={g.n[j]['name']:B[i] for i,j in enumerate(sk['joints'])};s.s={}
    def src(s,k):
        if k in s.s:return s.s[k]
        o=s.s[k]=S_(k);p=lambda b:s.P[b][:3,3];q=lambda b:o.bind[o.nm[b]][:3,3];leg=lambda f:sum(np.linalg.norm(f(a)-f(b)) for a,b in(('thigh_l','calf_l'),('calf_l','foot_l')));o.K=leg(p)/leg(q);o.A={}
        for b in BN:
            if b not in o.nm or o.nm[b] not in o.bind:continue
            A=np.eye(3);c=b[:-2];e=b[-2:]
            if c in CH and CH[c]+e in o.nm:A=Ro.align_vectors([u_(q(CH[c]+e)-q(b))],[u_(p(CH[c]+e)-p(b))])[0].as_matrix()
            o.A[b]=A
        for e in('_l','_r'):o.A['hand'+e]=o.A['lowerarm'+e];o.A['ball'+e]=o.A['foot'+e]
        return o
    def hold(s):     # 手に対する剣の向き(素材U と同じ握り方)。武器の向きを持たない動きに使う
        if not hasattr(s,'h'):l,s.lf=s.lf,False;a=s.at('U:Sword_Regular_A',0);s.lf=l;R=Ro.from_quat(a['R']['hand_r']).as_matrix();s.h=[R.T@np.array(a['dr']),R.T@np.array(a['fr'])]
        return s.h
    def key(s,k):     # 'U:動き|秒' か 'U:動き|秒>G:動き|秒>割合'
        q=k.split('>');p=[s.at(a.split('|')[0],float(a.split('|')[1])) for a in q[:2]]
        if len(q)<3:return p[0]
        from scipy.spatial.transform import Slerp
        a,b=p;u=float(q[2]);L=lambda x,y:[round(float(i),4) for i in np.array(x)*(1-u)+np.array(y)*u];U=lambda x,y:np.round(Slerp([0,1],Ro.from_matrix([np.eye(3),Ro.align_vectors([y],[x])[0].as_matrix()]))(u).apply(x),4).tolist();h=lambda p:Ro.from_quat(p['R']['hand_r'])
        R={k:np.round(Slerp([0,1],Ro.from_quat([a['R'][k],b['R'][k]]))(u).as_quat(),5).tolist() for k in a['R']};H=Ro.from_quat(R['hand_r']).as_matrix();o={'R':R,'hip':L(a['hip'],b['hip']),'o':L(a['o'],b['o'])}     # 剣は手に対する向きを混ぜる(手と剣が離れない)
        for c in('dr','fr'):x,y=(h(p).inv().apply(p[c]) for p in(a,b));o[c]=np.round(H@np.array(U(x,y)),4).tolist()
        if 'dl' in a and 'dl' in b:
            g=lambda p:Ro.from_quat(p['R']['hand_l']);J=Ro.from_quat(R['hand_l']).as_matrix()
            for c in('dl','fl'):x,y=(g(p).inv().apply(p[c]) for p in(a,b));o[c]=np.round(J@np.array(U(x,y)),4).tolist()
        return o
    full=False     # True=鎖骨の無い素材に、胸に付いたままの鎖骨を補う(別の素材とつなぐ時に要る)
    lf=False     # True=左手の武器の向きを持たない動きにも、右手と鏡の握りを補う
    def at(s,n,t):
        o=s.src(n[0]);W=o.world(n[2:],t);R={}
        for b,A in o.A.items():R[b]=[round(float(x),5) for x in Ro.from_matrix(nr(W[o.nm[b]])@nr(o.bind[o.nm[b]]).T@A@nr(s.P[b])).as_quat()]
        if s.full:
            for b in('clavicle_l','clavicle_r'):
                if b not in R:R[b]=(Ro.from_quat(R['spine_03'])*Ro.from_matrix(nr(s.P['spine_03']).T@nr(s.P[b]))).as_quat().round(5).tolist()
        h=W[o.nm['pelvis']][:3,3];r=dict(R=R,hip=(np.array([h[0],h[1],h[2]])*o.K+[0,s.P['pelvis'][1,3]-o.bind[o.nm['pelvis']][1,3]*o.K,0]).round(4).tolist())
        for e,(b,i,j) in o.wp.items():r['d'+e]=nr(W[b])[:,i].round(4).tolist();r['f'+e]=nr(W[b])[:,j].round(4).tolist()
        if 'dr' not in r:H=Ro.from_quat(R['hand_r']).as_matrix();r['dr'],r['fr']=[(H@x).round(4).tolist() for x in s.hold()]
        if s.lf and 'dl' not in r:H=Ro.from_quat(R['hand_l']).as_matrix();r['dl'],r['fl']=[(H@-x).round(4).tolist() for x in s.hold()]
        if s.full and 'Idle_Lantern' in n:     # 松明は立てて持つ
            r['dr'],r['fr']=[-.18,.96,.2],[1,.18,0]
        if s.full and '2H_Melee_Attack_Stab' in n:r['fr']=Ro.from_rotvec(np.radians(50)*np.array(r['dr'])).apply(r['fr']).round(4).tolist()     # 三つ又をひねり、突いた時に3本の先が見えるように
        r['o']=[r['hip'][0],r['hip'][2]];return r
if __name__=='__main__':     # 動きを並べて見る: python3 knight_motion.py 騎士.glb 注文.json 姿勢.json 種類 'U:Sword_Regular_A,始,終,枚数' ...
    import sys;K=Knight(sys.argv[1]);kind=sys.argv[4];sys.argv[-1:]=[sys.argv[-1]];from enemy_knight import BODY;B={};L=[]
    for a,q in enumerate(sys.argv[5:]):
        n,x,y,m=q.split(',')
        for i,t in enumerate(np.linspace(float(x),float(y),int(m))):t=round(float(t),3);B[f'{n}|{t:g}']=K.at(n,t);L.append([f'{a:02d}_{i:02d}',n,t])
    json.dump(B,open(sys.argv[3],'w'));json.dump({'opt':{'w':220,'h':220,'span':4.2,'cy':1.15,**BODY[kind],**({'skin':os.environ['SKIN']} if os.environ.get('SKIN') else {}),'bake':sys.argv[3],'kn':1,'follow':[]},'list':L},open(sys.argv[2],'w'));print(len(L))
