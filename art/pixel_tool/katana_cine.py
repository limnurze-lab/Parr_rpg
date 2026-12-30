"""刀の子の決め技「時空断ち」: 溜めが100%になると正面の顔へ寄り、目を閉じて待つ → 離すと静かに目を開く → 白い一閃 → 暗転から戻ると納める姿勢 → ゆっくり納めるにつれ、露出した刃から走る反射光の範囲も周りの明るさも狭まる → 納まり切る・目を閉じる・光が消える・真っ暗になる、が同時(鍔鳴り) → 暗闇を紫の亀裂が裂く → 背面へ戻る
納刀率 w(0=キーポーズ, 1=完全納刀)ひとつに、瞼・明るさ・反射光(demo_hero.js の rays)をすべて連動させる
MOTION=anim8 WHOLE=全身のVRM PAINT=0 python3 katana_cine.py three.min.js 出力先 [cine_番号 ...]"""
import os,sys;os.environ['MORPH']='Fcl_EYE_Close,Fcl_BRW_Angry,Fcl_MTH_Angry'
ARG=sys.argv[1:];sys.argv=sys.argv[:1]
import katana as K,anim8 as A,uchigatana as U
from katana import k,np,M
from cinepose import *
from cinecam import Cam,IO,ss
v,json,Image,Pool=k.v,k.json,k.Image,k.Pool
OFF=.6;F0=dict(out=0,close=0,ang=0,mode='sheath')
I0=dict(A.FR[0][2],**F0,);I0['mode']='held'
H=I0['hip'][1];ps0=M.pose;hd=lambda q:np.array(ps0(q)['T']['J_Bip_C_Head'][2])
FC=dict(A.deep(),**F0);FC['mode']='held'     # 溜めの構えのまま、顔だけを写す
R0=dict(FC,headR=eu(0,-7,0),close=1.,ang=.12);R1=dict(R0,headR=eu(0,-8,-1));R2=dict(R1,close=.0,ang=.18)     # 目を閉じて待つ → 開く(無表情のまま)
F=hd(R1);EY=F[1]+.060;FX=F[0];FZ=F[2]+1     # 目の高さと、顔の位置(世界)
PRE,VA,SL,NS,HC,HT,BK=.70,.85,.95,1.15,2.50,2.65,3.09     # 閉眼の終わり, 開眼の終わり(一閃), 納める姿勢, 納め始め, 納まり切る(鍔鳴り・真っ暗), 亀裂とダメージ, 背面へ戻る
END=BK+.25
Z=-4.25
# 納刀の姿勢(承認済みのキーポーズ: 骨盤5度、右脚が軸足)。鞘の口の位置と向きを基準に、刀は鞘と同じ円弧の上を滑らせるので、どこまで納めても軸がずれない
UP,LH,HD,RISE=.45,.055,.03,.102     # 抜けている刃の長さ(初め), 鯉口から左の手のひらまで, 手のひらから鍔側への柄の余り, 立ち上がり(軸足を伸ばした分)
def fit(q,want):     # 両手のひらを決めた位置へ。want(刀の置き方)→(右の手のひら, 刀の向き, 左の手のひら, 左手の握りの軸)
    for _ in range(12):
        P=ps0(q);g,d,l,t=want(U.frame(P));A_,_o,h=P['T']['J_Bip_L_Hand'];e=g-P['grip'];f=l-(h+A_@V(-.075,-.026,0))
        q=dict(q,sword=tuple(unit(d)),dL=tuple(t),grip=tuple(V(*q['grip'])+e),handR=tuple(V(*q['handR'])+e),handL=tuple(V(*q['handL'])+f-e))
    return q
def stand(w,o,g):     # w=0 静止 → 1 納め切った姿勢。足は動かさず、軸足に乗ったまま息を吐くように少しだけ沈む
    L=lambda a,b:a+(b-a)*w;e=min(1,w*2.2)**.8;hx=L(.125,.118);L0=np.linalg.norm(V(*I0['chest']))
    q=make(I0,(hx,H-.015+RISE-.008*w,0),0,0,0,(L(-32,-27),L(-13,-15),L(-13,-9)),(.06,0,.02),(-.09,.045,-.13),kneeL=tuple(unit(V(-.02,.1,-1))))
    q.update(hipR=eu(L(-8,-7),0,5),chest=(-hx,float(np.sqrt(L0**2-hx**2)),0),chestR=eu(L(-4,-1),L(3,1),0),toeL=(-.3,-.5,-.8),shR=(0,L(.05,.0),0),shL=(0,-.05,0),grip=tuple(g),handR=tuple(g),handL=(-.15,1.1,-.2),two=.1,rev=1,out=o,hold=HD,mode='sheath',flat=(1,0,0),
        elbR=tuple(unit(V(1,.35-1.35*e,-.15-.25*e))),elbL=tuple(unit(V(-1,-.6,.2))),close=.42,ang=.35,mth=.15,sword=(-.21,-1,.03))
    return q
