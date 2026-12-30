"""刀(居合)用の動き。anim6 と同じく全部アセットから組む。守りの間は抜かず、パリィは鞘に収めたまま柄を当てて弾く(柄当て)。反撃で初めて抜く。
足すのは、刀と鞘の位置合わせだけ。決め技の専用カットはまだ無い"""
import copy
import anim6 as A6
from anim6 import *
from anim6 import S,DUR
from miko import SM,SD
CINE=[];DA,RA,RB,RR='Sword_Dash','Sword_Regular_A','Sword_Regular_B','Sword_Regular_B_Rec'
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
