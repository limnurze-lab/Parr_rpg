"""拳の子(試作): vroid.py の全身に、籠手・すね当て・ひざ当て・黒いストッキングを足す。構えは関節の位置から写す
CG=.. HAIR=.. HEAD=.. WHOLE=全身のVRM POSE=構えのFBX python3 kobushi.py three.min.js 出力先"""
import vroid as v
from vroid import np,Ro,ID,P0,ND,MS,t,os,json,Image,M,FLIP,K,normals,u_
from cgfbx import Scene
STEEL,GOLD,RED=(.20,.175,.235),(.83,.62,.30),(.50,.05,.09);G=[]     # G: (骨, 頂点, 面, 色)
BODY=next(q for q in MS if q['id']==1);VB=BODY['v'];SG=(('L',1),('R',-1))
def add(bone,V,F,c):G.append((ID[bone],np.array(V,float),np.array(F),c))
def shell(bone,A,B,prof,ridge=0,ref=(0,0,1),N=20,arc=None):
    """手足の表面から少し浮かせた筒。prof=(位置0〜1, 浮かせるcm, 次の段までの色)。ridge=表側を尖らせる量"""
    A,B=np.array(A,float),np.array(B,float);ax=u_(B-A);e1=u_(np.array(ref,float)-ax*(np.array(ref)@ax));e2=np.cross(ax,e1);d=VB-A;h=d@ax/np.linalg.norm(B-A);L=np.linalg.norm(B-A);x,y=d@e1,d@e2;rr=np.hypot(x,y);an=np.arctan2(y,x);T=np.linspace(-np.pi,np.pi,N+1)
    def ring(u,ex):
        k=(abs(h-np.clip(u,.02,.98))*L<2.2)&(rr<(8.2 if 'Leg' in bone else 13));R=np.array([np.max(np.where(k&(abs((an-a+np.pi)%(2*np.pi)-np.pi)<.42),rr,0)) for a in T]);R=np.where(R<1,np.median(R[R>1]),R);R=(np.roll(R[:-1],1)+R[:-1]*2+np.roll(R[:-1],-1))/4;R=np.r_[R,R[0]]
        R=R+ex+ridge*np.maximum(0,np.cos(T))**6;return A+ax*L*u+np.outer(np.cos(T)*R,e1)+np.outer(np.sin(T)*R,e2)
    for (u0,e0,c),(u1,e_,_) in zip(prof,prof[1:]):
        a,b=ring(u0,e0),ring(u1,e_);V=np.r_[a,b];n=N+1;F=[f for i in range(N) for f in((i,i+1,n+i),(i+1,n+i+1,n+i))];add(bone,V,F,c)
def gem(bone,C,up,rt,ot,c,k=(0,)):     # とがった菱形の板
    C,up,rt,ot=[np.array(x,float) for x in(C,up,rt,ot)];sw=np.array([0,0,rt[2]])*(abs(rt[0])>3);V=[C+up,C+rt,C-up,C-rt+2*sw,C+ot];add(bone,V,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],c)
