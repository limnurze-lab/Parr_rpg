"""使い方: python3 enemy_knight.py list 注文.json / pack 絵のフォルダ 出力名 → 重装の騎士のコマ一覧と、1枚へのまとめ"""
import json,sys,numpy as np
from PIL import Image
OV,SL,HF,KN,DE='km_attack_overhead','km_attack_slash_sword','km_hit_front','km_kneel_oath','km_death_backward_inplace'
F=dict(idle=[('km_warrior_idle_b_sword',x) for x in(0,1.3,2.6,4,5.3,6.6)],up=[(OV,x) for x in(.3,.45,.6,.8,1.0)],cut=[(SL,x) for x in(.93,1.02,1.16)],rec=[(SL,x) for x in(1.4,1.65,1.9)],
 redup=[(SL,x) for x in(.05,.2)],redcut=[(SL,x) for x in(.62,.8,.93,1.02,1.16)],hit=[(HF,x) for x in(.3,.55,.8,1.05,1.5)],raise_=[('km_spin_slash',.1)],kneel=[(KN,x) for x in(.9,1.25,1.5,1.75,2.1,2.6)],death=[(DE,x) for x in(.1,.35,.6,.85,1.1,1.4,1.7,2.1)],
 side=[('km_walk_left@.42',1.6+i*1.0667/10) for i in range(10)],back=[('km_walk_backward@.5',.3667+i*1.1667/8) for i in range(8)],fwd=[('km_walk_forward_sword@.5',1.0333+i*1.2/8) for i in range(8)])
WALK=('side','back','fwd')
N=224;COLS=8;SS=3;SPAN=3.46     # 1マス=ゲーム画面の1.5ドット(敵と背景だけ粗くする)
BO=dict(pauldron_l=1.32,pauldron_r=1.32,hand_l=1.16,hand_r=1.16,head=1.04)     # 重装らしく、肩当てと籠手を大きく
IRON=np.array([[13,12,26],[34,34,54],[62,65,88],[104,109,130],[164,168,178],[226,226,220]],float)
RUST=np.array([[20,11,22],[52,29,38],[94,52,46],[142,86,58],[192,136,88],[232,196,146]],float)
CLOTH=np.array([[11,9,20],[22,18,34],[38,30,50],[58,46,68],[84,68,88],[110,92,108]],float)
EDGE=(9,7,20);RT=14
def smooth(a,m,idm):     # 同じ部品の中だけで、面の向きをならす
    s=a*0;t=a*0
    for dy in(-1,0,1):
        for dx in(-1,0,1):
            b=np.roll(a,(dy,dx),(0,1));k=(np.roll(idm,(dy,dx),(0,1))==idm)&np.roll(m,(dy,dx),(0,1));f=k*(2 if dx==dy==0 else 1);s+=b*f;t+=f
    return s/np.maximum(t,1)
