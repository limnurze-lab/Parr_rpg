"""刀の子の決め技: 溜めが100%になると、正面の目元へ切り替わり、暗い顔のまま離すのを待つ → 離した瞬間、刃の反射が顔をシュンと横切る → 白い一閃 → 敵の向こう側。体は斜め、顔だけ振り返り、右手は柄頭をこめかみの高さで押さえたまま、左手の鞘が刀を迎えに上がって納まる → 鍔が鳴った瞬間、背後の敵ごと空間が割れる → 背面へ戻る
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
PRE=.22;VA,LN,SL,HT=.296,.346,.406,1.336     # 消える, 一閃, 向こう側, 鍔が鳴る
Z=-4.25
def aim(q,m):     # 手のひらの実際の位置から逆算して、鞘の口が m(実際の高さ)に来るようにする
    d=unit(V(*q['sword']));T=V(*m)-d*(.10+q['out']+q['hold'])
    for _ in range(4):
        e=T-ps0(q)['grip'];q=dict(q,**{c:tuple(V(*q[c])+e) for c in('grip','handR','handL')})
    return q
HD,UP=.11,.50     # 柄頭寄りを握る量, 抜けている刃の長さ(初め)
TX,TY,TZ,HXX=.18,1.30,-.24,-.04                        # 納まった時の鞘の口(顔の右横=画面の左), 腰の左右
TL,TW,TR,TH,TE,TD,LH=2,28,4,8,(1,1,-.1),-.05,.30       # 前傾, 体のひねり(右肩が手前), 傾き, 首の傾げ, 右肘(頭から離して外の上へ), 鞘の傾き, 左手が鞘を握る位置
def tate(o):     # 縦の納刀: 体は斜め、刀は顔の横に垂直。右手の高さはほぼ保ち、左手の鞘が下から上がって刃を呑む
    k=min(1,o/UP);d=unit(V(.02,-1,TD));m=V(TX,TY-.47*k,TZ+TD*.47*k);c=.10+HD+o;g=m-d*c;w=c+LH
    q=make(I0,(HXX,H-.012,0),TL,TW,TR,(4,-9,TH),(.06,0,.06),(-.12,0,-.06),grip=tuple(g),handR=tuple(g),sword=tuple(d),flat=(-1,0,0),handL=tuple(g+d*w),two=w,out=o,hold=HD,mode='sheath',elbR=tuple(unit(V(*TE))),elbL=tuple(unit(V(-1,-.5,-.25))))
    q['hipR']=eu(TW*.95,0,-6);return aim(q,m)
NO=lambda u:float(np.interp(u,[.18,.40,.52,.66,.74,HT-SL-.015,HT-SL],[UP,UP-.02,.47,.13,.055,.045,0.]))     # 残りの刃の長さ。最後の5cmで一度止まる
def fin(t):     # 向こう側: 抜き終えて滑り込み、刀を立てて、静かに納める
    u=t-SL;z=Z+.75*max(0,1-u/.26)**2.2;e=float(ss(HT+.02,HT+.14,t));c=lambda x:dict(A.MD.at(.16+.26*x/.18),mode='cut',out=.6,two=False)
    if u<.18:q=dict(c(u),headR=eu(-4,-10,0))
    else:
        q=tate(NO(u));k=float(ss(.18,.30,u))
        if k<1:q=dict(blend(dict(c(.18),headR=eu(-4,-10,0)),q,k),mode='cut' if k<.5 else 'sheath')
    q=dict(q,close=.52-.24*e,ang=.5,mth=.35)     # 半目のまま見据え、鍔が鳴った時に少しだけ開く
    if e>0:q['headR']=eu(-4+3*e,-9+3*e,-7)
    return at(q,.0,z)
KEY=[(0,R0),(PRE,R1),(PRE+.01,R1),(VA,R2)]
def body(t):
    if t<VA:
        for (a,p),(b,q) in zip(KEY[:-1],KEY[1:]):
            if t<=b:u=(t-a)/(b-a);return blend(p,q,u*u*(3-2*u)),OFF
    if t<SL:return at(R2,0,40),OFF
    if t<BK:return fin(t),OFF
    return I0,OFF
BK=1.776
def face(P):
    q=P['q'];v.EX.clear();v.EX.update({'Fcl_EYE_Close':q.get('close',0),'Fcl_BRW_Angry':q.get('ang',0),'Fcl_MTH_Angry':q.get('mth',0)});return bd0(P)
bd0=M.body;M.body=face
CK=[[.00,FX+.10,EY+.02,FZ-1.45,FX,EY-.030,FZ, 19,.05],
 [.06,FX+.05,EY+.01,FZ-1.40,FX,EY-.018,FZ, 15,.02],
 [.22,FX+.03,EY,FZ-1.38,FX,EY-.012,FZ, 13.6,0],
 [.40,FX+.02,EY,FZ-1.36,FX,EY-.010,FZ, 12.8,0],
 [.406,-.55,1.45,-5.75,.05,1.14,-3.1, 44,-.05],
 [.50,-.40,1.42,-5.72,-.10,1.16,-3.1, 43,-.03],
 [.59,-.32,1.40,-5.68,-.20,1.17,-3.1, 42,0],
 [.70,.08,1.34,-5.60,.05,1.24,-3.1, 37,.02],
 [1.336,.07,1.30,-5.35,.05,1.26,-3.1, 34,0],
 [1.771,.06,1.30,-5.32,.05,1.27,-3.1, 33.5,0],
 [1.776,1.05,1.85,3.7,.15,1.25,-.6, 46,.03],
 [2.02,1.05,2.05,4.70,.15,1.25,-.60,50,0]]
CAM=Cam(CK,[(0,2.02,0,2.02,lambda u:u,0)],lambda t:.55+.20*ss(0,.12,t)-.35*(t>=SL)-.40*ss(BK,BK+.08,t))
CINE=[];GL=[];LTB=[];EN=[];LNF=[]
def play(ts):
    for a,b in zip(ts[:-1],ts[1:]):
        t=(a+b)/2;q,ph=body(t);c=CAM.shot(a+1e-5,b-1e-5);q=dict(q,eye=tuple(c['p']));CINE.append((q,ph,None,c,round(float(b-a),4)))
        g=(.9*np.exp(-((t-HT)/.03)**2) if t>1.2 else 0);GL.append(round(float(g),3));EN.append(int(t>=SL));LNF.append(int(LN<=t<SL));f=t-PRE;LTB.append(([round(float(np.interp(f/(VA-PRE),[.125,.375,.625,.875],[.36,.50,.55,.86])),4),.055,1.,.62] if f>0 else [0,0,0,round(.45+.20*float(ss(0,.10,t)),3)]) if t<VA else 0)     # 顔を横切る刃の反射: 高さ, 幅, 強さ, 顔の暗さ
play(np.linspace(0,PRE,9));NP=len(CINE);play(np.linspace(PRE,VA,5));J0=len(CINE);play([VA,(VA+LN)/2,LN]);play([LN,LN+.03,SL])
S0=len(CINE);play(np.linspace(SL,SL+.20,8));play(np.linspace(SL+.20,SL+.74,15));play([SL+.74,HT-.09,HT-.015,HT]);HIT=len(CINE);play([HT,HT+.12]);play(np.linspace(HT+.12,BK,7));B0=len(CINE);play(np.linspace(BK,2.02,7));CAM.BL[:3]=[[-.10,0],[-.05,0],[-.02,0]]
CAM.BL[J0:J0+2]=[[0,0,.10],[-.05,0,.22]];CAM.BL[S0:S0+4]=[[.12,.0],[.10,0],[.06,0],[.03,0]];CAM.BL[B0:B0+3]=[[0,0,.26],[0,0,.14],[0,0,.05]]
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
    J=[([(CINE[a][0],2.5/12)]*6,[(FR[i],*CINE[i][:3],CINE[i][4],w(i)) for i in range(a,b)],D) for a,b in((0,J0),(S0,B0),(B0,NC))]+[([(CINE[J0-1][0],2.5/12)]*6,[(FR[i],*ALL[i][:3],.03,w(i)) for i in range(J0,S0)],D)]
    J=[j for j in J if any(x[-1] for x in j[1])]
    if N:FR=[f for f in FR if f in N]
    for i,a in v.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    json.dump([[n,[['x',1080,1688]],ALL[int(n[5:])][3]] for n in FR],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS)
    with Pool(4) as P:P.map(k.sim,J,chunksize=1);k.subprocess.run(['node',D+'/r.js',T3,D],check=True);M.atlas(P.map(k.ps,[(f'{D}/{n}','x') for n in FR]),f'{D}/atlas_x.png')
    json.dump(outj(),open(D+'/cine.json','w'));print(len(FR),'コマ',len(CINE),'J0',J0,'S0',S0,'HIT',HIT,'B0',B0,round(sum(c[4] for c in CINE),2),'秒')
