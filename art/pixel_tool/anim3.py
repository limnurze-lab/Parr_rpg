"""決め技の専用カット。主人公の動きとカメラを一緒に設計する。カメラの値はゲーム側でも同じものを使い、敵と背景を重ねる
CINE=[(ポーズ,位相,剣の跡,カメラ,秒)]。カメラは世界座標(主人公の立ち位置が z=1)、f=縦の画角、r=傾き"""
import json,os
from anim2 import *
U_=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ual2_poses.json')))['poses']   # しゃがみと着地の下半身(CC0素材)
PT=('hip','handR','handL','grip','footR','footL')
def shift(q,x=0,y=0,z=0):
    q=dict(q);m=lambda p:(p[0]+x,p[1]+y,p[2]+z)
    for c in PT:q[c]=m(q[c])
    for c in SOFT:q[c]=[m(p) for p in q[c]]
    return q
def low(q,u,k=1.):       # 下半身を取り込んだ姿勢へ。上半身と髪・布は腰について動く
    u=U_[u];q=pose(q);h=tuple(a+(b-a)*k for a,b in zip(q['hip'],u['hip']));d=[b-a for a,b in zip(q['hip'],h)];f={c:q[c] for c in('footR','footL')};q=shift(q,*d);q.update(f)
    for c in('footR','footL','kneeR','kneeL','toeR','toeL'):q[c]=tuple(a+(b-a)*k for a,b in zip(q[c],u[c]))
    q['hip']=h;q['hipR']=tuple(a+(b-a)*k*.7 for a,b in zip(q['hipR'],u['hipR']));return q
FI=pose('finisher')
ready=pose(I,handR=(.34,1.40,-.10),handL=(.24,1.30,-.06),elbR=(.9,-.6,.2),elbL=(-.7,-.7,-.1),grip=(.33,1.40,-.12),sword=(.16,.97,-.02),flat=(1,-.1,.35),chestR=(20,2,-4),headR=(24,0,-6))
tight=pose(ready,handR=(.35,1.36,-.08),grip=(.34,1.36,-.10),handL=(.25,1.26,-.04),chestR=(24,-1,-5),hip=(.05,.985,0))
crouch=low(pose(I,chest=(0,.34,-.12),chestR=(34,-22,4),headR=(0,4,-2),handR=(.36,1.24,.10),elbR=(1,-.3,.4),handL=(.24,1.16,.08),elbL=(-.7,-.5,.1),grip=(.35,1.25,.10),sword=(-.06,.74,.66),flat=(.3,1,0)),'crouch',.9)
launch=pose(I,hip=(.09,1.22,-.14),hipR=(10,-4,8),chest=(.01,.38,-.03),chestR=(26,8,-2),headR=(6,14,-2),footR=(.10,.42,.22),toeR=(.1,-1,.3),kneeR=(.1,.1,-1),footL=(-.04,.28,.30),toeL=(0,-1,.4),kneeL=(.2,.1,-1),handR=(.34,1.78,.16),elbR=(1,-.1,.2),handL=(.22,1.72,.16),elbL=(-.8,-.2,.0),grip=(.33,1.79,.17),sword=(.06,.66,.75),flat=(.3,1,0),
 clothR=[(.20,.78,.20),(.20,.52,.26)],clothL=[(-.02,.78,.20),(-.08,.52,.26)])
apex=shift(pose(FI,chestR=(16,24,-10),headR=(4,-4,-4),kneeL=(.3,-.2,-1)),-.08,.62,-.70)
hang=shift(pose(FI,chestR=(20,32,-12),headR=(4,-8,-5),kneeL=(.3,-.2,-1),sword=(.62,.44,.66)),-.08,.74,-.84)
half=shift(mid,-.06,.42,-1.02);hitL=shift(low(Ld,'land1',.35),-.04,0,-1.15);deepL=shift(low(deep,'land2',.45),-.04,0,-1.15);riseL=shift(low(mix(Ld,fin_,.55),'rise',.35),-.03,0,-1.15);kimeL=shift(fin_,0,0,-1.15)
M=Move([(-.1,pose(I)),(0,ready),(.16,tight),(.28,tight),(.42,crouch),(.50,crouch),(.62,launch),(.80,apex),(1.0,hang),(1.05,half),(1.10,hitL),(1.26,deepL),(1.46,riseL),(1.68,kimeL),(1.86,shift(fin_,0,0,-1.12)),(2.12,fin_)],.8)
sm=lambda u:u*u*(3-2*u)
def cam(a,b,u):u=sm(min(1,max(0,u)));return {k:[round(x+(y-x)*u,4) for x,y in zip(a[k],b[k])] if k in'pl' else round(a[k]+(b[k]-a[k])*u,4) for k in a}
c_=lambda p,l,f,r=0:dict(p=p,l=l,f=f,r=r)
SHOT=[   # (始,終,カメラ始,カメラ終)
 (.0,.30,c_((.98,1.60,2.55),(.26,1.46,.6),40,-.04),c_((.86,1.56,2.25),(.28,1.46,.6),34,-.04)),          # 柄を握る手元。奥に敵
 (.30,.80,c_((2.35,.32,2.75),(-.62,.95,-.10),60,.05),c_((2.15,.42,2.75),(-.50,1.95,-.10),64,.10)),        # 足元の低い位置から跳躍を追う
 (.80,1.0,c_((1.15,3.15,3.15),(.10,2.25,-.75),64,.20),c_((1.05,3.25,2.95),(.10,2.30,-.80),60,.24)),       # 敵の頭上で止まる
 (1.0,1.24,c_((.95,1.75,2.55),(.12,1.55,-1.0),66,.10),c_((1.0,1.25,2.45),(.14,1.0,-1.0),62,-.06)),        # 振り下ろし
 (1.24,1.86,c_((1.35,.95,2.6),(.18,.95,-1.1),58,-.05),c_((1.05,2.0,3.6),(.15,1.25,-1.72),50,0)),          # 引いて決めへ
 (1.86,2.13,c_((1.05,2.0,3.6),(.15,1.25,-1.72),50,0),c_((1.05,2.05,4.7),(.15,1.25,-.6),50,0))]            # いつもの視点に戻る
D_=[.05]*6+[.042]*12+[.05]*4+[.034,.034,.034,.15]+[.05]*12+[.045]*6
CINE=[];t_=0;CINE_HIT=25;CINE_SHORT=18
for i,d in enumerate(D_):
    # 当たった絵は止めて見せる。体の時間とカメラの時間は同じ
    if i<22:x=[.025+.05*i,.30+.0417*(i-6),.80+.05*(i-18)][0 if i<6 else 1 if i<18 else 2]
    elif i<26:x=(1.034,1.068,1.10,1.115)[i-22]
    else:x=1.15+(2.12-1.15)*(i-26)/17
    s=[z for z in SHOT if z[0]<=x+1e-6][-1];k=(x-s[0])/(s[1]-s[0]);tr=M.trail(max(1.0,x-.055),x) if 22<=i<=25 else None
    CINE.append((M.at(x),x*9,tr,cam(s[2],s[3],k),d))
