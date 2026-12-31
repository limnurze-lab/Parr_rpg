"""片手剣+盾の動き。足腰は KayKit の盾の構え(CC0)、回避と被弾は anim6 のまま。盾と剣を振る腕だけ、形を決めて間をつなぐ
パリィは盾で弾く: parry=左上へ払い開く parryB=体の前を右へ押し払う。反撃は剣の一閃(右下から左上)"""
import copy
import anim6 as A6
from anim6 import *
from mocap import euler
from vita import slerp
from scipy.spatial.transform import Rotation as Ro
CINE,CINE_STEP,CINE_SHORT,CINE_JOIN,CINE_HIT=A6.CINE,A6.CINE_STEP,A6.CINE_SHORT,A6.CINE_JOIN,A6.CINE_HIT
S={};DUR={};ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def lean(q,f,side,tw):     # f=前へ side=右へ tw=左へひねる(度)
    E=lambda k,a,b:Ro.from_euler('yxz',[tw*k,-f*a,-side*b],degrees=True).as_matrix();q=dict(q);q['chest']=tuple(E(1,1,1)@V(*q['chest']))
    for c,R in(('chestR',E(1,1,1)),('hipR',E(.45,.25,.3)),('headR',E(.30,.45,.3))):q[c]=tuple(euler(R@rot(*q[c])))
    return q
VEC=('elbR','elbL','kneeR','kneeL','toeR','toeL','sword','flat','shN')
def blend(a,b,w):
    if w<=0:return a
    if w>=1:return b
    q=dict(a)
    for c in('hipR','chestR','headR'):q[c]=tuple(euler(slerp(rot(*a[c]),rot(*b[c]),w)))
    for c in('hip','chest','handR','handL','grip','footR','footL')+VEC:
        x=V(*a[c])*(1-w)+V(*b[c])*w;q[c]=tuple(unit(x) if c in VEC else x)
    return q
def P_(body,L,R,d,n,hip=(0,0,0),fL=(0,0,0),fR=(0,0,0),fl=(0,1,0),eL=(-.7,-.7,.2),eR=(.7,-.6,.5)):
    """body=(前傾,横傾き,ひねり) L/R=胸から見た左手と右手 d=剣の向き n=盾の表の向き hip,fL,fR=腰と足のずらし"""
    q=copy.deepcopy(K.pose('Blocking',.3,yaw=0.,x=.04));h=q['hip'];q['hip']=(h[0]+hip[0],h[1]+hip[1],h[2]+hip[2]);q=lean(q,*body)
    for c,o in(('footL',fL),('footR',fR)):q[c]=tuple(V(*q[c])+V(*o))
    c=V(*q['hip'])+V(*q['chest']);q['handL']=tuple(c+V(*L));q['handR']=q['grip']=tuple(c+V(*R));q['sword']=tuple(unit(V(*d)));q['flat']=tuple(unit(V(*fl)));q['shN']=tuple(unit(V(*n)));q['elbL']=tuple(unit(V(*eL)));q['elbR']=tuple(unit(V(*eR)));q['two']=False;return q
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
def kamae(a=0.):     # 構え: 盾を左前に立て、剣は右下へ提げる
    b=.012*np.sin(a);return P_((5+1.2*np.sin(a-.6),0,-10),(-.40,-.03+b,-.30),(.44,-.30+b,-.06),(.62,-.52,-.50),(-.45,.10,-1),hip=(0,.4*b,0))
