"""大鎌の子の決め技: 奥でひらりと回る → 首を傾げ、手を顎に添えてこちらを見る → 刹那で目の前へ現れ、もう刃が横から掛かっている → 引いて刈る → 構えへ戻る
MOTION=anim7 WHOLE=全身のVRM PAINT=0 python3 kama_cine.py three.min.js 出力先 [cine_番号 ...]   出力は atlas_x.png と cine.json"""
import os,sys;os.environ['MORPH']='Fcl_EYE_Highlight_Hide,Fcl_EYE_Close,Fcl_EYE_Joy,Fcl_MTH_Fun,Fcl_MTH_U,Fcl_BRW_Sorrow'
ARG=sys.argv[1:];sys.argv=sys.argv[:1]
import kama as k,anim7 as A
from kama import np,M,v,Pool,json,Image
from vita import V,unit,rot,slerp
from mocap import euler
from scipy.spatial.transform import Rotation as Ro
from cinecam import Cam,IO,ss
k.reaper.INK=k.reaper.HX('352b5c')     # 柄が目の前に来るので、暗い背景に溶けない明るさにする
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
def turn(q,a):
    """体ごと縦の軸で回す(度)"""
    R=Ro.from_euler('y',a,degrees=True).as_matrix();h=V(*q['hip'])*[1,0,1];q=dict(q)
    for c in('hip','handR','handL','grip','footR','footL'):q[c]=tuple(R@(V(*q[c])-h)+h)
    for c in DIR+('chest',):q[c]=tuple(R@V(*q[c]))
    for c in('hipR','chestR','headR'):q[c]=tuple(euler(R@rot(*q[c])))
    return q
FAR=.75
SC=dict(slide=0.)
# 奥でひらりと回る(終わりの姿勢は頬杖と同じ足)
W0=P_((.02,H-.01,FAR),-2,8,0,(0,-6,8),(.33,1.02,FAR-.16),(.22,.97,-.05),(.97,-.22,0),(-.42,1.02,FAR-.10),(.10,0,FAR+.02),(-.08,.03,FAR-.06),close=.8,smile=.3,**SC)
# 首を深く傾げ、左手を顎に添えてこちらを見る。鎌は脇に立て、刃が頭の上に弧を描く
PO=P_((.07,H-.03,FAR),7,9,7,(4,3,27),(.36,.98,FAR-.20),(.12,.99,-.04),(1,-.12,0),(-.100,1.335,FAR-.185),(.13,0,FAR+.03),(-.07,0,FAR-.10),close=.30,smile=.75,eye=0,touch=1.,elbL=tuple(unit(V(-.35,-1,-.25))),**SC)
P2=P_((.075,H-.035,FAR),8,10,8,(4,4,31),(.36,.975,FAR-.20),(.12,.99,-.04),(1,-.12,0),(-.110,1.325,FAR-.19),(.13,0,FAR+.03),(-.07,0,FAR-.10),close=.22,smile=.85,eye=0,touch=1.,elbL=tuple(unit(V(-.35,-1,-.25))),**SC)
# 目の前: 両手で持った柄を横から相手の首の脇へ通す。刃は首(カメラ)の後ろに回る
def two(g,d,o=-.30):d=unit(V(*d));return dict(grip=tuple(g),handR=tuple(g),sword=tuple(d),handL=tuple(V(*g)+d*o),two=True)
def near(hip,lean,yaw,roll,head,g,d,**x):return P_(hip,lean,yaw,roll,head,g,d,(1,.0,.05),g,(.12,0,hip[2]-.12),(-.14,0,hip[2]+.06),**two(g,d),**x)
SD=near((.02,H-.13,-1.28),14,6,-1,(2,-4,0),(.02,1.17,-1.62),(.93,.16,-.30),slide=0,close=.45,smile=.5)
HK=near((.00,H-.15,-1.34),19,12,-3,(3,2,-9),(-.03,1.17,-1.72),(.46,.30,-.83),slide=0,close=.08,smile=.7)
SM=near((.00,H-.155,-1.37),21,13,-4,(4,5,-15),(-.03,1.18,-1.74),(.43,.31,-.84),slide=0,close=.0,smile=.95)
# 掛けたまま、相手から見て右(自分の左)へ振り抜く。刃は回る向きの先へ向ける
def sw(hip,lean,yaw,g,d,up=0.,**x):q=near(hip,lean,yaw,2,(yaw*.75,-8,-3),g,d,**x);q['flat']=tuple(unit(V(d[2],-up,-d[0])));q['footR']=(.14,I0['footR'][1],hip[2]-.10);q['footL']=(-.20,I0['footL'][1],hip[2]+.10);return q
S1=sw((.00,H-.15,-1.30),16,20,(-.05,1.17,-1.62),(-.30,.10,-.95),close=.0,smile=.8)
S2=sw((-.02,H-.14,-1.12),11,46,(-.20,1.16,-1.36),(-.96,.02,-.28),up=.35,close=.3,smile=.5)
S3=sw((-.03,H-.13,-.92),7,84,(-.36,1.16,-.92),(-.36,.02,.93),up=.9,close=.9,smile=.3)
S4=sw((-.02,H-.11,-.84),4,92,(-.36,1.15,-.80),(-.10,.12,.99),up=1.0,close=1.,smile=.2)
# 頬杖: 手の弧と、胸→手→頭の順に遅れて動く時間差は、購入した感情モーション(落胆)を左右反転して使う。数値はここに書かず、環境変数CGのFBXから読む
def _src():
    from cgfbx import Scene
    s=Scene(os.environ['CG']+'/emotion/Emotion/CBG_Disappointment.fbx');T=np.arange(0,2.01,.05);I=s.world(0.);W=[s.world(t) for t in T];p=lambda w,n:np.array(w[n])[:3,3];e=lambda w,n:Ro.from_matrix(np.array(w[n])[:3,:3]@np.array(I[n])[:3,:3].T).as_euler('yxz',degrees=True)
    H_=np.array([p(w,'hand_r')-p(w,'head') for w in W]);h=np.array([e(w,'head') for w in W]);c=np.array([e(w,'spine_03')[1] for w in W]);x=np.array([p(w,'pelvis')[0] for w in W]);k=lambda a:a/a[int(1.7/.05)]
    return T,np.c_[(H_-H_[int(1.0/.05)])*[1,1,-1]*.0095,k(h),k(c),k(x)]
