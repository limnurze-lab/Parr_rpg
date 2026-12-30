"""VRoidのカスタムアイテム(.vroidcustomitemのワンピース)を、別の子の体に合わせて着せる。服の型は同じサンプルから借り、スカートは体の腰に合わせて作り直す
CG=.. HAIR=.. HEAD=.. WHOLE=着せる子 ITEM=アイテムを開いたフォルダ KATA=型を持つサンプル2つ(ワンピース,上着をカンマ区切り) python3 item.py three.min.js 出力先"""
import vroid as v,re,glob,io,struct
from vroid import np,Ro,ID,P0,ND,MS,t,os,json,Image,M,FLIP,K,normals,SC
from scipy.spatial import cKDTree
import scipy.sparse as sp
def images(d):     # {(型,何枚目): 絵}
    o={}
    for f in glob.glob(d+'/v1customitem/transferables/*'):
        b=open(f,'rb').read();a=re.search(rb'PartGroup\.(\w+)',b);n=a.group(1).decode() if a else 'mask';i=re.search(rb'106/(\S*?)\.?TransferableType',b).group(1).decode() or '0';s=b.find(b'\x89PNG\r\n');o[n,int(i)]=np.array(Image.open(io.BytesIO(b[s:b.find(b'IEND',s)+8])).convert('RGBA').resize((1024,1024),Image.LANCZOS),float)/255
    return o
IM=images(os.environ['ITEM']);KT,KJ=os.environ['KATA'].split(',')
def kata(path,name):
    """サンプルから服の型を1枚取り出す → 位置(cm・前が+z), 面, 模様座標, 重み, 骨の名前, {骨:位置}"""
    b=open(path,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:];N=J['nodes'];pa={c:i for i,x in enumerate(N) for c in x.get('children',[])}
    def acc(k):
        a=J['accessors'][k];w_=J['bufferViews'][a['bufferView']];T={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];d=np.dtype(T).itemsize;return np.ndarray((a['count'],w),T,B,w_.get('byteOffset',0)+a.get('byteOffset',0),(w_.get('byteStride') or w*d,d))
    def wp(i):
        p=np.zeros(3)
        while i is not None:p+=N[i].get('translation',(0,0,0));i=pa.get(i)
        return p*[-100,100,-100]
    for x in N:
        if 'mesh' not in x or 'skin' not in x:continue
        for p in J['meshes'][x['mesh']]['primitives']:
            if not J['materials'][p['material']]['name'].startswith(name):continue
            u,f=np.unique(acc(p['indices'])[:,0].astype(int),return_inverse=True);a=p['attributes'];jt=[N[j]['name'].replace('J_Bip_','') for j in J['skins'][x['skin']]['joints']];w=acc(a['WEIGHTS_0'])[u].astype(float);return acc(a['POSITION'])[u]*[-100.,100,-100],f.reshape(-1,3),acc(a['TEXCOORD_0'])[u].astype(float),w/w.sum(1,keepdims=True),np.array(jt)[acc(a['JOINTS_0'])[u].astype(int)],{x['name'].replace('J_Bip_',''):wp(i) for i,x in enumerate(N)}
SK=next(q for q in MS if q['id']==1);BV=SK['v'];BN=np.zeros_like(BV);np.add.at(BN,SK['f'].ravel(),normals(BV,SK['f']));BN/=np.linalg.norm(BN,axis=1)[:,None]+1e-9;KB=cKDTree(BV)
NX=dict(C_Hips='C_Spine',C_Spine='C_Chest',C_Chest='C_UpperChest',C_UpperChest='C_Neck',C_Neck='C_Head',**{f'{s}_{a}':f'{s}_{b}' for s in 'LR' for a,b in(('Shoulder','UpperArm'),('UpperArm','LowerArm'),('LowerArm','Hand'))})
def fit(x,w,jn,O,gap,it=8,f=None):
    """骨の長さの比で伸び縮みさせ、体の表面から gap cm 外へ出す"""
    y=np.zeros_like(x);z=lambda n:P0[ID[n]]
    for n in np.unique(jn):
        k=(w*(jn==n)).sum(1)[:,None];b=n
        while b not in ID or b not in NX:b='L_Hand' if False else 'C_Hips' if 'Sec' in b or 'Leg' in b or 'Foot' in b or 'Root' in b else b if b in ID else 'C_Hips';break
        g=np.ones(3)*(z('C_Neck')[1]/O['C_Neck'][1])
        if b in NX:l=np.linalg.norm(z(NX[b])-z(b))/np.linalg.norm(O[NX[b]]-O[b]);g[0 if b[0]!='C' else 1]=l
        y+=k*((x-O[b])*g+z(b))
    u,iv=np.unique(np.round(x,3),axis=0,return_inverse=True);iv=iv.ravel();e=iv[np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])];A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(u),)*2).tocsr();A=((A+A.T)>0).astype(float);A=sp.diags(1/np.maximum(1,np.asarray(A.sum(1)).ravel()))@A;Y=np.zeros((len(u),3));Y[iv]=y
    for i in range(it):
        d,k=KB.query(Y,k=6);s=((Y[:,None]-BV[k])*BN[k]).sum(-1).max(1);n=BN[k[:,0]];D=n*np.clip(gap-s,0,5)[:,None]*(d[:,0]<9)[:,None]
        for _ in range(3 if i<it-1 else 0):D=np.maximum(np.abs(D),np.abs(A@D))*np.sign(A@D+D)
        Y=Y+D
        if i<it-2:Y=.75*Y+.25*(A@Y)
    return Y[iv]
