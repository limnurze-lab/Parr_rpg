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
A=A2;C=A.C
# ---- 溜めと反撃: 沈んで脚を絡め、そこから後ろ足が抜けて踏み込む
Cq=leg(C,'B0.15',.8,.35)
M=Move([(-.2,pose(I)),(0,pose(I)),(.07,leg(pose(C,hip=(.19,.74,.06),chestR=(40,-8,4)),'A0.16',.7,.3)),(.15,Cq),(.30,Cq),(.31,Cq)],.8,.0001)
S['charge']=[(M.at(t,False),j*.6,None) for j,t in enumerate((.035,.075,.125))]
for j in range(4):
    p=TAU*j/4;q=pose(sway(Cq,p,1.3));q['hip']=(q['hip'][0],q['hip'][1]+.004*np.sin(p),q['hip'][2]);q['chestR']=(q['chestR'][0]+1.2*np.sin(p-.8),q['chestR'][1],q['chestR'][2]);S['charge'].append((q,p,None))
S['charge']=[(spine(q),p,t) for q,p,t in S['charge']]
Z=-.20
M=Move([(-.20,Cq),(0,Cq),(.030,leg(A.drive,'B0.24',.85,.35,dz=Z*.5)),(.052,leg(A.sweep,'B0.29',.85,.4,dz=Z)),(.080,leg(A.hitp,'B0.36',.85,.4,dz=Z)),(.150,leg(A.X,'Br0.19',.85,.35,dz=Z)),(.270,leg(A.kime,'Br0.47',.6,.15,dz=Z)),(.400,leg(pose(A.kime,chestR=(-49,14,-4)),'Br0.56',.5,.1,dz=Z)),(.530,leg(A.fall,'Br0.66',.8,.25,dz=Z*.6)),(.670,leg(A.sink,'Br0.85',.4,.2,dz=Z*.2)),(.820,pose(I))],1.)
d=DUR['strike'];c=np.cumsum([0]+d);bake('strike',M,d,[.034,.068,.102]+[c[i]+d[i]/2 for i in range(3,len(d))],{0:(.0,.034),1:(.028,.068),2:(.058,.102),3:(.090,.120)})
# ---- 回避: 踏み切り → 脚が交差して抜ける → 踏み直す。左右は反転して使う
for n,sg in(('dodgeR',1),('dodgeL',-1)):
    f=sg<0;q=pose(n);L=lambda p,u,k=.8,s=.35:leg(p,u,k,s,.15,f,move=.2);lead=pose(q,hip=(q['hip'][0]+.05*sg,.84,0),chest=(q['chest'][0]-.05*sg,.34,0),chestR=(q['chestR'][0]+10*sg,-2,7*sg));up=pose(q,hip=(q['hip'][0]-.01*sg,.93,0),chestR=(q['chestR'][0],7,q['chestR'][2]))
    M=Move([(-.12,pose(I)),(.03,L(lead,'A0.12')),(.09,L(q,'A0.20')),(.14,L(q,'Ar0.18')),(.20,L(up,'Ar0.26',.75,.2)),(.27,L(up,'Ar0.44',.6,.1)),(.40,pose(I))],1.,.10);d=DUR[n];c=np.cumsum([0]+d);bake(n,M,d,[c[i]+d[i]/2 for i in range(7)])
# ---- 被弾: 片膝が抜けてから、踏み直して戻る
q=pose('hit');M=Move([(-.2,leg(q,'Kn0.00',.55,.2)),(0,leg(pose(q,chestR=(q['chestR'][0]+6,38,-14)),'Kn0.00',.65,.3)),(.10,leg(q,'Ar0.35',.7,.2)),(.26,leg(A.sink,'Ar0.44',.6,.2)),(.42,pose(I))],1.);d=DUR['hit'];bake('hit',M,d,[.03,.11,.20,.29,.37])
# ---- 着地
G=lambda p,u,k,s:leg(p,u,k,s,.1,dz=-.18)
M=Move([(-.2,A.F_),(0,A.F_),(.040,A.mid),(.080,G(A.Ld,'Nl0.12',.75,.3)),(.17,G(A.deep,'Nl0.23',.8,.5)),(.26,G(A.Ld,'Nl0.35',.75,.4)),(.38,G(mix(A.Ld,A.fin_,.5),'Nl0.58',.6,.3)),(.52,A.fin_),(.80,pose(A.fin_,chestR=(-12,11,-3))),(.92,A.sink),(1.06,pose(I))],.8)
d=DUR['land'];c=np.cumsum([0]+d);bake('land',M,d,[.034,.068,.102]+[c[i]+d[i]/2 for i in range(3,len(d))],{0:(0,.034),1:(.025,.068),2:(.05,.102)})
# ---- パリィ: 膝と足で衝撃を受け、押し返して戻す
for n in('parry','parryB'):
    q=pose(n);sg=1 if n=='parry' else -1;f=sg<0;sh=lambda k,x,y,z:tuple(np.array(q[k],float)+V(x,y,z));L=lambda p,u,k=.8,s=.4:leg(p,u,k,s,.12,f,move=.2)
    hitq=pose(q,chestR=sh('chestR',-6*sg,-8,-3*sg),handR=sh('handR',.05*sg,.02,-.05),handL=sh('handL',.05*sg,.02,-.05),grip=sh('grip',.05*sg,.02,-.05))
    back=pose(q,hair=[(x+.05*sg*j,y-.02*j,z+.03*j) for j,(x,y,z) in enumerate(q['hair'])],hip=sh('hip',-.02*sg,-.055,.075),hipR=sh('hipR',5*sg,8,0),chest=sh('chest',-.03*sg,-.01,.05),chestR=sh('chestR',14*sg,13,4*sg),headR=sh('headR',0,6,0),handR=sh('handR',-.05*sg,-.05,.13),handL=sh('handL',-.05*sg,-.05,.13),grip=sh('grip',-.05*sg,-.05,.13),sword=tuple(unit(V(*q['sword']))+V(-.14*sg,.10,.22)))
    push_=pose(q,hip=sh('hip',0,.015,-.03),chestR=sh('chestR',-4*sg,-4,0))
    M=Move([(-.2,L(q,'Bl0.06')),(-.01,L(hitq,'Bl0.11')),(.09,L(back,'Bl0.22')),(.21,L(push_,'Bl0.67')),(.30,L(q,'Bl0.78',.75)),(.46,L(A.sink,'Bl0.90',.5,.2)),(.60,pose(I))],1.);d=DUR[n];c=np.cumsum([0]+d);bake(n,M,d,[0]+[c[i]+d[i]/2 for i in range(1,11)])
FR=[(n,i,*f) for n,s in S.items() for i,f in enumerate(s)]
