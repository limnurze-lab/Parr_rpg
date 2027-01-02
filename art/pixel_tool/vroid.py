"""VRoidで服まで着せたキャラ(VRM 0/1)を、そのままの体と服で動かす。動きは大剣の子の素材を写し、髪とスカートの骨は遅れて揺らす
CG=素材 HAIR=.. HEAD=.. WHOLE=全身のVRM [WEAPON=scythe PAINT=0] python3 vroid.py three.min.js 出力先 動き:番号 ...   (stand は立ち絵の正面と背面。カメラが違うので、動きとは別の出力先で描く)"""
import sys;ARG=sys.argv[1:];sys.argv=sys.argv[:1]
import taiken as t,io,struct
from taiken import np,Ro,json,os,Image,M,FLIP,K,DT,Pool,normals
b=open(os.environ['WHOLE'],'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:];V1='VRM' not in J['extensions'];SG=np.array([1.,1,1] if V1 else [-1.,1,-1]);ND=J['nodes'];PA={c:i for i,x in enumerate(ND) for c in x.get('children',[])}
def acc(k):
    a=J['accessors'][k];v=J['bufferViews'][a['bufferView']];T={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];d=np.dtype(T).itemsize;return np.ndarray((a['count'],w),T,B,v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride') or w*d,d))
def wp(i):
    m=np.eye(4)
    while i is not None:
        x=ND[i];l=np.eye(4);l[:3,:3]=Ro.from_quat(x.get('rotation',(0,0,0,1))).as_matrix()*np.array(x.get('scale',(1,1,1)));l[:3,3]=x.get('translation',(0,0,0));m=l@m;i=PA.get(i)
    return m[:3,3]*SG
P0=np.array([wp(i) for i in range(len(ND))]);ID={x.get('name','').replace('J_Bip_',''):i for i,x in enumerate(ND)}
MAP=dict(C_Hips='pelvis',C_Spine='spine_01',C_Chest='spine_02',C_UpperChest='spine_03',C_Neck='neck_01',C_Head='head')
for a,s in(('L','l'),('R','r')):
    MAP.update({f'{a}_{x}':f'{y}_{s}' for x,y in dict(Shoulder='clavicle',UpperArm='upperarm',LowerArm='lowerarm',Hand='hand',UpperLeg='thigh',LowerLeg='calf',Foot='foot',ToeBase='ball').items()})
    MAP.update({f'{a}_{f}{i}':f'{g}_0{i}_{s}' for f,g in dict(Thumb='thumb',Index='index',Middle='middle',Ring='ring',Little='pinky').items() for i in(1,2,3)})
BD=t.BODY.bind;MAP={ID[k]:v for k,v in MAP.items() if k in ID and v in BD};SC=BD['pelvis'][1,3]/P0[ID['C_Hips']][1];P0=P0*SC     # 脚の長さをそろえ、以後はcm
u_=lambda v:v/(np.linalg.norm(v)+1e-9);fr=lambda d,s:(lambda d,n:np.stack([d,n,np.cross(d,n)],1))(u_(d),u_(np.cross(d,s)))
AL={}
for i,s in MAP.items():
    n=ND[i]['name'].replace('J_Bip_','');a,k=n[0],n[2:];nx=dict(UpperArm='LowerArm',LowerArm='Hand',UpperLeg='LowerLeg',LowerLeg='Foot',Foot='ToeBase',Shoulder='UpperArm').get(k) or (k[:-1]+str(int(k[-1])+1) if k[-1] in '12' else None);q=np.eye(3)
    g=lambda x:ID.get(f'{a}_{x}')
    if k=='Hand':q=fr(BD[MAP[g('Middle1')]][:3,3]-BD[s][:3,3],BD[MAP[g('Index1')]][:3,3]-BD[MAP[g('Little1')]][:3,3])@fr(P0[g('Middle1')]-P0[i],P0[g('Index1')]-P0[g('Little1')]).T
    elif a in 'LR' and nx and g(nx) in MAP:d0,d1=u_(P0[g(nx)]-P0[i]),u_(BD[MAP[g(nx)]][:3,3]-BD[s][:3,3]);q=Ro.align_vectors([d1],[d0])[0].as_matrix()
    AL[i]=q
for i in MAP:     # 指先など、向きの決まらない骨は親に合わせる
    if ND[i]['name'][-1]=='3' or 'ToeBase' in ND[i]['name']:AL[i]=AL.get(PA[i],np.eye(3))
ORD=[];st=[i for i in range(len(ND)) if i not in PA]
while st:i=st.pop();ORD.append(i);st+=ND[i].get('children',[])
SB=([[j['node'] for j in s['joints']] for s in J['extensions'].get('VRMC_springBone',{}).get('springs',[])] if V1 else [])
if not V1:
    for g in J['extensions']['VRM']['secondaryAnimation']['boneGroups']:
        for r in g['bones']:
            c=[r]
            while ND[c[-1]].get('children'):c.append(ND[c[-1]]['children'][0])
            SB.append(c)
SB=[c for c in SB if 'Bust' not in ND[c[0]]['name'] and len(c)>1]     # 胸は揺らさず、体と一緒に動かす
CH=np.concatenate([[(c[k],c[k+1],k,0 if 'Skirt' in ND[c[0]]['name'] else 2 if 'Veil' in ND[c[0]]['name'] else 1) for k in range(len(c)-1)] for c in SB]) if SB else np.zeros((0,4),int);SEC={i for c in SB for i in c[:-1]}
class Rig:
    p=None;kh=.045;sk=0;bend=None;sbend=None;vbend=None;vtop=(0,None)     # vtop=(付け根から何節, その余弦) 布の付け根だけ固くする
    # kh=髪の硬さ sk=スカートの根元を太ももから骨盤へ付け替える割合(VRoidでは太ももの骨にぶら下がっているため、骨盤を傾けても裾がついてこない) bend=髪が元の向きから離れてよい角度の余弦 sbend=同じくスカート
    def pose(s,W,step=True,RB=None):
        """体の骨を写す → 揺れる骨を1/120秒進める → {骨:(回転,位置)}"""
        R={};X={};root=W['pelvis'][:3,3] if RB is None else P0[ID['C_Hips']]
        for i in ORD:
            a=PA.get(i);R[i]=RB[i] if RB and i in RB else W[MAP[i]][:3,:3]@np.linalg.inv(BD[MAP[i]][:3,:3])@AL[i] if i in MAP and not RB else R.get(a,np.eye(3));X[i]=root.copy() if i==ID['C_Hips'] else (X[a]+R[a]@(P0[i]-P0[a]) if a is not None else P0[i])
        lo=min(X[ID[k]][1] for k in('L_ToeBase','R_ToeBase'))-(P0[ID['L_ToeBase']][1] if RB else min(W[k][1,3] for k in('ball_l','ball_r')))
        for i in X:X[i]=X[i]-[0,lo*(1 if RB else .8),0]
        return s.sway(R,X,step)
    def sway(s,R,X,step=True):
        """髪とスカートの骨だけを進める(体の骨はそのまま)"""
        if len(CH):
            tip=CH[:,1]
            if s.p is None:s.p=np.array([X[i] for i in tip]);s.q=s.p.copy()
            if step:v=(s.p-s.q)*.93;v*=np.minimum(1,6/np.maximum(np.linalg.norm(v,axis=1),1e-6))[:,None];s.q=s.p.copy();s.p=s.p+v+np.array([0,-980,0])*DT*DT
            cap=[(X[ID[a]],X[ID[b]],r) for a,b,r in(('L_UpperLeg','L_LowerLeg',8.2),('R_UpperLeg','R_LowerLeg',8.2),('C_Spine','C_Neck',10.),('L_UpperLeg','R_UpperLeg',9.5))]
            for k in range(CH[:,2].max()+1):
                m=np.where(CH[:,2]==k)[0];i,j,kind=CH[m,0],CH[m,1],CH[m,3];pa=[PA[x] for x in i];Rp=np.array([R[x] for x in pa]);O=np.array([X[a]+R[a]@(P0[x]-P0[a]) for a,x in zip(pa,i)])
                if s.sk and k==0:
                    h=ID['C_Hips']
                    for y,x in enumerate(i):
                        if kind[y]==0 and 'UpperLeg' in ND[pa[y]]['name']:Rp[y]=Rp[y]*(1-s.sk)+R[h]*s.sk;O[y]=O[y]*(1-s.sk)+(X[h]+R[h]@(P0[x]-P0[h]))*s.sk
                d0=np.einsum('nij,nj->ni',Rp,P0[j]-P0[i]);L=np.linalg.norm(d0,axis=1)
                p=s.p[m];p=p+(O+d0-p)*np.where(kind==0,.10,np.where(kind==2,.10,s.kh/(1+k)))[:,None]
                for A,B_,r in cap:
                    ab=B_-A;tt=np.clip((p-A)@ab/(ab@ab),0,1);c=A+tt[:,None]*ab;e=p-c;l=np.linalg.norm(e,axis=1)+1e-6;p=np.where((l<r)[:,None],c+e/l[:,None]*r,p)
                for bd,kd in((s.bend,1),(s.sbend,0),(s.vtop[1] if k<s.vtop[0] else s.vbend,2)):
                    if bd is None:continue
                    e=(p-O)/(np.linalg.norm(p-O,axis=1)[:,None]+1e-9);a=d0/L[:,None];c=(e*a).sum(1);t_=e-a*c[:,None];t_/=np.linalg.norm(t_,axis=1)[:,None]+1e-9;p=np.where(((kind==kd)&(c<bd))[:,None],O+(a*bd+t_*np.sqrt(1-bd**2))*L[:,None],p)
                p=O+(p-O)/(np.linalg.norm(p-O,axis=1)[:,None]+1e-9)*L[:,None];s.p[m]=p
                for x,o,a,d,e,y in zip(i,O,Rp,d0,p-O,j):
                    a0,a1=u_(d),u_(e);c=np.cross(a0,a1);w=a0@a1;Q=np.eye(3)+(lambda z:z+z@z/(1+w+1e-6))(np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]));R[x]=Q@a;X[x]=o;R[y]=R[x];X[y]=o+R[x]@(P0[y]-P0[x])
        return R,X
