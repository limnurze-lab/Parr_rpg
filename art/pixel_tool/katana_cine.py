"""刀の子の決め技: 溜めが100%になると、正面の目元へ切り替わり、暗い顔のまま離すのを待つ → 離した瞬間、刃の反射が顔をシュンと横切る → 白い一閃 → 暗転から戻ると、もう敵の向こう側で納める姿勢(鞘は左腰から立て、右手は頭の高さ)のまま静止し、カチャッと一息に合わせる → 鍔が鳴った瞬間、背後の敵ごと空間が割れる → 背面へ戻る
MOTION=anim8 WHOLE=全身のVRM PAINT=0 python3 katana_cine.py three.min.js 出力先 [cine_番号 ...]"""
import os,sys;os.environ['MORPH']='Fcl_EYE_Close,Fcl_BRW_Angry,Fcl_MTH_Angry'
ARG=sys.argv[1:];sys.argv=sys.argv[:1]
import katana as K,anim8 as A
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
def aim(q,m,lh):     # 手のひらの実際の位置から逆算: 鞘の口が m に、左の手のひらが鞘の口から lh 下に来るようにする
    d=unit(V(*q['sword']));T=V(*m)-d*(.10+q['out']+q['hold']);L=V(*m)+d*lh
    for _ in range(5):
        P=ps0(q);A,o,h=P['T']['J_Bip_L_Hand'];e=T-P['grip'];f=L-(h+A@V(-.075,-.026,0))
        q=dict(q,grip=tuple(V(*q['grip'])+e),handR=tuple(V(*q['handR'])+e),handL=tuple(V(*q['handL'])+f-e))     # 左手は右手のずれにも付いて動くので、その分を引く
    return q
UP=.46     # 抜けている刃の長さ(初め)
M0,M1,DR=(-.03,1.02,-.25),(.03,1.10,-.26),(-.18,-1,.14)     # 鯉口の位置(抜けている時→納まった時), 刀の向き(鞘尻は左腰の後ろへ)
HD,TW,TR,TH,HP,TE,HXX=.03,28,5,9,-9,(1,1,-.1),-.07         # 鍔の近くを握る, 体のひねり(右肩が手前), 傾き, 首の傾げ, うつむき, 右肘(外の上へ), 腰の左右
def tate(o):     # 納刀: 鞘は左腰から斜めに立て、鯉口を左手で上へ向ける。右手は高い所から下ろし、左手が鯉口を上げて迎える
    k=min(1,o/UP);d=unit(V(*DR));m=V(*M1)*(1-k)+V(*M0)*k;g=m-d*(.10+HD+o)
    q=make(I0,(HXX,H-.012,0),2,TW,TR,(4,HP,TH),(.06,0,.06),(-.12,0,-.06),grip=tuple(g),handR=tuple(g),sword=tuple(d),flat=(-1,0,0),handL=tuple(m+d*.06),two=.1,rev=1,out=o,hold=HD,mode='sheath',elbR=tuple(unit(V(*TE))),elbL=tuple(unit(V(-1,-.45,.3))))
    q['hipR']=eu(TW*.95,0,-6);return aim(q,m,.055)
NO=lambda u:float(np.interp(u,[0,.58,.62,.72,HT-SL],[UP,UP-.012,UP-.03,.05,0.]))     # 残りの刃の長さ: ほぼ止まって見せ、一息に合わせる
def fin(t):     # 向こう側: 納める姿勢のまま静止 → 一息に納める
    u=t-SL;e=float(ss(HT+.02,HT+.14,t));q=dict(tate(NO(u)),close=.52-.24*e,ang=.5,mth=.35)     # 半目のまま見据え、鍔が鳴った時に少しだけ開く
    if e>0:q['headR']=eu(4-3*e,HP+3*e,TH)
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
 [.406,.09,1.33,-5.50,.01,1.27,-3.1, 35.5,.0],
 [1.00,.08,1.31,-5.40,.01,1.27,-3.1, 34,0],
 [1.186,.07,1.30,-5.36,.01,1.26,-3.1, 34,0],
 [1.621,.06,1.30,-5.32,.01,1.27,-3.1, 33.5,0],
 [1.626,1.05,1.85,3.7,.15,1.25,-.6, 46,.03],
 [1.87,1.05,2.05,4.70,.15,1.25,-.60,50,0]]