def skw(uv,x):     # スカートの重み: 着せる子の元のスカートから、近い所の骨を借りる
    q=[q for q in MS if 'N00_002_03' in q['nm']];U=np.vstack([a['uv'] for a in q]);W=np.vstack([a['w'] for a in q]);J_=np.vstack([a['j'] for a in q]);k=U[:,1]>.5;i=cKDTree(U[k]).query(uv)[1];return W[k][i],J_[k][i]
def skirt(tex,ln,fl,gap,nf,amp,ph):
    """腰から広がるスカート。ln=長さ fl=裾の広がり(cm) nf=ひだの数"""
    q=[q for q in MS if 'N00_002_03' in q['nm']];U=np.vstack([a['uv'] for a in q]);X=np.vstack([a['v'] for a in q]);k=(U[:,1]>.505)&(U[:,1]<.60);o=np.array([0,0,X[k][:,2].mean()]);an=np.unwrap(np.arctan2(X[k][np.argsort(U[k][:,0])][:,0],X[k][np.argsort(U[k][:,0])][:,2]));c=np.polyfit(np.sort(U[k][:,0]),an,1);sg=np.sign(c[0]);top=P0[ID['C_Spine']][1]+13;nu,nv=96,20
    vv,uu=np.mgrid[0:nv+1,0:nu+1].astype(float);uu/=nu;vv/=nv;th=sg*(uu-.5)*2*np.pi;s=(abs(BV[:,1]-top)<2.5)&(abs(BV[:,0])<18);cz=BV[s][:,2].mean();ab=np.arctan2(BV[s][:,0],BV[s][:,2]-cz);rb=np.hypot(BV[s][:,0],BV[s][:,2]-cz);R0=np.array([np.max(np.where(abs((ab-a+np.pi)%(2*np.pi)-np.pi)<.3,rb,0)) for a in th[0]]);r=R0[None]+gap+fl*(vv**1.05)*(1+.06*np.cos(th))+1.2*np.sin(np.pi*np.minimum(1,vv*2.2));r=r+amp*vv*np.sin(th*nf+ph)
    P=np.stack([np.sin(th)*r,top-ln*(vv-.05*vv**3)+.0*r,cz+np.cos(th)*r],-1);id_=np.arange((nv+1)*(nu+1)).reshape(nv+1,nu+1);a,b,c_,d=id_[:-1,:-1],id_[:-1,1:],id_[1:,:-1],id_[1:,1:];F=np.stack([a,c_,b,b,c_,d],-1).reshape(-1,3);uv=np.stack([uu,.515+(.955-.515)*vv],-1).reshape(-1,2);P=P.reshape(-1,3);w,j=skw(uv,P);return dict(v=P,f=F,uv=uv,w=w,j=j,t=tex,id=2,nm='skirt')