MS=[];TX={};EX={}     # EX=顔の表情 {変形の名前:強さ}
def paint(a):   # 緑→黒、桃→深紅、白→象牙、金はそのまま
    c=a[...,:3];l=c.mean(-1,keepdims=True);r,g,bl=[c[...,i:i+1] for i in(0,1,2)];G=np.clip((g-r-.02)/.08,0,1);Pk=np.clip((r-g-.04)/.16,0,1)*np.clip((bl-g+.03)/.05,0,1);Wt=np.clip((l-.80)/.12,0,1)*(1-Pk)
    c=c*(1-G)+(np.array([.10,.085,.125])+np.array([.20,.17,.24])*np.clip((l-.35)/.4,0,1))*G;k=np.array([.40,.03,.075])+np.array([.24,.06,.09])*np.clip((l-.72)/.2,0,1);c=c*(1-Pk)+k*Pk;c=c*(1-Wt)+np.array([.90,.85,.78])*l*Wt;return np.dstack([c,a[...,3]])
for x in ND:
    if 'mesh' not in x or 'skin' not in x:continue
    jt=np.array(J['skins'][x['skin']]['joints'])
    MX=J['meshes'][x['mesh']]
    for p in MX['primitives']:
        mt=J['materials'][p['material']];nm=mt['name'];ti=mt['pbrMetallicRoughness']['baseColorTexture']['index'];u,f=np.unique(acc(p['indices'])[:,0].astype(int),return_inverse=True);v=acc(p['attributes']['POSITION'])[u]*SG*SC;w=acc(p['attributes']['WEIGHTS_0'])[u].astype(float);w/=w.sum(1,keepdims=True)
        idn=4 if 'HAIR' in nm else 6 if 'line' in nm or 'lash' in nm or 'Brow' in nm else 7 if '_EYE' in nm else 1 if 'Body' in nm else 2 if 'CLOTH' in nm else 9
        if ti not in TX:o=J['bufferViews'][J['images'][J['textures'][ti]['source']]['bufferView']];s=o.get('byteOffset',0);a=np.array(Image.open(io.BytesIO(B[s:s+o['byteLength']])).convert('RGBA').resize((1024,1024),Image.LANCZOS),float)/255;TX[ti]=paint(a) if idn==2 and os.environ.get('PAINT','1')=='1' else a
        MS.append(dict(v=v,f=f.reshape(-1,3),uv=acc(p['attributes']['TEXCOORD_0'])[u].astype(float),w=w,j=jt[acc(p['attributes']['JOINTS_0'])[u].astype(int)],t=ti,id=idn,nm=nm,tg=(lambda N:{N[k]:(acc(x['POSITION'])[u].astype(float)*SG*SC) for k,x in enumerate(p.get('targets',[])) if N[k] in os.environ.get('MORPH','').split(',')})((p.get('extras') or MX.get('extras') or {}).get('targetNames',[]))))