CAM=Cam(CK,[(0,1.87,0,1.87,lambda u:u,0)],lambda t:.55+.20*ss(0,.12,t)-.35*(t>=SL)-.40*ss(BK,BK+.08,t))
CINE=[];GL=[];LTB=[];EN=[];LNF=[]
def play(ts):
    for a,b in zip(ts[:-1],ts[1:]):
        t=(a+b)/2;q,ph=body(t);c=CAM.shot(a+1e-5,b-1e-5);q=dict(q,eye=tuple(c['p']));CINE.append((q,ph,None,c,round(float(b-a),4)))
        g=(.9*np.exp(-((t-HT)/.03)**2) if t>SL else 0);GL.append(round(float(g),3));EN.append(int(t>=SL));LNF.append(int(LN<=t<SL));f=t-PRE;LTB.append(([round(float(np.interp(f/(VA-PRE),[.125,.375,.625,.875],[.36,.50,.55,.86])),4),.055,1.,.62] if f>0 else [0,0,0,round(.45+.20*float(ss(0,.10,t)),3)]) if t<VA else 0)     # 顔を横切る刃の反射: 高さ, 幅, 強さ, 顔の暗さ
play(np.linspace(0,PRE,9));NP=len(CINE);play(np.linspace(PRE,VA,5));J0=len(CINE);play([VA,(VA+LN)/2,LN]);play([LN,LN+.03,SL])
S0=len(CINE);play(np.linspace(SL,SL+.58,10));play([SL+.58,SL+.63,SL+.67,SL+.71,SL+.745,HT]);HIT=len(CINE);play([HT,HT+.12]);play(np.linspace(HT+.12,BK,7));B0=len(CINE);play(np.linspace(BK,1.87,7));CAM.BL[:3]=[[-.10,0],[-.05,0],[-.02,0]]
CAM.BL[J0:J0+2]=[[0,0,.10],[-.05,0,.22]];CAM.BL[B0:B0+3]=[[0,0,.26],[0,0,.14],[0,0,.05]]
NC=len(CINE);GH={J0:[[J0-1,.5]],J0+1:[[J0-1,.2]]}     # 斬った後に、顔が一瞬だけ焼き付く
LT='L=normalize(vec3(-.55,.72,.62))';assert LT in M.JS
M.JS=M.JS.replace(LT,'L=normalize(cameraPosition.z<2.4?vec3(-.60,.66,-.60):vec3(-.55,.72,.62))')
def outj():
    B=CAM.out()
    for i in range(len(CINE)):
        P=M.pose(CINE[i][0]);CINE[i][3]['g']=[round(float(x),3) for x in P['grip']+P['d']*(.10+CINE[i][0].get('out',0)*.5+CINE[i][0].get('hold',0))+V(0,0,1)]
    return {'cam':[c[3] for c in CINE],'dur':[c[4] for c in CINE],'hit':HIT,'short':HIT,'join':HIT,'step':-9,'x':None,'solo':1,'n':NC,'ghost':GH,'rift':1,'pre':NP,'lt':LTB,'gl':GL,'en':EN,'ln':LNF,**B}
if __name__=='__main__':
    sys.argv[1:]=ARG;T3,D,*N=ARG;os.makedirs(D,exist_ok=True);ALL=CINE;FR=[f'cine_{i:02d}' for i in range(len(ALL))];w=lambda i:not N or FR[i] in N
    J=[([(CINE[a][0],2.5/12)]*5+[(at(CINE[a][0],.10,.05),2.5/12)]*(a==S0),[(FR[i],*CINE[i][:3],CINE[i][4],w(i)) for i in range(a,b)],D) for a,b in((0,J0),(S0,B0),(B0,NC))]+[([(CINE[J0-1][0],2.5/12)]*6,[(FR[i],*ALL[i][:3],.03,w(i)) for i in range(J0,S0)],D)]
    J=[j for j in J if any(x[-1] for x in j[1])]
    if N:FR=[f for f in FR if f in N]
    for i,a in v.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    json.dump([[n,[['x',1080,1688]],ALL[int(n[5:])][3]] for n in FR],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS)
    with Pool(4) as P:P.map(k.sim,J,chunksize=1);k.subprocess.run(['node',D+'/r.js',T3,D],check=True);M.atlas(P.map(k.ps,[(f'{D}/{n}','x') for n in FR]),f'{D}/atlas_x.png')
    json.dump(outj(),open(D+'/cine.json','w'));print(len(FR),'コマ',len(CINE),'J0',J0,'S0',S0,'HIT',HIT,'B0',B0,round(sum(c[4] for c in CINE),2),'秒')
