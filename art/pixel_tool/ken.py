"""拳の子: 衣装を着せたGLBを、格闘の動き(人型・UE式の骨の名前)から写した姿勢で描く。武器は持たない
WHOLE=衣装込みのGLB KEN=動きのGLB LEG=0 PAINT=0 (ほか kama.py と同じ) python3 ken.py three.min.js 出力先 [姿勢の名前 ...] → 姿勢ごとの 名前.png(320x384) と fist.json(両手の画面位置)"""
import kama as k,sys
from kama import v,np,ID,P0,ND,PA,MS,TX,Image,M,F,os,json,Pool
from mocap import Glb
from scipy.spatial.transform import Rotation as Ro,Slerp
u_=v.u_;eu=lambda y,p=0,r=0:Ro.from_euler('YXZ',[y,p,r],degrees=True).as_matrix()     # y=体の向き(+で左を向く) p=前へ倒す r=横へ倒す
for q in MS:
    if q['nm']=='SKIN':q['id']=1
    if 'GOLD' in q['nm']:q['id']=3
A=Glb(os.environ['KEN']);sk=A.j['skins'][0];IB=A.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);nr=lambda m:m[:3,:3]/np.linalg.norm(m[:3,:3],axis=0)
BD={A.n[j]['name']:np.linalg.inv(m) for j,m in zip(sk['joints'],IB)};TR={}
MP={ID[a]:b for a,b in dict(C_Hips='pelvis',C_Spine='spine_01',C_Chest='spine_02',C_UpperChest='spine_03',C_Neck='neck_01',C_Head='head').items()};AL={i:np.eye(3) for i in MP}
for s,t in(('L','_l'),('R','_r')):
    for a,b,c in(('Shoulder','clavicle','UpperArm'),('UpperArm','upperarm','LowerArm'),('LowerArm','lowerarm','Hand'),('Hand','hand','Middle1'),('UpperLeg','thigh','LowerLeg'),('LowerLeg','calf','Foot'),('Foot','foot','ToeBase'),('ToeBase','ball',None)):
        i=ID[f'{s}_{a}'];MP[i]=b+t
    for a,c in(('Shoulder','UpperArm'),('UpperArm','LowerArm'),('LowerArm','Hand'),('UpperLeg','LowerLeg'),('LowerLeg','Foot'),('Foot','ToeBase')):
        i,j=ID[f'{s}_{a}'],ID[f'{s}_{c}'];AL[i]=Ro.align_vectors([u_(BD[MP[j]][:3,3]-BD[MP[i]][:3,3])],[u_(P0[j]-P0[i])])[0].as_matrix()
    AL[ID[s+'_ToeBase']]=AL[ID[s+'_Foot']];AL[ID[s+'_Hand']]=AL[ID[s+'_LowerArm']]
def clip(n,t,yaw=0):
    if n not in TR:TR[n]=A.tracks(n)
    W=A.world(TR[n],t);X=np.diag([-1,1,-1,1.]);Y=eu(yaw);return {i:Y@nr(X@W[b])@nr(BD[b]).T@AL[i] for i,b in MP.items()}
def aim(B,s,part,d,roll=0):     # 手足の1本を、体の外から見た向き d(左, 上, 敵の方) へ向ける
    a,b=dict(ua=('UpperArm','LowerArm'),la=('LowerArm','Hand'),ul=('UpperLeg','LowerLeg'),ll=('LowerLeg','Foot'),ft=('Foot','ToeBase'))[part];i,j=ID[f'{s}_{a}'],ID[f'{s}_{b}'];o=u_(B[i]@(P0[j]-P0[i]));e=u_(np.array(d,float));R=Ro.from_rotvec(e*np.radians(roll)).as_matrix()@Ro.align_vectors([e],[o])[0].as_matrix();B[i]=R@B[i];ch=dict(ua=['LowerArm','Hand'],la=['Hand'],ul=['LowerLeg','Foot','ToeBase'],ll=['Foot','ToeBase'],ft=['ToeBase'])[part]
    for c in ch:B[ID[f'{s}_{c}']]=R@B[ID[f'{s}_{c}']]
