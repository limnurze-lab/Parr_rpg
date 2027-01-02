"""全身に Universal Animation Library 2 (CC0) の動きを取り込んだ版。溜め・反撃・パリィ・回避・被弾が対象。待機と決めは自作のまま。
自作で直す所: 足幅を狭める / 左手を柄に添える / 剣の面をカメラへ向ける / 背骨の横曲げを抑える / 戻りは自作の構えへつなぐ"""
import anim4 as A4
from anim4 import *
from anim4 import S,DUR,heavy,lift
import json,os
sp0=spine
spine=lambda q:sp0(q,17,46,46)
A2.spine=spine                                  # Move の中の背骨の制限。人の動きなので前後とひねりは少しゆるめる
FU=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ual2_poses.json')))['full']
EYE=unit(V(1.05,2.05,4.7)-V(.15,1.25,-.6))
SG=1. if np.cross(V(*I['sword']),EYE)@V(*I['flat'])>=0 else -1.
def full(u,z=-.06,x=.06,wid=.88,both=0.,sw=(0,0,0),face=.9,up=.05,tw=1.,pit=.55,zs=.4,side=.45,mv=(0,0,0),**k):
    """u=取り込む絵 z,x=立ち位置 both=左手を柄に添える度合い sw=剣の向きの足し算 face=剣の面をカメラへ向ける度合い up=腰の沈みを戻す tw=腰と胸の向きの倍率"""
    q=pose(I);q.update({c:tuple(v) for c,v in FU[u].items()});h=V(*q['hip']);m=(V(*q['footR'])+V(*q['footL']))/2;o=V(x-m[0],0,z-m[2]);h2=h+o+V(0,(1.0-h[1])*up,0);d=h2-h
    for c in('handR','handL','grip'):q[c]=tuple(V(*q[c])+d)
    for c in('footR','footL'):f=V(*q[c])+o;q[c]=(x+(f[0]-x)*wid,max(.08,f[1]),f[2])
    q['hip']=tuple(h2);q['hipR']=(q['hipR'][0]*tw,*q['hipR'][1:]);q['chestR']=(q['chestR'][0]*tw,*q['chestR'][1:])
    a=V(*q['chest'])*[side,1,pit];a=unit(a)*.37;d=a-V(*q['chest']);q['chest']=tuple(a)       # 前に折れすぎると背中と剣が隠れるので、少し起こす
    for c in('handR','handL','grip'):q[c]=tuple(V(*q[c])+d*[1,.6,1]+V(*mv))
    for c in('hipR','chestR'):b=q[c];q[c]=(b[0],b[1]*(pit if b[1]<0 else 1),b[2]*side)
    s=unit(V(*q['sword'])*[1,1,zs]+V(*sw));q['sword']=tuple(s);w=np.cross(s,EYE)*SG;w=unit(w) if np.linalg.norm(w)>.15 else V(*q['flat']);f=V(*q['flat']);f=f if w@f>=0 else -f;q['flat']=tuple(unit(f*(1-face)+w*face))
    g=V(*q['grip']);a=V(*q['handL']);q['handL']=tuple(a*(1-both)+(g-s*.12)*both)
    if both:q['elbL']=tuple(unit(V(*q['elbL'])*(1-both)+V(-.8,-.5,.1)*both))
    t=V(*q['hip'])+V(*q['chest'])-V(*I['hip'])-V(*I['chest']);e=V(*q['hip'])-V(*I['hip']);q['hair']=[tuple(V(*p)+t) for p in I['hair']]
    for c in('clothL','clothR'):q[c]=[tuple(V(*p)+e*[1,.6,1]+V(0,.05*j,.02*j)) for j,p in enumerate(I[c])]
    q.update(k);return q
def seq(n,keys,d,lag=.35,first=None,tr={},settle=.12):
    M=Move(keys,lag,settle);c=np.cumsum([0]+d);ts=[c[i]+d[i]/2 for i in range(len(d))]
    for i,x in(first or {}).items():ts[i]=x
    bake(n,M,d,ts,tr);return M
# ---- 溜め: 低く引いてから、頭上へ担ぎ上げて反る。最後の4コマは重さをこらえて震える繰り返し
H=lambda t,**k:full(f'H{t:.2f}',**{**dict(both=.9,z=-.10,x=.24,up=.22),**k})
hold=H(2.54,sw=(.62,.62,-.1),tw=.8,side=.3)
Mc=Move([(-.2,pose(I)),(0,pose(I)),(.09,H(2.20,both=.6,tw=.7,sw=(.2,-.35,0))),(.17,H(2.28,tw=.7,sw=(.1,-.1,0))),(.29,H(2.37,tw=.8,sw=(-.2,.35,0))),(.42,H(2.45,tw=.8,sw=(-.1,.8,0))),(.56,hold),(.60,hold)],.35,.0001)
d=[.05,.06,.06,.06,.08,.10,.10];c=np.cumsum([0]+d);DUR['charge']=d;S['charge']=[(Mc.at(c[i]+d[i]*.6,False),i*.6,None) for i in range(len(d))]
e=Mc.at(.60,False)
for j in range(4):
    p=TAU*j/4;q=dict(e);b=.007*np.sin(p)
    for k in('handR','handL','grip'):v=q[k];q[k]=(v[0]+.004*np.cos(p),v[1]-b,v[2])
    q['hip']=(q['hip'][0],q['hip'][1]+b*.6,q['hip'][2]);q['chestR']=(q['chestR'][0],q['chestR'][1]+1.6*np.sin(p-.6),q['chestR'][2]);v=q['sword'];q['sword']=(v[0]+.012*np.sin(p-1),v[1],v[2]+.02*np.sin(p-1));S['charge'].append((q,p,None))
