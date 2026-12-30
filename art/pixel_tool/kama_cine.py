"""大鎌の子の決め技: 遠くでうつむく → コマを飛ばして目の前へ現れる → 顎の下に指を添える → 刃を横からスッと掛けて微笑む → 引いて刈る → 構えへ戻る
MOTION=anim7 WHOLE=全身のVRM PAINT=0 python3 kama_cine.py three.min.js 出力先 [cine_番号 ...]   出力は atlas_x.png と cine.json"""
import os,sys;os.environ['MORPH']='Fcl_EYE_Highlight_Hide,Fcl_EYE_Close,Fcl_EYE_Joy,Fcl_MTH_Fun,Fcl_MTH_U,Fcl_BRW_Sorrow'
ARG=sys.argv[1:];sys.argv=sys.argv[:1]
import kama as k,anim7 as A
from kama import np,M,v,Pool,json,Image
from vita import V,unit,rot,slerp
from mocap import euler
from scipy.spatial.transform import Rotation as Ro
from cinecam import Cam,IO,ss
I0=dict(k.low(next(f for f in A.FR if f[0]=='idle'))[2]);OFF=-9
eu=lambda y,p,r:tuple(euler(Ro.from_euler('yxz',[y,p,r],degrees=True).as_matrix()))
VEC=('hip','chest','handR','handL','grip','footR','footL','elbR','elbL','kneeR','kneeL','toeR','toeL','sword','flat');DIR=VEC[7:]
def blend(a,b,w):
    if w<=0:return a
    if w>=1:return b
    q=dict(a)
    for c in('hipR','chestR','headR'):q[c]=tuple(euler(slerp(rot(*a[c]),rot(*b[c]),w)))
    for c in VEC:x=V(*a[c])*(1-w)+V(*b[c])*w;q[c]=tuple(unit(x) if c in DIR else x)
    for c in('slide','eye','close','smile','lip','touch'):q[c]=a.get(c,0)*(1-w)+b.get(c,0)*w
    q['two']=(a if w<.5 else b).get('two',False);return q
def P_(hip,lean,yaw,roll,head,g,d,fl,hand,fR,fL,**x):
    """hip=腰 lean/yaw/roll=上体の倒し・ひねり・傾き head=(左右,上下,傾げ) g=握り d=柄の先 fl=刃の反対側 hand=左手 fR/fL=足"""
    q=dict(I0);c=Ro.from_euler('yxz',[yaw,-lean,roll],degrees=True);q.update(hip=hip,hipR=eu(yaw*.5,-lean*.3,0),chestR=tuple(euler(c.as_matrix())),headR=eu(*head),chest=tuple(Ro.from_euler('yxz',[yaw*.7,-lean*.7,roll*.6],degrees=True).as_matrix()@V(0,np.linalg.norm(V(*I0['chest'])),0)))
    q.update(handR=g,grip=g,sword=tuple(unit(V(*d))),flat=tuple(unit(V(*fl))),handL=hand,footR=(fR[0],I0['footR'][1]+fR[1],fR[2]),footL=(fL[0],I0['footL'][1]+fL[1],fL[2]),kneeR=(.1,.1,-1),kneeL=(-.1,.1,-1),toeR=(.12,-.1,-1),toeL=(-.12,-.1,-1),elbR=tuple(unit(V(.8,-.6,.3))),elbL=tuple(unit(V(-.6,-.8,.1))),slide=0,two=False,eye=0,close=0,smile=0,lip=0,touch=0);q.update(x);return q
