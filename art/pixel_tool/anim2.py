"""動きの設計・改。体を1つの塊で動かさず、腰→胸→腕→剣の順に遅らせて伝える。髪と腰布は物理計算で引っぱられる。
待機・パリィ2種・反撃を作り直し、残りは anim.py のまま。骨格は脚を長く、頭を小さく、腕を上げると肩も上がる"""
import numpy as np
from anim import *
from anim import S
from build import V,rot,unit
from poses import BODY as B
from scipy.interpolate import PchipInterpolator as PC
B.update(leg=.505,lift=.075,head=.90,shoulder=.195)
LAG={'footR':0,'footL':0,'kneeR':0,'kneeL':0,'toeR':0,'toeL':0,'hip':0,'hipR':0,'waist':.012,'chest':.016,'chestR':.022,'headR':.010,'handL':.040,'elbL':.034,'handR':.034,'elbR':.030,'grip':.034,'sword':.040,'flat':.040}
B.update(waist_r=.076)
def spine(q,side=15,twist=38,bend=34):
    """背骨を1本のしなりとして組み直す。腰と胸の角度差を人体の範囲に収め、胸の位置と腰のくびれは骨盤と肋骨の向きから決める。
    side=横曲げ twist=ひねり bend=前後 の上限(度)。上限に近づくほど効く"""
    q=dict(q);h=np.array(q['hipR'],float);c=np.array(q['chestR'],float);d=c-h;m=np.array([twist,bend,side],float);e=m*np.tanh(d/m);x=d-e
    c-=x*np.array([.5,.6,.65]);h+=x*np.array([.5,.4,.35]);Rh,Rc=rot(*h),rot(*c);uh,uc=Rh[:,1],Rc[:,1];o=np.array(q['chest'],float);L=np.clip(np.linalg.norm(o),.35,.38)
    di=unit(uh+uc);v=unit(di*.75+unit(o)*.25*np.array([.35,1,1]))*L          # 骨盤から真っすぐ出て、肋骨へ真っすぐ入る
    a=uh*.1;b=v-uc*.16;w=(a*2+uh*.06+b*2-uc*.06)/4-(a+b)/2-Rh[:,2]*.022        # くびれ: 横には折らず、腰を軽く反らす
    q['hipR'],q['chestR'],q['chest'],q['waist']=tuple(h),tuple(c),tuple(v),tuple(w);return q
I=K['idle']
def pose(b,**k):q=copy.deepcopy(K[b] if isinstance(b,str) else b);q.update(k);q.setdefault('waist',(0,0,0));return q
def rs(a,m):a=np.array(a,float);u=np.linspace(0,len(a)-1,m);return np.array([a[int(x)]*(1-x%1)+a[min(int(x)+1,len(a)-1)]*(x%1) for x in u])
class Move:
    """keys=[(秒,ポーズ)]。lag=伝わりの遅れの倍率"""
    def __init__(s,keys,lag=1.,settle=.14):
        s.k=keys;s.lag=lag;t=np.array([a for a,_ in keys]);s.end=t[-1];s.settle=settle;s.f={}
        for c in LAG:s.f[c]=PC(t,np.array([p[c] for _,p in keys],float),axis=0)
        s.g={c:PC(t,np.array([rs(p[c],len(I[c])) for _,p in keys]),axis=0) for c in SOFT}   # 髪と布の「決めの形」。ばねで引き寄せる
        s.sim()
    def body(s,t):
        q={}
        for c,l in LAG.items():
            # 始めと終わりは遅れをなくし、前後の絵とつなげる
            u=t-l*s.lag*min(1,max(0,(s.end-t)/.12));q[c]=tuple(s.f[c](np.clip(u,s.k[0][0],s.end)))
        q=spine(q)
        for n,sg in(('L',-1),('R',1)):      # 肩: 手を上げた向きへ肩ごとせり出す
            d=V(*q['hand'+n])-(V(*q['hip'])+V(*q['chest'])+rot(*q['chestR'])@V(sg*.185,.115,0));up=np.clip(d[1]/.45,-.4,1);q['sh'+n]=tuple(unit(d)*.030*max(0,up)+V(-sg*.022*max(0,up),.036*up,0))
        return q
    def roots(s,q):
        H=V(*q['hip'])+V(0,B['lift'],0);Rh=rot(*q['hipR']);Rn=rot(*q['headR']);nb=H+V(*q['chest'])+rot(*q['chestR'])@V(0,.17,0)
        return {'hair':nb+V(0,.17,0)+Rn@V(0,.095,.13),'clothL':H+Rh@V(-.13,.07,.125),'clothR':H+Rh@V(.13,.07,.125)},H,nb
    def sim(s):
        dt=1/240;t0=s.k[0][0];n=int((s.end-t0)/dt)+1;s.dt=dt;s.t0=t0;s.log=[];r0,_,_=s.roots(s.body(t0));P={}
        for c in SOFT:
            a=[r0[c]]+[V(*p)+V(0,B['lift'],0) for p in s.k[0][1][c]];i=[s.roots(I|{'waist':(0,0,0)})[0][c]]+[V(*p)+V(0,B['lift'],0) for p in I[c]]
            m=len(i);a=np.vstack([a[:1],rs(a[1:],m-1)]);L=np.linalg.norm(np.diff(i,axis=0),axis=1);P[c]=[a,a.copy(),L]
        for j in range(n):
            t=t0+j*dt;q=s.body(t);r,H,nb=s.roots(q);o={}
            for c,(x,old,L) in P.items():
                m=len(x);tg=s.g[c](np.clip(t-.03,t0,s.end))+V(0,B['lift'],0);kk=np.linspace(520,210,m-1)[:,None];v=(x-old)*.955;old[:]=x;x+=v;x[1:]+=(tg-x[1:])*kk*dt*dt+V(0,-1.5,0)*dt*dt;x[0]=r[c]
                for _ in range(8):
                    for i in range(len(L)):
                        d=x[i+1]-x[i];l=np.linalg.norm(d)+1e-9;e=d*(1-L[i]/l)
                        if i:x[i]+=e*.4;x[i+1]-=e*.6
                        else:x[1]-=e
                    for i in range(1,len(x)):   # 背中と腰にめり込ませない
                        for ce,ra in((nb-V(0,.12,0),.20 if c=='hair' else .1),(H,.235),(nb+V(0,.17,0),.15)):
                            d=x[i]-ce;l=np.linalg.norm(d)
                            if l<ra:x[i]=ce+(d/l if l>1e-6 else V(0,0,1))*ra
                        x[i][1]=max(x[i][1],.10)
                    x[0]=r[c]
                o[c]=x.copy()
            s.log.append(o)
    def at(s,t,idle_end=True):
        q=s.body(t);o=s.log[min(len(s.log)-1,max(0,int((t-s.t0)/s.dt)))];w=np.clip(1-(s.end-t)/s.settle,0,1) if idle_end else 0
        for c in SOFT:q[c]=[tuple((p-V(0,B['lift'],0))*(1-w)+V(*k)*w) for p,k in zip(o[c][1:],I[c])]
        return q
    def trail(s,a,b):
        o=[]
        for t in np.linspace(a,b,18):q=s.body(t);o.append((q['grip'],q['sword']))
        return o
