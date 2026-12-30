"""刀(居合)用の動き。anim6 と同じく全部アセットから組む。守りの間は抜かず、パリィは鞘に収めたまま柄を当てて弾く(柄当て)。反撃で初めて抜く。
足すのは、刀と鞘の位置合わせだけ"""
import copy
import anim6 as A6
from anim6 import *
from anim6 import S,DUR
from miko import SM,SD
DA,RA,RB,RR='Sword_Dash','Sword_Regular_A','Sword_Regular_B','Sword_Regular_B_Rec'
def hip(q):R=rot(*q['hipR']);return V(*q['hip'])+R@SM,R@SD,R
def iai(q,out=0.):
    """鞘は左腰。右手は柄、左手は鞘の口。out=抜いている長さ"""
    q=copy.deepcopy(q);m,d,R=hip(q);g=m-d*(.10+out);q.update(sword=tuple(d),flat=tuple(R@V(0,-1,0)),grip=tuple(g),handR=tuple(g),handL=tuple(m+d*.06));return q
def tsuka(q,low=0.):
    """柄当て: 手の動きは素材のまま、刀を鞘ごと「手と左腰を結ぶ線」に乗せる。柄頭が先に出る。low=手を腰の高さへ下げる度合い"""
    q=copy.deepcopy(q);m,sd,R=hip(q);g=V(*q['grip']);g=g+V(0,(m[1]-g[1])*low,0);d=unit(m+sd*.30-g);q.update(grip=tuple(g),handR=tuple(g),sword=tuple(d),flat=tuple(R@V(0,-1,0)),handL=tuple(g+d*.25));return q
def tag(q,mode,out=0.):   # in=抜いていない / out=抜きかけの長さ
    q=dict(q);q.update(mode=mode,out=out)
    if mode!='cut':
        g,d=V(*q['grip']),unit(V(*q['sword']));w=.25 if mode=='held' else .16+out;q['handL']=tuple(g+d*w);q['two']=w
    return q
ready=lambda t=0.,x=.12:iai(upper(idle(t,x=x),U.pose(RB,.15)))
J0=ready();A2.I.update({c:J0[c] for c in J0 if c not in('hair','clothL','clothR')})
def sheet_(n,M,d,modes,first={},tr={},end=True):
    cut(n,M,d,first,tr,end);S[n]=[(tag(f[0],*modes(i)),)+tuple(f[1:]) for i,f in enumerate(S[n])]
held=lambda i:('held',)
S['idle']=[(tag(spine(ready(2.5*i/12)),'held'),TAU*i/12,None) for i in range(12)]
# 溜め: 柄を握ったまま、腰を深く沈めて静止
deep=lambda t=.16:iai(U.pose(RB,t,x=.20,z=-.06,yaw=-58.))
M=mv([(0,J0),(.14,iai(U.pose(RB,.08,x=.16,z=-.05,yaw=-58.))),(.34,deep(.15)),(.60,deep())],.0001)
sheet_('charge',M,[.05,.06,.06,.06,.08,.10,.10],held,end=False)
for j in range(4):S['charge'].append((tag(spine(deep(.16+.004*np.sin(TAU*j/4)))|{c:M.at(.6,False)[c] for c in('hair','clothL','clothR')},'held'),j,None))
# 反撃: 一瞬で抜いて横に払い、振り抜いた形で止める → 納刀
KD=dict(x=-.17,z=-.10)
bk=lambda o:iai(upper(idle(.5,x=.10),U.pose(RB,.15)),o)
M=mv([(0,iai(U.pose(DA,.19,x=.05,z=-.08),.30))]+seg(U,DA,.26,.38,.022,.075,step=.012,x=(.0,-.17),z=-.10,yaw=(10.,46.))+seg(U,DA,.40,.86,.10,.42,yaw=(46.,50.),**KD)+[(.54,bk(.62)),(.66,bk(.30)),(.76,bk(0.)),(.90,J0)])
def ms(i):return ('cut',) if i<10 else ('sheath',[.62,.42,.20,0.,0.][min(4,i-10)])
sheet_('strike',M,[.034]*3+[.10]+[.06]*3+[.06]*4+[.065]*4,ms,{0:.040,1:.066,2:.098},{0:(.015,.040),1:(.022,.066),2:(.034,.098),3:(.055,.108)})
# パリィ(柄当て): 腹の高さへまっすぐ突く / 顔の高さへ突き上げる。止まる最初のコマで、柄が前に出ている
def par(n,c,b,rec,r0,r1,T0,low=0.,**k):
    t=lambda L:[(a,tsuka(q,low)) for a,q in L]
    M=mv(t(seg(U,c,b[0],b[1],-.03,.10,step=.012,**k))+t(seg(U,c,b[1],b[2],.12,.26,**k))+t([(.36,U.pose(rec,(r0+r1)/2,**k))])+[(.50,iai(upper(idle(.2,x=.1),U.pose(RB,.15)))),(.74,J0)])
    sheet_(n,M,[.05]*3+[.055]*4+[.055]*3+[.06]*3,held,{0:T0,1:T0+.03,2:.14})
