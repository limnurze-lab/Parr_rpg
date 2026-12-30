"""購入したFBXキャラ(骨入りの体・服・髪と、動きのFBX)を読む。データ本体はリポジトリに入れない。
model=Model(本体.fbx); clip=Clip(動き.fbx); model.skin(名前, clip.world(秒)) で、その瞬間の頂点(cm, y上, 前が+z)が出る"""
import numpy as np
from siroino import parse,get,nm
TK=46186158000.
def rx(e,order=0):
    a=np.radians(e);c,s=np.cos(a),np.sin(a);X=np.array([[1,0,0],[0,c[0],-s[0]],[0,s[0],c[0]]]);Y=np.array([[c[1],0,s[1]],[0,1,0],[-s[1],0,c[1]]]);Z=np.array([[c[2],-s[2],0],[s[2],c[2],0],[0,0,1]])
    L=dict(X=X,Y=Y,Z=Z);o=('XYZ','XZY','YZX','YXZ','ZXY','ZYX')[order];return L[o[2]]@L[o[1]]@L[o[0]]
def mat(r=None,t=None):
    m=np.eye(4)
    if r is not None:m[:3,:3]=r
    if t is not None:m[:3,3]=t
    return m
class Scene:
    def __init__(s,path):
        R=parse(path);s.O={n[1][0]:n for n in R['Objects'][2]};s.kid={};s.par={};s.links=[c[1] for c in R['Connections'][2]]
        for c in s.links:s.kid.setdefault(c[2],[]).append(c[1]);s.par.setdefault(c[1],[]).append(c[2])
        s.M={i:n for i,n in s.O.items() if n[0]=='Model'};s.P={}
        for i,n in s.M.items():
            s.P[i]={q[1][0].decode():q[1][4:] for c in n[2] if c[0]=='Properties70' for q in c[2]}
        s.name={i:nm(n) for i,n in s.M.items()};s.up={i:next((k for k in s.par.get(i,[]) if k in s.M),None) for i in s.M};s.cv={}
        for c in s.links:
            if len(c)>3 and c[2] in s.M and c[1] in s.O and s.O[c[1]][0]=='AnimationCurveNode':
                for d in s.links:
                    if d[2]==c[1] and len(d)>3 and s.O.get(d[1],[0])[0]=='AnimationCurve':
                        n=s.O[d[1]];s.cv[c[2],c[3].decode(),d[3].decode()[-1]]=(get(n,'KeyTime')/TK,get(n,'KeyValueFloat').astype(float))
        s.end=max((t[-1] for t,_ in s.cv.values()),default=0)
    def local(s,i,t=None):
        p=s.P[i];v=lambda k,d:np.array(p.get(k,d),float)
        def an(k,d):
            r=v(k,d)
            if t is not None:
                for j,a in enumerate('XYZ'):
                    if (i,k,a) in s.cv:r[j]=np.interp(t,*s.cv[i,k,a])
            return r
        T=an('Lcl Translation',(0,0,0));o=int(p.get('RotationOrder',[0])[0]);R=rx(an('Lcl Rotation',(0,0,0)),o);S=an('Lcl Scaling',(1,1,1));on=p.get('RotationActive',[0])[0]
        pre=rx(v('PreRotation',(0,0,0))) if on else np.eye(3);post=rx(v('PostRotation',(0,0,0))) if on else np.eye(3);z=(0,0,0);rp,ro,sp,so=(v(k,z) for k in('RotationPivot','RotationOffset','ScalingPivot','ScalingOffset'))
        return mat(t=T+ro+rp)@mat(pre@R@post.T)@mat(t=-rp+so+sp)@mat(np.diag(S))@mat(t=-sp)
    def world(s,t=None):
        W={}
        def g(i):
            if i not in W:W[i]=s.local(i,t) if s.up[i] is None else g(s.up[i])@s.local(i,t)
            return W[i]
        return {s.name[i]:g(i) for i in s.M}
