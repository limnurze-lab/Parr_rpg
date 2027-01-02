"""VRM(VRoid)から長い髪の束だけを取り出す。HAIR=ファイル。AvatarSample_B は pixiv のサンプル(CC0ではないが改変・商用可)"""
import json,struct,io,numpy as np
from PIL import Image
def load(f,big=1200):
    """(頂点,面,模様座標)の束の並びと、髪の模様。前が-z、mのまま"""
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    def acc(k):
        a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];d=np.dtype(t).itemsize;return np.ndarray((a['count'],w),t,B,v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride') or w*d,d))
    o=[];im=None
    for m in j['meshes']:
        if not m['name'].startswith('Hair'):continue
        for p in m['primitives']:
            ix=acc(p['indices']).ravel().astype(int)
            if len(ix)<big:continue
            u,iv=np.unique(ix,return_inverse=True);o.append((acc(p['attributes']['POSITION'])[u].astype(float),iv.reshape(-1,3),acc(p['attributes']['TEXCOORD_0'])[u].astype(float)));im=j['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']['index']
    v=j['bufferViews'][j['images'][j['textures'][im]['source']]['bufferView']];s=v.get('byteOffset',0);return o,Image.open(io.BytesIO(B[s:s+v['byteLength']])).convert('RGBA')
