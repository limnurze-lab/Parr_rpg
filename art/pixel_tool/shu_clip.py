"""4週目の主(黒いヴェールと光輪)。体も動きも Meshy の素材のまま、boss_shot.js で描き、ドットに塗って並べる
python3 shu_clip.py list 注文.json → node boss_shot.js … → python3 shu_clip.py pack 絵 出力(foe_shu と foe_shuk=巨大な拳)
b=床を左右の拳で叩き続ける動き(当たる瞬間は week.js の SHU.H) r=立ち上がって両腕で叩きつける(赤) walk,down=歩いて来てしゃがむ"""
import sys,json,numpy as np
from PIL import Image
K=2.6;SPAN=6.6;N=428;CY=2.4;SS=3;FN=168     # 普通の敵の約2.6倍の体。しゃがむと頭が普通の敵の少し上に来る
A=lambda s:[float(x) for x in s.split()]
T_,S_,W_,P_='Angry_To_Tantrum_Sit','Squat_Stance','Walking','Pull_Radish';I0=S_+'|1.2'
cl=lambda n,t,o=0:[[round(x+o,3),f'{n}|{x:g}'] for x in(A(t) if isinstance(t,str) else t)]
def bl(a,b,t):t=A(t);m=len(t)+1;return [[x,f'{a}>{b}>{(lambda u:u*u*(3-2*u))((i+1)/m):.3f}'] for i,x in enumerate(t)]
ar=lambda a,b,s:[round(a+i*s,3) for i in range(int(round((b-a)/s))+1)]
SQ=dict(idle=[[i*.4,f'{S_}|{x:g}'] for i,x in enumerate((1.12,1.18,1.25,1.32,1.25,1.18))],
 b=[[2.06,I0]]+bl(I0,T_+'|2.5','2.13 2.2 2.27 2.34 2.41')+cl(T_,ar(2.5,3.72,.04)),
 r=[[.9,I0]]+bl(I0,T_+'|1.5','.98 1.06 1.14 1.22 1.3 1.38')+cl(T_,'1.5 1.54 1.58 1.62 1.66 1.7 1.74 1.78 1.82 1.86 1.9 1.94 1.98 2.04 2.1'),
 re=[[0,T_+'|2.1']]+bl(T_+'|2.1',I0,'.1 .2 .3 .4 .5')+[[.6,I0]],
 hit=bl(T_+'|3.32',T_+'|5.36','.05 .1')+cl(T_,'5.36 5.44',-5.2)+bl(T_+'|5.44',I0,'.4 .55 .7')+[[.85,I0]],
 kneel=bl(I0,P_+'|1.5','.08 .16 .24 .32')+[[.4,P_+'|1.5'],[.5,P_+'|1.7']],
 walk=cl(W_,[round(i*1.0333/10,4) for i in range(10)]),
 down=[[0,W_+'|0']]+bl(W_+'|0',S_+'|.4','.07 .14 .21')+cl(S_,'.4 .47 .54 .61 .68 .75 .82 .9 1 1.1',-.12)+[[1.1,I0]])
for h in(2.76,3.04,3.32,3.64):SQ[f'e{h:g}'.replace('.','_')]=[[0,f'{T_}|{h:g}']]+bl(f'{T_}|{h:g}',I0,'.09 .18 .27 .36')+[[.46,I0]]
LOOP=dict(idle=.4,walk=.1033)
FP=[]     # 拳: [カメラまでの近さ, 横, 上, 奥] 近いほど大きい
for i in range(10):q=i/9;FP.append([round(2.6*(.62/2.6)**q,3),round(.18-.1*q,3),round(.55-.3*q,3),.1])
L_=np.array([-.52,.62,.58]);L_/=np.linalg.norm(L_);H_=L_+[0,0,1];H_/=np.linalg.norm(H_)
def paint(D,k,n,fist=0):     # もらった絵の色のまま、面の向きで明るさを6段に分ける。黒は少し青く持ち上げ、縁に紫の照り返しを入れて、暗い背景に沈まないように
    g=lambda t:np.array(Image.open(f'{D}/{k}_{t}.png').convert('RGBA')).astype(float).reshape(n,SS,n,SS,4)
    nn,c,p,d=map(g,'ncid');w=(p[...,3]>127)*1.;cv=w.sum((1,3));m=cv>=SS*SS*.5;q=np.maximum(cv,1);av=lambda a:(a*w[...,None]).sum((1,3))/q[...,None]
    V=av(nn)[...,:3]/127.5-1;idm=np.where(w>0,p[...,0],0).max((1,3));V/=np.linalg.norm(V,axis=-1,keepdims=True)+1e-6;dep=av(d)[...,0];l3=c[...,:3]@[.3,.59,.11]
    l=(l3*w).sum((1,3))/q;pk=np.where(w>0,l3,0).max((1,3));l=np.where(pk>110,l*.45+pk*.55,l)     # 細い銀の線は、平均で消えないように残す
    hipz=(idm>60)&(idm<80);dif=V@L_;sp=np.clip(V@H_,0,1)**14;rim=np.clip(V@np.array([.85,.25,-.25]),0,1);veil=idm>90
    b=np.clip(.36+.50*dif+.30*sp,0,.999);b=np.where(veil,np.clip(.26+.55*dif+.10*sp,0,.999),b);lv=np.floor(b*6).astype(int)
    for _ in range(3):
        Pd=np.pad(lv,1,'edge');nb=np.stack([Pd[:-2,1:-1],Pd[2:,1:-1],Pd[1:-1,:-2],Pd[1:-1,2:]]);al=(nb!=lv).all(0);lv=np.where(al,np.sort(nb,0)[1],lv)
    C=lambda *a:np.array([[int(h[i:i+2],16) for i in(0,2,4)] for h in a],float)
    BODY=C('09080f','11111b','1b1c29','292b3b','3d4153','5d6477');VEIL=C('08070d','0e0d16','161520','20202d','2d2e3d','3f4252');SILV=C('4a4c5c','6e7284','989dac','c0c4cc','e0e2e4','f4f4f0')
    o=np.where(veil[...,None],VEIL[lv],BODY[lv]);s=l>(78 if not fist else 92);s&=~(hipz&(k[0] in 'behki'));o=np.where((s&~veil)[...,None],SILV[np.clip(lv+(l>140),0,5)],o)
    o=np.where(((rim>.62)&(lv<4)&~s)[...,None],np.where(veil[...,None],np.array([38,34,66.]),np.array([62,54,108.])),o);Q=np.pad(dep*m,1);J=np.zeros((n,n),bool)
    for a,b_ in((0,1),(2,1),(1,0),(1,2)):J|=(Q[a:a+n,b_:b_+n]-Q[1:-1,1:-1]>(5 if not fist else 9))&m
    M=np.pad(m,1);out=(M[:-2,1:-1]|M[2:,1:-1]|M[1:-1,:-2]|M[1:-1,2:])&~m;E=np.array([6,5,14.])
    o=np.where((J&~s)[...,None],o*.35+E*.65,o);R=np.zeros((n,n,4),np.uint8);R[m]=np.c_[o[m],np.full(m.sum(),255)];R[out]=(*E,255);return Image.fromarray(R)
