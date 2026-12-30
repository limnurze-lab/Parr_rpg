"""刀の子の決め技: 溜めが100%になると、正面の目元へ切り替わる。刀は見せず、暗い顔に刃の反射の帯だけが掛かる(ここまでは押している間に流れ、離すまで待つ) → 目を閉じた瞬間に消える → 白い一閃 → 敵の向こう側で、刀を体の前に真っ直ぐ立て、頭上の右手から腰の鞘へ、目を伏せたまま静かに納める → 鍔が鳴った瞬間、背後の敵ごと空間が割れる → 背面へ戻る
MOTION=anim8 WHOLE=全身のVRM PAINT=0 python3 katana_cine.py three.min.js 出力先 [cine_番号 ...]"""
import os,sys;os.environ['MORPH']='Fcl_EYE_Close,Fcl_BRW_Angry,Fcl_MTH_Close'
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
R0=dict(FC,headR=eu(0,-3,0),close=.06,ang=.55);R1=dict(FC,headR=eu(0,-7,-2),close=.10,ang=.75);R2=dict(FC,headR=eu(0,-10,-2),close=1.,ang=.2)
F=hd(R1);EY=F[1]+.060;FX=F[0];FZ=F[2]+1     # 目の高さと、顔の位置(世界)
PRE=.36;VA,LN,SL,HT=.56,.61,.67,1.60     # 消える, 一閃, 向こう側, 鍔が鳴る
Z=-4.25
def aim(q,m):     # 手のひらの実際の位置から逆算して、鞘の口が m(実際の高さ)に来るようにする
    d=unit(V(*q['sword']));T=V(*m)-d*(.10+q['out'])
    for _ in range(4):
        e=T-ps0(q)['grip'];q=dict(q,**{c:tuple(V(*q[c])+e) for c in('grip','handR','handL')})
    return q
def tate(o):     # 縦の納刀: 腰を左へ出し、肩は逆に傾ける。o=抜けている長さ
    d=unit(V(.035,-1,-.02));m=V(-.150,H+.03,-.255);g=m-d*(.10+o);w=.10+o+.075;k=min(1,o/.5)
    q=make(I0,(-.055,H-.012,0),2,-10,3+4*k,(-12-6*k,-12,-5-8*k),(.10,0,-.10),(-.07,0,.05),grip=tuple(g),handR=tuple(g),sword=tuple(d),flat=(0,0,1),handL=tuple(g+d*w),two=w,out=o,mode='sheath',elbR=tuple(unit(V(1,.75*k-.3*(1-k),.05))),elbL=tuple(unit(V(-1,-.25,.25))))
    q['hipR']=eu(-6,0,-9);return aim(q,m)
NO=lambda u:float(np.interp(u,[.18,.40,.52,.66,.74,HT-SL-.015,HT-SL],[.68,.66,.55,.13,.055,.045,0.]))     # 残りの刃の長さ。最後の5cmで一度止まる
def fin(t):     # 向こう側: 抜き終えて滑り込み、刀を立てて、静かに納める
    u=t-SL;z=Z+.75*max(0,1-u/.26)**2.2;e=float(ss(HT+.02,HT+.14,t));c=lambda x:dict(A.MD.at(.16+.26*x/.18),mode='cut',out=.6,two=False)
    if u<.18:q=dict(c(u),headR=eu(-4,-10,0))
    else:
        q=tate(NO(u));k=float(ss(.18,.30,u))
        if k<1:q=dict(blend(dict(c(.18),headR=eu(-4,-10,0)),q,k),mode='cut' if k<.5 else 'sheath')
    q=dict(q,close=.86-.80*e,ang=.35)
    if e>0:q['headR']=eu(-13+9*e,-12+4*e,-5+3*e)
    return at(q,.0,z)
KEY=[(0,R0),(PRE,R1),(PRE+.03,R1),(PRE+.12,R2),(VA,R2)]
def body(t):
    if t<VA:
        for (a,p),(b,q) in zip(KEY[:-1],KEY[1:]):
            if t<=b:u=(t-a)/(b-a);return blend(p,q,u*u*(3-2*u)),OFF
    if t<SL:return at(R2,0,40),OFF
    if t<BK:return fin(t),OFF
    return I0,OFF
BK=2.04
def face(P):
    q=P['q'];v.EX.clear();v.EX.update({'Fcl_EYE_Close':q.get('close',0),'Fcl_BRW_Angry':q.get('ang',0),'Fcl_MTH_Close':.0});return bd0(P)
bd0=M.body;M.body=face
CK=[[.00,FX+.10,EY+.02,FZ-1.45,FX,EY-.030,FZ, 19,.05],
 [.09,FX+.05,EY+.01,FZ-1.40,FX,EY-.018,FZ, 15,.02],
 [.36,FX+.03,EY,FZ-1.38,FX,EY-.012,FZ, 13.6,0],
 [.661,FX+.02,EY,FZ-1.36,FX,EY-.010,FZ, 13,0],
 [.67,-.55,1.45,-5.75,.05,1.14,-3.1, 44,-.05],
 [.90,-.30,1.32,-5.60,.00,1.28,-3.1, 34,-.02],
 [1.60,-.16,1.27,-5.35,-.01,1.30,-3.1, 30.5,0],
 [2.035,-.14,1.27,-5.32,-.01,1.31,-3.1, 30,0],
 [2.04,1.05,1.85,3.7,.15,1.25,-.6, 46,.03],
 [2.28,1.05,2.05,4.70,.15,1.25,-.60,50,0]]