def hand(B,s,d,palm,curl=1.):     # 指の向き d, 手のひらの向き palm。curl 1=握り拳 0=開いた手
    g=1 if s=='L' else -1;h=ID[s+'_Hand'];d=u_(np.array(d,float));p=np.array(palm,float);p=u_(p-d*(p@d));a=u_(P0[ID[s+'_Middle1']]-P0[h]);n=np.array([0,-1.,0]);n=u_(n-a*(n@a));f=lambda x,y:np.stack([x,y,np.cross(x,y)],1);B[h]=f(d,p)@f(a,n).T
    for x,sp,lo in(('Index',7,.04),('Middle',1,.17),('Ring',-5,.31),('Little',-11,.40)):     # 開いた手は、小指へ行くほど軽く曲げて力を抜く
        q=B[h]@Ro.from_euler('y',-g*sp*(1-curl)*.8,degrees=True).as_matrix()
        for i,z in((1,78),(2,95),(3,62)):q=q@Ro.from_euler('z',-g*(z*(curl+(1-curl)*lo)+4*(1-curl)),degrees=True).as_matrix();B[ID[f'{s}_{x}{i}']]=q
    for i,q in((1,(.90*g,-.35,.12)),(2,(.45*g,-.42,-.79)),(3,(-.1*g,-.05,-1.))):
        if i<3:a=P0[ID[f'{s}_Thumb{i+1}']]-P0[ID[f'{s}_Thumb{i}']]
        z=Ro.align_vectors([u_(np.array(q)*curl+u_(a)*(1-curl))],[u_(a)])[0].as_matrix();B[ID[f'{s}_Thumb{i}']]=B[h]@z
def legs(B,L,R):     # 脚を決め直す。1本ごとに (太もも, すね, つま先) の向き
    for s,q in(('L',L),('R',R)):
        for p_,d in zip(('ul','ll','ft'),q):aim(B,s,p_,d)
def trunk(B,dy=0,p=0,r=0,head=None):     # 腰から上だけをひねる・倒す(下から順に効かせる)。head=顔の向き
    for n,w in(('C_Spine',.35),('C_Chest',.7),('C_UpperChest',1),('C_Neck',1),('C_Head',1)):B[ID[n]]=eu(dy*w,p*w,r*w)@B[ID[n]]
    R=eu(dy,p,r)
    for s in 'LR':
        for x in('Shoulder','UpperArm','LowerArm','Hand'):B[ID[f'{s}_{x}']]=R@B[ID[f'{s}_{x}']]
    if head is not None:
        B[ID['C_Head']]=eu(*head);a,b=B[ID['C_UpperChest']],B[ID['C_Head']];B[ID['C_Neck']]=Slerp([0,1],Ro.from_matrix([a,b]))(.5).as_matrix()
def mixb(a,b,u):return {i:Slerp([0,1],Ro.from_matrix([a[i],b[i]]))(u).as_matrix() for i in a}
# ---- 姿勢。向きは (左, 上, 敵の方)。下半身と重心は動きの素材から写し、腕と手だけ決め直す
def kamae():     # 半身。前の手は開いて間合いを測り、後ろの拳は腰
    B=clip('box_03',0.,-8);trunk(B,-6,2,0,(4,3,0));aim(B,'L','ua',(.92,-.28,.40));aim(B,'L','la',(.10,.80,.60));hand(B,'L',(.15,.95,.25),(-.3,-.2,.9),.06);aim(B,'R','ua',(-.72,-.70,-.30));aim(B,'R','la',(-.12,.10,1));hand(B,'R',(-.05,.1,1),(.3,1,0),1);return B
def parry():     # 前腕を外へ回して刃を弾く。腰から回す
    B=clip('box_03',.0,10);trunk(B,20,-4,-8,(-6,0,4));aim(B,'R','ua',(-.75,.42,.55));aim(B,'R','la',(-.30,.90,.35));hand(B,'R',(-.35,.9,.1),(-.6,.1,.8),.04);aim(B,'L','ua',(.80,-.50,-.45));aim(B,'L','la',(.25,-.05,1));hand(B,'L',(.1,.05,1),(-.3,1,0),1);return B
def kaihi():     # 深く沈みながら横へ抜ける
    B=clip('km_shoulder_charge_inplace',.49);trunk(B,-10,18,30,(6,4,14));legs(B,((.66,-.72,.18),(.70,-.70,-.10),(.35,-.42,.84)),((-.62,-.42,.66),(-.02,-.94,-.34),(-.35,-.42,.84)));aim(B,'L','ua',(.80,.10,.50));aim(B,'L','la',(-.10,.90,.40));hand(B,'L',(-.1,.95,.2),(-.4,0,.9),.06);aim(B,'R','ua',(-.80,.30,-.40));aim(B,'R','la',(-.80,.55,-.30));hand(B,'R',(-.85,.35,-.3),(0,-1,0),.06);return B