def paint(D,k):
    """面の向き・元の色・部品・奥行き → 主人公と同じ、段のある塗り+輪郭線"""
    g=lambda t:np.array(Image.open(f'{D}/{k}_{t}.png').convert('RGBA')).astype(float).reshape(N,SS,N,SS,4)
    n,c,p,d=map(g,'ncid');w=(p[...,3]>127)*1.;cv=w.sum((1,3));m=cv>=SS*SS*.5;q=np.maximum(cv,1);av=lambda a:(a*w[...,None]).sum((1,3))/q[...,None]
    V=av(n)[...,:3]/127.5-1;idm=np.where(w>0,p[...,0],0).max((1,3));V=np.dstack([smooth(V[...,j],m,idm) for j in range(3)]);V/=np.linalg.norm(V,axis=-1,keepdims=True)+1e-6;col=av(c)[...,:3];dep=av(d)[...,0]
    def blur(a,r):
        def b1(x,ax):y=np.cumsum(np.concatenate([np.zeros_like(np.take(x,[0],ax)),x],ax),ax);L=x.shape[ax];i=np.arange(L);hi=np.minimum(i+r+1,L);lo=np.maximum(i-r,0);return np.take(y,hi,ax)-np.take(y,lo,ax)
        k_=b1(b1(m*1.,0),1);return b1(b1(a*m,0),1)/np.maximum(k_,1)
    l=col@[.3,.59,.11];det=np.clip((l-blur(l,3))/40,-1,1)
    L=np.array([-.52,.62,.58]);L/=np.linalg.norm(L);H=L+[0,0,1];H/=np.linalg.norm(H)
    dif=V@L;sp=np.clip(V@H,0,1)**14;rim=np.clip(V@np.array([.85,.25,-.25]),0,1)
    sword=idm>240;v=.06+.50*np.clip(dif,-.1,1)+.42*sp**1.6+.10*det;v=np.where(sword,v+.16,v)
    y=(np.arange(N)[:,None]/N);v-=.10*np.clip((y-.52)/.3,0,1)     # 足元ほど暗くして、床になじませる
    lv=np.clip(np.floor(v*6.2),0,5).astype(int)
    for _ in range(3):     # 1ドットだけの点々を消す
        P=np.pad(lv,1,'edge');nb=np.stack([P[:-2,1:-1],P[2:,1:-1],P[1:-1,:-2],P[1:-1,2:]]);al=(nb!=lv).all(0);lv=np.where(al,np.sort(nb,0)[1],lv)
    sat=blur(col[...,0]-col[...,2],2);rust=(blur(sat,2)>RT)&~sword;dark=blur(l,2)<30
    o=np.where(rust[...,None],RUST[lv],np.where((dark&~sword)[...,None],CLOTH[lv],IRON[lv]))
    o=np.where(((rim>.62)&(lv<4)&~sword)[...,None],np.array([112,92,190.]),o)     # 奥からの紫の照り返し
    P=np.pad(dep*m,1);I=np.pad(idm*m,1);jump=np.zeros((N,N),bool)
    for a,b in((0,1),(2,1),(1,0),(1,2)):q=P[a:a+N,b:b+N];jump|=(q-P[1:-1,1:-1]>8)&m
    M=np.pad(m,1);out=(M[:-2,1:-1]|M[2:,1:-1]|M[1:-1,:-2]|M[1:-1,2:])&~m
    o=np.where((jump&~sword)[...,None],o*.42+np.array(EDGE)*.58,o);R=np.zeros((N,N,4),np.uint8);R[m]=np.c_[o[m],np.full(m.sum(),255)];R[out]=(*EDGE,255);return Image.fromarray(R)
if __name__=='__main__' and sys.argv[1]=='list':json.dump({'opt':{'w':N*SS,'h':N*SS,'span':SPAN,'cy':1.2,'sword':1.42,'pass':1,'bones':BO,'follow':[F[k][0][0] for k in WALK]},'list':[[f'{k}{i}',*x] for k,v in F.items() for i,x in enumerate(v)]},open(sys.argv[2],'w'))
elif __name__=='__main__':
    D,O=sys.argv[2:];I=json.load(open(D+'/info.json'));A={};P=[];n=sum(map(len,F.values()));W=Image.new('RGBA',(N*COLS,N*-(-n//COLS)));q=0
    for k,v in F.items():
        A[k]=[]
        for i,_ in enumerate(v):W.paste(paint(D,f'{k}{i}'),(q%COLS*N,q//COLS*N));A[k].append(q);z=I[f'{k}{i}'];P.append([*z['eye'],*z['a'],*z['b']]);q+=1
    a=np.array(W);m=a[...,3]>127;im=Image.fromarray(a[...,:3]);pal=im.quantize(47,method=2,dither=0);r=np.array(pal);r[~m]=47;o=Image.fromarray(r,'P');pp=pal.getpalette()[:47*3];o.putpalette(pp+[0]*(768-len(pp)));o.save(O+'.png',transparency=47,optimize=True)
    mv={}
    for k in WALK:     # 着いている足が動かないように、体の方を何歩ぶん進めるか
        f=[I[f'{k}{i}']['ft'] for i in range(len(F[k]))];R=[]
        for i in range(len(f)):
            a,b=f[i-1],f[i];j=2 if a[3]+b[3]<a[6]+b[6] else 5;R.append([round(((a[j]-a[0])-(b[j]-b[0]))*1.5,3),round(((a[j+2]-a[1])-(b[j+2]-b[1]))*1.5,3),j//5])
        mv[k]=R;print(k,[round(sum(r[c] for r in R),2) for c in(0,1)],R)
    json.dump(dict(m=mv,a=A,p=P,cols=COLS,rows=-(-n//COLS)),open(O+'.json','w'));print(n,W.size)
