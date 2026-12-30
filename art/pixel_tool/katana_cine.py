"""刀の子の決め技: 溜めが100%になると、正面の目元へ切り替わり、暗い顔のまま離すのを待つ → 離した瞬間、刃の反射が顔をシュンと横切る → 白い一閃 → 暗転から戻ると、もう敵の向こう側で納める姿勢(鞘は左腰から立て、右手は頭の高さ)のまま静止し、カチャッと一息に合わせる → 鍔が鳴った瞬間、背後の敵ごと空間が割れる → 背面へ戻る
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
R0=dict(FC,headR=eu(0,-3,0),close=.06,ang=.55);R1=dict(FC,headR=eu(0,-7,-2),close=.10,ang=.75);R2=dict(R1,ang=.95,close=.04)
F=hd(R1);EY=F[1]+.060;FX=F[0];FZ=F[2]+1     # 目の高さと、顔の位置(世界)
PRE=.22;VA,LN,SL,HT=.296,.346,.406,1.186     # 消える, 一閃, 向こう側, 鍔が鳴る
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
NO=lambda u:float(np.interp(u,[0,.56,.62,.665,.71,.745,HT-SL],[UP,UP-.006,UP-.035,.27,.075,.022,0.]))     # 残りの刃の長さ: ほぼ止まって見せ、一息に滑り込ませ、最後の数cmを静かに合わせる
def fin(t):     # 向こう側: 納める姿勢のまま静止 → 一息に納める
    u=t-SL;e=float(ss(HT+.02,HT+.14,t));q=nou(NO(u))
    if e>0:q=dict(q,close=.42-.16*e)     # 鍔が鳴った時に、目だけ少し開く
    return at(q,.0,Z)
KEY=[(0,R0),(PRE,R1),(PRE+.01,R1),(VA,R2)]
def body(t):
    if t<VA:
        for (a,p),(b,q) in zip(KEY[:-1],KEY[1:]):
            if t<=b:u=(t-a)/(b-a);return blend(p,q,u*u*(3-2*u)),OFF
    if t<SL:return at(R2,0,40),OFF
    if t<BK:return fin(t),OFF
    return I0,OFF
BK=1.626
def face(P):
    q=P['q'];v.EX.clear();v.EX.update({'Fcl_EYE_Close':q.get('close',0),'Fcl_BRW_Angry':q.get('ang',0),'Fcl_MTH_Angry':q.get('mth',0)});return bd0(P)
bd0=M.body;M.body=face
CK=[[.00,FX+.10,EY+.02,FZ-1.45,FX,EY-.030,FZ, 19,.05],
 [.06,FX+.05,EY+.01,FZ-1.40,FX,EY-.018,FZ, 15,.02],
 [.22,FX+.03,EY,FZ-1.38,FX,EY-.012,FZ, 13.6,0],
 [.40,FX+.02,EY,FZ-1.36,FX,EY-.010,FZ, 12.8,0],
 [.406,.04,1.41+RISE,-5.40,.01,1.37+RISE,-3.1, 40.5,.0],
 [1.03,.04,1.41+RISE,-5.40,.01,1.37+RISE,-3.1, 40.5,0],
 [1.186,.035,1.40+RISE,-5.38,.005,1.36+RISE,-3.1, 40.0,0],
 [1.621,.03,1.39+RISE,-5.34,.0,1.35+RISE,-3.1, 39.0,0],
 [1.626,1.05,1.85,3.7,.15,1.25,-.6, 46,.03],
 [1.87,1.05,2.05,4.70,.15,1.25,-.60,50,0]]
CAM=Cam(CK,[(0,1.87,0,1.87,lambda u:u,0)],lambda t:.55+.20*ss(0,.12,t)-.35*(t>=SL)-.40*ss(BK,BK+.08,t))
CINE=[];GL=[];LTB=[];EN=[];LNF=[]
def play(ts):
    for a,b in zip(ts[:-1],ts[1:]):
        t=(a+b)/2;q,ph=body(t);c=CAM.shot(a+1e-5,b-1e-5);q=dict(q,eye=tuple(c['p']));CINE.append((q,ph,None,c,round(float(b-a),4)))
        g=(.9*np.exp(-((t-HT)/.03)**2) if t>SL else 0);GL.append(round(float(g),3));EN.append(int(t>=SL));LNF.append(int(LN<=t<SL));f=t-PRE;LTB.append(([round(float(np.interp(f/(VA-PRE),[.125,.375,.625,.875],[.36,.50,.55,.86])),4),.055,1.,.62] if f>0 else [0,0,0,round(.45+.20*float(ss(0,.10,t)),3)]) if t<VA else 0)     # 顔を横切る刃の反射: 高さ, 幅, 強さ, 顔の暗さ
play(np.linspace(0,PRE,9));NP=len(CINE);play(np.linspace(PRE,VA,5));J0=len(CINE);play([VA,(VA+LN)/2,LN]);play([LN,LN+.03,SL])
S0=len(CINE);play(np.linspace(SL,SL+.58,10));play([SL+.58,SL+.62,SL+.655,SL+.69,SL+.725,HT]);HIT=len(CINE);play([HT,HT+.12]);play(np.linspace(HT+.12,BK,7));B0=len(CINE);play(np.linspace(BK,1.87,7));CAM.BL[:3]=[[-.10,0],[-.05,0],[-.02,0]]
CAM.BL[J0:J0+2]=[[0,0,.10],[-.05,0,.22]];CAM.BL[B0:B0+3]=[[0,0,.26],[0,0,.14],[0,0,.05]]
NC=len(CINE);GH={J0:[[J0-1,.5]],J0+1:[[J0-1,.2]]}     # 斬った後に、顔が一瞬だけ焼き付く
LT='L=normalize(vec3(-.55,.72,.62))';assert LT in M.JS
M.JS=M.JS.replace(LT,'L=normalize(cameraPosition.z<2.4?vec3(-.60,.66,-.60):vec3(-.55,.72,.62))')
def outj():
    B=CAM.out()
    for i in range(len(CINE)):
        P=M.pose(CINE[i][0]);CINE[i][3]['g']=[round(float(x),3) for x in U.arc(U.frame(P),CINE[i][0].get('out',0)*.5)[0]+V(0,0,1)]
    return {'cam':[c[3] for c in CINE],'dur':[c[4] for c in CINE],'hit':HIT,'short':HIT,'join':HIT,'step':-9,'x':None,'solo':1,'n':NC,'ghost':GH,'rift':1,'pre':NP,'lt':LTB,'gl':GL,'en':EN,'ln':LNF,**B}
if __name__=='__main__':
    sys.argv[1:]=ARG;T3,D,*N=ARG;os.makedirs(D,exist_ok=True);ALL=CINE;FR=[f'cine_{i:02d}' for i in range(len(ALL))];w=lambda i:not N or FR[i] in N
    J=[([(CINE[a][0],2.5/12)]*5+[(at(CINE[a][0],.02,.01),2.5/12)]*(a==S0),[(FR[i],*CINE[i][:3],CINE[i][4],w(i)) for i in range(a,b)],D) for a,b in((0,J0),(S0,B0),(B0,NC))]+[([(CINE[J0-1][0],2.5/12)]*6,[(FR[i],*ALL[i][:3],.03,w(i)) for i in range(J0,S0)],D)]
    J=[j for j in J if any(x[-1] for x in j[1])]
    if N:FR=[f for f in FR if f in N]
    for i,a in v.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    json.dump([[n,[['x',1080,1688]],ALL[int(n[5:])][3]] for n in FR],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS)
    with Pool(4) as P:P.map(k.sim,J,chunksize=1);k.subprocess.run(['node',D+'/r.js',T3,D],check=True);M.atlas(P.map(k.ps,[(f'{D}/{n}','x') for n in FR]),f'{D}/atlas_x.png')
    json.dump(outj(),open(D+'/cine.json','w'));print(len(FR),'コマ',len(CINE),'J0',J0,'S0',S0,'HIT',HIT,'B0',B0,round(sum(c[4] for c in CINE),2),'秒')