for q in MS:     # 腰まわりは黒いショートパンツで覆う(大剣の子と同じ形)
    if q['id']==1:
        y=q['v'][q['f']].mean(1);hp=P0[ID['C_Hips']][1];c=y[(abs(y[:,0])<1.2)&(y[:,1]>hp*.7)&(y[:,1]<hp+4)][:,1].min();hem=c-1.5+np.clip((abs(y[:,0])-3.5)/12,0,1)*np.where(y[:,2]>0,10.5,6);q['ink']=(y[:,1]>hem)&(y[:,1]<hp+7)&(abs(y[:,0])<22)
def mesh(R,X):
    n=len(ND);A=np.array([R[i] for i in range(n)]);T=np.array([X[i] for i in range(n)])-np.einsum('nij,nj->ni',A,P0);o=[]
    for q in MS:
        v=np.zeros_like(q['v'],float);b=q['v']+sum(EX[n]*x for n,x in q['tg'].items() if n in EX) if EX and q['tg'] else q['v']
        for k in range(4):v+=q['w'][:,k,None]*(np.einsum('nij,nj->ni',A[q['j'][:,k]],b)+T[q['j'][:,k]])
        f=q['f'];N=normals(v,f).reshape(-1,3,3);uv=q['uv'][f];I=q.get('ink',np.zeros(len(f),bool));I=I|q['sock'] if 'sock' in q else I
        o.append((v[f[~I]].reshape(-1,3),N[~I].reshape(-1,3),uv[~I].reshape(-1,2),60+q['t'],q['id']))
        if I.any():p=v[f[I]].reshape(-1,3);nn=N[I].reshape(-1,3);o.append((p+nn*.25,nn,np.tile((.10,.09,.12),(len(p),1)),-1,2))
    return o
