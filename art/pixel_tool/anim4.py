"""通常の動きの下半身に、Universal Animation Library 2 (CC0) の足運びを取り込んだ版。上半身と剣は anim2 の自作のまま。
取り込むのは足の位置・膝・爪先と、腰の沈み。足幅は狭め、腰の向きは控えめに足す(背面視点と女性らしい立ち姿を保つ)。コマの長さは anim2 と同じ"""
import json,os
import anim2 as A2
from anim2 import *
from anim2 import S,DUR
U_=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ual2_poses.json')))['poses']
fx=lambda p:(-p[0],p[1],p[2])
def src(u,flip):
    u=U_[u]
    if not flip:return u
    o={'hip':(.09-u['hip'][0],*u['hip'][1:]),'hipR':(-u['hipR'][0],u['hipR'][1],-u['hipR'][2])}
    for a,b in(('R','L'),('L','R')):
        o['foot'+a]=(.09-u['foot'+b][0],*u['foot'+b][1:]);o['knee'+a]=fx(u['knee'+b]);o['toe'+a]=fx(u['toe'+b])
    return o
def leg(q,u,k=.8,sink=.6,turn=.2,flip=0,dz=0.,move=.4,wid=.85):
    """k=足の取り込み具合 sink=腰の沈み move=腰の前後左右 turn=腰の向き wid=足幅。上半身と髪・布は腰について動く"""
    u=src(u,flip);q=pose(q);h=q['hip'];n=(h[0]+(u['hip'][0]-h[0])*move,h[1]+(u['hip'][1]-h[1])*sink,h[2]+(u['hip'][2]+dz-h[2])*move);d=[b-a for a,b in zip(h,n)];ad=lambda p:tuple(a+b for a,b in zip(p,d))
    for c in('handR','handL','grip'):q[c]=ad(q[c])
    for c in SOFT:q[c]=[ad(p) for p in q[c]]
    q['hip']=n;cx=n[0]
    for c in('footR','footL'):f=u[c];f=(cx+(f[0]-u['hip'][0])*wid,f[1],f[2]+dz);q[c]=tuple(a+(b-a)*k for a,b in zip(q[c],f))
    for c in('kneeR','kneeL','toeR','toeL'):q[c]=tuple(a+(b-a)*k for a,b in zip(unit(V(*q[c])),unit(V(*u[c]))))
    r=q['hipR'];q['hipR']=(r[0]+float(np.clip(u['hipR'][0]-r[0],-60,60))*turn,r[1]+(u['hipR'][1]-r[1])*turn*.5,r[2]);return q
A=A2
# ---- 大剣の重さ: 両手で振る / 振り抜いた剣に体が引かれる / 剣が落ちて体が沈む / 持ち直しは遅い
def two(q,g,sw,gap=.115,**k):
    d=unit(V(*sw));g=V(*g);return pose(q,grip=tuple(g),handR=tuple(g+V(.01,.0,.01)),handL=tuple(g-d*gap),sword=tuple(d),**k)
C=pose(A.C,chestR=(58,-25,9),headR=(2,4,2),handR=(-.09,.85,-.06),handL=(-.15,.81,.08),grip=(-.12,.85,.0),sword=(.08,-.50,.95))
heavy=pose(A.sink,hip=(.075,.885,.01),hipR=(-20,-6,9),chestR=(-4,-15,-5),headR=(24,6,-4),handR=(.38,.78,.06),elbR=(.8,-.2,.8),grip=(.38,.75,.06),sword=(.60,-.52,.42),handL=(-.24,1.0,.02),elbL=(-1,-.1,.5))
lift=pose(A.sink,hip=(.055,.985,0),chestR=(9,4,-2),handR=(.34,.92,.06),grip=(.34,.89,.06),sword=(.56,-.60,.34))
# ---- 溜めと反撃: 沈んで脚を絡め、そこから後ろ足が抜けて踏み込む
Cq=leg(C,'B0.15',.8,.35)
M=Move([(-.2,pose(I)),(0,pose(I)),(.07,leg(pose(C,hip=(.19,.74,.06),chestR=(40,-8,4)),'A0.16',.7,.3)),(.15,Cq),(.30,Cq),(.31,Cq)],.8,.0001)
S['charge']=[(M.at(t,False),j*.6,None) for j,t in enumerate((.035,.075,.125))]
for j in range(4):
    p=TAU*j/4;q=pose(sway(Cq,p,1.3));q['hip']=(q['hip'][0],q['hip'][1]+.008*np.sin(p),q['hip'][2]);q['chestR']=(q['chestR'][0]+1.2*np.sin(p-.8),q['chestR'][1]+2.*np.sin(p-.5),q['chestR'][2]);S['charge'].append((q,p,None))
