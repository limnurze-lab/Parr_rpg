"""大鎌用の動き。anim6 と同じく全部アセットから組む(自作の姿勢は使わない)。
構え・パリィ・回避・被弾は anim6 のまま両手持ちにし、溜め・斬り・勝利は KayKit の両手武器の回転斬り(CC0)で横に大きく刈る。
足すのは、左手を柄に添えることと、刃を振る向きへ回すことだけ"""
import copy
import anim6 as A6
from anim6 import *
from anim6 import S,DUR,CINE,CINE_STEP,CINE_SHORT,CINE_JOIN,CINE_HIT
from poses import BODY as B
PULL=.30     # 左手が届くように、柄ごと体へ寄せてよい長さ
SP='2H_Melee_Attack_Spin';LEN=.98
def hold(q):
    """左手を柄に添える。肩から無理なく届く所を選び、少し遠ければ柄ごと寄せる。それでも届かない時は片手のまま"""
    q=copy.deepcopy(q);R=rot(*q['chestR']);sh=V(*q['hip'])+V(*q['chest'])+R@V(-B['shoulder'],.115,0);ch=V(*q['hip'])+V(*q['chest']);g=V(*q['grip']);d=unit(V(*q['sword']));f=unit(R@V(0,0,-1)*[1,0,1])
    best=min((np.linalg.norm(g+d*o-sh)+1.2*max(0,.12-(g+d*o-ch)@f)+.10*abs(abs(o)-.30),o) for s in(-1,1) for o in s*np.linspace(.16,.52,19));p=g+d*best[1];D=np.linalg.norm(p-sh);m=min(PULL,max(0,D-.54))*unit(sh-p)
    if D-PULL<.545:q['handR']=q['grip']=tuple(g+m);q['handL']=tuple(p+m);q['two']=best[1]
    return q
def edge(n,a,b,k):
    """刃(flat の反対側)を、柄の先が動く向き+少し下へ向ける"""
    def f(t):
        t=min(max(t,a),b);tip=lambda t:(lambda q:V(*q['grip'])+V(*q['sword'])*LEN)(K.pose(n,t,**k));return unit(unit(tip(t+.03)-tip(t-.03))+V(0,-.75,0))
    return f
KW=dict(x=.10,z=-.04)
def spin(a,b,t0,t1,ea=.70,eb=1.05,step=.012,**k):
    k={**KW,**k};e=edge(SP,ea,eb,KW);n=max(2,int((t1-t0)/step)+1);o=seg(K,SP,a,b,t0,t1,step=step,**k)
    for (t,q),u in zip(o,np.linspace(a,b,len(o))):q['flat']=tuple(-e(u))
    return o
RB,RR='Sword_Regular_B','Sword_Regular_B_Rec'
low=lambda n,t,x=-.10:U.pose(n,t,x=x,z=-.08)          # 脚と腰: 踏み込みのある UAL2
arm=lambda t,r=1.:spin(t,t+.001,0,.01,reach=r)[0][1]   # 腕と鎌: KayKit の回転斬り
mix=lambda n,t,s,r=1.,x=-.10:upper(low(n,t,x),arm(s,r))|{'flat':upper(low(n,t,x),arm(s,r))['flat']}
def run(n,a,b,s0,s1,t0,t1,r=(1.,1.),x=(-.10,-.10),m=6):return [(t0+(t1-t0)*u,mix(n,a+(b-a)*u,s0+(s1-s0)*u,r[0]+(r[1]-r[0])*u,x[0]+(x[1]-x[0])*u)) for u in np.linspace(0,1,m)]
G=.74                                                  # 振り抜きで両手が柄に届くよう、右手を体へ寄せる
def wind(b=0.):
    """溜め: しゃがまずに立ったまま、上体だけを左へひねり、鎌を静かに引いて頭の後ろに三日月を見せる"""
    d=unit(V(-.66,.70,-.12));return dict(I0,hip=(.05,.925-.006*b,.05),hipR=(16,1,-2),chest=(.0,.37,-.03),chestR=(38,-9,-5),headR=(2,-13,-7),footR=(.17,.08,.13),footL=(-.13,.08,-.17),handR=(.05,1.03-.008*b,-.20),grip=(.05,1.03-.008*b,-.20),sword=tuple(d),flat=(-.62,-.76,.12))