I0=kamae();S['idle']=[(spine(kamae(TAU*i/12)),TAU*i/12,None) for i in range(12)]
# 白: 左上へ払い開く。当たった瞬間から始まり、開き切ってから戻る
A0=P_((-2,-6,2),(-.30,.30,-.46),(.42,-.34,.10),(.70,-.45,-.10),(-.20,.30,-1),hip=(-.02,-.05,-.10),fL=(-.04,0,-.24))
A1=P_((-8,-9,30),(-.50,.38,-.22),(.44,-.24,-.02),(.74,-.30,-.40),(-.85,.42,-.55),hip=(-.02,-.02,-.10),fL=(-.04,0,-.24))
A2=P_((2,-4,18),(-.47,.12,-.24),(.44,-.28,-.04),(.68,-.44,-.44),(-.80,.15,-.70),hip=(-.02,-.05,-.08),fL=(-.04,0,-.24))
D13=[.05]*3+[.055]*4+[.055]*3+[.06]*3
cut('parry',[(0,A0,1),(.05,A0,1),(.17,A1,2),(.30,A1,1),(.46,A2,1),(.68,I0,1)],D13)
# 白: 体の前を右へ押し払う
B0=P_((8,4,-16),(.02,.24,-.52),(.46,-.26,.16),(.80,-.20,.20),(.20,.20,-1),hip=(.03,-.06,-.10),fR=(.04,0,-.22),eL=(-.9,-.3,.1))
B1=P_((4,9,-44),(.34,.26,-.40),(.44,-.12,.30),(.80,.10,.50),(.75,.28,-.75),hip=(.05,-.05,-.10),fR=(.04,0,-.22),eL=(-.7,-.6,-.2))
B2=P_((6,4,-28),(.06,.04,-.46),(.46,-.22,.16),(.78,-.30,.0),(.25,.12,-1),hip=(.02,-.05,-.08),fR=(.04,0,-.22),eL=(-.9,-.4,.1))
cut('parryB',[(0,B0,1),(.05,B0,1),(.17,B1,2),(.30,B1,1),(.46,B2,1),(.68,I0,1)],D13)
# 溜め: 盾を前に残して、剣を右の腰の後ろへ引く。沈むほど溜まる
def tame(u=1.,b=0.):return P_((14*u,5*u,-34*u),(-.34-.02*b,.06,-.44),(.46,-.16-.02*b,.36),(.62,-.10,.78),(-.30,.10,-1),hip=(.04,-.11*u-.006*b,.04),fL=(-.05,0,-.20),fR=(.08,0,.10),fl=(.2,1,0))
cut('charge',[(0,I0,1),(.30,tame(),1),(.6,tame(),1)],[.05,.06,.06,.06,.08,.10,.10]);S['charge']+=[(spine(tame(1,np.sin(TAU*j/4))),j,None) for j in range(4)]
# 反撃: 踏み込んで、右下から左上へ一閃
H1=P_((12,2,-6),(-.44,-.02,-.16),(.20,.02,-.52),(.50,.10,-.85),(-.8,.1,-.5),hip=(-.02,-.10,-.16),fL=(-.05,0,-.36),fR=(.08,0,.10),fl=(-.9,.45,-.3))
H2=P_((4,-6,30),(-.46,-.16,.02),(-.12,.26,-.46),(-.80,.55,-.30),(-.9,.0,-.2),hip=(-.04,-.08,-.18),fL=(-.05,0,-.36),fR=(.08,0,.10),fl=(-.5,-.8,0),eR=(.6,-.7,-.2))
H3=P_((-2,-9,40),(-.44,-.24,.08),(-.24,.34,-.34),(-.72,.68,.16),(-.9,.0,.0),hip=(-.04,-.05,-.18),fL=(-.05,0,-.36),fR=(.08,0,.10),fl=(-.6,-.6,.3),eR=(.6,-.7,-.2))
KS=[(-.03,tame(),1),(.03,H1,0),(.075,H2,0),(.12,H3,2),(.34,H3,1),(.50,A2,1),(.74,I0,1)]
cut('strike',KS,[.034]*3+[.10]+[.06]*3+[.06]*4+[.065]*4,.02,{0:(-.03,.02),1:(-.005,.054),2:(.02,.088),3:(.05,.12)})
# 決め技(仮の短い版): 盾を構えて沈み、踏み込んで左から右へ大きく斬り抜け、剣を外へ伸ばして止まる
L0=P_((22,-4,24),(-.24,.10,-.44),(-.14,.10,-.38),(-.86,.30,.20),(-.10,.12,-1),hip=(-.02,-.17,-.02),fL=(-.06,0,-.22),fR=(.08,0,.12),fl=(0,1,0),eR=(.6,-.7,-.2))
cut('leap',[(0,I0,1),(.17,L0,1)],[.05,.06,.06,9])
G1=P_((14,0,8),(-.44,.02,-.22),(.12,.10,-.54),(-.05,.10,-1),(-.8,.1,-.5),hip=(0,-.12,-.22),fL=(.0,0,-.10),fR=(.02,0,-.44),fl=(1,0,0))
G2=P_((8,6,-34),(-.46,-.04,-.12),(.52,.10,-.18),(.92,.14,-.25),(-.9,.1,-.3),hip=(.03,-.10,-.24),fL=(.0,0,-.02),fR=(.02,0,-.44),fl=(.3,0,1))
G3=P_((2,6,-42),(-.44,-.12,-.04),(.56,.06,.04),(.90,-.12,.36),(-.9,.1,-.2),hip=(.03,-.05,-.22),fL=(.0,0,-.02),fR=(.02,0,-.44),fl=(.3,0,1))
KL=[(-.03,L0,1),(.03,G1,0),(.07,G2,0),(.14,G3,2),(1.2,G3,1),(1.5,I0,1)]
cut('land',KL,[.034]*3+[.045]*4+[.06]*5+[.62]+[.08]*4,.02,{0:(-.03,.02),1:(-.005,.054),2:(.02,.088),3:(.05,.12)});DUR['landHold']=12
# 回避と被弾: 体は anim6、腕は構えのまま
for n,c in(('dodgeR','Dodge_Right'),('dodgeL','Dodge_Left')):
    k=[(t,dict(upper(q,I0),shN=I0['shN']),0) for t,q in seg(K,c,.04,.38,.0,.34,fix=True,x=.08)];cut(n,[(-.06,I0,0)]+k+[(.50,I0,1)],[.045]*2+[.055]*5+[.06]*2)
k=[(t,dict(q,shN=(-.7,.4,-.5)),0) for t,q in seg(U,'Idle_Shield_Break',.12,.8,0,.50,rise=0.,z=.05)];cut('hit',k+[(.66,I0,1)],[.06,.07,.07,.07]+[.07]*5,.02)
FR=[(n,i,*f) for n,s in S.items() for i,f in enumerate(s)]