S['charge']=[(spine(q),p,t) for q,p,t in S['charge']]
Z=-.20
drive=two(A.drive,(.10,.84,.14),(.40,-.46,.85),chestR=(32,-26,9))
sweep=two(A.sweep,(.42,1.02,-.20),(.95,-.16,-.12),chestR=(-14,-16,0),elbR=(.6,-.8,.3),elbL=(-.3,-.9,.2))
hitp=two(A.hitp,(.43,1.42,-.22),(.52,.80,-.10),chestR=(-52,4,-4),elbR=(.8,-.6,.2),elbL=(-.6,-.7,0))
top=two(A.kime,(.30,1.78,-.14),(.16,.95,.22),chestR=(-38,17,-6),headR=(2,8,-6),elbR=(.9,-.3,.1),elbL=(-.9,-.3,0))
tip=two(A.kime,(.36,1.68,-.06),(.50,.66,.56),chestR=(-30,12,-7),hip=(.17,.98,-.34),headR=(6,4,-8),elbR=(.9,-.4,.2),elbL=(-.7,-.6,.1),flat=(1,.4,0))
drop=pose(A.fall,hip=(.14,.90,-.22),chestR=(-22,-10,-7),headR=(12,2,-8),handR=(.52,1.12,.02),elbR=(.8,-.5,.4),grip=(.52,1.10,.03),sword=(.84,.02,.52),handL=(-.20,1.16,.02),elbL=(-1,-.2,.4))
thud=pose(A.fall,hip=(.13,.76,-.18),hipR=(-24,-8,9),chestR=(-26,-27,-9),headR=(16,10,-6),handR=(.45,.70,.04),elbR=(.8,-.2,.7),grip=(.45,.68,.04),sword=(.80,-.42,.44),flat=(1,.5,0),handL=(-.26,1.02,.02),elbL=(-1,-.2,.4))
bounce=pose(thud,hip=(.125,.80,-.16),chestR=(-22,-20,-7),handR=(.45,.76,.04),grip=(.45,.74,.04),sword=(.80,-.32,.46))
M=Move([(-.20,Cq),(0,Cq),(.030,leg(drive,'B0.24',.85,.35,dz=Z*.5)),(.052,leg(sweep,'B0.29',.85,.4,dz=Z)),(.080,leg(hitp,'B0.36',.85,.35,dz=Z)),(.150,leg(hitp,'Br0.19',.85,.32,dz=Z)),(.27,leg(top,'Br0.47',.6,.12,dz=Z)),(.36,leg(tip,'Br0.47',.6,.12,dz=Z)),(.43,leg(drop,'Br0.47',.7,.2,dz=Z)),(.47,leg(thud,'Br0.47',.8,.2,dz=Z)),(.54,leg(thud,'Br0.47',.8,.2,dz=Z)),(.62,leg(bounce,'Br0.56',.8,.2,dz=Z)),(.78,leg(heavy,'Br0.66',.7,.2,dz=Z*.6)),(.92,leg(lift,'Br0.85',.4,.2,dz=Z*.2)),(1.06,pose(I))],.7)
d=[.034]*3+[.09]+[.05]*2+[.065]*2+[.034]*2+[.09]+[.07]*6;c=np.cumsum([0]+d);DUR['strikeDrop']=float(c[10])
bake('strike',M,d,[.034,.068,.102]+[c[i]+d[i]/2 for i in range(3,len(d))],{0:(.0,.034),1:(.028,.068),2:(.058,.102),3:(.090,.120),8:(.38,c[8]+.017),9:(.41,c[9]+.017)})
# ---- 回避: 踏み切り → 脚が交差して抜ける → 踏み直す。左右は反転して使う
for n,sg in(('dodgeR',1),('dodgeL',-1)):
    f=sg<0;q=pose(n);L=lambda p,u,k=.8,s=.35:leg(p,u,k,s,.15,f,move=.2);lead=pose(q,hip=(q['hip'][0]+.05*sg,.84,0),chest=(q['chest'][0]-.05*sg,.34,0),chestR=(q['chestR'][0]+10*sg,-2,7*sg));up=pose(q,hip=(q['hip'][0]-.01*sg,.93,0),chestR=(q['chestR'][0],7,q['chestR'][2]))
    M=Move([(-.12,pose(I)),(.03,L(lead,'A0.12')),(.09,L(q,'A0.20')),(.14,L(q,'Ar0.18')),(.20,L(up,'Ar0.26',.75,.2)),(.27,L(up,'Ar0.44',.6,.1)),(.40,leg(heavy,'Ar0.62',.4,.1)),(.52,lift),(.64,pose(I))],1.7,.10);d=[.045,.045,.06,.06,.06,.06,.06,.06,.06,.06,.06];DUR[n]=d;c=np.cumsum([0]+d);bake(n,M,d,[c[i]+d[i]/2 for i in range(len(d))])