CAM=Cam(CK,[(0,2.28,0,2.28,lambda u:u,0)],lambda t:.55+.20*ss(0,.12,t)-.35*(t>=SL)-.40*ss(BK,BK+.08,t))
CINE=[];GL=[];LTB=[];EN=[];LNF=[]
def play(ts):
    for a,b in zip(ts[:-1],ts[1:]):
        t=(a+b)/2;q,ph=body(t);c=CAM.shot(a+1e-5,b-1e-5);q=dict(q,eye=tuple(c['p']));CINE.append((q,ph,None,c,round(float(b-a),4)))
        g=(.9*np.exp(-((t-HT)/.03)**2) if t>1.2 else 0);GL.append(round(float(g),3));EN.append(int(t>=SL));LNF.append(int(LN<=t<SL));r=float(ss(.05,.27,t));o=float(ss(PRE+.02,PRE+.11,t));LTB.append([round(.30+.215*r,4),round((.006+.026*r)*(1-.93*o),4),round(float(ss(.03,.10,t))*(1-.6*o),3),round(.60+.12*o,3)] if t<VA else 0)     # 反射の帯: 高さ, 幅, 強さ, 顔の暗さ
play(np.linspace(0,PRE,13));NP=len(CINE);play(np.linspace(PRE,VA,7));J0=len(CINE);play([VA,(VA+LN)/2,LN]);play([LN,LN+.03,SL])
S0=len(CINE);play(np.linspace(SL,SL+.20,8));play(np.linspace(SL+.20,SL+.74,15));play([SL+.74,HT-.09,HT-.015,HT]);HIT=len(CINE);play([HT,HT+.12]);play(np.linspace(HT+.12,BK,7));B0=len(CINE);play(np.linspace(BK,2.28,7));CAM.BL[:3]=[[-.10,0],[-.05,0],[-.02,0]]
CAM.BL[J0:J0+2]=[[0,0,.10],[-.05,0,.22]];CAM.BL[S0:S0+4]=[[.12,.0],[.10,0],[.06,0],[.03,0]];CAM.BL[B0:B0+3]=[[0,0,.26],[0,0,.14],[0,0,.05]]
# 残像: 踏み込んで、カメラの脇を抜けていく
G1=at(R2,.05,-.40,-.02);G2=at(R2,-.10,-.75,-.05)
XT=[(dict(q,eye=tuple(CINE[J0][3]['p'])),OFF,None,CINE[J0][3],.03) for q in(G1,G2)];NC=len(CINE);GH={J0:[[J0-1,.55],[NC,.60]],J0+1:[[J0-1,.25],[NC,.35],[NC+1,.65]]}
LT='L=normalize(vec3(-.55,.72,.62))';assert LT in M.JS
M.JS=M.JS.replace(LT,'L=normalize(cameraPosition.z<2.4?vec3(-.60,.66,-.60):vec3(-.55,.72,.62))')
def outj():
    B=CAM.out()
    for i in range(len(CINE)):
        P=M.pose(CINE[i][0]);CINE[i][3]['g']=[round(float(x),3) for x in P['grip']+P['d']*(.10+CINE[i][0].get('out',0)*.5)+V(0,0,1)]
    return {'cam':[c[3] for c in CINE],'dur':[c[4] for c in CINE],'hit':HIT,'short':HIT,'join':HIT,'step':-9,'x':None,'solo':1,'n':NC+len(XT),'ghost':GH,'rift':1,'pre':NP,'lt':LTB,'gl':GL,'en':EN,'ln':LNF,**B}
if __name__=='__main__':
    sys.argv[1:]=ARG;T3,D,*N=ARG;os.makedirs(D,exist_ok=True);ALL=CINE+XT;FR=[f'cine_{i:02d}' for i in range(len(ALL))];w=lambda i:not N or FR[i] in N
    J=[([(CINE[a][0],2.5/12)]*6,[(FR[i],*CINE[i][:3],CINE[i][4],w(i)) for i in range(a,b)],D) for a,b in((0,J0),(S0,B0),(B0,NC))]+[([(CINE[J0-1][0],2.5/12)]*6,[(FR[i],*ALL[i][:3],.03,w(i)) for i in(*range(J0,S0),NC,NC+1)],D)]
    J=[j for j in J if any(x[-1] for x in j[1])]
    if N:FR=[f for f in FR if f in N]
    for i,a in v.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    json.dump([[n,[['x',1080,1688]],ALL[int(n[5:])][3]] for n in FR],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS)
    with Pool(4) as P:P.map(k.sim,J,chunksize=1);k.subprocess.run(['node',D+'/r.js',T3,D],check=True);M.atlas(P.map(k.ps,[(f'{D}/{n}','x') for n in FR]),f'{D}/atlas_x.png')
    json.dump(outj(),open(D+'/cine.json','w'));print(len(FR),'コマ',len(CINE),'J0',J0,'S0',S0,'HIT',HIT,'B0',B0,round(sum(c[4] for c in CINE),2),'秒')
