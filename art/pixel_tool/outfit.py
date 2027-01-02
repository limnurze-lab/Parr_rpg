"""衣装まで着せたGLBを、VRoidの子と同じ読み方ができる形にする(元のファイルは変えない)。色だけの材質には1色の絵、UVの無い面にはUVを足し、揺れる骨の根元を書き込む
python3 outfit.py 元.glb 出力.glb 骨の名前の頭 金の材質,.. [骨なら何でも固定したい名前,..]"""
import json,struct,io,sys,numpy as np
from PIL import Image
a,o,PRE,GOLD=sys.argv[1:5];FIX=(sys.argv[5] if len(sys.argv)>5 else '-').split(',')
b=open(a,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=bytearray(b[28+n:]);N=j['nodes'];par={c:i for i,x in enumerate(N) for c in x.get('children',[])}
def view(d):
    while len(B)%4:B.append(0)
    j['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=len(d)));B.extend(d);return len(j['bufferViews'])-1
for m in j['materials']:
    p=m['pbrMetallicRoughness'];nm=m['name'];st='N00_' not in nm
    if 'baseColorTexture' not in p:
        c=np.array(p['baseColorFactor'][:3]);c=np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055);q=io.BytesIO();Image.new('RGB',(8,8),tuple(int(v*255+.5) for v in c)).save(q,'PNG')
        j['images'].append(dict(bufferView=view(q.getvalue()),mimeType='image/png',name=nm));j['textures'].append(dict(source=len(j['images'])-1));p['baseColorTexture']=dict(index=len(j['textures'])-1)
    if st:m['name']='SKIN' if nm=='BackTone' else ('GOLD_' if nm in GOLD.split(',') else 'CLOTH_')+nm
for m in j['meshes']:
    for p in m['primitives']:
        if 'TEXCOORD_0' not in p['attributes']:k=j['accessors'][p['attributes']['POSITION']]['count'];j['accessors'].append(dict(bufferView=view(np.full((k,2),.5,'<f4').tobytes()),componentType=5126,count=k,type='VEC2'));p['attributes']['TEXCOORD_0']=len(j['accessors'])-1
r=[i for i,x in enumerate(N) if ('Hair1_' in x.get('name','') or x.get('name','').startswith(PRE) and x['name'].endswith('_1')) and x['name'] not in FIX]
print([N[i]['name']+'<'+N[par[i]]['name'] for i in r])
j['extensions']={'VRM':{'secondaryAnimation':{'boneGroups':[{'bones':r}]}}}
while len(B)%4:B.append(0)
j['buffers'][0]['byteLength']=len(B);h=json.dumps(j).encode();h+=b' '*(-len(h)%4);open(o,'wb').write(b'glTF'+struct.pack('<II',2,28+len(h)+len(B))+struct.pack('<I',len(h))+b'JSON'+h+struct.pack('<I',len(B))+b'BIN\0'+bytes(B))
