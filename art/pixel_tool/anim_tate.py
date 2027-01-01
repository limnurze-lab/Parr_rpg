"""片手剣+盾の動き。全部アセットから組む。やるのは、選ぶ・つなぐ・速さと向きを変える、だけ
解放の回転: 購入素材の大剣モーション(環境変数 CG) / 構え・盾で払うパリィ・被弾: Human Melee Animations FREE (Kevin Iglesias)の女性用 / 一閃と決め技: UAL2 (CC0) / 回避: KayKit (CC0)
環境変数 FEM=Human Melee Animations の FBX がある場所"""
import copy
import anim6 as A6
from anim6 import *
from mocap import euler
from vita import slerp
from clips import fem,cgirl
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
def shock(q,a,A):
    """衝撃: 当たった瞬間から、胴・頭・腕が少しずつ遅れて震え、すぐ収まる。a=当たってからの秒 A=強さ"""
    if a<0 or a>.45:return q
    w=lambda d:A*np.exp(-max(0,a-d)*8)*np.sin(max(0,a-d)*2*np.pi*6.5);q=dict(q);T=lambda c,p,r:tuple(euler(Ro.from_euler('yxz',[r*.6,p,r],degrees=True).as_matrix()@rot(*q[c])))
    q['chestR']=T('chestR',7*w(0),3*w(0));q['headR']=T('headR',-10*w(.03),4*w(.03));h=q['hip'];q['hip']=(h[0],h[1]-.035*abs(w(0)),h[2]+.02*w(0))
    for c,k in(('handL',1.),('handR',-.7),('grip',-.7)):v=q[c];q[c]=(v[0]+.02*w(.02)*k,v[1]+.045*w(.02),v[2]+.03*w(.02))
    return q
def twirl(q,u):     # 手首で剣をくるりと回す(画面の面で1回転)
    if not 0<u<1:return q
    R=Ro.from_euler('z',-360*u*u*(3-2*u),degrees=True).as_matrix();return dict(q,sword=tuple(R@V(*q['sword'])),flat=tuple(R@V(*q['flat'])))
def cut(n,keys,d,first=0.,trail=None,ph=9,hits=(),spin=None):
    c=first+np.cumsum([0]+d[:-1]);L=[]
    for i,t in enumerate(c):
        tr=None
        if trail and i in trail:a,b=trail[i];tr=[(q['grip'],q['sword']) for q in(seq(keys,x) for x in np.linspace(a,b,14))]
        q=seq(keys,t)
        for h,A in hits:q=shock(q,t-h,A)
        if spin:q=twirl(q,(t-spin[0])/(spin[1]-spin[0]))
        L.append((spine(q),t*ph,tr))
    S[n]=L;DUR[n]=d