# ---- 反撃: 全身で叩き落とす → 沈んだまま重さに耐える → 剣を引きずって起き上がる
R_=(.95,-.42,.1)
keys=[(-.2,hold),(0,hold),(.022,H(2.58,tw=.8,sw=(.5,0,0))),(.045,H(2.62,tw=.6,mv=(.10,.02,.05),sw=(.9,-.25,0))),(.072,H(2.66,tw=.5,mv=(.20,.04,.10),sw=R_)),(.095,H(2.71,tw=.45,mv=(.20,.04,.10),sw=R_)),(.20,H(2.79,tw=.45,mv=(.20,.04,.10),sw=R_)),(.32,H(2.96,tw=.45,mv=(.20,.04,.10),sw=R_)),(.40,H(3.30,tw=.45,mv=(.20,.04,.10),sw=R_,both=.7)),(.50,H(3.46,tw=.4,mv=(.16,.04,.10),sw=(1.3,-.35,.3),both=.3)),(.60,H(3.54,tw=.35,mv=(.12,.02,.08),sw=(1.4,-.3,.4),both=0)),(.76,heavy),(.90,lift),(1.02,pose(I))]
d=[.034]*3+[.10]+[.06]*3+[.06]*3+[.065]*5;DUR.pop('strikeDrop',None)
seq('strike',keys,d,.3,{0:.030,1:.058,2:.098},{0:(-.0,.030),1:(.018,.058),2:(.040,.098),3:(.060,.110)})
# ---- パリィ: 剣で受けて弾く / 払って弾く、を交互に
def recoil(q,x,y,z,b):   # 当たった衝撃
    q=pose(q);g=lambda k,s=1.:tuple(V(*q[k])+V(x,y,z)*s)
    for k in('handR','handL','grip'):q[k]=g(k)
    q['hip']=g('hip',.45);q['chestR']=(q['chestR'][0]+x*60,q['chestR'][1]+b,q['chestR'][2]);return q
P=lambda t,**k:full(f'Bl{t:.2f}',**{**dict(z=-.02,both=.0,up=.1,x=.12,zs=.1,sw=(-.25,.1,0),mv=(.0,.26,-.04)),**k})
seq('parry',[(-.2,P(.09)),(-.01,P(.14)),(.07,recoil(P(.14),.03,-.07,.12,16)),(.17,recoil(P(.28),0,-.02,.03,3)),(.27,P(.57)),(.34,P(.66)),(.44,pose(mix(P(.76),heavy,.6))),(.54,heavy),(.68,lift),(.80,pose(I))],[.05]*3+[.06]*3+[.055]*4+[.07]*4,.35,{0:0})
Q=lambda k,t,**a:full(f'{k}{t:.2f}',**{**dict(z=-.08,x=.26,both=.55,up=.25,tw=.55),**a})
seq('parryB',[(-.2,Q('A',.26)),(-.01,Q('A',.30)),(.07,recoil(Q('A',.36),-.04,-.07,.12,14)),(.17,recoil(Q('A',.43),0,-.02,.03,3)),(.27,Q('Ar',.09)),(.35,Q('Ar',.26,both=.2)),(.44,Q('Ar',.35,both=0)),(.55,heavy),(.68,lift),(.80,pose(I))],[.05]*3+[.06]*3+[.055]*4+[.07]*4,.35,{0:0})
# ---- 回避: 低く潜って抜ける
E_=[(.44,heavy),(.56,lift),(.68,pose(I))];d=[.045,.045]+[.055]*6+[.06]*4
seq('dodgeR',[(-.12,pose(I)),(.04,full('Sd0.08',up=.25)),(.11,full('Sd0.12',up=.25)),(.18,full('Sd0.15',up=.25)),(.26,full('Sd0.12',up=.35)),(.34,full('Sd0.08',up=.4))]+E_,d,.8)
seq('dodgeL',[(-.12,pose(I)),(.04,full('Sh0.08',up=.25,x=.02)),(.11,full('Sh0.17',up=.25,x=.02)),(.20,full('Sh0.34',up=.25,x=.02)),(.28,full('Sh0.51',up=.3,x=.03)),(.35,full('Sh0.59',up=.3))]+E_,d,.8)
# ---- 被弾: 弾かれて反り、剣の重さに振られて落ちる
B_=lambda t,**k:full(f'Ib{t:.2f}',**{**dict(z=.06,up=.1,zs=.2),**k})
seq('hit',[(-.2,B_(.12)),(0,B_(.16)),(.10,recoil(B_(.25),0,-.03,.06,8)),(.20,B_(.41)),(.28,B_(.49)),(.36,B_(.58)),(.48,heavy),(.60,lift),(.72,pose(I))],[.06,.07,.07,.07]+[.075]*6,.4,{0:.02})
FR=[(n,i,*f) for n,s in S.items() for i,f in enumerate(s)]