par('parry',DA,(.27,.38,.60),DA,.62,.90,.075,low=.35,x=-.05,z=-.10,yaw=46.)
par('parryB',RB,(.225,.31,.50),RR,.20,.50,.080,x=-.02,z=-.08,rise=22.,yaw=12.)
for n in('dodgeR','dodgeL','hit','leap'):S[n]=[(tag(iai(upper(f[0],J0) if n!='hit' else f[0]),'held'),)+tuple(f[1:]) for f in S[n]]
# 勝利: 抜き打ちに払い上げ、ゆっくり納めて止まる
M=mv(seg(U,RB,.16,.36,0,.12,step=.01,x=-.04,z=-.08,rise=12.)+seg(U,RR,.05,.45,.16,.46,x=-.04,z=-.08,rise=12.)+[(.62,bk(.62)),(.76,bk(.30)),(.92,bk(0.)),(1.1,J0)])
sheet_('land',M,[.034]*3+[.08]+[.06]*5+[.07]*4+[.3]+[.06]*2,lambda i:('cut',) if i<9 else ('sheath',[.60,.45,.28,.10,0.,0.,0.][i-9]),{0:.03,1:.065,2:.10},{0:(0,.03),1:(.02,.065),2:(.045,.10)});DUR['landHold']=13
FR=[(n,i,*f) for n,s in S.items() for i,f in enumerate(s)]

# ---- 決め技の専用カット
# 溜め(HOLD): 斜め前から。溜めた分だけ、刃が鞘から約10cmまでのぞく
# 全編: 閃光 → 抜き打ち → 敵の向こうで静かに納刀 → 鍔が鳴った瞬間(HIT)に、遅れて空間が割れる / 短縮: 閃光 → 横一文字 → 納刀
CINE=[];c_=lambda p,l,f,r=0,o=(0,0,0):dict(p=p,l=l,f=f,r=r,o=o);sm=lambda u:u*u*(3-2*u)
def mix(a,b,u):u=sm(min(1,max(0,u)));return {k:[round(float(x+(y-x)*u),4) for x,y in zip(a[k],b[k])] if k in'plo' else round(float(a[k]+(b[k]-a[k])*u),4) for k in a}
def put(q,cam,d,mode='sheath',out=0.,tr=None):
    q=tag(q,mode,out)
    if mode=='sheath':w=q['two']+.08;q['two']=w;q['handL']=tuple(V(*q['grip'])+unit(V(*q['sword']))*w)   # のぞいた刃を左手で隠さない
    q['eye']=tuple(cam['p']);CINE.append((spine(q),len(CINE)*.45,tr,cam,d))
HA,HB=c_((-.95,1.10,-2.75),(-.03,1.0,0),46,-.02),c_((-.90,1.0,-2.35),(-.03,1.02,0),38,-.07)
NH=10;low=lambda t,o:iai(upper(U.pose(RA,t,x=.05,z=0.),U.pose(RB,.15)),o)
for i in range(NH):u=i/(NH-1);put(low(.02+.08*sm(min(1,u*2.5)),.005+.095*u),mix(HA,HB,u),.06,out=.005+.095*u)
ZF=-3.35;BK=c_((1.05,1.75,4.0),(.15,1.10,-.6),50,.05);RV0,RV1=c_((.55,1.25,-3.35),(-.13,1.02,0),46,0,(0,0,ZF)),c_((.42,1.18,-2.95),(-.10,1.04,0),43,-.03,(0,0,ZF))
MD=mv([(0,iai(U.pose(DA,.19,x=.05,z=-.08),.30))]+seg(U,DA,.26,.38,.022,.075,step=.012,x=(.0,-.17),z=(-.1,-.35),yaw=(10.,46.))+seg(U,DA,.40,.62,.10,.60,yaw=46.,x=-.17,z=-.35),.02)
def slash(cam,dz):
    for i,(a,b) in enumerate(((.0,.030),(.018,.062),(.030,.10))):
        c=dict(cam);c['o']=(0,0,dz*i);put(MD.at(b),c,.038,'cut',tr=MD.trail(a,b) if i else None)
F0=len(CINE)
for i in range(2):put(low(.10,.10),HB,.06,out=.10)
slash(BK,-.55)
RQ=U.pose(DA,.62,x=.0,z=.0,yaw=46.);sh_=lambda o:iai(upper(idle(.5,x=.0),U.pose(RB,.15)),o);MR=mv([(0,RQ),(.26,RQ),(.50,sh_(.60)),(.62,sh_(.42)),(.90,sh_(.10)),(1.02,sh_(.06)),(1.06,sh_(0.)),(2.,sh_(0.))],.02)
for i in range(16):
    x=i*.07;o=0 if x<.44 else float(np.interp(x,[.50,.62,.90,1.02,1.06],[.60,.42,.10,.06,0.]));put(MR.at(x),mix(RV0,RV1,x/1.05),.056,'cut' if x<.44 else 'sheath',out=o)
HF=len(CINE)
for i in range(8):put(MR.at(1.2+i*.05),RV1,.16 if i==0 else .06)
EB=c_((1.05,2.0,4.2),(.15,1.25,-.6),50)
for i in range(6):put(ready(.3+i*.05),mix(EB,c_((1.05,2.05,4.7),(.15,1.25,-.6),50),i/5),.05)
F1=len(CINE)
for i in range(2):put(low(.10,.10),HB,.05,out=.10)
slash(BK,0.);HS=len(CINE)-1
for i in range(7):put(MD.at(.12+.05*i),mix(BK,EB,i/6),.12 if i==0 else .055,'cut')
MB=mv([(0,MD.at(.45)),(.16,bk(.60)),(.30,bk(.28)),(.42,bk(0.)),(.56,J0)],.02)
for i in range(9):x=.03+i*.062;put(MB.at(x),mix(EB,c_((1.05,2.05,4.7),(.15,1.25,-.6),50),i/8),.055,'cut' if x<.13 else 'sheath',out=float(np.interp(x,[.16,.30,.42],[.60,.28,0.])))
CINE_HIT=HF;CINE_SHORT=F1;CINE_JOIN=CINE_STEP=0;CINE_X=dict(hold=NH,full=[F0,F1,HF],short=[F1,len(CINE),HS],flash=2,name=['時空断ち','一文字'])
