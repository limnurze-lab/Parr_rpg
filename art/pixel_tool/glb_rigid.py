"""背負った物(断頭台)が体と一緒にぐにゃっと曲がらないよう、その頂点を背骨1本に固く付ける: python3 glb_rigid.py 体.glb 出力.glb (glb_slim.py の後に使う)。形と色は変えない"""
import sys,json,struct,numpy as np
from mocap import Glb
g=Glb(sys.argv[1]);j=g.j;b=bytearray(g.b);nm=[j['nodes'][i]['name'].split(':')[-1] for i in j['skins'][0]['joints']];T=nm.index('Spine2')
a=j['meshes'][0]['primitives'][0]['attributes'];V=g.acc(a['POSITION']);x,y,z=abs(V[:,0]),V[:,1],V[:,2]
k=(z<-.085)&(y>.78)&~((x>.33)&(y<1.18));k|=(z<-.05)&(y>1.5)&(x>.1)
CT={5121:'u1',5123:'<u2',5126:'<f4'}
for n,v in(('JOINTS_0',[T,0,0,0]),('WEIGHTS_0',[1,0,0,0])):
    A=j['accessors'][a[n]];B=j['bufferViews'][A['bufferView']];o=B.get('byteOffset',0)+A.get('byteOffset',0);t=CT[A['componentType']];M=np.frombuffer(b,t,A['count']*4,o).reshape(-1,4).copy();M[k]=np.array(v)*(1 if n[0]=='J' or t=='<f4' else np.iinfo(t).max);b[o:o+M.nbytes]=M.tobytes()
J=json.dumps(j).encode();J+=b' '*(-len(J)%4);open(sys.argv[2],'wb').write(struct.pack('<4sIIII',b'glTF',2,28+len(J)+len(b),len(J),0x4E4F534A)+J+struct.pack('<II',len(b),0x4E4942)+bytes(b));print('固く付けた頂点',k.sum(),'/',len(k))
