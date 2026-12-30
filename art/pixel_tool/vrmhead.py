"""VRoidで作った頭(顔・目・髪)をVRM 0.0から取り出し、大剣の子の寸法(cm・前が+z)に合わせる。HEAD=ファイル"""
import json,struct,io,numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
FT=[]     # 表情の差分: load()が返す顔の部品と同じ並び。[(材質名, {表情名: 頂点の動き(cm)}), ...]
def load(f,eye_y,eye_z,chin):
    """→ 顔の部品[(頂点,面,模様座標,模様番号,種類)], 動かない髪, 長い髪の束, 模様{番号:画像}"""
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    def acc(k):
        a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];d=np.dtype(t).itemsize;return np.ndarray((a['count'],w),t,B,v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride') or w*d,d))
    def img(ti):v=j['bufferViews'][j['images'][j['textures'][ti]['source']]['bufferView']];s=v.get('byteOffset',0);return Image.open(io.BytesIO(B[s:s+v['byteLength']])).convert('RGBA')
    def mor(k,n):     # 差分は、動く頂点だけを持つ形(sparse)の場合がある
        a=j['accessors'][k];d=acc(k).copy() if 'bufferView' in a else np.zeros((n,3));q=a.get('sparse')
        if q:
            g=lambda e,t,w:np.frombuffer(B,t,q['count']*w,j['bufferViews'][e['bufferView']].get('byteOffset',0)+e.get('byteOffset',0));d[g(q['indices'],{5125:'<u4',5123:'<u2',5121:'u1'}[q['indices']['componentType']],1).astype(int)]=g(q['values'],'<f4',3).reshape(-1,3)
        return d*[-1.,1,-1]
    G=[];T={};MO={}
    for m in j['meshes']:
        for p in m['primitives']:
            mt=j['materials'][p['material']];k=mt['name'];ti=mt['pbrMetallicRoughness']['baseColorTexture']['index'];v=acc(p['attributes']['POSITION'])*[-1.,1,-1];ix=acc(p['indices']).ravel().astype(int).reshape(-1,3);uv=acc(p['attributes']['TEXCOORD_0']).astype(float);kd='hair' if 'HAIR' in k else 'skin' if 'Body' in k else 'line' if 'line' in k or 'lash' in k or 'Brow' in k else 'eye' if '_EYE' in k else 'face'
            if m['name'].startswith('Body'):
                if kd!='skin':continue
                ix=ix[(v[ix][:,:,1].min(1)>1.325)&(abs(v[ix][:,:,0]).max(1)<.06)]
            tn=(p.get('extras') or m.get('extras') or {}).get('targetNames',[]);MO[len(G)]={a:mor(x['POSITION'],len(v)) for a,x in zip(tn,p.get('targets',[]))};G.append([v,ix,uv,ti,kd,k]);T[ti]=img(ti)
            if 'Brow' in k:     # 眉は白髪に合わせた色にする
                q=np.array(T[ti]).astype(float);l=q[...,:3].mean(-1,keepdims=True)/255;q[...,:3]=np.array([150,130,160])*(.75+.5*l);T[ti]=Image.fromarray(np.clip(q,0,255).astype(np.uint8))
    ir=next(g for g in G if 'Iris' in g[5]);iy=ir[0][np.unique(ir[1])].mean(0);sk=next(g for g in G if 'Face_00_SKIN' in g[5]);x=sk[0][np.unique(sk[1])];c=x[(abs(x[:,0])<.015)&(x[:,2]>.055)][:,1].min()
    s=float(np.clip((eye_y-chin)/(iy[1]-c),88,104));off=np.array([0,chin-c*s+.2,eye_z-iy[2]*s]);face=[];still=[];lock=[];FT.clear()
    for gi,(v,ix,uv,ti,kd,k) in enumerate(G):
        v=v*s+off
        if kd!='hair':u,iv=np.unique(ix,return_inverse=True);face.append((v[u],iv.reshape(-1,3),uv[u],ti,kd));FT.append((k,{a:(x[u]*s) for a,x in MO[gi].items() if abs(x[u]).max()>1e-6}));continue
        w,q=np.unique(np.round(v,3),axis=0,return_inverse=True);g=q.ravel()[ix];_,l=connected_components(coo_matrix((np.ones(len(g)*2),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),(len(w),)*2));l=l[g[:,0]]
        for i in np.unique(l):     # 左右にまたがる束は、左右に分けて揺らす
            k=l==i;x=v[ix[k]];lo=x[:,:,1].mean(1)<1.40*s+off[1];cx=x[:,:,0].mean(1)
            if lo.any() and cx[lo].min()<-4 and cx[lo].max()>4:l[np.where(k)[0][cx>0]]=l.max()+1
        for i in np.unique(l):
            u,iv=np.unique(ix[l==i],return_inverse=True);P=(v[u],iv.reshape(-1,3),uv[u],ti)
            (lock if P[0][:,1].min()<1.36*s+off[1] else still).append(P)
    return face,still,lock,T
