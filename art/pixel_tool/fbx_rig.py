"""Rigify骨(DEF-..)のFBXを、ほかの敵と同じ mixamorig の骨だけのGLBに直す。ねじれ用などの細かい骨の重みは、元になる骨へまとめる
python3 fbx_rig.py 体.fbx 出力.glb 材質名の一部=色画像 ...   肌の材質は「Body」。首から下の胴と脚の肌は、黒い鎧下(材質 tights)に分けて覆う"""
import sys,json,struct,io,numpy as np
from PIL import Image
from cgfbx import Model
F,O,*T=sys.argv[1:];T=dict(x.split('=') for x in T);m=Model(F);W=m.bind;H=max(m.skin(k)[:,1].max() for k in m.mesh);K=1.75/H
TR=dict(zip(['DEF-spine','DEF-spine.001','DEF-spine.002','DEF-spine.003','DEF-spine.005','DEF-spine.006'],['Hips','Spine','Spine1','Spine2','Neck','Head']));PA=dict(Hips=None,Spine='Hips',Spine1='Spine',Spine2='Spine1',Neck='Spine2',Head='Neck')
for a,A in(('L','Left'),('R','Right')):
    c=[('shoulder','Shoulder'),('upper_arm','Arm'),('forearm','ForeArm'),('hand','Hand')],[('thigh','UpLeg'),('shin','Leg'),('foot','Foot'),('toe','ToeBase')]
    for l,p0 in zip(c,('Spine2','Hips')):
        p=p0
        for s,d in l:TR[f'DEF-{s}.{a}']=A+d;PA[A+d]=p;p=A+d
    for f,g in(('thumb','Thumb'),('f_index','Index'),('f_middle','Middle'),('f_ring','Ring'),('f_pinky','Pinky')):
        p=A+'Hand'
        for i in(1,2,3):n=f'{A}Hand{g}{i}';TR[f'DEF-{f}.0{i}.{a}']=n;PA[n]=p;p=n
B=list(PA);ix={n:i for i,n in enumerate(B)};inv={v:k for k,v in TR.items()};P={n:W[inv[n]][:3,3]*K for n in B}
def to(b):     # 細かい骨 → まとめ先
    if b in TR:return ix[TR[b]]
    s=b[-2:] if b[-2:] in('.L','.R') else '';x=b.replace('.001','')
    if x in TR:return ix[TR[x]]
    if b=='DEF-spine.004':return ix['Neck']
    if 'palm' in b:return ix[('Left' if s=='.L' else 'Right')+'Hand']
    return ix['Hips' if 'pelvis' in b else 'Spine2' if 'breast' in b else 'Head']
G={}
for k,x in m.mesh.items():
    mt=x.mats[0];key=next((t for t in T if t in mt),None)
    if key is None:continue
    v=m.skin(k)*K;w=np.zeros((len(v),len(B)))
    for b,i,q,_ in x.cl:np.add.at(w[:,to(b)],i,q)
    j=np.argsort(-w,1)[:,:4];q=np.take_along_axis(w,j,1);q/=q.sum(1,keepdims=True)+1e-9;f=x.f.reshape(-1);uv=x.uv.reshape(-1,2)*[1,-1]+[0,1];V=v[f];n=np.cross(V[1::3]-V[::3],V[2::3]-V[::3]);N=np.zeros_like(v)
    for c in range(3):np.add.at(N,x.f[:,c],n)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;y=V.reshape(-1,3,3)[:,:,1].mean(1);x3=abs(V.reshape(-1,3,3)[:,:,0].mean(1));cut=(key=='Body')&((y<P['Hips'][1]*1.25)|(y<P['Neck'][1]-.03)&(x3<.15))
    for s,z in((key,~cut),('tights',cut)):
        z=np.repeat(z,3)
        if z.any():G.setdefault(s,[]).append((V[z],N[f][z],uv[z],j[f][z],q[f][z]))
b=bytearray();J=dict(asset=dict(version='2.0'),scene=0,bufferViews=[],accessors=[],images=[],textures=[],materials=[],meshes=[],skins=[],nodes=[])
def view(d):
    while len(b)%4:b.append(0)
    J['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(d)));b.extend(d);return len(J['bufferViews'])-1
def acc(a,t,c,**k):J['accessors'].append(dict(bufferView=view(a.tobytes()),componentType=c,count=len(a),type=t,**k));return len(J['accessors'])-1
for n in B:J['nodes'].append(dict(name='mixamorig'+n,translation=[float(x) for x in P[n]-(P[PA[n]] if PA[n] else 0)],children=[ix[c] for c in B if PA[c]==n]))
for x in J['nodes']:x['children'] or x.pop('children')
I=np.tile(np.eye(4,dtype='<f4'),(len(B),1,1));I[:,3,:3]=[-P[n] for n in B];J['skins'].append(dict(joints=list(range(len(B))),inverseBindMatrices=acc(I.reshape(-1,16),'MAT4',5126),skeleton=0))
for s,L in G.items():
    V,N,U,j,q=(np.concatenate(a) for a in zip(*L));im=Image.open(T[s]).convert('RGB') if s in T else Image.new('RGB',(8,8),(24,20,30));im.thumbnail((1024,1024));o=io.BytesIO();im.save(o,'PNG');J['images'].append(dict(bufferView=view(o.getvalue()),mimeType='image/png'));t=len(J['images'])-1;J['textures'].append(dict(source=t));J['materials'].append(dict(name=s,pbrMetallicRoughness=dict(baseColorTexture=dict(index=t))))
    V=V.astype('<f4');J['meshes'].append(dict(name=s,primitives=[dict(material=t,attributes=dict(POSITION=acc(V,'VEC3',5126,min=V.min(0).tolist(),max=V.max(0).tolist()),NORMAL=acc(N.astype('<f4'),'VEC3',5126),TEXCOORD_0=acc(U.astype('<f4'),'VEC2',5126),JOINTS_0=acc(j.astype('<u2'),'VEC4',5123),WEIGHTS_0=acc(q.astype('<f4'),'VEC4',5126)))]));J['nodes'].append(dict(name=s,mesh=t,skin=0));print(s,len(V)//3)
while len(b)%4:b.append(0)
J['scenes']=[dict(nodes=[0,*range(len(B),len(J['nodes']))])];J['buffers']=[dict(byteLength=len(b))];h=json.dumps(J).encode();h+=b' '*(-len(h)%4);open(O,'wb').write(b'glTF'+struct.pack('<II',2,28+len(h)+len(b))+struct.pack('<I',len(h))+b'JSON'+h+struct.pack('<I',len(b))+b'BIN\0'+bytes(b))