# ---- 被弾: 片膝が抜けてから、踏み直して戻る
q=pose('hit');M=Move([(-.2,leg(q,'Kn0.00',.55,.2)),(0,leg(pose(q,chestR=(q['chestR'][0]+6,38,-14)),'Kn0.00',.65,.3)),(.11,leg(pose(q,chestR=(q['chestR'][0]*.6,8,-8),handR=(.46,.92,.02),grip=(.46,.90,.02),sword=(.86,-.20,.36)),'Ar0.35',.7,.3)),(.19,leg(pose(thud,hip=(.08,.80,.02)),'Ar0.35',.7,.2)),(.30,leg(pose(bounce,hip=(.08,.84,.02)),'Ar0.44',.6,.2)),(.44,leg(heavy,'Ar0.62',.4,.2)),(.56,lift),(.68,pose(I))],1.);d=[.06,.07,.06,.09]+[.075]*5;DUR['hit']=d;c=np.cumsum([0]+d);bake('hit',M,d,[.03]+[c[i]+d[i]/2 for i in range(1,len(d))])
# ---- 着地
G=lambda p,u,k,s:leg(p,u,k,s,.1,dz=-.18)
M=Move([(-.2,A.F_),(0,A.F_),(.040,A.mid),(.080,G(A.Ld,'Nl0.12',.75,.3)),(.17,G(A.deep,'Nl0.23',.8,.5)),(.26,G(A.Ld,'Nl0.35',.75,.4)),(.38,G(mix(A.Ld,A.fin_,.5),'Nl0.58',.6,.3)),(.52,A.fin_),(.80,pose(A.fin_,chestR=(-12,11,-3))),(.92,A.sink),(1.06,pose(I))],.8)
d=DUR['land'];c=np.cumsum([0]+d);bake('land',M,d,[.034,.068,.102]+[c[i]+d[i]/2 for i in range(3,len(d))],{0:(0,.034),1:(.025,.068),2:(.05,.102)})
# ---- パリィ: 膝と足で衝撃を受け、押し返して戻す
for n in('parry','parryB'):
    q=pose(n);sg=1 if n=='parry' else -1;f=sg<0;sh=lambda k,x,y,z:tuple(np.array(q[k],float)+V(x,y,z));L=lambda p,u,k=.8,s=.4:leg(p,u,k,s,.12,f,move=.2)
    hitq=pose(q,chestR=sh('chestR',-6*sg,-8,-3*sg),handR=sh('handR',.05*sg,.02,-.05),handL=sh('handL',.05*sg,.02,-.05),grip=sh('grip',.05*sg,.02,-.05))
    back=pose(q,hair=[(x+.05*sg*j,y-.02*j,z+.03*j) for j,(x,y,z) in enumerate(q['hair'])],hip=sh('hip',-.03*sg,-.10,.10),hipR=sh('hipR',6*sg,9,0),chest=sh('chest',-.03*sg,-.01,.06),chestR=sh('chestR',18*sg,21,5*sg),headR=sh('headR',0,-6,0),handR=sh('handR',-.07*sg,-.13,.17),handL=sh('handL',-.07*sg,-.13,.17),grip=sh('grip',-.07*sg,-.13,.17),sword=tuple(unit(V(*q['sword']))+V(-.22*sg,.12,.34)))
    push_=pose(q,hip=sh('hip',0,-.02,-.03),chestR=sh('chestR',-5*sg,-9,0),handR=sh('handR',0,-.03,-.02),handL=sh('handL',0,-.03,-.02),grip=sh('grip',0,-.03,-.02))
    M=Move([(-.2,L(q,'Bl0.06')),(-.01,L(hitq,'Bl0.11')),(.09,L(back,'Bl0.22')),(.21,L(push_,'Bl0.67')),(.30,L(q,'Bl0.78',.75)),(.44,L(heavy,'Bl0.78',.6,.2)),(.52,L(heavy,'Bl0.78',.6,.2)),(.66,lift),(.78,pose(I))],1.);d=[.05]*3+[.06]*3+[.05]*4+[.07]*3+[.055];DUR[n]=d;c=np.cumsum([0]+d);bake(n,M,d,[0]+[c[i]+d[i]/2 for i in range(1,len(d))])
FR=[(n,i,*f) for n,s in S.items() for i,f in enumerate(s)]
