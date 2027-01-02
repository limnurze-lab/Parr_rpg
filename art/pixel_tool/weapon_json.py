"""Meshyで作った得物(.glb、長い方がx)を、剣の差し替え用の形にする: python3 weapon_json.py 得物.glb 出力.json 刃の根元(0〜1) [flip] → 長さ1、中心が原点、x=握り→先、y=幅、z=厚み。flip=握りが+x側にある時、y軸まわりに半回転"""
import sys,io,json,base64,numpy as np
from PIL import Image
from mocap import Glb
g=Glb(sys.argv[1]);j=g.j;V=[];U=[]
for m in j['meshes']:
    for p in m['primitives']:f=g.acc(p['indices'])[:,0];V.append(g.acc(p['attributes']['POSITION'])[f]);U.append(g.acc(p['attributes']['TEXCOORD_0'])[f])
V=np.concatenate(V).astype(float);U=np.concatenate(U).astype(float);a,b=V.min(0),V.max(0);V=(V-(a+b)/2)/(b-a)[0]
if 'flip' in sys.argv:V=V*[-1,1,-1]
k=V[:,0]<float(sys.argv[3])-.5;V[:,1]-=np.median(V[k][:,1])     # 握りの中心を軸に合わせる
t=j['textures'][j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source'];v=j['bufferViews'][j['images'][t]['bufferView']];o=v.get('byteOffset',0);T=Image.open(io.BytesIO(g.b[o:o+v['byteLength']])).convert('RGB').resize((512,512),Image.LANCZOS);q=io.BytesIO();T.save(q,'PNG')
json.dump(dict(v=V.round(4).ravel().tolist(),uv=U.round(4).ravel().tolist(),guard=float(sys.argv[3])-.5,tex='data:image/png;base64,'+base64.b64encode(q.getvalue()).decode()),open(sys.argv[2],'w'));print(len(V)//3,V.min(0),V.max(0))
