"""全部の動きをアセットから組んだ版。自作の姿勢は使わない。やるのは、選ぶ・つなぐ・テンポを変える・体ごと向きを変える、だけ。
UAL2 (CC0, Quaternius) と KayKit Adventurers (CC0, Kay Lousberg)"""
import os
import anim2 as A2
from anim2 import Move,V,rot,unit,np,TAU,PC
from clips import kaykit,ual2,seg,upper
sp0=A2.spine;spine=lambda q:sp0(q,16,60,50);A2.spine=spine
U=ual2(os.environ['UAL2']);K=kaykit(os.environ['KK']);S={};DUR={}
ID='Idle_Shield_Loop'
idle=lambda t=0.,**k:U.pose(ID,t,**k)
I0=idle();A2.I.update({c:I0[c] for c in I0 if c not in('hair','clothL','clothR')})     # 布と髪の戻り先も新しい構えに
def mv(keys,settle=.10,lag=0.):
    keys=sorted(keys,key=lambda k:k[0]);return Move([(-.25,keys[0][1])]+keys,lag,settle)
def cut(n,M,d,first={},tr={},end=True,ph=9):
    c=np.cumsum([0]+d);ts=[c[i]+d[i]/2 for i in range(len(d))]
    for i,x in first.items():ts[i]=x
    S[n]=[(M.at(t,end),t*ph,M.trail(*tr[i]) if i in tr else None) for i,t in enumerate(ts)];DUR[n]=d
# 待機: 2.5秒の呼吸をそのまま1周
S['idle']=[(spine(idle(2.5*i/12)),TAU*i/12,None) for i in range(12)]
# 溜め: 両手で担ぎ上げる(斧を振りかぶる動き)。頂点は次の斬りの始まりの姿勢
TC,CB='TreeChopping_Loop','Sword_Regular_Combo'
W=dict(x=.06,z=-.04)
top=lambda t=1.50,**k:U.pose(CB,t,**{**dict(both=.8,**W),**k})
M=mv([(0,I0)]+seg(U,TC,.50,.90,.10,.40,both=1.,**W)+[(.56,top()),(.60,top())],.0001)
d=[.05,.06,.06,.06,.08,.10,.10];cut('charge',M,d,end=False)
for j in range(4):S['charge'].append((spine(top(1.50-.012*(1+np.sin(TAU*j/4)))|{c:M.at(.6,False)[c] for c in('hair','clothL','clothR')}),j,None))
YS=42.   # 斬り終わりの体の向き。剣が横に長く見える側へ
# 反撃: 担いだ所から斜めに叩き落とす → 沈んで耐える → 引き上げて戻す
M=mv(seg(U,CB,1.50,1.73,0,.100,step=.01,both=(.8,0.),x=(.06,.40),z=-.04,yaw=(0.,YS))+seg(U,CB,1.75,1.98,.13,.36,x=.40,z=-.04,yaw=YS)+seg(U,CB,2.02,2.60,.42,.72,x=(.40,.06),z=-.04,yaw=(YS,0.))+[(.88,I0)])
cut('strike',M,[.034]*3+[.10]+[.06]*3+[.06]*4+[.065]*4,{0:.030,1:.062,2:.098},{0:(0,.030),1:(.022,.062),2:(.045,.098),3:(.066,.108)})
# パリィ: 右下から左上へ払う / 左から右へ払う。当たる瞬間から始める
def parry(n,a,b,rec,r0,r1,**k):
    M=mv(seg(U,a,b[0],b[1],-.03,.16,step=.012,**k)+seg(U,a,b[1],b[2],.18,.30,**k)+seg(U,rec,r0,r1,.34,.60,**k)+[(.74,I0)])
    cut(n,M,[.05]*3+[.055]*4+[.055]*3+[.06]*3,{0:0},{0:(-.03,.0),1:(0,.07)})
parry('parry','Sword_Regular_A',(.215,.32,.43),'Sword_Regular_A_Rec',.10,.62,x=.10,z=-.08,rise=6.)
parry('parryB','Sword_Regular_B',(.225,.31,.50),'Sword_Regular_B_Rec',.20,.80,x=-.04,z=-.08,rise=14.)
# 回避: KayKit の左右ステップ。腕と剣は構えのまま体についていく
for n,c in(('dodgeR','Dodge_Right'),('dodgeL','Dodge_Left')):
    k=[(t,upper(q,I0)) for t,q in seg(K,c,.04,.38,.0,.34,fix=True,x=.08)]
    cut(n,mv([(-.06,I0)]+k+[(.50,I0)],.10,.6),[.045]*2+[.055]*5+[.06]*2)