for s,g in SG:
    el,wr=P0[ID[s+'_LowerArm']],P0[ID[s+'_Hand']];d=wr-el
    shell(s+'_LowerArm',el+d*.10,wr-d*.02,[(-.02,2.7,GOLD),(.03,2.0,STEEL),(.36,1.3,STEEL),(.36,1.9,GOLD),(.395,1.6,STEEL),(.68,1.0,STEEL),(.68,1.6,GOLD),(.715,1.3,STEEL),(.95,.9,STEEL),(.95,1.5,GOLD),(1.01,1.3,GOLD)],1.2,(0,1,0))
    gem(s+'_LowerArm',el+[g*4.5,5.2,0],[g*5,.4,0],[0,0,3.6],[0,2.4,0],GOLD)
    m1=P0[ID[s+'_Middle1']];hd=m1-wr;zs=[P0[ID[f'{s}_{f}1']][2] for f in('Index','Middle','Ring','Little')];zc=np.mean(zs)     # 手の甲の板と、拳の鋲
    nx=6;nz=6;VV=[[wr[0]+hd[0]*(.02+1.02*i/nx),m1[1]+1.5+.9*np.cos((j/nz-.5)*2.6)-(.5 if i==nx else 0),zc+(j/nz-.5)*2*(3.1+1.0*i/nx)] for i in range(nx+1) for j in range(nz+1)];add(s+'_Hand',VV,[f for i in range(nx) for j in range(nz) for f in((i*7+j,i*7+j+1,i*7+j+7),(i*7+j+1,i*7+j+8,i*7+j+7))],STEEL)
    for f in('Index','Middle','Ring','Little'):
        k=P0[ID[f'{s}_{f}1']];b=f'{s}_{f}1';gem(b,k+[g*1.5,1.0,0],[g*1.9,0,0],[0,0,1.15],[0,1.7,0],GOLD)
    kn,ft=P0[ID[s+'_LowerLeg']],P0[ID[s+'_Foot']];d=ft-kn
    shell(s+'_LowerLeg',kn+d*.13,ft-d*.02,[(-.02,1.5,GOLD),(.015,1.0,STEEL),(.36,.7,STEEL),(.36,1.2,GOLD),(.385,1.0,STEEL),(.70,.6,STEEL),(.70,1.1,GOLD),(.725,.9,STEEL),(.98,.8,STEEL),(.98,1.3,GOLD),(1.02,1.1,GOLD)],1.3)
    gem(s+'_LowerLeg',kn+[0,1.5,5.2],[0,8.,0],[5.2,0,-3.2],[0,.6,3.4],STEEL);gem(s+'_LowerLeg',kn+[0,1.8,7.0],[0,4.6,0],[2.3,0,0],[0,.3,2.4],GOLD)
TOP=P0[ID['C_Hips']][1]     # 腰から下は全部、黒いタイツ
for q in MS:     # 元の飾りで、籠手・すね当てと重なるものを外す
    y=q['v'][q['f']].mean(1);k=np.ones(len(y),bool)
    if 'Onepiece' in q['nm']:k&=~((abs(y[:,0])>34)|(y[:,1]<85))
    if 'Shoes' in q['nm']:k&=y[:,1]<13.5
    if q['id']==1:q['sock']=y[:,1]<TOP
    else:q['f']=q['f'][k]