def wear(sleeve=1.55):
    keep=[]
    for q in MS:     # 元の服と飾りを外す(靴は残す)。服の下に隠れる肌は、アイテムの型紙どおりに消す
        if q['id']==2 and 'Shoes' not in q['nm']:continue
        if q['id']==1:
            m=IM['mask',0][...,:3].mean(-1);c=q['uv'][q['f']].mean(1);h=m[(np.clip(c[:,1],0,.999)*1024).astype(int),(np.clip(c[:,0],0,.999)*1024).astype(int)]<.5;q['f']=q['f'][~h];q['ink']=q['ink'][~h]
        keep.append(q)
    new=[]
    for i,k in enumerate(IM):
        if k[0]=='mask':continue
        v.TX[300+i]=IM[k].copy();c=v.TX[300+i];l=c[...,:3];c[...,:3]=np.clip(l*1.45+.018,0,1)     # 暗い画面でも刺繍が見えるよう、少し明るく
    tx={k:300+i for i,k in enumerate(IM)}
    x,f,uv,w,jn,O=kata(KT,'N00_002_03_Tops_01_CLOTH_01');k=uv[f][:,:,1].max(1)<.512;f=f[k];u,g=np.unique(f,return_inverse=True);x,uv,w,jn=x[u],uv[u],w[u],jn[u];f=g.reshape(-1,3);jj=np.vectorize(lambda n:ID.get(n,ID['C_Hips']))(jn);new.append(dict(v=fit(x,w,jn,O,.7,f=f),f=f,uv=uv,w=w,j=jj,t=tx['N00_002_03_Tops',0],id=2,nm='bodice'))
    x,f,uv,w,jn,O=kata(KJ,'N00_007_01_Tops_01_CLOTH_01');jj=np.vectorize(lambda n:ID.get(n,ID['C_Hips']))(jn)
    for n,gap in((0,1.5),(1,2.0)):
        y=fit(x,w,jn,O,gap,f=f)
        for s,g in(('L',1),('R',-1)):     # 袖口を広げ、少し下へ垂らす
            e,h=P0[ID[s+'_LowerArm']],P0[ID[s+'_Hand']];r=np.clip((y[:,0]*g-(abs(e[0])-2))/(abs(h[0])-abs(e[0])+2),0,1.1)**1.5;m=y[:,0]*g>0;c=np.array([0,e[1],e[2]]);y[m,1:]=c[1:]+(y[m,1:]-c[1:])*(1+(sleeve-1)*r[m])[:,None];y[m,1]-=1.6*r[m]
        new.append(dict(v=y,f=f,uv=uv,w=w,j=jj,t=tx['N00_007_01_Tops',n],id=2,nm='jacket'))
    new+=[skirt(tx['N00_002_03_Tops',3],62,21,.6,9,.9,0),skirt(tx['N00_002_03_Tops',2],60,23.5,1.1,12,1.1,1.),skirt(tx['N00_002_03_Tops',0],56,25,1.8,6,.8,2.)]
    for q in keep:
        if q['id']==2:     # 靴も黒と銀に。足首の葉の飾りは外す
            q['f']=q['f'][q['v'][q['f']].mean(1)[:,1]<13.5]
            a=v.TX[q['t']];l=a[...,:3].mean(-1,keepdims=True);a[...,:3]=np.clip((l-.25)*.55,.05,.5)*np.array([1,.98,1.06])
    MS[:]=keep+new
def scene(W,R,X,weapon):
    A=W['add_weapon_r'].copy();A[:3,3]+=X[ID['R_Hand']]-W['hand_r'][:3,3];return [(p*FLIP*K,n*[-1,1,-1],c,a,i) for p,n,c,a,i in v.mesh(R,X)]+weapon(A)
def scythe(A):
    from reaper import scythe as sc
    g=(A@[0,0,-22,1])[:3]*FLIP*K;d=A[:3,:3]@[0,0,1.]*[-1,1,-1];d/=np.linalg.norm(d);fl=A[:3,:3]@[0,1.,0]*[-1,1,-1];o=sc(g,d,fl,M);return [(p,n,c,-1,i) for p,n,c,i in o]
if __name__=='__main__':
    T3,D=v.ARG[:2];os.makedirs(D,exist_ok=True);wear()
    for i,a in v.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    W=t.raw('Idle',0.);g=v.Rig()
    for _ in range(200):R,X=g.pose(W)
    S=scene(W,R,X,scythe);t.writes(S,D+'/back');t.writes([(p*[-1,1,-1],n*[-1,1,-1],*r) for p,n,*r in S],D+'/front');cm=dict(p=[0,1.12,6.2],l=[0,1.0,1],f=24.5,r=0)
    json.dump([[n,[['x',2580,3360]],cm] for n in('front','back')],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS);t.subprocess.run(['node',D+'/r.js',T3,D],check=True)
