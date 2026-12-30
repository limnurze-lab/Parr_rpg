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
# (ヨーイドンの構え: 体を右へひねり、左足を大きく後ろへ引いて右足に乗り、顔だけ敵へ。鞘は左肩の横から斜め上へ)
from cinepose import make,Ro,euler
cSX,cSD,cEL=.32,(-.46,.70,.45),-.6     # 溜めながら半歩右へ入る量(縦画面の左端に鞘を収める), 鞘尻の向き(左上・後ろ), 左肘の上げ
cY0,cLE,cYW,cHY,cBK=.50,60,-42,.8,-.31          # 腰の高さ, 前傾, 右へのひねり(骨盤はその cHY 倍), 腰の前後
cFF,cFB,cLX,cMX,cMZ=.86,.30,-.20,.02,-.29      # 右足を前へ, 左足を後ろへ, 左足を外へ, 鞘の口の左右と前後
cCY,cER=-20,(.9,.5,-.7)                         # 胸のひねりは骨盤より浅くして右肩を前へ。右肘も前へ入れて柄を握り込む(抜き打ちの振り幅を作る)
def deep(t=.16,k=1.):     # k=沈み込む度合い。背筋は骨盤からまっすぐ倒し、右肘は外へ張って胴との間を空け、鞘尻は左上へ跳ね上げる
    b=(t-.16)*1.2;h=J0['hip'][1];y0,le,yw,bk_,mx,mz=cY0,cLE,cYW,cBK,cMX,cMZ;q=make(J0,(cSX*k,h+(y0+b-h)*k,bk_*k),le*k,yw*k,0,(-4*k,2*k,0),(.085+cSX*k,0,-cFF*k),(-.075+(cSX+cLX)*k,.085*k,cFB*k))
    R=lambda a,c:Ro.from_euler('yxz',[yw*a*k,-le*c*k,0],degrees=True).as_matrix();q.update(hipR=tuple(euler(R(cHY,.62))),chest=tuple(R(.7,.92)@V(0,np.linalg.norm(V(*J0['chest'])),0)))
    q['chestR']=tuple(euler(Ro.from_euler('yxz',[cCY*k,-le*k,0],degrees=True).as_matrix()))
    q.update(kneeR=tuple(unit(V(.12,.35,-1))),kneeL=tuple(unit(V(-.05,-.55,-1))),toeL=(-.02,-.75*k-.1,-1))
    H_=V(*q['hip']);m0,d0,_=hip(q);j=min(1,k*1.6);d=unit(d0*(1-j)+unit(V(*cSD))*j);m=m0*(1-k)+(H_+V(mx,.09,mz))*k;g=m-d*.10
    q.update(sword=tuple(d),flat=(0,-1,0),grip=tuple(g),handR=tuple(g),handL=tuple(m+d*.06),elbR=tuple(unit(V(1,-.4,0)*(1-k)+V(*cER)*k)),elbL=tuple(unit(V(-.85,cEL,.55))));return q
M=mv([(0,J0),(.14,deep(.16,.55)),(.34,deep(.150,1.04)),(.60,deep())],.0001)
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
# 溜め(HOLD): 斜め後ろから(顔は見せない)。溜めた分だけ、刃が鞘から約10cmまでのぞく
# 全編: 閃光 → 抜き打ちで斬撃を飛ばす → 背中で静かに納刀 → 鍔が鳴った瞬間(HIT)に、遅れて空間が割れる / 短縮: 閃光 → 斬撃を飛ばす → 当たる(HIT) → 納刀
CINE=[];c_=lambda p,l,f,r=0,o=(0,0,0):dict(p=p,l=l,f=f,r=r,o=o);sm=lambda u:u*u*(3-2*u)
def mix(a,b,u):u=sm(min(1,max(0,u)));return {k:[round(float(x+(y-x)*u),4) for x,y in zip(a[k],b[k])] if k in'plo' else round(float(a[k]+(b[k]-a[k])*u),4) for k in a}
def put(q,cam,d,mode='sheath',out=0.,tr=None):
    q=tag(q,mode,out)
    if mode=='sheath':w=q['two']+.08;q['two']=w;q['handL']=tuple(V(*q['grip'])+unit(V(*q['sword']))*w)   # のぞいた刃を左手で隠さない
    q['eye']=tuple(cam['p']);CINE.append((spine(q),len(CINE)*.45,tr,cam,d))
HA,HB=c_((-1.15,1.40,3.75),(.02,1.12,.2),46,-.02),c_((-1.25,1.22,3.05),(-.02,1.08,.2),42,-.05)
NH=10;low=lambda t,o:iai(upper(U.pose(RA,t,x=.05,z=0.,yaw=24.),U.pose(RB,.15)),o)
for i in range(NH):u=i/(NH-1);put(low(.02+.08*sm(min(1,u*2.5)),.005+.095*u),mix(HA,HB,u),.06,out=.005+.095*u)
BK=c_((1.05,1.75,4.0),(.15,1.10,-.6),52,.05);EB=c_((1.05,2.0,4.2),(.15,1.25,-.6),50);ED=c_((1.05,2.05,4.7),(.15,1.25,-.6),50);QT=c_((.75,1.45,4.25),(.12,1.20,-.6),46)
MD=mv([(0,iai(U.pose(DA,.19,x=.05,z=-.08),.30))]+seg(U,DA,.26,.38,.022,.075,step=.012,x=(.0,-.17),z=(-.1,-.2),yaw=(10.,46.))+seg(U,DA,.40,.62,.10,.60,yaw=46.,x=-.17,z=-.2),.02)
MB=mv([(0,MD.at(.42)),(.16,bk(.60)),(.28,bk(.42)),(.56,bk(.10)),(.66,bk(.06)),(.70,bk(0.)),(2.,bk(0.))],.02)
def slash():
    for i,(a,b) in enumerate(((.0,.030),(.018,.062),(.030,.10))):put(MD.at(b),BK,.038,'cut',tr=MD.trail(a,b) if i else None)
def sheathe(xs,ca,cb,d):
    for x in xs:put(MB.at(x),mix(ca,cb,x/.70),d,'cut' if x<.13 else 'sheath',out=float(np.interp(x,[.16,.28,.56,.66,.70],[.60,.42,.10,.06,0.])))
F0=len(CINE)
for i in range(2):put(low(.10,.10),HB,.06,out=.10)
slash()
for i in range(6):put(MD.at(.12+.05*i),mix(BK,QT,i/8),.055,'cut')
sheathe([.03+.056*i for i in range(12)]+[.70],mix(BK,QT,.7),QT,.052)
HF=len(CINE)
for i in range(8):put(MB.at(.9+i*.05),QT,.16 if i==0 else .055)
for i in range(5):put(ready(.3+i*.05),mix(QT,ED,i/4),.05)
F1=len(CINE)
for i in range(2):put(low(.10,.10),HB,.05,out=.10)
slash()
for i in range(2):put(MD.at(.12+.03*i),BK,.045,'cut')
HS=len(CINE)
for i in range(6):put(MD.at(.18+.05*i),mix(BK,EB,i/5),.12 if i==0 else .055,'cut')
sheathe([.04+.08*i for i in range(9)],EB,ED,.055)
CINE_HIT=HF;CINE_SHORT=F1;CINE_JOIN=CINE_STEP=0;CINE_X=dict(hold=NH,full=[F0,F1,HF],short=[F1,len(CINE),HS],flash=2,name=['時空断ち','一文字'])
