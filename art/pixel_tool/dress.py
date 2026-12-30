"""着せ替えの試験: 別のモデルの服だけを取り出し、体型の違う共通の素体に合わせて着せる(見本はCC0のVita)
使い方: VITA=Vita.vrm BODY=素体.glb UAL2=.. KK=.. MOTION=anim6 python3 dress.py three.min.js 作業フォルダ [コマ名_番号 ...]
LOOK=reaper のように書くと、塗り替えと追加の飾りをそのファイルから読む(なければVitaの服のまま)
手順: 骨の位置と長さをそろえる → 服を素体の表面まで動かす(隣同士でならす) → 素体の骨の重みを移す → 服の下に隠れる体を消す"""
import os,importlib,numpy as np
import vita as M
from vita import V,unit
GV,OV=M.G,M.O;PAL={k:getattr(M,k) for k in('BLACK','GOLD_','GLOW','IVORY','HAIRHI')};EX=M.extras;bv=lambda n:OV['J_Bip_'+n]
LK=importlib.import_module(os.environ['LOOK']) if os.environ.get('LOOK') else None
CL=[];HD=[]     # 服 / 頭と髪
MP={m['name']:m['textureProperties'].get('_MainTex') for m in GV.j['extensions']['VRM']['materialProperties']}
for i,x in enumerate(GV.n):
    if 'mesh' not in x:continue
    J=[GV.n[j]['name'].replace('J_Bip_','') for j in GV.j['skins'][x['skin']]['joints']]
    for p in GV.j['meshes'][x['mesh']]['primitives']:
        mt=GV.j['materials'][p['material']]['name'];a=p['attributes']
        if 'HAIR_03' in mt or 'EyeExtra' in mt:continue
        ix=GV.acc(p['indices'])[:,0].astype(int);u,f=np.unique(ix,return_inverse=True);v=GV.acc(a['POSITION']).astype(float)[u];w=GV.acc(a['WEIGHTS_0']).astype(float)[u];w/=w.sum(1,keepdims=True)
        kind='hair' if 'HAIR' in mt else 'cloth' if 'Body' in mt or 'CLOTH' in mt else 'eye' if 'Iris' in mt else 'raw';M.recolor(MP[mt],kind)
        q=dict(v=M.tidy(v) if kind=='hair' else v,f=f.ravel().reshape(-1,3),uv=GV.acc(a['TEXCOORD_0']).astype(float)[u],t=MP[mt],w=w,j=GV.acc(a['JOINTS_0']).astype(int)[u],J=J,mt=mt)
        if x['name']!='Body' or 'HairBack' in mt or v[:,1].min()>1.45:q['id']=4 if kind=='hair' else 9;HD.append(q)
        else:q['id']=2;q['shoe']=v[:,1].max()<.19;q['shell']='Body' in mt and not q['shoe'];CL.append(q)
# 服の絵から肌の部分を抜く
for t in{q['t'] for q in CL}:
    o=GV.j['bufferViews'][GV.j['images'][t]['bufferView']];s=o.get('byteOffset',0);import io;from PIL import Image
    raw=np.array(Image.open(io.BytesIO(GV.b[s:s+o['byteLength']])).convert('RGBA'),float)/255;c=raw[...,:3]
    if LK:M.TEX[t]=LK.paint(raw,[q for q in CL if q['t']==t][0]['mt']);continue
    cool=(c[...,2]>c[...,0]+.03)|(c[...,1]>c[...,0]+.005);TX=M.TEX[t];TX[...,3]=np.where(cool,TX[...,3],0)
if LK:
    LK.cut(CL)
    if hasattr(LK,'head'):HD[:]=LK.head(HD)     # 使う髪だけ残す
    for t in{q['t'] for q in HD if q['id']==4}:M.TEX[t]=LK.hair(np.array(Image.open(io.BytesIO((lambda o:GV.b[o.get('byteOffset',0):o.get('byteOffset',0)+o['byteLength']])(GV.j['bufferViews'][GV.j['images'][t]['bufferView']]))).convert('RGBA'),float)/255)