def sheet(im,n,O,cl_=None,cols=0):
    a=[np.array(x) for x in im]
    if cl_:
        for x in a:x[:,:n//2-cl_]=0;x[:,n//2+cl_:]=0     # 画面の外に出る裾は捨てる
    bx=[]
    for x in a:y,z=np.where(x[...,3]>0);bx.append((z.min(),y.min(),z.max()+1,y.max()+1))
    cw,ch=(max(b[k+2]-b[k] for b in bx)+4 for k in(0,1));cw+=cw%2;ch+=ch%2;cols=min(len(a),int(5120//cw));rw=-(-len(a)//cols);Z=np.zeros((rw*ch,cols*cw,4),np.uint8);of=[]
    for i,(x,b) in enumerate(zip(a,bx)):ox,oy=min(max(0,b[0]-2),n-cw),min(max(0,b[1]-2),n-ch);of.append([int(ox),int(oy)]);Z[i//cols*ch:i//cols*ch+ch,i%cols*cw:i%cols*cw+cw]=x[oy:oy+ch,ox:ox+cw]
    m=Z[...,3]>127;pal=Image.fromarray(Z[...,:3]).quantize(47,method=2,dither=0);r=np.array(pal);r[~m]=47;o=Image.fromarray(r,'P');pp=pal.getpalette()[:141];o.putpalette(pp+[0]*(768-len(pp)));o.save(O+'.png',transparency=47,optimize=True);print(O.split('/')[-1],len(a),o.size,cw,ch);return dict(of=of,cw=int(cw),ch=int(ch),cols=cols,rows=rw,n=n)
if __name__=='__main__':
    if sys.argv[1]=='list':json.dump(dict(n=N,ss=SS,span=SPAN,cy=CY,k=K,seq=[[k,v,LOOP.get(k,0)] for k,v in SQ.items()],fist=dict(n=FN,curl=1,pose=FP)),open(sys.argv[2],'w'));print(sum(map(len,SQ.values())))
    else:
        from multiprocessing import Pool
        from functools import partial
        D,O=sys.argv[2:4];I=json.load(open(D+'/info.json'));nm=[];key={};ix={}
        for k,v in SQ.items():
            for i,(t,q) in enumerate(v):
                u=(q,k if k in('walk','idle','r') else '') if q!=I0 else q
                if u not in key:key[u]=len(nm);nm.append(f'{k}_{i}')
                ix[k,i]=key[u]
        with Pool(4) as p:im=p.map(partial(paint,D,n=N),nm,4);fi=p.map(partial(paint,D,n=FN,fist=1),[f'fist_{i}' for i in range(len(FP))])
        a=sheet(im,N,O,cl_=136);f=[I[f'walk_{i}']['ft'] for i in range(10)];st=[]
        for i in range(10):     # 着いている足が動かないように体を進める
            x,y=f[i-1],f[i];j=0 if x[0][1]+y[0][1]<x[1][1]+y[1][1] else 1;st.append(round(x[j][2]-y[j][2],3))
        json.dump(dict(a,kg=.5+.343*224/N*CY/1.2,sq={k:[[t,ix[k,i]] for i,(t,q) in enumerate(v)] for k,v in SQ.items()},a={k:[ix[k,i] for i in range(len(v))] for k,v in SQ.items()},m={},st=st,p=[[*I[n]['eye'],*I[n]['hand'],*I[n]['handR']] for n in nm]),open(O+'.json','w'));print('歩幅',st)
        b=sheet(fi,FN,O+'k');b['px']=[int((np.array(x)[...,3]>0).any(0).sum()) for x in fi];json.dump(b,open(O+'k.json','w'));print(b['px'])