H=I0['hip'][1]
def at(q,x,z):return dict(q,**{c:(q[c][0]+x,q[c][1],q[c][2]+z) for c in('hip','handR','handL','grip','footR','footL')})
# 遠くにうつむいて立つ
W0=P_((.03,H-.02,0),4,-7,2,(0,-20,-5),(.42,1.06,-.10),(.55,.12,-.82),(.80,.05,.60),(-.25,.86,-.06),(.11,0,.03),(-.10,0,-.06),slide=.20,close=1.,smile=.2)
FAR=1.35
# 目の前に現れ、左手を伸ばして相手の顎の下に指を添える。鎌は右に寝かせておく
SG=dict(slide=.30);G1=((.50,1.30,-.80),(.70,-.20,-.68),(.80,.05,.60))
AR=P_((.02,H-.05,-.50),-3,-10,2,(-2,-10,-2),*G1,(-.22,1.12,-.86),(.12,0,-.62),(-.12,0,-.40),close=1.,smile=.4,touch=.6,**SG)
CH=P_((.02,H-.04,-.64),11,-17,-3,(0,-6,-9),*G1,(-.03,1.275,-1.16),(.12,0,-.66),(-.12,0,-.62),elbL=tuple(unit(V(-1,-.15,-.35))),close=.80,smile=.7,touch=1.,**SG)
C2=P_((.01,H-.04,-.67),13,-18,-4,(1,-3,-13),*G1,(-.015,1.30,-1.18),(.12,0,-.66),(-.12,0,-.62),elbL=tuple(unit(V(-1,-.15,-.35))),close=.72,smile=.8,touch=1.,**SG)
# 刃を首の高さで横から水平に滑らせて掛ける
HK=P_((.02,H-.04,-.60),12,10,-3,(4,-8,-8),(.47,1.50,-.98),(.06,-.48,-.87),(1,.04,0),(-.27,1.08,-1.0),(.12,0,-.74),(-.12,0,-.66),slide=.34,close=1.,smile=.45)
# 顔を寄せ、頬へ手を伸ばして微笑む
SM=P_((.00,H-.06,-.70),17,8,-4,(5,2,-15),(.44,1.55,-1.02),(.0,-.50,-.86),(1,.08,0),(-.27,1.10,-1.22),(.12,0,-.74),(-.12,0,-.66),slide=.38,close=.35,smile=.8,eye=2)
# 引き刈る: 掛けた刃を手前へ引き寄せて刈り、そのまま鎌を掲げて止まる
SW=P_((.03,H-.08,-.50),3,-26,2,(-4,-4,-8),(.46,1.30,-.36),(.30,-.22,-.93),(1,.0,.3),(-.36,1.0,-.60),(.18,0,-.20),(-.16,0,-.78),slide=.30,close=.6,smile=.6)
RP=P_((.05,H-.12,-.46),6,-30,5,(-6,-12,8),(.44,1.20,-.30),(.34,.90,-.10),(.9,-.4,.1),(-.44,.92,-.40),(.22,0,.06),(-.16,0,-.78),slide=.08,close=1.,smile=.2)
RE=P_((.06,H-.10,-.44),5,-36,5,(-8,-16,9),(.46,1.18,-.26),(.20,.97,-.06),(.95,-.28,.1),(-.46,.88,-.36),(.22,0,.06),(-.16,0,-.78),slide=.08,close=1.,smile=.2)
HT=1.46
KEY=[(.26,AR),(.36,CH),(.72,C2),(.93,HK),(1.16,SM),(HT-.05,SM),(HT+.02,SW),(HT+.12,RP),(HT+.24,RE),(HT+.62,I0)]
JUMP=[(.18,.22,-.30,.70),(.22,.26,.24,.02)]     # 瞬間移動の途中に見せる2コマ: 始め, 終わり, 左右, 前後
def body(t):
    if t<.18:return at(W0,0,FAR),OFF
    for a,b,x,z in JUMP:
        if t<b:return at(blend(W0,AR,.35),x,z+.2),OFF
    for (a,p),(b,q) in zip(KEY[:-1],KEY[1:]):
        if t<=b:
            u=(t-a)/(b-a);o=blend(p,q,1-(1-u)**2.5 if a==.26 else u if b in(.72,HT+.12) else u**1.6 if a==HT-.05 else ss(0,1,u));o['lip']=.55*max(0,np.sin((t-1.18)*30)) if 1.18<t<1.39 else 0;return o,OFF
    return I0,OFF