if LK and hasattr(LK,'vhead') and os.environ.get('SHEAD'):HD[:]=LK.vhead(os.environ['SHEAD'],M,bv('C_Head'))     # VRoidで作った頭に差し替える
import holy as H
from scipy.spatial import cKDTree
import scipy.sparse as sp
for k,v in PAL.items():setattr(M,k,v)
W=H.weights(H.v0,H.F0)[0];R=np.array([H.RR[k] for k in H.BN]);oT=np.array([H.O[k] for k in H.BN]);rj=np.array([H.RJ[k] for k in H.BN])
BT=np.einsum('vk,kij,vj->vi',W,R,H.v0)+W@(oT-np.einsum('kij,kj->ki',R,rj));NT=H.nrm(BT,H.F0);KT=cKDTree(BT);LM=W[:,[H.IX[k] for k in H.BN if k[0]=='L']].sum(1);RM=W[:,[H.IX[k] for k in H.BN if k[0]=='R']].sum(1)
SEG={'C_Hips':'C_Spine','C_Spine':'C_Chest','C_Chest':'C_UpperChest','C_UpperChest':'C_Neck','C_Neck':'C_Head'}
for n in 'LR':SEG.update({n+'_UpperArm':n+'_LowerArm',n+'_LowerArm':n+'_Hand',n+'_UpperLeg':n+'_LowerLeg',n+'_LowerLeg':n+'_Foot'})
def bone(n):
    """見本の骨から素体の骨への、向きと長さの変換"""
    if n.startswith('J_Sec'):n='C_Hips'
    n={'L_ToeBase':'L_Foot','R_ToeBase':'R_Foot'}.get(n,n)
    if n not in H.O:n='C_Hips' if n=='Root' else 'C_Head' if 'Head' in n or 'Face' in n or 'Hair' in n else n
    if n not in H.O:return bone('L_Hand' if n[0]=='L' else 'R_Hand')
    if n in SEG:
        m=SEG[n];d0=bv(m)-bv(n);d1=H.O[m]-H.O[n];rr=1.0 if 'Leg' in n or 'Arm' in n else 1.15;l=np.linalg.norm(d1)/np.linalg.norm(d0);up=V(0,0,-1);return M.fr(d1,up)@np.diag([l,rr,rr])@M.fr(d0,up).T if 'C_' not in n else np.diag([rr,(d1[1]/d0[1]),rr]),bv(n),H.O[n]
    if n.endswith('_Foot'):return M.fr(H.TB,V(0,1,0))@M.fr(bv(n[0]+'_ToeBase')-bv(n),V(0,1,0)).T*.92,bv(n),H.O[n]
    return np.eye(3),bv(n),H.O[n]
def edges(f,n):e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr();A=((A+A.T)>0).astype(float);return sp.diags(1/np.maximum(1,np.asarray(A.sum(1)).ravel()))@A
def near(x,n=None,k=12):
    """一番近い素体の表面。向きの合わない面(反対側の脚など)は選ばない"""
    d,i=KT.query(x,k=k)
    if n is None:return i[:,0]
    c=d+.05*(1-(NT[i]*n[:,None]).sum(-1));return i[np.arange(len(x)),c.argmin(1)]
for q in CL:
    A,o,t=[np.array(z) for z in zip(*[bone(n) for n in q['J']])];w=np.zeros((len(q['v']),len(q['J'])));np.add.at(w,(np.arange(len(w))[:,None],q['j']),q['w']);q['x0']=np.einsum('vk,kij,vj->vi',w,A,q['v'])+w@(t-np.einsum('kij,kj->ki',A,o));q['hang']=w[:,[n.startswith('J_Sec') for n in q['J']]].sum(1)
sh=[q for q in CL if q['shell']]
for q in sh:
    x=q['x0'].copy();u,iv=np.unique(np.round(q['v'],4),axis=0,return_inverse=True);iv=iv.ravel();f=iv[q['f']];X=np.zeros((len(u),3));X[iv]=x;A=edges(f,len(u))
    for it in range(14):
        n=H.nrm(X,f);i=near(X,n);D=BT[i]+NT[i]*.009-X
        for _ in range(max(0,10-it)):D=.4*D+.6*(A@D)
        X=X+D
        if it<11:X=.8*X+.2*(A@X)
    q['x']=X[iv]
P0=np.vstack([q['x0'] for q in sh]);DD=np.vstack([q['x']-q['x0'] for q in sh]);K0=cKDTree(P0)
for q in CL:
    if q['shell']:continue
    if q['shoe']:q['x']=q['x0']+V(0,.016,0);continue
    d,i=K0.query(q['x0'],k=16);g=np.exp(-(d/(d[:,:1]+.02))**2)+1e-9;x=q['x0']+(DD[i]*g[...,None]).sum(1)/g.sum(1)[:,None]     # 近くの服と同じだけ動かす
    d0,j0=K0.query(q['x0']);gap=np.clip(d0*.5,.010,.018)
    for _ in range(4):i=near(x);s=((x-BT[i])*NT[i]).sum(1);x=x+NT[i]*np.clip(gap-s,0,.08)[:,None]*(abs(s)<.09)[:,None]
    q['x']=x