# 被弾: 弾かれて反り、剣が落ちて戻る
M=mv(seg(U,'Idle_Shield_Break',.12,1.0,0,.66,rise=0.,z=.05));cut('hit',M,[.06,.07,.07,.07]+[.07]*5,{0:.02})
# 撃破した時: 右へ払い抜けて、剣を下ろして止まる
M=mv(seg(U,'Sword_Regular_B',.16,.36,0,.12,step=.01,x=-.04,z=-.08,rise=12.)+seg(U,'Sword_Regular_B_Rec',.05,.52,.16,.52,x=-.04,z=-.08,rise=12.)+[(.9,U.pose('Sword_Regular_B_Rec',.56,x=-.04,z=-.08,rise=12.)),(1.1,I0)])
cut('land',M,[.034]*3+[.08]+[.06]*6+[.3]+[.06]*3,{0:.03,1:.065,2:.10},{0:(0,.03),1:(.02,.065),2:(.045,.10)});DUR['landHold']=10
S['leap']=[(spine(U.pose(TC,t,both=1.,**W)),i,None) for i,t in enumerate((.66,.74,.82,.90))]
FR=[(n,i,*f) for n,s in S.items() for i,f in enumerate(s)]

# ---- 決め技の専用カット: 構え → しゃがんで跳ぶ → 空中で担ぐ → 斜めに叩き落とす → 引き上げて構えへ
NJ,NL='NinjaJump_Start','NinjaJump_Idle_Loop'
def air(u,q):   # u の上半身と腰に、q の脚を付ける
    u=dict(u);h=V(*u['hip'])-V(*q['hip'])
    for c in('footR','footL'):u[c]=tuple(V(*q[c])+h)
    for c in('kneeR','kneeL','toeR','toeL'):u[c]=q[c]
    return u
up=lambda t,z,l:air(top(t,z=z,lift=l),U.pose(NL,.3,x=.06))
Q0='Sword_Regular_A'
keys=[(0,U.pose(Q0,0)),(.27,U.pose(Q0,.02)),(.40,U.pose(NJ,0.)),(.49,U.pose(NJ,.01))]+seg(U,NJ,.03,.20,.52,.64,z=(-.05,-.30),lift=(0.,.36))+[(.79,up(1.44,-.70,.66)),(.90,up(1.48,-.80,.74)),(1.0,up(1.50,-.84,.76))]
keys+=seg(U,CB,1.52,1.73,1.015,1.10,step=.012,x=(.06,.36),z=(-.88,-1.15),lift=(.66,0.),yaw=(0.,YS))+seg(U,CB,1.75,1.98,1.13,1.40,x=.36,z=-1.15,yaw=YS)+seg(U,CB,2.02,2.7,1.46,1.84,x=(.36,.06),z=-1.15,yaw=(YS,0.))+[(1.90,idle(z=-1.10)),(2.12,I0)]
M=mv(keys,.05)
g=V(*U.pose(Q0,0)['grip'])+V(0,.075,1)
sm=lambda u:u*u*(3-2*u)
def cam(a,b,u):u=sm(min(1,max(0,u)));return {k:[round(float(x+(y-x)*u),4) for x,y in zip(a[k],b[k])] if k in'pl' else round(float(a[k]+(b[k]-a[k])*u),4) for k in a}
c_=lambda p,l,f,r=0:dict(p=p,l=l,f=f,r=r)
look=lambda dy:(g[0]-.06,g[1]+dy,g[2]-.3)
SHOT=[(.0,.30,c_((g[0]+.75,1.95,g[2]+2.05),(g[0]-.02,1.52,g[2]-.3),40,-.04),c_((g[0]+.62,1.92,g[2]+1.8),(g[0]-.02,1.54,g[2]-.3),38,-.04)),
 (.30,.80,c_((2.35,1.25,2.95),(-.45,1.10,-.10),58,.05),c_((2.15,1.45,2.95),(-.35,1.85,-.10),62,.10)),
 (.80,1.0,c_((1.15,3.15,3.15),(.10,2.25,-.75),64,.20),c_((1.05,3.25,2.95),(.10,2.30,-.80),60,.24)),
 (1.0,1.24,c_((.95,1.75,2.55),(.05,1.55,-1.0),66,.10),c_((1.0,1.25,2.45),(-.02,1.0,-1.0),62,-.06)),
 (1.24,1.86,c_((1.35,.95,2.6),(.0,.95,-1.1),58,-.05),c_((1.05,2.0,3.6),(.15,1.25,-1.72),50,0)),
 (1.86,2.13,c_((1.05,2.0,3.6),(.15,1.25,-1.72),50,0),c_((1.05,2.05,4.7),(.15,1.25,-.6),50,0))]
CINE=[];CINE_HIT=25;CINE_SHORT=18
for i,dd in enumerate([.05]*6+[.042]*12+[.05]*4+[.034,.034,.034,.15]+[.05]*12+[.045]*6):
    x=.025+.05*i if i<6 else .30+.0417*(i-6) if i<18 else .80+.05*(i-18) if i<22 else (1.034,1.068,1.10,1.115)[i-22] if i<26 else 1.15+(2.12-1.15)*(i-26)/17
    s_=[z for z in SHOT if z[0]<=x+1e-6][-1];CINE.append((M.at(x),x*9,M.trail(max(1.0,x-.055),x) if 22<=i<=25 else None,cam(s_[2],s_[3],(x-s_[0])/(s_[1]-s_[0])),dd))