FI={'Index':(-4,12,18),'Middle':(10,24,26),'Ring':(24,36,34),'Little':(32,44,38)};ps0=M.pose
def pose(q):     # 左手: 手のひらを上へ向け、人差し指だけを伸ばして相手の顎を持ち上げる形
    P=ps0(q);w=q.get('touch',0)
    if w>0:
        T=P['T'];A,o,h=T['J_Bip_L_Hand'];s=np.linalg.norm(A[:,0]);f=unit(V(.24,.68,-.74));y=V(.25,-1,-.95);y=unit(y-f*(y@f));A1=slerp(A/s,np.stack([-f,y,np.cross(-f,y)],1),w)*s;T['J_Bip_L_Hand']=(A1,o,h)
        for k_,an in FI.items():
            t=h+A1@(T[f'J_Bip_L_{k_}1'][1]-o)
            for i in(1,2,3):
                n=f'J_Bip_L_{k_}{i}';b_=np.radians(((34,85,115)[i-1]*(1-w)+an[i-1]*w));c,d=np.cos(b_),np.sin(b_);R=A1@np.array([[c,-d,0],[d,c,0],[0,0,1]]);T[n]=(R,T[n][1],t)
                if i<3:t=t+R@(T[f'J_Bip_L_{k_}{i+1}'][1]-T[n][1])
    return P
M.pose=pose
EYES=[i for i,x in enumerate(v.ND) if x.get('name','').endswith('FaceEye')];bd0=M.body
def face(P):
    q=P['q'];v.EX.clear();c=q.get('close',0);v.EX.update({'Fcl_EYE_Highlight_Hide':1.,'Fcl_EYE_Close':c,'Fcl_MTH_Fun':q.get('smile',0),'Fcl_MTH_U':q.get('lip',0),'Fcl_BRW_Sorrow':.35 if 'smile' in q else 0});e=q.get('eye',0)
    if e:
        R=dict(k.CUR[0][0])
        for i in EYES:R[i]=R[i]@Ro.from_euler('x',-e,degrees=True).as_matrix()
        k.CUR[0]=(R,k.CUR[0][1])
    return bd0(P)
M.body=face
ex0=M.extras
def ex(P,ph):     # 首の高さに走る、白から紫へ消えていく三日月の弧。左の端から痩せて消える
    o=ex0(P,ph);c=P['q'].get('cut')
    if c is not None:
        a=-1.25+1.5*c**1.5;L=[V(1.15*x+.05,1.34+.16*x-.15*(1-x*x)+P['dy'][1]*0,-.98-.35*(1-x*x)) for x in -np.linspace(a,1.25,26)];r=.055*(1-c)**.7+.004
        for m,cl,z in((1.,('b48cff','5a2fb0'),0),(.5,('ffffff','e2ccff'),-.05)):o.append((*M.tube([p+V(0,0,z) for p in L],lambda u,m=m:r*m*np.sin(np.pi*min(1,u*.96+.02))**.8+.001,lambda u,cl=cl:M.HX(cl[0])*u+M.HX(cl[1])*(1-u)),8))
    return o
M.extras=ex
# カメラは動かず待ち、向こうから来る → 顎に触れる手と顔 → 少し引いて鎌を見せる → 目へ寄る → 引き寄せられる → 弾かれる → 後ろへ
CK=[[.00,-.26,1.20,-1.75, .04,1.10,1.60, 31,-.04],
 [.26,-.18,1.34,-1.62, .02,1.38, .40, 36,-.02],
 [.72,-.07,1.47,-1.30, .00,1.42, .15, 35, .04],
 [.93,-.10,1.48,-1.85, .00,1.42, .12, 35, .05],
 [1.41,-.05,1.55,-1.62, .02,1.51, .10, 24, .08],
 [1.46,-.01,1.53,-1.02, .02,1.50, .10, 34, .10],
 [1.52,-.35,.95,-2.60, .10,1.38, .40, 48, .20],
 [1.66,-.45,.85,-2.65, .10,1.40, .40, 48, .14],
 [1.84,-3.0,1.50,.20, .05,1.05, .55, 54, .02],
 [1.96,-1.6,1.80,3.30, .08,1.14, .45, 54, .01],
 [2.08,1.05,2.05,4.70, .15,1.25,-.60, 50, 0]]
