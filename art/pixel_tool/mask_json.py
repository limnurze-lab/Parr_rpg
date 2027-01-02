"""Meshyで作った面(.glb、正面が+z)を、頭の骨に付ける形にする: python3 mask_json.py 面.glb 出力.json → 高さ1、中心が原点。色の絵は512に縮める"""
import sys,io,json,base64,numpy as np
from PIL import Image
from mocap import Glb
g=Glb(sys.argv[1]);j=g.j;V=[];U=[]
for m in j['meshes']:
    for p in m['primitives']:f=g.acc(p['indices'])[:,0];V.append(g.acc(p['attributes']['POSITION'])[f]);U.append(g.acc(p['attributes']['TEXCOORD_0'])[f])
V=np.concatenate(V).astype(float);U=np.concatenate(U).astype(float);a,b=V.min(0),V.max(0);V=(V-(a+b)/2)/(b-a)[1]
t=j['textures'][j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source'];v=j['bufferViews'][j['images'][t]['bufferView']];o=v.get('byteOffset',0);T=Image.open(io.BytesIO(g.b[o:o+v['byteLength']])).convert('RGB').resize((512,512),Image.LANCZOS);q=io.BytesIO();T.save(q,'PNG')
json.dump(dict(v=V.round(4).ravel().tolist(),uv=U.round(4).ravel().tolist(),tex='data:image/png;base64,'+base64.b64encode(q.getvalue()).decode()),open(sys.argv[2],'w'));print(len(V)//3,(V.max(0)-V.min(0)).round(3))
