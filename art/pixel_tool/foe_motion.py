"""動きが最初から付いた人型の素材(UE式の骨の名前のFBX)を、mixamorig の骨の敵へそのまま移す。姿勢は作らず、時刻ごとの骨の向きと武器の位置を書き出すだけ
move(注文, 敵.glb, 体.fbx, 動きの場所の型 '.../GS_{}.fbx') → {動き|秒: 骨の向き・腰の位置・武器・足の位置}   glb_shot.js の opt.bake に渡す"""
import json,struct,glob,numpy as np
from scipy.spatial.transform import Rotation as Ro
from cgfbx import Scene,Model
u_=lambda v:v/(np.linalg.norm(v)+1e-9);nr=lambda m:m[:3,:3]/np.linalg.norm(m[:3,:3],axis=0)
MP={'Hips':'pelvis','Spine':'spine_01','Spine1':'spine_02','Spine2':'spine_03','Neck':'neck_01','Head':'head'};CH={}
for A,s in(('Left','l'),('Right','r')):
    for c in([('Shoulder','clavicle'),('Arm','upperarm'),('ForeArm','lowerarm'),('Hand','hand')],[('UpLeg','thigh'),('Leg','calf'),('Foot','foot'),('ToeBase','ball')]):
        for i,(a,b) in enumerate(c):
            MP[A+a]=f'{b}_{s}'
            if i<3:CH[A+a]=A+c[i+1][0]
    for a,b in(('Thumb','thumb'),('Index','index'),('Middle','middle'),('Ring','ring'),('Pinky','pinky')):
        for i in(1,2,3):
            MP[f'{A}Hand{a}{i}']=f'{b}_0{i}_{s}'
            if i<3:CH[f'{A}Hand{a}{i}']=f'{A}Hand{a}{i+1}'
def rest(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];N=json.loads(b[20:20+n])['nodes'];P={}
    def g(i,p):
        x=N[i]
        if x['name'].startswith('mixamorig'):
            q=p+np.array(x.get('translation',(0,0,0)),float);P[x['name'][9:]]=q;[g(c,q) for c in x.get('children',[])]
    g(0,np.zeros(3));return P
class Mover:
    def __init__(s,foe,body,pat):
        s.P=P=rest(foe);s.B=B=Model(body).bind;s.pat=pat;s.c={};s.M={k:v for k,v in MP.items() if k in P and v in B};leg=lambda g:sum(np.linalg.norm(g(a)-g(b)) for a,b in(('LeftUpLeg','LeftLeg'),('LeftLeg','LeftFoot')));s.K=leg(lambda a:P[a])/leg(lambda a:B[MP[a]][:3,3]);s.A={}
        for k,v in s.M.items():
            q=np.eye(3);c=CH.get(k)
            if k.endswith('Hand'):
                fr=lambda d,x:(lambda d,n:np.stack([d,n,np.cross(d,n)],1))(u_(d),u_(np.cross(d,x)));p=lambda n,src:(B[MP[k+n]][:3,3] if src else P[k+n]);h=lambda src:B[v][:3,3] if src else P[k];q=fr(p('Middle1',1)-h(1),p('Index1',1)-p('Pinky1',1))@fr(p('Middle1',0)-h(0),p('Index1',0)-p('Pinky1',0)).T
            elif c in s.M:q=Ro.align_vectors([u_(B[MP[c]][:3,3]-B[v][:3,3])],[u_(P[c]-P[k])])[0].as_matrix()
            s.A[k]=q
        for k in s.M:
            if k.endswith('ToeBase'):s.A[k]=s.A[k.replace('ToeBase','Foot')]
            if k[-1]=='3':s.A[k]=s.A[k[:-1]+'2']
    def dur(s,n):return s.clip(n).end
    def clip(s,n):
        if n not in s.c:s.c[n]=Scene(glob.glob(s.pat.format(n),recursive=True)[0])
        return s.c[n]
    def at(s,n,t):
        W=s.clip(n).world(t);R={k:nr(W[v])@nr(s.B[v]).T@s.A[k] for k,v in s.M.items()};w=W['add_weapon_r'];h=W['hand_r'][:3,3]
        return dict(R={k:[round(float(x),5) for x in Ro.from_matrix(m).as_quat()] for k,m in R.items()},hip=(W['pelvis'][:3,3]*s.K).round(4).tolist(),d=nr(w)[:,2].round(4).tolist(),f=nr(w)[:,1].round(4).tolist(),g=((w[:3,3]-h)*s.K).round(4).tolist())
