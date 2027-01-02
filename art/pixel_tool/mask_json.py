"""Meshyで作った面(.glb、正面が+z)を、頭の骨に付ける形にする: python3 mask_json.py 面.glb 出力.json → 高さ1、中心が原点。色の絵は512に縮める。3つ目に face と書くと、顔(檻の中の白い顔)を別の部品に分ける"""
import sys,io,json,base64,numpy as np
from PIL import Image
from mocap import Glb
g=Glb(sys.argv[1]);j=g.j;V=[];U=[]
for m in j['meshes']:
    for p in m['primitives']:f=g.acc(p['indices'])[:,0];V.append(g.acc(p['attributes']['POSITION'])[f]);U.append(g.acc(p['attributes']['TEXCOORD_0'])[f])
V=np.concatenate(V).astype(float);U=np.concatenate(U).astype(float);a,b=V.min(0),V.max(0);V=(V-(a+b)/2)/(b-a)[1]
t=j['textures'][j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source'];v=j['bufferViews'][j['images'][t]['bufferView']];o=v.get('byteOffset',0);T=Image.open(io.BytesIO(g.b[o:o+v['byteLength']])).convert('RGB').resize((512,512),Image.LANCZOS);q=io.BytesIO();T.save(q,'PNG')
P={}
if len(sys.argv)>3:     # 顔を別の部品に分ける: 目と口の影も足して、小さなドット絵でも顔と分かるようにする
    T3=V.reshape(-1,3,3);c=T3.mean(1);k=((c[:,0]/.155)**2+((c[:,1]+.185)/.225)**2<1)&(c[:,2]>.2);U3=U.reshape(-1,3,2);P['face']=dict(v=T3[k].round(4).ravel().tolist(),uv=U3[k].round(4).ravel().tolist());F=T3[k].reshape(-1,3);V,U=T3[~k].reshape(-1,3),U3[~k].reshape(-1,2);D=[]
    def z(x,y):d=np.hypot(F[:,0]-x,F[:,1]-y);return F[d<.03][:,2].max()+.012
    def el(x,y,w,h,s=0):
        n=10;R=[(x+w*np.cos(a),y+h*np.sin(a)+s*(np.cos(a)*w)) for a in np.linspace(0,2*np.pi,n+1)];o=(x,y,z(x,y))
        for a,b in zip(R,R[1:]):D.extend([*o,a[0],a[1],z(*a),b[0],b[1],z(*b)])
    el(-.068,-.125,.05,.026,-.2);el(.068,-.125,.05,.026,.2);el(0,-.3,.045,.017);P['dark']=dict(v=np.round(D,4).tolist())
json.dump(dict(**P,v=V.round(4).ravel().tolist(),uv=U.round(4).ravel().tolist(),tex='data:image/png;base64,'+base64.b64encode(q.getvalue()).decode()),open(sys.argv[2],'w'));print(len(V)//3,(V.max(0)-V.min(0)).round(3))
