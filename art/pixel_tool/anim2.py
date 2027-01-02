"""動きの設計・改。体を1つの塊で動かさず、腰→胸→腕→剣の順に遅らせて伝える。髪と腰布は物理計算で引っぱられる。
全部の動きを作り直してある。anim.py は元のポーズの置き場。
女性らしさ: 肩ではなく腰から動く / 足幅を狭く、膝を寄せる / 肘を締める / 片脚に体重を乗せ、反対の踵を浮かせる / 肩幅より腰幅を広く"""
import numpy as np
from anim import *
from anim import S
from build import V,rot,unit
from poses import BODY as B
from scipy.interpolate import PchipInterpolator as PC
B.update(leg=.505,lift=.075,head=.90,shoulder=.174)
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
# ---- 元のポーズの足幅・膝・肘を直す
K['idle'].update(hip=(.045,1.015,0),hipR=(-16,2,14),chest=(-.02,.36,.0),chestR=(8,5,-3),headR=(30,-2,-7),footR=(.10,.08,.06),kneeR=(.05,0,-1),toeR=(.35,-.25,-1),footL=(-.12,.135,-.10),kneeL=(.55,0,-1),toeL=(-.25,-.75,-1),
 handR=(.33,.91,.05),elbR=(.7,0,1),grip=(.33,.88,.05),sword=(.56,-.66,.28),handL=(-.175,1.035,.05),elbL=(-1,.1,.55),
 hair=[(-.12,1.58,.22),(-.19,1.32,.26),(-.23,1.05,.22),(-.19,.80,.27),(-.25,.60,.29)],clothR=[(.24,.66,.20),(.28,.42,.30)],clothL=[(-.12,.68,.20),(-.17,.42,.22)])
K['parry'].update(hip=(.10,.85,.0),footR=(.33,.08,.30),kneeR=(.5,.1,-1),toeR=(.6,-.2,-.8),footL=(-.13,.10,-.40),kneeL=(.25,.2,-1),toeL=(-.1,-.3,-1),elbR=(.7,-.5,.3),elbL=(-.6,-.8,0))
K['parryB'].update(hip=(.10,.88,-.04),footR=(.31,.08,-.32),kneeR=(.2,.2,-1),footL=(-.08,.13,.32),kneeL=(.5,-.1,-1),toeL=(-.2,-.8,-.7),elbR=(.6,-.8,.3))
K['charge'].update(hip=(.17,.72,.04),hipR=(26,-8,-9),chestR=(56,-16,8),footR=(.32,.08,-.32),kneeR=(.25,.3,-1),toeR=(.15,-.1,-1),footL=(.0,.14,.40),kneeL=(.7,-.5,-1),toeL=(-.05,-.85,-.7),
 handR=(-.09,.90,-.08),handL=(-.15,.86,.06),elbL=(-.7,-.2,.7),grip=(-.12,.90,-.02),sword=(.06,-.40,1),hair=[(.18,1.28,.24),(.34,1.12,.36),(.50,1.08,.42),(.62,1.16,.42)],clothR=[(.34,.54,.30),(.46,.36,.40)],clothL=[(.06,.50,.32),(.12,.28,.44)])
K['strike'].update(hip=(.14,.84,-.18),footR=(.32,.08,-.50),kneeR=(.2,.2,-1),footL=(-.10,.13,.44),kneeL=(.5,-.3,-1),toeL=(-.05,-.85,-.7),handR=(.62,1.56,-.10),grip=(.63,1.59,-.11),handL=(-.30,1.12,.16),elbL=(-.3,-1,.3))
K['dodgeR'].update(hip=(.15,.86,0),hipR=(-26,-2,11),chest=(.04,.35,-.02),chestR=(-10,4,-4),headR=(14,0,-9),footR=(.26,.08,-.08),kneeR=(.1,.1,-1),toeR=(.5,-.2,-1),footL=(-.13,.15,.18),kneeL=(.7,-.2,-1),toeL=(-.1,-.9,-.6),handR=(.34,.90,.06),elbR=(.6,-.1,1),grip=(.33,.88,.07),sword=(-.40,-.40,.90),handL=(-.36,1.14,.10),elbL=(-.6,-.6,.5),
 hair=[(-.02,1.48,.24),(-.22,1.40,.32),(-.42,1.26,.34),(-.58,1.20,.32),(-.70,1.18,.30)],clothR=[(.10,.64,.28),(-.08,.52,.36)],clothL=[(-.10,.66,.24),(-.32,.56,.28)])