def scene(W,R,X,ex=()):   # 本編の向きへ。剣は、買った動きの手から新しい手へ移す
    A=W['add_weapon_r'].copy();A[:3,3]+=X[ID['R_Hand']]-W['hand_r'][:3,3]
    if os.environ.get('WEAPON')=='scythe':
        from reaper import scythe
        F=np.array([-1,1,-1]);z=u_(A[:3,2])*F;return [(p*FLIP*K,n*F,c,a,i) for p,n,c,a,i in mesh(R,X)]+[(p,n,c,-1,i) for p,n,c,i in scythe((A@[0,0,-22,1])[:3]*FLIP*K,z,A[:3,1]*F,M)]
    m=t.WPN.mesh['Weapon_GreatSword_A'];o=mesh(R,X)
    v=t.WPN.skin('Weapon_GreatSword_A');v=(np.c_[v,np.ones(len(v))]@A.T)[:,:3];o.append((v[m.f].reshape(-1,3),normals(v,m.f),m.uv.reshape(-1,2)*[1,-1]+[0,1],3,2));return [(p*FLIP*K,n*[-1,1,-1],c,a,i) for p,n,c,a,i in [*o,*ex]]
def one(a):
    x,D=a;n,_,k=x.partition(':');g=Rig()
    if n=='stand':
        W=t.raw('Idle',0.)
        for _ in range(200):R,X=g.pose(W)
        G=scene(W,R,X);t.writes(G,f'{D}/back');t.writes([(v*[-1,1,-1],n*[-1,1,-1],*r) for v,n,*r in G],f'{D}/front');return ['front','back']
    k=int(k);d=[min(z,.3) for z in t.DUR.get(n,[])]+[.075]*4;u=np.cumsum(d)[k]-d[k]*.3 if n in t.DUR else (k+.5)*2.5/12
    for m,e in [('idle',.8)]+([(t.PREV[n],.6)] if n in t.PREV else [])+[(n,u)]:
        for i in range(int(round(e/DT))):
            if i%2==0:W=t.at(m,i*DT)
            R,X=g.pose(W)
    c,d_=t.TRAIL.get(n,(0,0));t.writes(scene(W,R,X,[t.trail(n,u-.1,u)] if c<=k<d_ else []),f'{D}/{n}_{k:02d}');return [f'{n}_{k:02d}']
if __name__=='__main__':
    T3,D,*w=ARG;os.makedirs(D,exist_ok=True);t.textures(D,1)
    for i,a in TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    with Pool(4) as P:
        N=sum(P.map(one,[(x,D) for x in w],chunksize=1),[]);cm=dict(p=[0,1.12,6.2],l=[0,1.0,1],f=24.5,r=0)
        json.dump([[n,[['x',2580,3360]] if n in('front','back') else [['f',1280,1536]],cm if n in('front','back') else None] for n in N],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS);t.subprocess.run(['node',D+'/r.js',T3,D],check=True)
    json.dump(N,open(D+'/names.json','w'))