class Mesh:pass
class Model(Scene):
    def __init__(s,path):
        super().__init__(path);s.mesh={}
        for i,n in s.O.items():
            if n[0]!='Geometry' or n[1][2]!=b'Mesh':continue
            mi=next(k for k in s.par[i] if k in s.M);m=Mesh();p=s.P[mi];z=(0,0,0);gm=mat(rx(np.array(p.get('GeometricRotation',z),float)),np.array(p.get('GeometricTranslation',z),float))
            m.v=get(n,'Vertices').reshape(-1,3).copy();m.geo=gm;m.id=mi;m.bs={};m.mats=[nm(s.O[k]) for k in s.kid[mi] if k in s.O and s.O[k][0]=='Material']
            pi=get(n,'PolygonVertexIndex');L=next(c for c in n[2] if c[0]=='LayerElementUV');uv=get(L,'UV').reshape(-1,2);ui=get(L,'UVIndex');ML=next(c for c in n[2] if c[0]=='LayerElementMaterial');ma=get(ML,'Materials');f=[];fu=[];fm=[];a=0
            for k,e in enumerate(np.where(pi<0)[0]):
                q=[*pi[a:e],~pi[e]]
                for j in range(1,len(q)-1):f.append((q[0],q[j],q[j+1]));fu.append((ui[a],ui[a+j],ui[a+j+1]));fm.append(ma[k if len(ma)>1 else 0])
                a=e+1
            m.f=np.array(f);m.uv=uv[np.array(fu)];m.fm=np.array(fm);m.cl=[]
            for d in s.kid.get(i,[]):
                D=s.O.get(d)
                if D is None or D[0]!='Deformer':continue
                for c in s.kid.get(d,[]):
                    C=s.O.get(c)
                    if C is None or C[0]!='Deformer':continue
                    if C[1][2]==b'Cluster' and get(C,'Indexes') is not None:m.cl.append((s.name[next(k for k in s.kid[c] if k in s.M)],get(C,'Indexes'),get(C,'Weights'),get(C,'Transform').reshape(4,4).T))
                    if C[1][2]==b'BlendShapeChannel':
                        for g in s.kid[c]:
                            if s.O[g][0]=='Geometry':m.bs[nm(C).strip()]=(get(s.O[g],'Indexes'),get(s.O[g],'Vertices').reshape(-1,3))
            s.mesh[s.name[mi]]=m
        s.bind=s.world()
    def skin(s,name,W=None,shape={}):
        """Wに無い骨(髪など)は、親の骨に付いて動く"""
        W=s.pose(W);m=s.mesh[name];v=m.v.copy()
        for k,a in shape.items():i,d=m.bs[k];v[i]+=d*a
        h=np.c_[v,np.ones(len(v))]@m.geo.T
        if not m.cl:return (h@W[name].T)[:,:3]
        o=np.zeros((len(v),3));w=np.zeros(len(v))
        for b,i,x,T in m.cl:o[i]+=x[:,None]*(h[i]@(W[b]@T).T)[:,:3];w[i]+=x
        return o/np.maximum(w,1e-9)[:,None]
    def pose(s,W):
        if W is None:return s.bind
        if '_full' in W:return W
        R=dict(W);id={v:k for k,v in s.name.items()}
        def g(n):
            if n not in R:
                u=s.up[id[n]];R[n]=s.local(id[n]) if u is None else g(s.name[u])@s.local(id[n])
            return R[n]
        for n in id:g(n)
        # 胸の補助骨は単独で弾ませない: 胸骨に固定して、体と一緒にだけ動かす
        for a in 'lr':
            for k in('01','02'):
                b=f'add_chest_{a}{k}'
                if b in s.bind:R[b]=R['spine_03']@np.linalg.inv(s.bind['spine_03'])@s.bind[b]
        R['_full']=1;return R