K['dodgeL'].update(hip=(-.06,.86,0),hipR=(24,-2,-11),chest=(-.04,.35,-.02),chestR=(14,4,4),headR=(-4,0,9),footL=(-.20,.08,-.08),kneeL=(.1,.1,-1),toeL=(-.4,-.2,-1),footR=(.20,.15,.20),kneeR=(-.6,-.2,-1),toeR=(.1,-.9,-.6),handR=(.32,1.02,.12),elbR=(.6,-.5,.6),grip=(.33,1.0,.13),sword=(.80,-.42,.45),handL=(-.24,1.04,.02),elbL=(-1,.0,.6),
 hair=[(.02,1.50,.24),(.20,1.42,.32),(.38,1.26,.36),(.52,1.18,.34),(.62,1.14,.32)],clothR=[(.18,.66,.26),(.36,.56,.30)],clothL=[(.0,.64,.28),(.18,.52,.36)])
K['hit'].update(hip=(.05,.92,.10),footR=(.20,.08,.30),kneeR=(-.3,0,-1),footL=(-.12,.11,-.20),kneeL=(.6,0,-1),handL=(-.38,1.30,-.06),elbL=(-.6,-.8,.4),handR=(.46,1.20,-.02),grip=(.47,1.18,-.03))
K['finisher'].update(clothR=[(.34,.88,.28),(.42,.68,.42)],clothL=[(.04,.82,.28),(-.08,.62,.44)])
K['land'].update(clothR=[(.12,.50,.20),(-.02,.38,.38)],clothL=[(-.10,.50,.18),(-.28,.40,.32)],footR=(.36,.08,-.52),kneeR=(.2,.4,-1),footL=(-.12,.13,.46),kneeL=(.5,-.5,-1))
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
                        if c!='hair':x[i][1]=min(x[i][1],r[c][1]-.105*i)   # 腰布は腰より上へめくれない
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
    ad('hip',w(0,.014),w(1.2,.006));ad('hipR',w(.8,2.0),0,w(0,2.6));ad('chest',w(.5,-.010),w(1.7,.009));ad('chestR',w(.9,.8),w(1.7,2.4),w(.5,-1.2));ad('headR',0,w(2.2,-1.5),w(.9,1.6))
    for k in('handR','grip'):ad(k,w(1.0,.007),w(2.1,.012))
    ad('handL',w(.2,.013),w(1.3,.008));q['sword']=(q['sword'][0]+w(1.5,.018),q['sword'][1]+w(2.4,.020),q['sword'][2]);fr.append((q,p,None))
S['idle']=fr
def bake(n,m,dur,ts,tr={}):S[n]=[(m.at(t),t*9,m.trail(*tr[i]) if i in tr else None) for i,t in enumerate(ts)];DUR[n]=dur
# ---- 反撃: 沈み込み → 腰が先に回る(剣は残る) → 腕が抜ける → 当たって伸び切る → 剣の重さに引かれる → 踏み直して構えへ
C=pose('charge');X=pose('strike')
drive=pose(C,hair=[(.18,1.30,.28),(.30,1.12,.40),(.40,1.04,.48),(.48,1.04,.48),(.54,1.06,.46)],clothR=[(.36,.56,.32),(.46,.42,.42)],clothL=[(.08,.52,.36),(.12,.32,.48)],
 hip=(.19,.73,-.10),hipR=(-18,-12,5),chest=(.02,.34,-.12),chestR=(30,-20,8),headR=(-6,-4,2),handR=(.12,.86,.12),handL=(.0,.88,.04),grip=(.10,.86,.15),sword=(.46,-.42,.80),flat=(1,.3,0),footR=(.32,.15,-.42),footL=(-.04,.13,.42))
sweep=pose(X,hair=[(.06,1.40,.30),(.06,1.22,.44),(.10,1.08,.54),(.18,1.02,.58),(.26,1.02,.58)],clothR=[(.24,.60,.36),(.26,.44,.52)],clothL=[(-.02,.58,.34),(-.06,.40,.50)],
 hip=(.17,.76,-.18),hipR=(-42,-8,11),chest=(.07,.35,-.08),chestR=(-20,-10,0),handR=(.58,1.06,-.16),elbR=(.4,-.9,.4),handL=(-.14,1.0,.06),grip=(.59,1.07,-.17),sword=(.97,-.12,-.10),flat=(.2,1,.2))
hitp=pose(X,hair=[(-.02,1.52,.24),(-.18,1.42,.36),(-.30,1.28,.42),(-.38,1.22,.44),(-.44,1.22,.44)],clothR=[(.12,.62,.32),(-.02,.50,.50)],clothL=[(-.10,.62,.30),(-.24,.50,.42)],
 hipR=(-44,-4,14),chestR=(-72,10,-6),headR=(-8,2,-8),sword=(.26,.90,-.02))