def key0():
    p,d=V(-.005,1.725+RISE,-.205),unit(V(-.21,-1,.03));return fit(stand(0,UP,p),lambda F:(p,d,U.arc(F,UP+LH)[0],U.arc(F,UP+LH)[1]))
Q0=key0();SM0,ST0,_s=U.arc(U.frame(ps0(Q0)),UP)     # 静止した時の、鞘の口の位置と向き
LIFT=V(-.005,.055,-.085)     # 納める間に、左手が鞘を迎えに上げる分
TAIL=V(-.06,0,0)     # 納めながら鞘尻を少し外へ逃がし、左の太ももに当てない
def nou(o):
    w=1-o/UP;m=SM0+LIFT*w;a=o/U.R0;c,n=np.cos(a),np.sin(a);st=unit(ST0+TAIL*w)
    def want(F):
        s=F[2]*c+F[1]*n;s=unit(s-st*(s@st));d=st*c+s*n;s0=s*c-st*n;g=m-(d*U.R0*n-s0*U.R0*(1-c))-d*(HD+.10);G=(m,st,s);return g,d,U.arc(G,LH)[0],U.arc(G,LH)[1]
    return fit(dict(stand(w,o,SM0+LIFT*w+V(.05,.13+o,0)),sword=tuple(st)),want)
from scipy.interpolate import PchipInterpolator as PC
_w=PC([0,.12,.30,.41,.52,.66,.82,.92,.965,1.],[0,.035,.17,.33,.50,.635,.785,.895,.93,1.])     # ゆっくり納め(腕が顔の前を通る間だけ少し速く抜く)、最後の3cmだけ小さく鋭く
wt=lambda t:float(_w(np.clip((t-NS)/(HC-NS),0,1)))
lid=lambda w:float(np.interp(w,[0,.77,.90,1.],[.42,.42,.76,1.]))     # 瞼: 8割から閉じ始め、9割で半分以上、納まり切ると閉じる
BGK=lambda w:float(np.interp(w,[0,.25,.5,.75,.9,1.],[1.,.70,.40,.15,.05,0.]));CHK=lambda w:float(np.interp(w,[0,.25,.5,.75,.9,.955,1.],[1.,.92,.80,.62,.48,.38,0.]))     # 背景が先に、人物が後から暗くなる
def fin(t):
    w=wt(t);return at(dict(nou(UP*(1-w)),close=lid(w)),.0,Z)
def body(t):
    if t<PRE:return blend(R0,R1,float(ss(0,PRE,t))),OFF
    if t<VA:return dict(R2,close=float(np.interp(t,[PRE,PRE+.055],[.75,0.]))),OFF
    if t<SL:return at(R2,0,40),OFF
    if t<BK:return fin(t),OFF
    return I0,OFF
def face(P):
    q=P['q'];v.EX.clear();v.EX.update({'Fcl_EYE_Close':q.get('close',0),'Fcl_BRW_Angry':q.get('ang',0),'Fcl_MTH_Angry':q.get('mth',0)});return bd0(P)
bd0=M.body;M.body=face
CK=[[.00,FX+.08,EY+.02,FZ-1.45,FX,EY-.026,FZ, 18,.03],
 [.10,FX+.04,EY+.01,FZ-1.40,FX,EY-.016,FZ, 14.6,.0],
 [.70,FX+.02,EY,FZ-1.38,FX,EY-.012,FZ, 13.8,0],
 [.944,FX+.02,EY,FZ-1.36,FX,EY-.010,FZ, 13.2,0],
 [SL,.04,1.41+RISE,-5.40,.01,1.37+RISE,-3.1, 40.5,.0],
 [NS,.04,1.41+RISE,-5.40,.01,1.37+RISE,-3.1, 40.5,0],
 [HC,.035,1.405+RISE,-5.38,.007,1.365+RISE,-3.1, 39.6,0],
 [BK-.005,.03,1.39+RISE,-5.34,.0,1.35+RISE,-3.1, 39.0,0],
 [BK,1.05,1.85,3.7,.15,1.25,-.6, 46,.03],
 [END,1.05,2.05,4.70,.15,1.25,-.60,50,0]]
CAM=Cam(CK,[(0,END,0,END,lambda u:u,0)],lambda t:.80-.40*(t>=SL)-.40*ss(BK,BK+.08,t))
CINE=[];LTB=[];EN=[];LNF=[];TT=[]
def play(ts):
    for a,b in zip(ts[:-1],ts[1:]):
        t=(a+b)/2;q,ph=body(t);c=CAM.shot(a+1e-5,b-1e-5);q=dict(q,eye=tuple(c['p']));CINE.append((q,ph,None,c,round(float(b-a),4)));TT.append((a+1e-6,b-1e-6))
        EN.append(int(t>=SL));LNF.append(int(VA<=t<SL));LTB.append([-1,0,0,round(float(np.interp(t,[0,.10,PRE,PRE+.06],[.40,.58,.60,.50])),3)] if t<VA else 0)     # 顔の暗さだけ(横切る反射は無し)