DUR={}
# ---- 待機: 重心がゆっくり左右に移り、胸・頭・手・剣先へ順に伝わる
fr=[]
for i in range(12):
    p=TAU*i/12;w=lambda d,a:a*np.sin(p-d);q=pose(sway(I,p,1.5));ad=lambda k,x,y,z=0:q.__setitem__(k,(q[k][0]+x,q[k][1]+y,q[k][2]+z))
    ad('hip',w(0,.011),w(1.2,.007));ad('hipR',0,0,w(0,2.2));ad('chest',w(.5,-.008),w(1.7,.010));ad('chestR',w(.6,1.5),w(1.7,2.6),w(.5,-2.4));ad('headR',0,w(2.2,-1.5),w(.9,1.6))
    for k in('handR','grip'):ad(k,w(1.0,.007),w(2.1,.012))
    ad('handL',w(1.1,.008),w(2.2,.016));q['sword']=(q['sword'][0]+w(1.5,.018),q['sword'][1]+w(2.4,.020),q['sword'][2]);fr.append((q,p,None))
S['idle']=fr
def bake(n,m,dur,ts,tr={}):S[n]=[(m.at(t),t*9,m.trail(*tr[i]) if i in tr else None) for i,t in enumerate(ts)];DUR[n]=dur
# ---- 反撃: 沈み込み → 腰が先に回る(剣は残る) → 腕が抜ける → 当たって伸び切る → 剣の重さに引かれる → 踏み直して構えへ
C=pose('charge');X=pose('strike')
drive=pose(C,hair=[(.20,1.20,.26),(.34,1.02,.38),(.46,.96,.46),(.56,1.0,.46),(.62,1.06,.44)],clothR=[(.40,.52,.32),(.54,.40,.42)],clothL=[(.08,.46,.36),(.14,.26,.48)],hip=(.20,.63,-.08),hipR=(-14,-16,2),chest=(.02,.32,-.15),chestR=(44,-26,8),headR=(-6,-4,2),handR=(.16,.78,.10),handL=(.02,.80,.02),grip=(.14,.78,.13),sword=(.50,-.42,.80),flat=(1,.3,0),footR=(.44,.17,-.46),footL=(-.17,.10,.45))
sweep=pose(X,hair=[(.06,1.30,.30),(.06,1.12,.44),(.10,.98,.54),(.18,.92,.58),(.26,.92,.58)],clothR=[(.24,.52,.36),(.26,.36,.52)],clothL=[(-.02,.50,.34),(-.06,.32,.50)],hip=(.15,.68,-.15),hipR=(-40,-10,10),chest=(.09,.34,-.10),chestR=(-14,-12,-2),handR=(.62,1.00,-.14),elbR=(.6,-.8,.4),handL=(-.12,.94,.0),grip=(.63,1.01,-.15),sword=(.97,-.12,-.10),flat=(.2,1,.2),footR=(.39,.08,-.54))
hitp=pose(X,hair=[(-.04,1.40,.24),(-.18,1.30,.36),(-.30,1.16,.42),(-.38,1.10,.44),(-.44,1.10,.44)],clothR=[(.12,.56,.32),(-.02,.44,.50)],clothL=[(-.12,.56,.30),(-.28,.44,.42)],hip=(.10,.76,-.17),hipR=(-42,-6,17),chest=(.12,.37,-.05),chestR=(-74,10,-22),headR=(-8,2,-8),handR=(.70,1.54,-.10),handL=(-.34,1.02,.20),grip=(.71,1.57,-.11),sword=(.26,.90,-.02))
heavy=pose(X,hair=[(-.06,1.46,.24),(-.24,1.44,.34),(-.42,1.36,.38),(-.56,1.32,.36),(-.70,1.28,.34)],clothR=[(.02,.62,.28),(-.20,.56,.42)],clothL=[(-.18,.62,.24),(-.42,.58,.30)],hip=(.12,.83,-.17),hipR=(-46,-2,14),chest=(.06,.38,.03),chestR=(-84,18,-14),headR=(-4,8,-4),handR=(.52,1.72,.08),handL=(-.36,1.12,.12),grip=(.52,1.75,.08),sword=(.04,1,.30),footL=(-.25,.14,.42))
fall=pose(X,hair=[(-.10,1.40,.26),(-.24,1.24,.34),(-.36,1.06,.38),(-.46,.92,.40),(-.54,.80,.40)],clothR=[(.18,.58,.28),(.10,.40,.40)],clothL=[(-.18,.58,.24),(-.32,.40,.32)],hip=(.08,.80,-.09),hipR=(-34,2,6),chest=(.02,.34,.02),chestR=(-40,8,-6),headR=(12,0,-2),handR=(.58,1.32,.10),elbR=(1,-.3,.5),handL=(-.32,1.06,-.02),elbL=(-1,-.3,.4),grip=(.59,1.32,.11),sword=(.52,.42,.74),flat=(1,.5,0),footR=(.30,.14,-.30),footL=(-.27,.10,.20),toeL=(-.5,-.5,-.9))
sink=pose(I,hair=[(-.10,1.42,.24),(-.18,1.18,.28),(-.24,.92,.28),(-.24,.68,.30),(-.28,.50,.32)],clothR=[(.28,.54,.24),(.32,.34,.34)],clothL=[(-.13,.56,.24),(-.22,.32,.26)],hip=(.09,.86,0),hipR=(-20,-2,12),chest=(-.08,.33,-.01),chestR=(16,-6,-12),headR=(34,-8,-3),handR=(.46,.90,.06),grip=(.46,.87,.06),sword=(.50,-.62,.42))
M=Move([(-.20,C),(0,C),(.030,drive),(.052,sweep),(.080,hitp),(.170,X),(.300,heavy),(.440,fall),(.600,sink),(.760,pose(I))],1.)
d=[.034]*3+[.09]+[.05]*7+[.055]*4;c=np.cumsum([0]+d)
bake('strike',M,d,[.034,.068,.102]+[c[i]+d[i]/2 for i in range(3,15)],{0:(.0,.034),1:(.028,.068),2:(.058,.102),3:(.090,.120)})
# ---- パリィ: 当たった衝撃で腕→胸→腰の順に押され、膝で受けて戻す
for n in('parry','parryB'):
    q=pose(n);sg=1 if n=='parry' else -1;sh=lambda k,x,y,z:tuple(np.array(q[k],float)+V(x,y,z))
    hitq=pose(q,chestR=sh('chestR',-6*sg,-8,-3*sg),handR=sh('handR',.05*sg,.02,-.05),handL=sh('handL',.05*sg,.02,-.05),grip=sh('grip',.05*sg,.02,-.05))
    back=pose(q,hair=[(x+.05*sg*j,y-.02*j,z+.03*j) for j,(x,y,z) in enumerate(q['hair'])],hip=sh('hip',-.02*sg,-.055,.075),hipR=sh('hipR',5*sg,8,0),chest=sh('chest',-.03*sg,-.01,.05),chestR=sh('chestR',14*sg,13,4*sg),headR=sh('headR',0,6,0),handR=sh('handR',-.05*sg,-.05,.13),handL=sh('handL',-.05*sg,-.05,.13),grip=sh('grip',-.05*sg,-.05,.13),sword=tuple(unit(V(*q['sword']))+V(-.14*sg,.10,.22)))
    push_=pose(q,hip=sh('hip',0,.015,-.03),chestR=sh('chestR',-4*sg,-4,0))
    M=Move([(-.2,q),(-.01,hitq),(.09,back),(.21,push_),(.30,q),(.46,sink),(.60,pose(I))],1.);d=[.05]*3+[.055]*5+[.055]*3;c=np.cumsum([0]+d);bake(n,M,d,[0]+[c[i]+d[i]/2 for i in range(1,11)])
for n in S:
    if n not in('strike','parry','parryB'):S[n]=[(spine(q),p,t) for q,p,t in S[n]]
FR=[(n,i,*f) for n,s in S.items() for i,f in enumerate(s)]
