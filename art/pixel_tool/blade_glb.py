"""素材の体に付いている剣(別の部品)を、blade_json.js と同じ並びの形にする: python3 blade_glb.py 体.glb 部品名 出力.json"""
import sys,io,json,base64,numpy as np
from PIL import Image
from mocap import Glb
g=Glb(sys.argv[1]);j=g.j;n=next(x for x in j['nodes'] if x.get('name')==sys.argv[2]);V=[];U=[]
for p in j['meshes'][n['mesh']]['primitives']:f=g.acc(p['indices'])[:,0];V.append(g.acc(p['attributes']['POSITION'])[f]);U.append(g.acc(p['attributes']['TEXCOORD_0'])[f]);mt=p['material']
V=np.concatenate(V).astype(float);U=np.concatenate(U).astype(float);pc=lambda P:np.linalg.svd(P-P.mean(0),full_matrices=False)[2]
X=pc(np.unique(V.round(5),axis=0))[0]
for _ in range(4):     # 部品は斜めに置かれていることがあるので、刃だけの主軸を長さの向きにする。鍔(一番太い所)に近い端が柄
    x=V@X;e=np.linspace(x.min(),x.max(),41);R=V-np.outer(x,X);w=[np.linalg.norm(np.ptp(R[(x>=c)&(x<=d)],0)) if ((x>=c)&(x<=d)).sum()>1 else 0 for c,d in zip(e,e[1:])];i=int(np.argmax(w))
    if i>19:X=-X;continue
    bl=np.unique(V[x>e[i+1]+.12*(e[-1]-e[0])].round(5),axis=0);c=bl.mean(0);Z=pc(bl);X=Z[0]*np.sign(Z[0]@X)
Y=Z[1];V=np.c_[V@X,(V-c)@Y,(V-c)@np.cross(X,Y)];L=np.ptp(V[:,0]);V[:,0]-=(V[:,0].min()+V[:,0].max())/2;V/=L;z=np.ptp(V,0);k=slice(None)
t=j['textures'][j['materials'][mt]['pbrMetallicRoughness']['baseColorTexture']['index']]['source'];v=j['bufferViews'][j['images'][t]['bufferView']];o=v.get('byteOffset',0);T=Image.open(io.BytesIO(g.b[o:o+v['byteLength']])).convert('RGB');T.thumbnail((512,512));q=io.BytesIO();T.save(q,'PNG')
json.dump(dict(v=V.round(4).ravel().tolist(),uv=U.round(4).ravel().tolist(),guard=(i+.5)/40-.5,tex='data:image/png;base64,'+base64.b64encode(q.getvalue()).decode()),open(sys.argv[3],'w'));print(len(V)//3,z[k].round(3),'鍔',(i+.5)/40-.5)
