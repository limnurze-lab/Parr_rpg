"""購入キャラ(cgfbx.pyで読む)を、本編と同じカメラと vita.py と同じ変換でドット絵にする
CG=素材フォルダ python3 cgbake.py three.min.js 出力先 色番号 動き:秒 [動き:秒 ...]"""
import os,sys,json,glob,subprocess,numpy as np
from PIL import Image
import vita as M
from cgfbx import *
CG=os.environ['CG'];find=lambda p:next(iter(glob.glob(f'{CG}/**/{p}',recursive=True)),None)
BODY=Model(find('CombatGirl_GreatSword.fbx'));WPN=Model(find('Weapon_GreatSword.fbx'));CLIP={}
FLIP=np.array([-.01,.01,-.01])     # cm→m、前を-zへ
SKIN=(236,200,184)
def clip(n):
    if n not in CLIP:CLIP[n]=Scene(find(f'GS_{n}.fbx'))
    return CLIP[n]
def textures(D,col):
    T={'GreatSword_Cloth_A':(0,find(f'GreatSword_Cloth_A_{"" if col==1 else col}.png'),2),'GreatSword_Cloth_B':(1,find(f'GreatSword_Cloth_B_{col}.png'),2),'GreatSword_Hair':(2,find(f'GreatSword_Hair_{col}.png'),4),'Weapon_GreatSword_A':(3,find('Weapon_GreatSword_A.png'),2),'Body':(4,find('Body.png'),1),'Face':(5,find('Face12345.png') ,9),'Eye':(6,find('Eye 1.png'),9)}
    for i,p,_ in T.values():(Image.open(p).convert('RGBA').resize((1024,1024),Image.LANCZOS) if p else Image.new('RGBA',(8,8),SKIN+(255,))).save(f'{D}/tex{i}.png')
    return T
def normals(v,f):
    u,iv=np.unique(np.round(v,3),axis=0,return_inverse=True);iv=iv.ravel()[f];x=v[f];fn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);n=np.zeros((len(u),3))
    for i in range(3):np.add.at(n,iv[:,i],fn)
    n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;return n[iv].reshape(-1,3)
PARTS=('GreatSword_Cloth_B','Body_GreatSword_Cloth_B','GreatSword_Hair','GreatSword_Horn')
def frame(W,T):
    """(位置,法線,模様座標,模様番号,材質番号) の並び。足元の移動は消してその場で動かす"""
    o=[];r=W['root'][:3,3]*[1,0,1]
    def add(src,name,A=None):
        m=src.mesh[name];v=src.skin(name,W if A is None else None)
        if A is not None:v=(np.c_[v,np.ones(len(v))]@A.T)[:,:3]
        v=(v-r)*FLIP;n=normals(v,m.f).reshape(-1,3,3);p=v[m.f]
        for j,mt in enumerate(m.mats):
            k=m.fm==j
            if not k.any() or mt not in T:continue
            uv=m.uv[k].reshape(-1,2)*[1,-1]+[0,1];o.append((p[k].reshape(-1,3),n[k].reshape(-1,3),uv,T[mt][0],T[mt][2]))
    for n in PARTS:add(BODY,n)
    add(WPN,'Weapon_GreatSword_A',W['add_weapon_r']);return o
def write(g,f):
    J=[];B=[]
    for v,n,uv,t,i in g:J.append(dict(n=len(v),tex=t,id=i));B.append(np.concatenate([v.ravel(),n.ravel(),np.c_[uv,np.zeros(len(uv))].ravel()]))
    np.concatenate(B).astype('f4').tofile(f+'.vbin');json.dump(J,open(f+'.vjson','w'))
def bake(T3,D,names,sizes=(('f',1280,1536),),cams=None):
    json.dump([[n,sizes,cams and cams[i]] for i,n in enumerate(names)],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS);subprocess.run(['node',D+'/r.js',T3,D],check=True)
    for t,_,_ in sizes:M.atlas([M.post(f'{D}/{n}',t) for n in names],f'{D}/atlas_{t}.png')
if __name__=='__main__':
    T3,D,col,*fr=sys.argv[1:];os.makedirs(D,exist_ok=True);T=textures(D,int(col));N=[]
    for k,x in enumerate(fr):n,t=x.split(':');write(frame(clip(n).world(float(t)),T),f'{D}/c_{k:02d}');N.append(f'c_{k:02d}')
    bake(T3,D,N)
