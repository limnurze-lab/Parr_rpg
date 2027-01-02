"""使い方: python3 -I glb_trim.py 元.glb 出力.glb 動き1,動き2,... → 使う動きだけ残し、模様を1024に縮めた軽いGLBを作る"""
import struct,json,sys,io
from PIL import Image
f=open(sys.argv[1],'rb').read();n=struct.unpack('<I',f[12:16])[0];j=json.loads(f[20:20+n]);B=memoryview(f)[28+n:]
keep=set(sys.argv[3].split(','));j['animations']=[a for a in j['animations'] if a['name'] in keep];print('動き',len(j['animations']),'なし',keep-{a['name'] for a in j['animations']})
use={}
def acc(k):
    if k not in use:use[k]=len(use)
    return use[k]
for m in j['meshes']:
    for p in m['primitives']:p['attributes']={a:acc(k) for a,k in p['attributes'].items()};p['indices']=acc(p['indices'])
for s in j['skins']:s['inverseBindMatrices']=acc(s['inverseBindMatrices'])
for a in j['animations']:
    for s in a['samplers']:s['input']=acc(s['input']);s['output']=acc(s['output'])
A=[None]*len(use)
for k,i in use.items():A[i]=j['accessors'][k]
out=bytearray();V=[];seen={}
def put(d,o):
    while len(out)%4:out.append(0)
    V.append({**o,'buffer':0,'byteOffset':len(out),'byteLength':len(d)});out.extend(d);return len(V)-1
def raw(k):v=j['bufferViews'][k];s=v.get('byteOffset',0);return B[s:s+v['byteLength']],{q:v[q] for q in('target','byteStride') if q in v}
for a in A:
    k=a['bufferView']
    if k not in seen:seen[k]=put(*raw(k))
    a['bufferView']=seen[k]
for i in j['images']:
    im=Image.open(io.BytesIO(raw(i['bufferView'])[0])).convert('RGB').resize((1024,1024),Image.LANCZOS);q=io.BytesIO();im.save(q,'JPEG',quality=93);i['bufferView']=put(q.getvalue(),{});i['mimeType']='image/jpeg'
j['accessors']=A;j['bufferViews']=V;j['buffers']=[{'byteLength':len(out)}];h=json.dumps(j).encode();h+=b' '*(-len(h)%4);out+=b'\0'*(-len(out)%4)
open(sys.argv[2],'wb').write(b'glTF'+struct.pack('<II',2,28+len(h)+len(out))+struct.pack('<I',len(h))+b'JSON'+h+struct.pack('<I',len(out))+b'BIN\0'+bytes(out));print(len(out)//1000,'KB')