lift=lambda q,h:dict(q,**{c:(q[c][0],q[c][1]+h,q[c][2]) for c in('hip','handR','handL','grip')})     # 腰を上げる(足はそのまま)
# 溜め: 立ったまま、鎌を左へスッと引く
M=mv([(0,I0),(.30,wind()),(.52,wind()),(.60,wind())],.0001)
DUR['charge']=d=[.05,.06,.06,.06,.08,.10,.10];cut('charge',M,d,end=False)
for j in range(4):S['charge'].append((spine(wind(np.sin(TAU*j/4)))|{c:M.at(.6,False)[c] for c in('hair','clothL','clothR')},j,None))
# 反撃: 左から右へ横に刈り抜く → 流れたまま重さに耐える → 引き戻す
LF=lambda L:[(t,lift(q,.15)) for t,q in L]
M=mv([(0,wind())]+LF(run(RB,.22,.34,1.04,1.38,.022,.105,(.9,G),(.05,-.22))+run(RB,.35,.42,1.40,1.52,.13,.38,(G,G),(-.22,-.22))+[(.52,mix(RR,.20,1.70,G,-.14))])+[(.64,mix(RR,.50,2.0,.85,.0)),(.88,I0)])
cut('strike',M,[.034]*3+[.10]+[.06]*3+[.06]*4+[.065]*4,{0:.030,1:.062,2:.098},{0:(0,.030),1:(.012,.062),2:(.030,.098),3:(.055,.108)})
# 勝利: その場で一回転して刈り、構えへ戻って止まる
M=mv(spin(.62,1.36,0,.30,step=.02,ea=.62)+spin(1.40,1.62,.34,.52)+[(.80,I0),(1.1,I0)])
cut('land',M,[.034]*3+[.045]*4+[.06]*5+[.3]+[.06]*2,{0:.03,1:.065,2:.10},{i:(max(0,a-.05),a) for i,a in((0,.03),(1,.065),(2,.10),(3,.125),(4,.17),(5,.215),(6,.26))});DUR['landHold']=12
def blade(L,ts):
    """速く振っている間は、刃を振る向きへ回す(パリィと決め技)"""
    T=[V(*q['grip'])+V(*q['sword'])*LEN-V(*q['hip']) for q in L];o=[]
    for i,q in enumerate(L):
        a,b=max(0,i-1),min(len(L)-1,i+1);v=(T[b]-T[a])/max(1e-3,ts[b]-ts[a]);sp=np.linalg.norm(v);w=np.clip((sp-2.5)/4,0,1);q=dict(q);s=unit(-V(*q['flat'])*(1-w)+(unit(v)+V(0,-.35,0))*w+1e-6);q['flat']=tuple(-s);o.append(q)
    return o
ACT=('parry','parryB')
k=dict(x=-.04,z=-.08,rise=14.,yaw=12.)     # anim6 と同じ振りで、体の向きだけ少し変える
M=mv(seg(U,RB,.225,.31,-.03,.16,step=.012,**k)+seg(U,RB,.31,.50,.18,.30,**k)+seg(U,RR,.20,.80,.34,.60,**k)+[(.74,I0)])
T0=.082                                    # JUSTで画面が止まるのは最初のコマ。刃が前へ来た瞬間から見せる
cut('parryB',M,[.05]*3+[.055]*4+[.055]*3+[.06]*3,{0:T0,1:.105,2:.14},{0:(-.01,T0),1:(.03,.105)})
def face(q,w):
    """刃の面をカメラへ向ける(刃先は下向き)。w=効かせる度合い"""
    d=unit(V(*q['sword']));v=unit(V(1.05,2.05,5.7)-V(*q['grip'])-d*.7);s=np.cross(d,v);s=unit(s)*(1 if s[1]<0 else -1);f=V(*q['flat']);a=-unit(f-d*(f@d));return dict(q,flat=tuple(-unit(a*(1-w)+s*w)))
SL=dict(charge=(.30,1,0),strike=(.30,0,4),parry=(.26,0,4),parryB=(.32,0,4),land=(.18,1,3),leap=(.2,0,0))   # 振る時は柄の刃寄りを持つ(長さ, 始めと終わりで持ち替えるコマ数)
def slide(n,i,m):
    v,a,b=SL.get(n,(0,0,0));return v*min(1,(i+1)/(a+1) if a else 1,(m-1-i)/b if b else 1)
for n in S:
    qs=[f[0] for f in S[n]]
    if n in ACT:qs=blade(qs,np.cumsum(DUR[n]))
    if n=='parryB':m=len(qs);qs=[face(q,.92*min(1,max(0,(m-2-i)/4))) for i,q in enumerate(qs)]
    S[n]=[(hold(q),)+tuple(f[1:]) for q,f in zip(qs,S[n])]
    for i,f in enumerate(S[n]):f[0]['slide']=slide(n,i,len(S[n]))
    if n=='parryB':     # 右へ伸びきる分だけ左に立つ
        for i,f in enumerate(S[n]):
            for c in('hip','handR','handL','grip','footR','footL'):f[0][c]=(f[0][c][0]-.20*min(1,(len(S[n])-1-i)/5),*f[0][c][1:])
FR=[(n,i,*f) for n,s in S.items() for i,f in enumerate(s)]
def cb(a,b):
    qs=blade([c[0] for c in CINE[a:b]],np.cumsum([c[4] for c in CINE[a:b]]))
    for i,q in zip(range(a,b),qs):q=hold(q);q['slide']=.26*min(1,(len(CINE)-1-i)/6);CINE[i]=(q,)+tuple(CINE[i][1:])
for i in range(CINE_JOIN,len(CINE)):   # 鎌は長いので、振り下ろしの間だけ少し広く写す
    c=dict(CINE[i][3]);u=max(0,1-max(0,i-CINE_JOIN-9)/6);c['f']=round(c['f']+11*u,3);CINE[i]=tuple(CINE[i][:3])+(c,)+tuple(CINE[i][4:])
cb(0,CINE_SHORT);cb(CINE_SHORT,CINE_JOIN);cb(CINE_JOIN,len(CINE))