ST,SV=_src();sv=lambda u:np.array([np.interp(u,ST,SV[:,i]) for i in range(8)])
TAU=lambda t:np.interp(t,[.20,.92,1.14],[.05,1.05,1.7]);HA=V(-.42,1.02,FAR-.10);HB=V(-.103,1.332,FAR-.187)
def chin0(t):
    u=TAU(t);a=sv(u);a0=sv(.05);g=ss(.05,.9,u);L=lambda p,q,w:p+(q-p)*w;l=lambda p,q,w:tuple(V(*p)*(1-w)+V(*q)*w);hy,hp,hr,cy,hx=a[3:];hr=max(hr,-.45)
    b=ss(.02,.62,u)     # 鎌を持つ右手は、腰の横を回って背中へ隠す
    hand=HB+a[:3]+(HA-HB-a0[:3])*(1-ss(.05,.50,u))
    return P_((L(.02,.075,hx),L(H-.01,H-.035,g),FAR),L(-2,8,cy),L(8,10,cy),L(0,8,cy),(L(0,4,hy),L(-6,4,hp),L(8,31,hr)),tuple(V(*l((.33,1.02,FAR-.16),(.13,.97,FAR+.23),b))+V(.20,0,.03)*np.sin(np.pi*b)),l((.22,.97,-.05),(.20,.97,.10),b),l((.97,-.22,0),(1,-.20,0),b),tuple(hand),l((.10,0,FAR+.02),(.13,0,FAR+.03),g),l((-.08,.03,FAR-.06),(-.07,0,FAR-.10),g),close=L(.8,.22,ss(.70,1.15,u)),smile=L(.3,.85,ss(.8,1.4,u)),touch=float(ss(.30,.66,u)),elbL=tuple(unit(V(*l((-.6,-.8,.1),(-.35,-1,-.25),g)))),elbR=tuple(unit(V(*l((.8,-.6,.3),(1,-.25,.55),b)))),**SC)
headp=lambda q:np.array(ps0(q)['T']['J_Bip_C_Head'][2])
def chin(t):
    """体の線: 腰を手の側(-x)へ出して骨盤を傾け、肩は逆に傾ける。重心は左足、右膝はゆるめる。手は頭が動いた分だけ付いていく"""
    q=chin0(t);w=ss(.15,.95,TAU(t));o=dict(q);y,p_,r_=Ro.from_matrix(rot(*q['chestR'])).as_euler('yxz',degrees=True);HX,HR,CL,SR=.24,20,18,8     # 腰を出す量, 骨盤の傾き, 胴の返し, 肩の傾き
    m=lambda c,x=0,y=0,z=0:tuple(V(*q[c])+V(x,y,z)*w)
    o.update(hip=m('hip',-HX,-.012,0),hipR=eu(y*.5-10*w,p_*.3,-HR*w),chest=tuple(Ro.from_euler('yxz',[y*.7,p_*.7,r_*.6*(1-w)-CL*w],degrees=True).as_matrix()@V(0,np.linalg.norm(V(*q['chest'])),0)),chestR=eu(y+4*w,p_,r_+SR*w))
    o.update(footL=m('footL',-.06,0,.05),footR=m('footR',-.01,.0,-.10),kneeR=tuple(unit(V(.1-.25*w,.1,-1))),toeR=tuple(unit(V(.12+.15*w,-.1,-1))),grip=m('grip',-.07,-.01,.02),handR=m('handR',-.07,-.01,.02))
    d=headp(o)-headp(q);o['handL']=tuple(V(*q['handL'])+d*float(ss(.1,.6,TAU(t))));return o
