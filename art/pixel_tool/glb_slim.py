"""Meshyの体を軽くする(動きと法線の絵を捨て、色の絵を縮める)。頭を別の物に差し替える時は、頭の骨に付いた面を外す: python3 glb_slim.py 元.glb 出力.glb [nohead]"""
import sys,io,json,struct,numpy as np
from PIL import Image
from mocap import Glb
g=Glb(sys.argv[1]);j=g.j;cut='nohead' in sys.argv;out=bytearray();BV=[];AC=[]
def put(b,**k):
    while len(out)%4:out.append(0)
    BV.append(dict(buffer=0,byteOffset=len(out),byteLength=len(b)));out.extend(b);return len(BV)-1
def raw(i):return g.acc(i)
CT={5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'}
def acc(i,a=None):
    A={k:v for k,v in j['accessors'][i].items() if k!='bufferView' and k!='byteOffset'};a=(raw(i) if a is None else a);A['count']=len(a);A['bufferView']=put(np.ascontiguousarray(a).astype(CT[A['componentType']]).tobytes());AC.append(A);return len(AC)-1
sk=j['skins'][0];nm=[j['nodes'][n]['name'] for n in sk['joints']];hd=next(i for i,n in enumerate(nm) if n.endswith('Head'))
for m in j['meshes']:
    for p in m['primitives']:
        f=raw(p['indices'])[:,0].reshape(-1,3);a=p['attributes']
        if cut:
            w=(raw(a['WEIGHTS_0'])*(raw(a['JOINTS_0'])==hd)).sum(1);k=~(w[f]>.5).all(1);print('頭の面を外す',(~k).sum(),'/',len(k));f=f[k]
        p['indices']=acc(p['indices'],f.reshape(-1,1));p['attributes']={k:acc(v) for k,v in a.items() if k in('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')}
sk['inverseBindMatrices']=acc(sk['inverseBindMatrices']);M=j['materials'][0]['pbrMetallicRoughness'];t=j['textures'][M['baseColorTexture']['index']];v=j['bufferViews'][j['images'][t['source']]['bufferView']];o=v.get('byteOffset',0)
q=io.BytesIO();Image.open(io.BytesIO(g.b[o:o+v['byteLength']])).convert('RGB').resize((1024,1024),Image.LANCZOS).save(q,'PNG')
j['images']=[dict(bufferView=put(q.getvalue()),mimeType='image/png')];j['textures']=[dict(source=0)];j['materials'][0]=dict(name='m',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0)));j.pop('animations',0);j.pop('extensionsUsed',0);j.pop('extensionsRequired',0);j['accessors']=AC;j['bufferViews']=BV
while len(out)%4:out.append(0)
j['buffers']=[dict(byteLength=len(out))];J=json.dumps(j).encode();J+=b' '*(-len(J)%4);open(sys.argv[2],'wb').write(struct.pack('<4sIIII',b'glTF',2,28+len(J)+len(out),len(J),0x4E4F534A)+J+struct.pack('<II',len(out),0x4E4942)+out)
