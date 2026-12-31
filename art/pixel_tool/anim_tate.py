"""片手剣+盾の動き。全部アセットから組む。やるのは、選ぶ・つなぐ・速さと向きを変える、だけ
構え・盾で払うパリィ・被弾: Human Melee Animations FREE (Kevin Iglesias)の女性用 / 一閃と決め技: UAL2 (CC0) / 回避: KayKit (CC0)
環境変数 FEM=Human Melee Animations の FBX がある場所"""
import copy
import anim6 as A6
from anim6 import *
from mocap import euler
from vita import slerp
from clips import fem
N_=fem(os.environ['FEM'])     # Human Melee Animations FREE (Kevin Iglesias)
from scipy.spatial.transform import Rotation as Ro
CINE,CINE_STEP,CINE_SHORT,CINE_JOIN,CINE_HIT=A6.CINE,A6.CINE_STEP,A6.CINE_SHORT,A6.CINE_JOIN,A6.CINE_HIT
S={};DUR={};ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
VEC=('elbR','elbL','kneeR','kneeL','toeR','toeL','sword','flat','shN')
def blend(a,b,w):
    if w<=0:return a
    if w>=1:return b
    q=dict(a)
    for c in('hipR','chestR','headR'):q[c]=tuple(euler(slerp(rot(*a[c]),rot(*b[c]),w)))
    for c in('hip','chest','handR','handL','grip','footR','footL')+VEC:
        x=V(*a[c])*(1-w)+V(*b[c])*w;q[c]=tuple(unit(x) if c in VEC else x)
    return q
def seq(keys,t):     # [(秒, 姿勢, なめらかさ)] の途中の姿勢
    for (a,p,_),(b,q,e) in zip(keys,keys[1:]):
        if t<b:u=max(0,(t-a)/(b-a));return blend(p,q,u if e==0 else ss(0,1,u) if e==1 else 1-(1-u)**2)
    return keys[-1][1]
def cut(n,keys,d,first=0.,trail=None,ph=9):
    c=first+np.cumsum([0]+d[:-1]);L=[]
    for i,t in enumerate(c):
        tr=None
        if trail and i in trail:a,b=trail[i];tr=[(q['grip'],q['sword']) for q in(seq(keys,x) for x in np.linspace(a,b,14))]
        L.append((spine(seq(keys,t)),t*ph,tr))
    S[n]=L;DUR[n]=d
SN=dict(shN=tuple(unit(V(-.55,.12,-1))))
def sg(src,n,a,b,t0,t1,**k):return [(t,dict(q,**SN),0) for t,q in seg(src,n,a,b,t0,t1,step=.012,**k)]
ID1,SHA,RA,RC='CombatIdle1H01','AttackShield01','Sword_Regular_A','Sword_Regular_C'
W=dict(x=.06,z=-.04);LI=N_.dur(ID1);kamae=lambda u:dict(N_.pose(ID1,LI*(u%1),**W),**SN);I0=kamae(0)
S['idle']=[(spine(kamae(i/12)),TAU*i/12,None) for i in range(12)]
# 白: 盾の裏拳で、体の前から左の外へ払い開く / その逆に、外から体の前へ押さえ込む
D13=[.05]*3+[.055]*4+[.055]*3+[.06]*3
cut('parry',sg(N_,SHA,.24,.36,0,.12,x=(.16,.30),z=-.04)+sg(N_,SHA,.36,.52,.15,.36,x=(.30,.24),z=-.04)+[(.66,I0,1)],D13)
cut('parryB',sg(N_,SHA,.33,.20,0,.12,x=(.26,.10),z=-.04)+sg(N_,SHA,.20,.17,.14,.32,x=(.10,.06),z=-.04)+[(.62,I0,1)],D13)
# 溜め: 腰を落とし、剣を右の低い所へ引く → 反撃: 踏み込んで下から斬り上げる
A_=dict(x=.10,z=-.08);tame=lambda b=0.:dict(U.pose(RA,.175+.012*b,**A_),**SN)
cut('charge',[(0,I0,1)]+sg(U,RA,.09,.175,.14,.34,**A_)+[(.6,tame(),1)],[.05,.06,.06,.06,.08,.10,.10]);S['charge']+=[(spine(tame(np.sin(TAU*j/4))),j,None) for j in range(4)]
cut('strike',sg(U,RA,.175,.32,-.03,.10,x=(.10,.30),z=-.08)+sg(U,RA,.32,.43,.13,.36,x=.30,z=-.08)+sg(U,RA+'_Rec',.10,.55,.42,.68,x=(.30,.10),z=-.08)+[(.88,I0,1)],[.034]*3+[.10]+[.06]*3+[.06]*4+[.065]*4,.02,{0:(-.03,.02),1:(-.01,.054),2:(.01,.088),3:(.04,.12)})
# 決め技(仮の短い版): 跳んで身を翻し、着地と同時に叩き斬る
C_=dict(x=.16,z=-.10);AIR=.52
cut('leap',[(0,I0,1)]+sg(U,RC,.20,AIR,.07,.17,**C_),[.05,.06,.06,9])
cut('land',sg(U,RC,AIR,.80,-.03,.11,**C_)+sg(U,RC,.80,1.10,.15,1.15,**C_)+sg(U,RC,1.10,1.40,1.17,1.36,**C_)+[(1.56,I0,1)],[.034]*3+[.045]*4+[.06]*5+[.62]+[.08]*4,.02,{0:(-.03,.02),1:(-.005,.054),2:(.02,.088),3:(.05,.12)});DUR['landHold']=12
for n,c in(('dodgeR','Dodge_Right'),('dodgeL','Dodge_Left')):
    k=[(t,dict(upper(q,I0),**SN),0) for t,q in seg(K,c,.04,.38,.0,.34,fix=True,x=.08)];cut(n,[(-.06,I0,0)]+k+[(.50,I0,1)],[.045]*2+[.055]*5+[.06]*2)
cut('hit',sg(N_,'CombatDamage01',.06,.60,0,.42,**W)+[(.62,I0,1)],[.06,.07,.07,.07]+[.07]*5,.02)
FR=[(n,i,*f) for n,s in S.items() for i,f in enumerate(s)]