GO,IN=1.14,1.20     # 消える → 目の前にいる。間は残像だけ
HT=1.50
HK0=blend(SD,HK,.55)
G1=dict(at(P_((.02,H-.16,-1.28),32,10,-6,(2,14,-6),(.10,1.08,-1.60),(.93,.16,.30),(1,0,.05),(.1,1.08,-1.6),(.16,0,-1.5),(-.14,.10,-.95),**two((.10,1.08,-1.60),(.93,.16,.30)),slide=0,close=.5,smile=.6),.20,1.40))
G2=at(blend(G1,at(SD,.20,1.40),.5),-.36,-.80)
KEY=[(IN,HK0),(IN+.09,HK),(HT-.05,SM),(HT+.02,S1),(HT+.08,S2),(HT+.17,S3),(HT+.32,S4),(HT+.66,I0)]
def body(t):
    if t<GO:q=chin(t);return (turn(q,-300*(1-t/.40)**1.9) if t<.40 else q),OFF     # 回り終わる前から、手はもう上がり始める
    if t<IN:return at(SD,0,40),OFF
    for (a,p),(b,q) in zip(KEY[:-1],KEY[1:]):
        if t<=b:
            u=(t-a)/(b-a);o=blend(p,q,1-(1-u)**2.5 if a==IN else 1-(1-u)**2 if a==HT+.17 else u if b in(HT+.08,HT+.17) else u**1.6 if a==HT-.05 else ss(0,1,u));return o,OFF
    return I0,OFF
FI={'Index':(30,48,30),'Middle':(44,58,36),'Ring':(56,64,40),'Little':(64,66,42)};ps0=M.pose
def pose(q):     # 左手: 軽く握って、甲をこちらへ向け、指を自分の顎に添える形
    P=ps0(q);w=q.get('touch',0)
    if w>0:
        T=P['T'];A,o,h=T['J_Bip_L_Hand'];s=np.linalg.norm(A[:,0]);f=unit(V(.30,1,.18));y=V(-.30,.1,-1);y=unit(y-f*(y@f));A1=slerp(A/s,np.stack([-f,y,np.cross(-f,y)],1),w)*s;T['J_Bip_L_Hand']=(A1,o,h)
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
def ex(P,ph):     # 刃を追う、白から紫へ消えていく弧
    o=ex0(P,ph);c=P['q'].get('cut')
    if c is not None:
        g,d=P['grip'],P['d'];t1=np.arctan2(-d[0],-d[2]);r=.050*(1-c)**.7+.003;L=[g+V(-np.sin(z)*1.0,d[1]*.9,-np.cos(z)*1.0) for z in np.linspace(t1-2.4*(1-c)**.8-.05,t1,26)]     # 刃の通った所をなぞる
        for m,cl,z in((1.,('b48cff','5a2fb0'),1.),(.5,('ffffff','e2ccff'),1.04)):o.append((*M.tube([g+(p-g)*z for p in L],lambda u,m=m:r*m*np.sin(np.pi*min(1,u*.96+.02))**.8+.001,lambda u,cl=cl:M.HX(cl[0])*u+M.HX(cl[1])*(1-u)),8))
    return o
M.extras=ex
# カメラは敵の目線で固定し、奥の全身を写したまま待つ。本人が目の前まで来て寄りになる → 刈られて傾き、落ちる → 後ろへ
CK=[[.00, .00,1.50,-1.45, .02,1.10,1.75, 40, 0],
 [.94, .00,1.50,-1.45, .02,1.10,1.75, 40, 0],
 [1.10,.00,1.50,-1.45, .02,1.10,1.75, 40, 0],
 [1.31,.00,1.50,-1.45, .02,1.10,1.75, 40, 0],
 [1.36,.00,1.49,-1.45, .03,1.10,1.75, 42,.02],
 [1.41,-.75,1.46,-1.80,-.20,1.25,-.45, 46,-.08],
 [1.47,-2.35,1.42,-1.20,-.38,1.18, -.12, 54,-.12],
 [1.54,-3.25,1.85,.55,-.40,1.12, .20, 58,-.08],
 [1.70,-3.20,1.95,1.20,-.38,1.12, .24, 57,-.03],
 [1.86,-.90,1.92,4.05, .05,1.20,-.20, 50, 0],
 [2.02,1.05,2.05,4.70, .15,1.25,-.60, 50, 0]]