GUARD=dict(L_UpperArm=(.40,-.85,.42),L_LowerArm=(.02,.66,.75),R_UpperArm=(-.42,-.90,.05),R_LowerArm=(.16,.74,.62))     # 体の向きから見た、構えた腕
def stance(f,tm=.3):
    """関節の位置だけを使い、向きを写す"""
    W=Scene(f).world(tm);p=lambda k:W['B-'+k][:3,3][[0,2,1]]*[1,1,-1];fr=lambda up,rt:(lambda u,r:np.stack([r,u,np.cross(r,u)],1))(u_(up),u_(rt-u_(up)*(rt@u_(up))));z=lambda k:P0[ID[k]];RB={}
    H=fr(p('spine')-p('hips'),p('thigh.L')-p('thigh.R'))@fr(z('C_Spine')-z('C_Hips'),z('L_UpperLeg')-z('R_UpperLeg')).T;C=fr(p('neck')-p('chest'),p('upperArm.L')-p('upperArm.R'))@fr(z('C_Neck')-z('C_Chest'),z('L_UpperArm')-z('R_UpperArm')).T
    mix=lambda a,b,k:(Ro.from_matrix(a)*Ro.from_rotvec((Ro.from_matrix(a).inv()*Ro.from_matrix(b)).as_rotvec()*k)).as_matrix()
    for b,m in(('C_Hips',H),('C_Spine',mix(H,C,.4)),('C_Chest',mix(H,C,.75)),('C_UpperChest',C),('C_Neck',mix(C,np.eye(3),.5)),('C_Head',mix(C,Ro.from_euler('xy',[6,8],degrees=True).as_matrix(),.85))):RB[ID[b]]=m
    CY=Ro.from_euler('y',np.arctan2(C[0,2],C[2,2])).as_matrix()
    for s,g in SG:
        RB[ID[s+'_Shoulder']]=C
        for a,b,x,y,pr in((s+'_UpperArm',s+'_LowerArm','upperArm.','forearm.',C),(s+'_LowerArm',s+'_Hand','forearm.','hand.',None),(s+'_UpperLeg',s+'_LowerLeg','thigh.','shin.',H),(s+'_LowerLeg',s+'_Foot','shin.','foot.',None),(s+'_Foot',s+'_ToeBase','foot.','toe.',None)):
            pr=RB[ID[a.replace('Lower','Upper') if 'Lower' in a else s+'_LowerLeg']] if pr is None else pr;d1=CY@np.array(GUARD[a]) if a in GUARD else p(y+s)-p(x+s);RB[ID[a]]=Ro.align_vectors([u_(d1)],[u_(pr@(z(b)-z(a)))])[0].as_matrix()@pr
        ax=u_(RB[ID[s+'_LowerArm']]@(z(s+'_Hand')-z(s+'_LowerArm')));RB[ID[s+'_LowerArm']]=Ro.from_rotvec(ax*np.radians(35)*g).as_matrix()@RB[ID[s+'_LowerArm']];RB[ID[s+'_Hand']]=Ro.from_rotvec(ax*np.radians(25)*g).as_matrix()@RB[ID[s+'_LowerArm']];RB[ID[s+'_ToeBase']]=RB[ID[s+'_Foot']]
        for f_ in('Index','Middle','Ring','Little'):     # 拳を握る
            a=RB[ID[s+'_Hand']]
            for i,q in((1,78),(2,95),(3,62)):a=a@Ro.from_euler('z',-g*q,degrees=True).as_matrix();RB[ID[f'{s}_{f_}{i}']]=a
        for i,q in((1,(.90*g,-.35,.12)),(2,(.45*g,-.42,-.79)),(3,(-.1*g,-.05,-1.))):a=P0[ID[f'{s}_Thumb{i+1}']]-P0[ID[f'{s}_Thumb{i}']] if i<3 else a;RB[ID[f'{s}_Thumb{i}']]=RB[ID[s+'_Hand']]@Ro.align_vectors([u_(np.array(q))],[u_(a)])[0].as_matrix()
    return RB
def deco(R,X):
    o=[]
    for b,V,F,c in G:
        q=(V-P0[b])@R[b].T+X[b];n=normals(q,F);ct=np.repeat(X[b][None],len(n),0);tri=q[F].reshape(-1,3);o.append((tri,n,np.tile(c,(len(n),1)),-1,3))
    return o
def scene(R,X):return [(p*FLIP*K,n*[-1,1,-1],c,a,i) for p,n,c,a,i in v.mesh(R,X)+deco(R,X)]
if __name__=='__main__':
    T3,D=v.ARG[:2];os.makedirs(D,exist_ok=True)
    for i,a in v.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    RB=stance(os.environ['POSE']);g=v.Rig()
    for _ in range(200):R,X=g.pose(None,RB=RB)
    S=scene(R,X);rot=lambda a:(lambda r:[(p@r.T,n@r.T,*q) for p,n,*q in S])(Ro.from_euler('y',a,degrees=True).as_matrix());t.writes(rot(180),D+'/front');t.writes(rot(0),D+'/back');cm=dict(p=[0,1.0,6.2],l=[0,.86,1],f=22,r=0)
    json.dump([[n,[['x',2580,3360]],cm] for n in('front','back')],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS);t.subprocess.run(['node',D+'/r.js',T3,D],check=True)
