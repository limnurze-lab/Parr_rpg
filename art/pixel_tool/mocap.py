"""glTF(.glb)の人物モデルと動きを読む。座標は model.py と同じ向き(敵が-z、右が+x)に直して返す"""
import json,struct,numpy as np
T={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def qm(q):
    x,y,z,w=np.moveaxis(np.asarray(q,float),-1,0);return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(np.shape(q)[:-1]+(3,3))
class Glb:
    def __init__(s,f):
        b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];s.j=json.loads(b[20:20+n]);s.b=b[28+n:];s.n=s.j['nodes'];s.name={x.get('name'):i for i,x in enumerate(s.n)}
        s.par={c:i for i,x in enumerate(s.n) for c in x.get('children',[])};s.an={a['name']:a for a in s.j.get('animations',[])}
    def acc(s,i):
        a=s.j['accessors'][i];v=s.j['bufferViews'][a['bufferView']];t=np.dtype(T[a['componentType']]);k=N[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',0) or t.itemsize*k
        r=np.lib.stride_tricks.as_strided(np.frombuffer(s.b,t,offset=o,count=((a['count']-1)*st)//t.itemsize+k),(a['count'],k),(st,t.itemsize)).copy()
        return r.astype(float)/np.iinfo(t).max if a.get('normalized') else r
    def tracks(s,name):
        o={};a=s.an[name]
        for c in a['channels']:
            m=a['samplers'][c['sampler']];v=s.acc(m['output']).astype(float);v=v[1::3] if m.get('interpolation')=='CUBICSPLINE' else v;o[c['target']['node'],c['target']['path']]=(s.acc(m['input'])[:,0],v)
        return o
    def dur(s,name):return max(t[-1] for t,_ in s.tracks(name).values())
    def world(s,tr=None,t=0,src=None):
        """全ての骨の行列。srcを渡すと、別モデルの動き(同じ骨の名前)を当てる"""
        W={};val={}
        for (n,p),(k,v) in (tr or {}).items():
            nm=src.n[n]['name'] if src else s.n[n].get('name');i=min(max(np.searchsorted(k,t)-1,0),max(len(k)-2,0));u=np.clip((t-k[i])/(k[i+1]-k[i]),0,1) if len(k)>1 else 0;a=v[i];b=v[min(i+1,len(v)-1)]
            if p=='rotation':b=b if a@b>=0 else -b;x=a+(b-a)*u;x/=np.linalg.norm(x)
            else:x=a+(b-a)*u
            if p=='translation' and src and nm not in('root','pelvis'):continue
            val[nm,p]=x
        def go(i):
            if i in W:return W[i]
            x=s.n[i];nm=x.get('name');M=np.eye(4)
            if 'matrix' in x:M=np.array(x['matrix'],float).reshape(4,4).T
            else:M[:3,:3]=qm(val.get((nm,'rotation'),x.get('rotation',[0,0,0,1])))*np.array(val.get((nm,'scale'),x.get('scale',[1,1,1])));M[:3,3]=val.get((nm,'translation'),x.get('translation',[0,0,0]))
            W[i]=go(s.par[i])@M if i in s.par else M;return W[i]
        F=np.diag([-1,1,-1,1.]);return {s.n[i].get('name'):F@go(i) for i in range(len(s.n))}
    def skin(s,W):
        sk=s.j['skins'][0];B=s.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);J=np.array([W[s.n[j]['name']] for j in sk['joints']])@B;o=[]
        for p in s.j['meshes'][0]['primitives']:
            a=p['attributes'];v=s.acc(a['POSITION']);nn=s.acc(a['NORMAL']);M=np.einsum('vk,vkij->vij',s.acc(a['WEIGHTS_0']),J[s.acc(a['JOINTS_0']).astype(int)]);P=np.einsum('vij,vj->vi',M[:,:3,:3],v)+M[:,:3,3];Q=np.einsum('vij,vj->vi',M[:,:3,:3],nn);f=s.acc(p['indices'])[:,0].astype(int);o.append((P[f],Q[f],p.get('material',0)))
        return o
def euler(R):return np.degrees([np.arctan2(R[0,2],R[2,2]),np.arcsin(np.clip(-R[1,2],-1,1)),np.arctan2(R[1,0],R[1,1])])
def to_pose(W,W0,B,rot,unit,stance=.75,off=(.08,0,0)):
    """取り込んだ骨の姿勢を、主人公のポーズ(辞書)に変える。stance=足幅の倍率。手足は体格の違いに合わせて長さを直す"""
    p=lambda n:W[n][:3,3];nr=lambda M:M[:3,:3]/np.linalg.norm(M[:3,:3],axis=0);d=lambda n:nr(W[n])@nr(W0[n]).T;l=lambda a,b:np.linalg.norm(W0[a][:3,3]-W0[b][:3,3]);off=np.array(off,float)
    s=2*B['leg']/(l('thigh_r','calf_r')+l('calf_r','foot_r'));g=lambda v:np.array([v[0]*s*stance,v[1]*s,v[2]*s*stance]);H=np.array([p('pelvis')[0]*s,p('pelvis')[1]*s,p('pelvis')[2]*s])+off;q={}
    e=[euler(d(n)) for n in('pelvis','spine_03','Head')];q['hipR'],q['chestR'],q['headR']=map(tuple,e);ch=unit(p('neck_01')-p('pelvis'))*.37;q['hip']=tuple(H-[0,B['lift'],0]);q['chest']=tuple(ch);q['waist']=(0,0,0);Rc=rot(*e[1]);k=.555/(l('upperarm_r','lowerarm_r')+l('lowerarm_r','hand_r'))
    for n,t,sg in(('L','_l',-1),('R','_r',1)):
        sh=H+ch+Rc@np.array([sg*B['shoulder'],.115,0]);q['hand'+n]=tuple(sh+(p('hand'+t)-p('upperarm'+t))*k-[0,B['lift'],0]);q['elb'+n]=tuple(unit(p('lowerarm'+t)-(p('upperarm'+t)+p('hand'+t))/2+1e-6))
        f=g(p('foot'+t))+off;q['foot'+n]=(f[0],max(.08,f[1]-.02),f[2]);q['knee'+n]=tuple(unit(p('calf'+t)-(p('thigh'+t)+p('foot'+t))/2+1e-6));q['toe'+n]=tuple(unit(p('ball'+t)-p('foot'+t)))
    R=nr(W['hand_r']);q['grip']=tuple(np.array(q['handR'])+R[:,1]*.03);q['sword']=tuple(R[:,2]);q['flat']=tuple(R[:,1]);return q