play(np.linspace(0,PRE,8));NP=len(CINE);play([PRE,PRE+.03,PRE+.06,VA]);J0=len(CINE);play([VA,VA+.034,VA+.070,SL])
S0=len(CINE);play(np.linspace(SL,NS,4));N0=len(CINE);play(np.r_[np.linspace(NS,NS+1.29,26),HC]);BLK=len(CINE);play([HC,HT]);HIT=len(CINE);play([HT,HT+.12]);play(np.linspace(HT+.12,BK,6));B0=len(CINE);play(np.linspace(BK,END,7))
CAM.BL[0]=[-.05,0];CAM.BL[B0:B0+3]=[[0,0,.26],[0,0,.14],[0,0,.05]]
def lum(t):     # (納刀率, 背景の明るさ, 人物の明るさ)
    if t<NS:return 0.,1.,1.
    if t<HC:w=wt(t);return w,BGK(w),CHK(w)
    if t<HT:return 1.,0.,0.
    if t<BK:return 1.,float(np.interp(t-HT,[0,.05,.14,.30],[0,.06,.8,1.])),float(np.interp(t-HT,[0,.05,.12,.24],[0,.06,.40,.85]))     # 裂け目の光で浮かび上がる
    return 1.,1.,1.
NC=len(CINE);GH={}
LT='L=normalize(vec3(-.55,.72,.62))';assert LT in M.JS
M.JS=M.JS.replace(LT,'L=normalize(cameraPosition.z<2.4?vec3(-.60,.66,-.60):vec3(-.55,.72,.62))')
def prj(c):     # 世界の点 → コマの中心からの位置(コマの高さを1とする。右+, 上+)と、1mの大きさ
    p,l=V(*c['p']),V(*c['l']);f=unit(l-p);r=unit(np.cross(f,V(0,1,0)));u=np.cross(r,f);k_=.5/np.tan(np.radians(c['f']/2));return lambda x:(lambda w:[round(float(w@r/(w@f)*k_),4),round(float(w@u/(w@f)*k_),4),round(float(k_/(w@f)),4)])(np.asarray(x)+V(0,0,1)-p)
def outj():
    B=CAM.out();EY_,BE,WT=[],[],[]
    for i in range(len(CINE)):
        q,c=CINE[i][0],CINE[i][3];P=M.pose(q);F_=U.frame(P);o=q.get('out',0);g=prj(c);c['g']=[round(float(x),3) for x in U.arc(F_,o*.5)[0]+V(0,0,1)];T=P['T']['J_Bip_C_Head'];h=T[2]+P['Rn']@V(0,.060,-.085)
        EY_.append(g(h) if c['p'][2]<1 and T[2][2]<30 else 0);BE.append([g(U.arc(F_,o*(1-x))[0]+U.arc(F_,o*(1-x))[2]*.016)[:2] for x in np.linspace(0,1,6)] if S0<=i<HIT else 0)     # 露出した刃の先(鯉口→鍔)
        WT.append([[round(x,4) for x in lum(t)] for t in TT[i]])
    return {'cam':[c[3] for c in CINE],'dur':[c[4] for c in CINE],'hit':HIT,'short':HIT,'join':HIT,'step':-9,'x':None,'solo':1,'n':NC,'ghost':GH,'rift':1,'pre':NP,'lt':LTB,'gl':[0]*len(CINE),'en':EN,'ln':LNF,'eyes':EY_,'edge':BE,'wt':WT,'still':S0,'nou':N0,'click':BLK,'line':J0,**B}
if __name__=='__main__':
    sys.argv[1:]=ARG;T3,D,*N=ARG;os.makedirs(D,exist_ok=True);ALL=CINE;FR=[f'cine_{i:02d}' for i in range(len(ALL))];w=lambda i:not N or FR[i] in N
    J=[([(CINE[a][0],2.5/12)]*5+[(at(CINE[a][0],.02,.01),2.5/12)]*(a==S0),[(FR[i],*CINE[i][:3],CINE[i][4],w(i)) for i in range(a,b)],D) for a,b in((0,J0),(S0,B0),(B0,NC))]+[([(CINE[J0-1][0],2.5/12)]*6,[(FR[i],*ALL[i][:3],.03,w(i)) for i in range(J0,S0)],D)]
    J=[j for j in J if any(x[-1] for x in j[1])]
    if N:FR=[f for f in FR if f in N]
    for i,a in v.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    json.dump([[n,[['x',1080,1688]],ALL[int(n[5:])][3]] for n in FR],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS)
    with Pool(4) as P:P.map(k.sim,J,chunksize=1);k.subprocess.run(['node',D+'/r.js',T3,D],check=True);M.atlas(P.map(k.ps,[(f'{D}/{n}','x') for n in FR]),f'{D}/atlas_x.png')
    json.dump(outj(),open(D+'/cine.json','w'));print(len(FR),'コマ',len(CINE),'J0',J0,'S0',S0,'HIT',HIT,'B0',B0,'NP',NP,'N0',N0,'BLK',BLK,round(sum(c[4] for c in CINE),2),'秒')