CAM=Cam(CK,[(0,HT+.01,0,1.36,lambda u:u,0),(HT+.01,HT+.18,1.36,1.54,IO(1.5),4),(HT+.18,HT+.34,1.54,1.70,lambda u:u,0),(HT+.34,HT+.66,1.70,2.02,IO(1.7),0)],
 lambda t:.35+.35*ss(.30,.50,t)-.70*ss(HT,HT+.04,t)+.45*ss(HT+.03,HT+.08,t)*(1-ss(HT+.18,HT+.42,t)))
CINE=[]
def play(ts,sq=None):
    for a,b in zip(ts[:-1],ts[1:]):
        m=(a+b)/2;q,ph=body(m);tr=None
        if HT+.015<m<HT+.315:q=dict(q,cut=(m-HT-.015)/.30)     # 刈り取る弧
        CINE.append((q,ph,tr,CAM.shot(a,b),round(float(b-a) if sq is None else sq,4)))
play(np.linspace(0,.36,10));play(np.linspace(.36,.92,17));play(np.linspace(.92,GO,5));J0=len(CINE);play([GO,(GO+IN)/2,IN]);play([IN,IN+.03,IN+.06,IN+.09]);CAM.BL[J0:J0+5]=[[0,0],[0,0,.14],[0,0,.24],[-.03,0,.10],[0,0]];play(np.linspace(IN+.09,HT-.05,5))
play([HT-.05,HT-.028,HT-.006,HT+.015])
SHORT=JOIN=HIT_=len(CINE);play([HT+.015,HT+.04,HT+.065,HT+.09,HT+.12,HT+.15,HT+.18,HT+.22,HT+.27,HT+.32]+list(HT+.32+.34*np.arange(1,9)/8));CAM.BL[HIT_:]=[[x*k for x in b] for b,k in zip(CAM.BL[HIT_:],[.6,.5,.4,.25]+[0]*6+[.45]*8)]     # 振り抜いた横顔ははっきり見せる
# 残像: 再生はされない絵をアトラスの末尾に足し、コマごとに [絵の番号, 濃さ] で重ねる
XT=[(q,OFF,None,CINE[J0][3],.03) for q in(G1,G2)];NC=len(CINE);GH={J0:[[J0-1,.55],[NC,.70]],J0+1:[[J0-1,.28],[NC,.45],[NC+1,.80]],J0+2:[[NC+1,.42],[NC,.20]],J0+3:[[NC+1,.20]]}
LT='L=normalize(vec3(-.55,.72,.62))';assert LT in M.JS
M.JS=M.JS.replace(LT,'L=normalize(mix(vec3(-.55,.72,.62),vec3(-.70,.62,-.55),smoothstep(2.4,-.2,cameraPosition.z)))')
if __name__=='__main__':
    sys.argv[1:]=ARG;T3,D,*N=ARG;os.makedirs(D,exist_ok=True);ALL=CINE+XT;FR=[f'cine_{i:02d}' for i in range(len(ALL))]
    J=[([(W0,2.5/12)]*6,[(FR[i],*CINE[i][:3],CINE[i][4],not N or FR[i] in N) for i in range(len(CINE))],D),([(CINE[J0-1][0],2.5/12)]*6,[(FR[NC],*XT[0][:3],XT[0][4],not N or FR[NC] in N),(FR[NC+1],*XT[1][:3],XT[1][4],not N or FR[NC+1] in N)],D)]
    if N:FR=[f for f in FR if f in N]
    for i,a in v.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    json.dump([[n,[['x',1080,1688]],ALL[int(n[5:])][3]] for n in FR],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS)
    with Pool(4) as P:P.map(k.sim,J,chunksize=1);k.subprocess.run(['node',D+'/r.js',T3,D],check=True);M.atlas(P.map(k.ps,[(f'{D}/{n}','x') for n in FR]),f'{D}/atlas_x.png')
    json.dump({'cam':[c[3] for c in CINE],'dur':[c[4] for c in CINE],'hit':HIT_,'short':SHORT,'join':JOIN,'step':-9,'x':None,'solo':1,'n':len(ALL),'ghost':GH,**CAM.out()},open(D+'/cine.json','w'));print(len(FR),'コマ',len(CINE),HIT_,round(sum(c[4] for c in CINE),2),'秒')