SN=dict(shN=tuple(unit(V(-.55,.12,-1))))
def sg(src,n,a,b,t0,t1,**k):return [(t,dict(q,**SN),0) for t,q in seg(src,n,a,b,t0,t1,step=.012,**k)]
ID1,SHA,RA,RC='CombatIdle1H01','AttackShield01','Sword_Regular_A','Sword_Regular_C'
W=dict(x=.06,z=-.04);LI=N_.dur(ID1);kamae=lambda u:dict(N_.pose(ID1,LI*(u%1),**W),**SN);I0=kamae(0)
S['idle']=[(spine(kamae(i/12)),TAU*i/12,None) for i in range(12)]
# 白: 盾の裏拳で、体の前から左の外へ払い開く / その逆に、外から体の前へ押さえ込む
D13=[.05]*3+[.055]*4+[.055]*3+[.06]*3
cut('parry',sg(N_,SHA,.24,.36,0,.12,x=(.16,.30),z=-.04)+sg(N_,SHA,.36,.52,.15,.36,x=(.30,.24),z=-.04)+[(.66,I0,1)],D13,hits=[(0,1.3)])
cut('parryB',sg(N_,SHA,.33,.20,0,.12,x=(.26,.10),z=-.04)+sg(N_,SHA,.20,.17,.14,.32,x=(.10,.06),z=-.04)+[(.62,I0,1)],D13,hits=[(0,1.3)])
# 溜め: 腰を落とし、剣を右の低い所へ引く → 反撃: 踏み込んで下から斬り上げる
A_=dict(x=.10,z=-.08);tame=lambda b=0.:dict(U.pose(RA,.175+.012*b,**A_),**SN)
cut('charge',[(0,I0,1)]+sg(U,RA,.09,.175,.14,.34,**A_)+[(.6,tame(),1)],[.05,.06,.06,.06,.08,.10,.10]);S['charge']+=[(spine(tame(np.sin(TAU*j/4))),j,None) for j in range(4)]
cut('strike',sg(U,RA,.175,.32,-.03,.10,x=(.10,.30),z=-.08)+sg(U,RA,.32,.43,.13,.36,x=.30,z=-.08)+sg(U,RA+'_Rec',.10,.55,.42,.68,x=(.30,.10),z=-.08)+[(.88,I0,1)],[.034]*3+[.10]+[.06]*3+[.06]*4+[.065]*4,.02,{0:(-.03,.02),1:(-.01,.054),2:(.01,.088),3:(.04,.12)},hits=[(.06,.8)],spin=(.36,.66))
# 浅い一太刀: 横へ素早く薙ぐ
RB='Sword_Regular_B';B_=dict(x=.16,z=-.08)
cut('strikeS',sg(U,RB,.20,.34,-.03,.09,**B_)+sg(U,RB,.34,.42,.11,.22,**B_)+[(.46,I0,1)],[.034]*3+[.06]*3+[.06]*3,.02,{0:(-.03,.02),1:(-.01,.054),2:(.01,.088)},hits=[(.05,.6)])
# 光の解放: 沈んで溜める → 斬り上げ → 体ごと1回転して薙ぐ(回転は購入素材の大剣の回転斬りをそのまま) → もう一度沈んで溜める → 跳んで叩き斬る → 剣を回して構えへ
# 姿勢を作る時刻の当たりは .21 .62 1.08、流した時の当たりは .21 .495 1.1 (tate.js の TBH と同じ)
G_=cgirl(os.environ['CG'])
def spin_(n,a,b,t0,t1,**k):return [(t,dict(q,shN=tuple(unit(rot(*q['chestR'])@V(*SN['shN'])))),0) for t,q in seg(G_,n,a,b,t0,t1,step=.01,**k)]
BR=sg(U,RA,.10,.172,0,.07,x=(.10,.12),z=-.06)+sg(U,RA,.172,.165,.08,.15,x=.12,z=-.06)+sg(U,RA,.166,.32,.155,.26,x=(.12,.22),z=-.08)+sg(U,RA,.32,.35,.265,.29,x=.22,z=-.08)+spin_('Sp_Skill_2',.69,1.06,.31,.71,x=.18,z=-.08)+sg(U,RC,.30,.34,.76,.79,x=.20,z=-.10)+sg(U,RC,.34,.35,.80,.90,x=.20,z=-.10)+sg(U,RC,.35,.60,.905,1.03,x=.20,z=-.10)+sg(U,RC,.60,.82,1.035,1.12,x=.20,z=-.10)+sg(U,RC,.82,1.0,1.14,1.42,x=.20,z=-.10)+sg(U,RC,1.10,1.40,1.46,1.68,x=(.20,.08),z=-.08)+[(1.86,I0,1)]
BD=[.05,.05,.065]+[.034]*4+[.0345]*12+[.04,.05,.09]+[.034]*7+[.05]*3+[.07]*8;bc=.01+np.cumsum([0]+BD[:-1]);BW=((.17,.30),(.50,.73),(1.0,1.16))
cut('burst',BR,BD,.01,{i:(t-.036,t+.004) for i,t in enumerate(bc) if any(a<t<b for a,b in BW)},hits=[(.21,.6),(.62,.8),(1.08,1.4)],spin=(1.48,1.74));DUR['burst']=[.05,.05,.065]+[.034]*3+[.02]+[.022]*12+[.04,.09,.23]+[.034]*7+[.05]*3+[.07]*8     # 流す速さ: ザンザン・ザン(1と2を詰め、3の前で溜める)。姿勢は上の時刻で作り、時間だけここで変える
print('burst',len(BD),[round(float(x),2) for x in bc])
# 決め技(仮の短い版): 跳んで身を翻し、着地と同時に叩き斬る
C_=dict(x=.16,z=-.10);AIR=.52
cut('leap',[(0,I0,1)]+sg(U,RC,.20,AIR,.07,.17,**C_),[.05,.06,.06,9])
cut('land',sg(U,RC,AIR,.80,-.03,.11,**C_)+sg(U,RC,.80,1.10,.15,1.15,**C_)+sg(U,RC,1.10,1.40,1.17,1.36,**C_)+[(1.56,I0,1)],[.034]*3+[.045]*4+[.06]*5+[.62]+[.08]*4,.02,{0:(-.03,.02),1:(-.005,.054),2:(.02,.088),3:(.05,.12)});DUR['landHold']=12
for n,c in(('dodgeR','Dodge_Right'),('dodgeL','Dodge_Left')):
    k=[(t,dict(upper(q,I0),**SN),0) for t,q in seg(K,c,.04,.38,.0,.34,fix=True,x=.08)];cut(n,[(-.06,I0,0)]+k+[(.50,I0,1)],[.045]*2+[.055]*5+[.06]*2)
cut('hit',sg(N_,'CombatDamage01',.06,.60,0,.42,**W)+[(.62,I0,1)],[.06,.07,.07,.07]+[.07]*5,.02,hits=[(0,1.6)])
FR=[(n,i,*f) for n,s in S.items() for i,f in enumerate(s)]