# 決め: 前脚1本にすっと乗り、後ろ脚は爪先を残す。胸を開いて反り、左手は後ろへ流す
kime=pose(X,hair=[(-.02,1.66,.18),(-.20,1.62,.28),(-.38,1.50,.32),(-.52,1.42,.32),(-.66,1.36,.30)],clothR=[(.08,.76,.16),(-.12,.66,.30)],clothL=[(-.04,.76,.14),(-.28,.68,.22)],
 hip=(.20,1.0,-.38),hipR=(-34,2,15),chest=(.02,.37,.05),chestR=(-52,16,-4),headR=(-2,8,-9),footR=(.27,.08,-.46),kneeR=(.05,0,-1),footL=(.03,.17,.16),kneeL=(.5,-.4,-1),toeL=(.0,-1,-.4),
 handR=(.50,1.80,-.14),elbR=(.5,-.8,.4),handL=(-.24,1.06,.02),elbL=(-.9,-.3,.7),grip=(.50,1.83,-.14),sword=(.34,.94,.12))
fall=pose(X,hair=[(-.08,1.56,.24),(-.22,1.40,.32),(-.34,1.22,.36),(-.44,1.06,.38),(-.50,.94,.38)],clothR=[(.18,.66,.26),(.12,.46,.38)],clothL=[(-.12,.66,.22),(-.24,.46,.30)],
 hip=(.10,.95,-.14),hipR=(-24,2,4),chest=(.0,.35,.01),chestR=(-14,6,-2),headR=(14,0,-4),handR=(.50,1.36,.08),elbR=(.7,-.3,.7),handL=(-.24,1.10,.06),elbL=(-1,-.1,.5),grip=(.51,1.36,.09),sword=(.52,.42,.74),flat=(1,.5,0),footR=(.18,.15,-.22),kneeR=(.0,.2,-1),footL=(-.10,.09,.02),kneeL=(.3,0,-1),toeL=(-.4,-.4,-1))
sink=pose(I,clothR=[(.25,.60,.24),(.28,.38,.34)],clothL=[(-.13,.62,.24),(-.20,.38,.26)],hip=(.065,.945,0),hipR=(-20,-2,7),chestR=(6,-3,0),handR=(.36,.90,.08),grip=(.36,.87,.08),sword=(.52,-.62,.44))
M=Move([(-.20,C),(0,C),(.030,drive),(.052,sweep),(.080,hitp),(.150,X),(.270,kime),(.400,pose(kime,chestR=(-49,14,-4),hip=(.195,1.006,-.375))),(.530,fall),(.670,sink),(.820,pose(I))],1.)
d=[.034]*3+[.08]+[.045]*3+[.10]+[.05]*8;c=np.cumsum([0]+d)
bake('strike',M,d,[.034,.068,.102]+[c[i]+d[i]/2 for i in range(3,len(d))],{0:(.0,.034),1:(.028,.068),2:(.058,.102),3:(.090,.120)})
# ---- 溜め: 腰から沈み、上体が遅れてひねり込む。3〜6コマ目は繰り返し
M=Move([(-.2,pose(I)),(0,pose(I)),(.07,pose(C,hip=(.19,.70,.06),chestR=(40,-8,4))),(.15,pose(C)),(.30,pose(C)),(.31,pose(C))],.8,.0001)
S['charge']=[(M.at(t,False),j*.6,None) for j,t in enumerate((.035,.075,.125))]
for j in range(4):
    p=TAU*j/4;q=pose(sway(C,p,1.3));q['hip']=(q['hip'][0],q['hip'][1]+.004*np.sin(p),q['hip'][2]);q['chestR']=(q['chestR'][0]+1.2*np.sin(p-.8),q['chestR'][1],q['chestR'][2]);S['charge'].append((q,p,None))
# ---- 回避: 腰から先に抜け、肩・髪・剣が弧を描いて後を追う
for n,sg in(('dodgeR',1),('dodgeL',-1)):
    q=pose(n);lead=pose(q,hip=(q['hip'][0]+.05*sg,.80,0),chest=(q['chest'][0]-.05*sg,.34,0),chestR=(q['chestR'][0]+10*sg,-2,7*sg));up=pose(q,hip=(q['hip'][0]-.01*sg,.93,0),chestR=(q['chestR'][0],7,q['chestR'][2]))
    M=Move([(-.12,pose(I)),(.03,lead),(.12,q),(.22,up),(.40,pose(I))],1.,.10);d=[.045,.045,.06,.06,.06,.06,.05];c=np.cumsum([0]+d);bake(n,M,d,[c[i]+d[i]/2 for i in range(7)])