CAM=Cam(CK,[(0,.26,0,.26,lambda u:u,0),(.26,.72,.26,.72,lambda u:1-(1-u)**1.8,0),(.72,.93,.72,.93,IO(1.8),0),(.93,HT-.05,.93,1.41,lambda u:1-(1-u)**1.5,0),(HT-.05,HT+.015,1.41,1.46,lambda u:u**1.6,0),(HT+.015,HT+.10,1.46,1.52,lambda u:1-(1-u)**3,0),(HT+.10,HT+.28,1.52,1.66,lambda u:u,0),(HT+.28,HT+.62,1.66,2.08,IO(2.4),8)],
 lambda t:.35+.35*ss(.18,.30,t)-.70*ss(HT,HT+.04,t)+.45*ss(HT+.03,HT+.08,t)*(1-ss(HT+.25,HT+.5,t)))
CINE=[]
def play(ts,sq=None):
    for a,b in zip(ts[:-1],ts[1:]):
        m=(a+b)/2;q,ph=body(m);tr=None
        if HT+.015<m<HT+.19:q=dict(q,cut=(m-HT-.015)/.175)     # 刈り取る弧
        CINE.append((q,ph,tr,CAM.shot(a,b),round(float(b-a) if sq is None else sq,4)))
play([0,.06,.12,.18]);play([.18,.22,.26]);play([.26,.29,.32,.36]);CAM.BL[3:7]=[[.13,.012],[-.13,.012],[.07,.0],[.03,0]];play(np.linspace(.36,.72,7));play(np.linspace(.72,.93,6));play(np.linspace(.93,HT-.05,9))
play([HT-.05,HT-.028,HT-.006,HT+.015])
SHORT=JOIN=HIT_=len(CINE);play([HT+.015,HT+.04,HT+.07,HT+.11,HT+.16,HT+.22,HT+.28]+list(HT+.28+.34*np.arange(1,10)/9))
LT='L=normalize(vec3(-.55,.72,.62))';assert LT in M.JS
M.JS=M.JS.replace(LT,'L=normalize(mix(vec3(-.55,.72,.62),vec3(-.70,.62,-.55),smoothstep(2.4,-.2,cameraPosition.z)))')
if __name__=='__main__':
    sys.argv[1:]=ARG;T3,D,*N=ARG;os.makedirs(D,exist_ok=True);FR=[f'cine_{i:02d}' for i in range(len(CINE))]
    J=[([(W0,2.5/12)]*6,[(FR[i],*CINE[i][:3],CINE[i][4],not N or FR[i] in N) for i in range(len(FR))],D)]
    if N:FR=[f for f in FR if f in N]
    for i,a in v.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    json.dump([[n,[['x',1080,1688]],CINE[int(n[5:])][3]] for n in FR],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS)
    with Pool(4) as P:P.map(k.sim,J,chunksize=1);k.subprocess.run(['node',D+'/r.js',T3,D],check=True);M.atlas(P.map(k.ps,[(f'{D}/{n}','x') for n in FR]),f'{D}/atlas_x.png')
    json.dump({'cam':[c[3] for c in CINE],'dur':[c[4] for c in CINE],'hit':HIT_,'short':SHORT,'join':JOIN,'step':-9,'x':None,'solo':1,**CAM.out()},open(D+'/cine.json','w'));print(len(FR),'コマ',len(CINE),HIT_,round(sum(c[4] for c in CINE),2),'秒')