def cover(q):   # 絵の色が付いている頂点か
    T=M.TEX[q['t']];h,w=T.shape[:2];return T[(np.clip(q['uv'][:,1]%1,0,.999)*h).astype(int),(np.clip(q['uv'][:,0]%1,0,.999)*w).astype(int),3]>.5
CX=np.vstack([q['x'] for q in CL if q['shell']]);CO=np.concatenate([cover(q) for q in CL if q['shell']]);d,i=cKDTree(CX).query(BT,k=5);hid=(d[:,0]<.045)&(CO[i].sum(1)>=4);foot=H.v0[:,1]<.13;hid|=foot;head=H.v0[:,1]>1.715
keep=~(hid[H.F0].any(1)|foot[H.F0].any(1)|head[H.F0].any(1));H.PIECES.clear();H.add(H.v0,H.F0[keep],H.SKIN,W,1)
Ri=np.linalg.inv(R)
for q in CL:
    if H.SIRO and 'Tops' in q['mt']:   # 袖口のひらひらは、手首で跳ねて見えるので締める
        for n in 'LR':h_=H.O[n+'_Hand'];x=q['x'];m=abs(x[:,0])>abs(h_[0])-.09;m&=x[:,0]*h_[0]>0;d=x[m]-h_;r=np.hypot(d[:,1],d[:,2]);k=np.minimum(1,(.036+.35*np.minimum(r,.062))/np.maximum(r,1e-6));d[:,1:]*=k[:,None];x[m]=h_+d
    i=near(q['x']);w=W[i].copy()
    if q['shoe']:w[:]=0;w[np.arange(len(w)),[H.IX['L_Foot' if a<0 else 'R_Foot'] for a in q['x'][:,0]]]=1
    else:
        d=KT.query(q['x'])[0];far=np.clip((d-.03)/.05,0,1)[:,None];hp=np.zeros(len(H.BN));hp[H.IX['C_Hips']]=1;low=(q['x'][:,1]<1.15)[:,None];w=np.where(low,w*(1-far)+hp*far,w)
    if H.SIRO and 'Tops' in q['mt']:   # 袖口は手のひらではなく前腕に付いて動く
        for n in 'LR':h=[H.IX[k] for k in H.BN if k==n+'_Hand' or k[:2]==n+'_' and k[-1] in '123'];w[:,H.IX[n+'_LowerArm']]+=w[:,h].sum(1);w[:,h]=0
    q['W']=w;s=((q['x']-BT[i])*NT[i]).sum(1);q['pen']=(s<0)&(d_:=KT.query(q['x'])[0]<.05) if not q['shoe'] else np.zeros(len(w),bool)
if LK:LK.finish(CL,H,M,W,keep)
STAT={q['mt']+('/'+str(k)):(len(q['x']),int(q['pen'].sum())) for k,q in enumerate(CL)}
def body(P):
    out=[];A=np.array([P['T']['J_Bip_'+k][0] for k in H.BN]);t=np.array([P['T']['J_Bip_'+k][2] for k in H.BN]);b=t-np.einsum('kij,kj->ki',A,oT)
    for q in CL:
        x=np.einsum('vk,kij,vj->vi',q['W'],A,q['x'])+q['W']@b;x=LK.drape(q,x,P,H,M) if LK else x;n=H.nrm(x,q['f']);out.append((x[q['f']].reshape(-1,3),n[q['f']].reshape(-1,3),q['uv'][q['f']].reshape(-1,2),q['t'],2))
    a,o,t_=P['T']['J_Bip_C_Head']
    for q in HD:x=((q['v']-bv('C_Head'))*(LK.HEAD if LK else 1)+V(0,.040,0))@a.T+t_;x=LK.sway(q,x,P,M) if 'low' in q else x;n=H.nrm(x,q['f']);out.append((x[q['f']].reshape(-1,3),n[q['f']].reshape(-1,3),q['uv'][q['f']].reshape(-1,2),q['t'],q['id']))
    return out
DECO=os.environ.get('DECO','1')=='1'
def extras(P,ph):
    A,b=H.mats(P);out=[]
    for v,f,c,w,i in H.PIECES:x=np.einsum('vk,kij,vj->vi',w,A,v)+w@b;n=H.nrm(x,f);out.append((x[f].reshape(-1,3),n[f].reshape(-1,3),np.repeat(c,3,0),i))
    if LK:return out+LK.extras(P,ph,H,M)
    e=EX(P,ph);nb=len(M.blade(P['grip'],P['d'],P['flat']))
    if DECO:return out+e
    return out+[z for k,z in enumerate(e) if k<nb or z[3]==4]   # 剣と髪だけ
M.body=body;M.extras=extras
if __name__=='__main__':print(STAT);M.main()