# ---- 被弾・決め技
q=pose('hit');M=Move([(-.2,q),(0,pose(q,chestR=(q['chestR'][0]+6,38,-14))),(.10,q),(.26,sink),(.42,pose(I))],1.);d=[.06,.1,.1,.08,.08];bake('hit',M,d,[.03,.11,.20,.29,.37])
S['leap']=[(mix('idle','coil',.9),0,None),(mix('coil','finisher',.62),1,None),(mix('coil','finisher',1.06),2,None),(sway(K['finisher'],1),3,None)]
F_=pose('finisher');Ld=pose('land');mid=pose(mix('finisher','land',.55));mid['sword']=(.72,.55,-.55);mid['grip']=(.40,1.62,-.42);mid['handR']=(.42,1.63,-.40);mid['handL']=(.30,1.58,-.44)
deep=pose(Ld,hip=(.10,.62,-.20),chestR=(-34,-26,-6))
# 決め技の決め: 立ち上がりながら半身になり、剣を横へ払って止める
fin_=pose(I,hip=(.07,1.0,-.10),hipR=(-30,2,15),chest=(-.01,.37,.03),chestR=(-14,13,-3),headR=(24,5,-9),footR=(.14,.08,-.14),footL=(-.10,.16,.16),kneeL=(.6,-.3,-1),toeL=(-.05,-1,-.5),handR=(.50,1.16,-.02),elbR=(.5,-.8,.5),grip=(.51,1.15,-.02),sword=(.80,-.36,.46),flat=(.3,1,0),
 hair=[(-.08,1.62,.22),(-.24,1.48,.32),(-.38,1.30,.36),(-.48,1.16,.36),(-.58,1.06,.34)],clothR=[(.18,.70,.24),(.06,.50,.36)],clothL=[(-.12,.70,.22),(-.30,.52,.30)])
M=Move([(-.2,F_),(0,F_),(.040,mid),(.080,Ld),(.17,deep),(.34,Ld),(.52,fin_),(.80,pose(fin_,chestR=(-12,11,-3))),(.92,sink),(1.06,pose(I))],.8)
d=[.034]*3+[.09]+[.07]*2+[.05]*4+[.24]+[.055]*4;c=np.cumsum([0]+d);bake('land',M,d,[.034,.068,.102]+[c[i]+d[i]/2 for i in range(3,len(d))],{0:(0,.034),1:(.025,.068),2:(.05,.102)});DUR['landHold']=10
# ---- パリィ: 当たった衝撃で腕→胸→腰の順に押され、膝で受けて戻す
for n in('parry','parryB'):
    q=pose(n);sg=1 if n=='parry' else -1;sh=lambda k,x,y,z:tuple(np.array(q[k],float)+V(x,y,z))
    hitq=pose(q,chestR=sh('chestR',-6*sg,-8,-3*sg),handR=sh('handR',.05*sg,.02,-.05),handL=sh('handL',.05*sg,.02,-.05),grip=sh('grip',.05*sg,.02,-.05))
    back=pose(q,hair=[(x+.05*sg*j,y-.02*j,z+.03*j) for j,(x,y,z) in enumerate(q['hair'])],hip=sh('hip',-.02*sg,-.055,.075),hipR=sh('hipR',5*sg,8,0),chest=sh('chest',-.03*sg,-.01,.05),chestR=sh('chestR',14*sg,13,4*sg),headR=sh('headR',0,6,0),handR=sh('handR',-.05*sg,-.05,.13),handL=sh('handL',-.05*sg,-.05,.13),grip=sh('grip',-.05*sg,-.05,.13),sword=tuple(unit(V(*q['sword']))+V(-.14*sg,.10,.22)))
    push_=pose(q,hip=sh('hip',0,.015,-.03),chestR=sh('chestR',-4*sg,-4,0))
    M=Move([(-.2,q),(-.01,hitq),(.09,back),(.21,push_),(.30,q),(.46,sink),(.60,pose(I))],1.);d=[.05]*3+[.055]*5+[.055]*3;c=np.cumsum([0]+d);bake(n,M,d,[0]+[c[i]+d[i]/2 for i in range(1,11)])
for n in S:
    if n in('idle','charge','leap'):S[n]=[(spine(q),p,t) for q,p,t in S[n]]
FR=[(n,i,*f) for n,s in S.items() for i,f in enumerate(s)]