def rush():     # ラッシュ: 右の突きを体の外側へ
    B=clip('box_02',2.1);trunk(B,12,4,0,(0,2,0));aim(B,'R','ua',(-.70,.30,.65));aim(B,'R','la',(-.55,.34,.76));hand(B,'R',(-.55,.34,.76),(0,-1,.2),1);aim(B,'L','ua',(.75,-.60,-.40));aim(B,'L','la',(.15,.25,1));hand(B,'L',(.1,.2,1),(-.3,1,0),1);return B
def tetsuzan():     # 締め(鉄山靠): 踏み込んで背を向け、肩と背中でぶつかる
    B=clip('km_shoulder_charge_inplace',.49,-82);trunk(B,-26,30,6,(-52,8,0));legs(B,((-.12,-.45,.88),(.02,-.98,-.18),(-.55,-.40,.70)),((.34,-.66,-.62),(.40,-.68,-.60),(-.72,-.42,-.30)));aim(B,'L','ua',(-.10,-.80,.62));aim(B,'L','la',(-.45,-.85,.20));hand(B,'L',(-.4,-.9,.1),(-1,.2,0),1);aim(B,'R','ua',(-.55,.10,-.80));aim(B,'R','la',(-.70,.35,-.60));hand(B,'R',(-.7,.5,-.4),(0,-1,.2),.05);return B
def sunkei():     # 決め技(寸勁): 敵の胸の一寸手前に拳を置く
    B=clip('km_shoulder_charge_inplace',.49,72);trunk(B,4,12,-4,(8,-2,0));legs(B,((.52,-.62,-.58),(.30,-.68,-.68),(.80,-.42,.20)),((-.10,-.48,.86),(-.06,-.98,-.16),(-.10,-.42,.90)));aim(B,'R','ua',(-.62,.02,.78));aim(B,'R','la',(-.46,.24,.86));hand(B,'R',(-.46,.24,.86),(1,0,0),1);aim(B,'L','ua',(.55,-.45,-.75));aim(B,'L','la',(.55,.45,-.10));hand(B,'L',(.3,.9,.1),(0,-.1,1),.05);return B
POSE=dict(kamae=(kamae,1,40,(0,0,0)),parry=(parry,14,5,(0,0,10)),kaihi=(kaihi,18,6,(-22,0,0)),rush=(rush,12,5,(0,0,25)),tetsuzan=(tetsuzan,18,7,(-8,0,75)),sunkei=(sunkei,40,40,(4,0,55)))     # (姿勢, 移る時間, なびかせる時間, 踏み込みcm)
def solve(name):
    """構えから目的の姿勢へ短い時間で移り、布と髪が遅れてなびいた所で止める"""
    f,mv,hold,off=POSE[name];g=v.Rig();g.__dict__.update(kh=.06,bend=.2,sbend=.1);a=POSE['kamae'][0]();b=f();key=set(a)&set(b)
    a={i:a[i] for i in key};b={i:b[i] for i in key}
    for _ in range(170):R,X=g.pose(None,RB=a)
    for i in range(mv):R,X=g.pose(None,RB=mixb(a,b,k.np.clip((i+1)/mv,0,1)**1.5))
    for _ in range(hold):R,X=g.pose(None,RB=b)
    return R,{i:x+np.array(off,float) for i,x in X.items()}
def one(a):
    n,D=a;R,X=solve(n);o=[(p*v.FLIP,m*F,c,t,i) for p,m,c,t,i in v.mesh(R,X)];grp=[];buf=[]
    for p,m,c,t,i in o:c=np.asarray(c,float);grp.append(dict(n=len(p),tex=t if t>=0 else -1,id=i));buf.append(np.concatenate([p.ravel(),m.ravel(),(np.c_[c,np.zeros(len(c))] if c.shape[1]==2 else c).ravel()]))
    np.concatenate(buf).astype('f4').tofile(f'{D}/{n}.vbin');json.dump(grp,open(f'{D}/{n}.vjson','w'))
    h={s:[float(x) for x in ((X[ID[s+'_Hand']]+X[ID[s+'_Middle2']])/2*v.FLIP)] for s in 'LR'};h['F']={s:[float(x) for x in X[ID[s+'_Foot']]*v.FLIP] for s in 'LR'};return n,h
if __name__=='__main__':
    T3,D,*N=k.A_;N=N or list(POSE);os.makedirs(D,exist_ok=True)
    for i,a in TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    with Pool(4) as P:
        H=dict(P.map(one,[(n,D) for n in N],chunksize=1));json.dump(H,open(D+'/fist.json','w'));json.dump([[n,[['f',1280,1536]],None] for n in N],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS);k.subprocess.run(['node',D+'/r.js',T3,D],check=True)
        for n,x in zip(N,P.map(k.ps,[(f'{D}/{n}','f') for n in N])):Image.fromarray(x).save(f'{D}/{n}.png')
