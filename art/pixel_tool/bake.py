"""使い方: python3 bake.py three.min.jsの場所 作業フォルダ [確認するコマ名の頭...]
全コマを作り、色数を絞ったドット絵の一覧(atlas_f=細かめ, atlas_c=粗め)と anim.json を出す"""
import sys,os,json,subprocess,glob,numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy.ndimage import binary_dilation
import importlib
anim=importlib.import_module(os.environ.get('MOTION','anim'))   # MOTION=anim2 で動きの改良版
model=importlib.import_module(os.environ.get('HERO','model'))   # HERO=model_cross で衣装案を切り替え
T,D=sys.argv[1:3];PICK=[a for a in sys.argv[3:] if a[:2]!='--'];CINE='--cine' in sys.argv   # --cine: 決め技の専用カットだけを作る
hx=lambda s:[[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()]
RAMP=np.array([hx(s) for s in('000000 000000 000000 000000 000000',
 '5a2c4a a3546a d98a7a f3bd98 ffe6c4','0c0920 171433 262452 3f4582 8696d0','3a0a2c 7a1236 b8213f e2474a ff8a6a','5b4668 9c8296 d3b9ae f1e0c6 fffbe8','4c4268 857896 bfb2b8 e8dccf fffaf0',
 '3f2430 7a4a30 b5802f e6bc55 fff0a8','2d2d55 5a6090 939fc2 d0dbea ffffff','1e1020 3a1f2a 5c3532 8a5540 b98058','7a1a6a d0307a ff5a9a ffb0c8 ffffff')])
RIM=np.array(hx('000000 ff9ab0 9a5ad0 ff7a90 ffd0e8 e8a0d8 ffd890 d8b0ff a05a80 ffffff'))
for k,v in getattr(model,'RAMPS',{}).items():RAMP[k]=hx(v)
for k,v in getattr(model,'RIMS',{}).items():RIM[k]=hx(v)[0]
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
def mk(a):
    n,i,q,ph,t=a;p,nn,m=model.model(q,ph,t);np.concatenate([p.ravel(),nn.ravel(),m]).astype('f4').tofile(f'{D}/{n}_{i:02d}.bin')
def post(a):
    n,i,t=a;A=np.array(Image.open(f'{D}/{n}_{i:02d}_{t}0.png').convert('RGB')).astype(float);Z=np.array(Image.open(f'{D}/{n}_{i:02d}_{t}1.png').convert('RGB')).astype(float);Z=Z[...,0]+Z[...,1]/255
    h,w=A.shape[0]//4,A.shape[1]//4;blk=lambda x:x.reshape(h,4,w,4).transpose(0,2,1,3).reshape(h,w,16)
    ID,L,Rm,Z=[blk(x) for x in(np.round(A[...,0]/20),A[...,1]/255,A[...,2]/255,Z)]
    cnt=np.stack([(ID==k).sum(-1) for k in range(10)],-1).astype(float);cov=cnt[...,1:].sum(-1);cnt[...,0]=0;cnt[...,[6,7,8]]*=1.35;k=cnt.argmax(-1);on=cov>=7
    same=ID==k[...,None];ns=np.maximum(same.sum(-1),1);l=(L*same).sum(-1)/ns;r=(Rm*same).sum(-1)/ns;z=np.where(on,(Z*same).sum(-1)/ns,99)
    dz=np.zeros((h,w))                                             # 奥行きの段差の奥側を1段暗くして、重なりを読ませる
    for s in((0,1),(0,-1),(1,0),(-1,0)):zz=np.roll(z,s,(0,1));dz=np.maximum(dz,np.where(on,z-zz,0))
    d=B4[np.arange(h)[:,None]%4,np.arange(w)%4]*.055
    lv=np.digitize(l+d-(k==2)*.07,[.20,.40,.62,.86]);tr=k==9;lv=np.where((dz>1.6)&~tr,np.maximum(lv-1,0),lv);lv=np.where(tr,np.clip((l*5.2+d*9).astype(int),0,4),lv)
    c=RAMP[k,lv].copy();rm=on&(r>.34)&~tr&(dz<=1.6);c[rm]=(RIM[k[rm]]*.5+c[rm]*.5);al=np.where(on,255,0)
    fade=tr&(l+d*5<.30)&((np.arange(h)[:,None]+np.arange(w))%2==0);al[fade]=0   # 剣の跡の尾は市松で抜く
    body=on&~tr;   # 輪郭線はこの1色だけに使い、表示側で消せるようにする
    out=binary_dilation(body)&~on;c[out]=(14,9,30);al[out]=255;return np.dstack([c,al]).round().astype(np.uint8)
def save(o,f):   # 色数が少ないので、色番号の画像にして軽くする
    a=o.copy();a[a[...,3]==0]=0;u,ix=np.unique(a.reshape(-1,4),axis=0,return_inverse=True);assert len(u)<=256
    im=Image.fromarray(ix.reshape(a.shape[:2]).astype(np.uint8),'P');im.putpalette(u[:,:3].astype(np.uint8).tobytes());im.save(f,optimize=True,transparency=bytes(u[:,3].astype(np.uint8)))
if __name__=='__main__':
    os.makedirs(D,exist_ok=True)
    POST='--post' in sys.argv   # 3Dの描画は前回のまま、色付けだけやり直す
    for f in [] if POST else glob.glob(D+'/*.bin')+glob.glob(D+'/*_[fcx][01].png'+'' ):os.remove(f)
    FR=[f for f in anim.FR if not PICK or any(f'{f[0]}_{f[1]:02d}'==x for x in PICK)]
    CF=getattr(anim,'CINE',[]) if CINE else []
    if CINE:FR=[('cine',i,*c[:3]) for i,c in enumerate(CF) if not PICK or str(i) in PICK]
    json.dump({f'cine_{i:02d}':c[3] for i,c in enumerate(CF)},open(D+'/cams.json','w'))
    with Pool(4) as P:
        if not POST:P.map(mk,FR,chunksize=2);subprocess.run(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'render.js'),T,D],check=True)
        for t in('x' if CINE else 'fc'):
            F=P.map(post,[(f[0],f[1],t) for f in FR]);h,w=F[0].shape[:2];nc=8;o=np.zeros((h*((len(F)+nc-1)//nc),w*nc,4),np.uint8)
            for i,x in enumerate(F):o[i//nc*h:i//nc*h+h,i%nc*w:i%nc*w+w]=x
            save(o,f'{D}/atlas_{t}.png')
    for f in glob.glob(D+'/*.bin'):os.remove(f)
    if CINE:json.dump({'cam':[c[3] for c in CF],'dur':[c[4] for c in CF],'hit':anim.CINE_HIT,'short':anim.CINE_SHORT,'join':getattr(anim,'CINE_JOIN',-1),'step':getattr(anim,'CINE_STEP',-1)},open(D+'/cine.json','w'));print(len(FR),os.path.getsize(D+'/atlas_x.png')//1024,'KB');sys.exit()
    j={};
    for i,f in enumerate(FR):j.setdefault(f[0],[]).append(i)
    json.dump(j,open(D+'/anim.json','w'));json.dump(getattr(anim,'DUR',{}),open(D+'/dur.json','w'));print(len(FR),[os.path.getsize(f'{D}/atlas_{t}.png')//1024 for t in 'fc'],'KB')
