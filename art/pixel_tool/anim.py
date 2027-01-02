"""動きの設計。キーポーズの間を補間してコマを作る。髪と布は体より遅れて動く"""
import sys,os,copy,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../guide_tool'))
from poses import POSES as G
K={k[3:]:{a:b for a,b in v.items() if a!='label'} for k,v in G.items()}
def mod(b,**k):q=copy.deepcopy(K[b]);q.update(k);return q
K['parryB']=mod('parry',hip=(.12,.80,-.02),hipR=(28,6,-10),chest=(.05,.34,.10),chestR=(-34,16,14),headR=(-6,2,4),waist=(-.04,0,-.04),
 handR=(.40,1.40,-.22),elbR=(1,-.6,.3),handL=(.27,1.30,-.30),elbL=(-.3,-1,-.2),footR=(.44,.08,-.36),kneeR=(.6,.2,-1),toeR=(.5,-.1,-1),footL=(-.22,.08,.40),kneeL=(-.8,.1,-.6),toeL=(-.8,-.2,-.5),
 grip=(.35,1.37,-.27),sword=(-.42,.88,-.18),flat=(1,.4,0),hair=[(.02,1.36,.36),(-.12,1.14,.46),(-.24,.94,.46),(-.40,.86,.44)],clothR=[(.30,.58,.30),(.20,.38,.42)],clothL=[(-.06,.60,.32),(-.26,.44,.42)])
K['dodgeR']=mod('idle',hip=(.10,.72,0),hipR=(-24,-6,-12),chest=(.12,.33,-.04),chestR=(-10,-10,-24),headR=(6,0,-6),handR=(.44,.80,-.16),elbR=(1,.2,.5),handL=(-.24,1.10,.02),elbL=(-1,.3,.3),
 footR=(.36,.08,-.10),kneeR=(.8,.2,-1),toeR=(1,-.1,-.4),footL=(-.36,.14,.18),kneeL=(-.2,-.1,-1),toeL=(.2,-.8,-.7),grip=(.43,.78,-.15),sword=(-.35,-.28,1),flat=(1,.2,0),
 hair=[(-.10,1.28,.22),(-.32,1.22,.28),(-.52,1.10,.30),(-.68,1.12,.28)],clothR=[(.02,.60,.26),(-.22,.52,.32)],clothL=[(-.20,.62,.22),(-.46,.56,.24)])
K['dodgeL']=mod('idle',hip=(-.02,.72,0),hipR=(26,-6,12),chest=(-.12,.33,-.04),chestR=(20,-10,24),headR=(10,0,6),handR=(.40,1.02,.08),elbR=(1,-.2,.4),handL=(-.34,.92,-.18),elbL=(-1,.2,.3),
 footR=(.40,.14,.20),kneeR=(.2,-.1,-1),toeR=(-.2,-.8,-.7),footL=(-.28,.08,-.10),kneeL=(-.8,.2,-1),toeL=(-1,-.1,-.4),grip=(.41,1.0,.09),sword=(.86,-.32,.42),flat=(.4,1,0),
 hair=[(.06,1.30,.24),(.26,1.24,.30),(.46,1.10,.32),(.62,1.14,.30)],clothR=[(.24,.62,.24),(.48,.54,.28)],clothL=[(.0,.60,.26),(.22,.50,.32)])
K['hit']=mod('idle',hip=(.04,.88,.10),hipR=(-8,14,6),chest=(-.10,.33,.16),chestR=(8,32,-12),headR=(-10,34,10),handR=(.52,1.16,-.06),elbR=(.8,-.4,.6),handL=(-.44,1.24,-.10),elbL=(-1,-.4,.5),
 footR=(.24,.08,.34),kneeR=(.3,0,-1),footL=(-.18,.10,-.30),grip=(.53,1.14,-.07),sword=(.84,.10,.4),hair=[(-.14,1.46,.10),(-.20,1.50,-.10),(-.30,1.36,-.16),(-.40,1.22,-.10)],clothR=[(.24,.60,.02),(.28,.44,-.12)],clothL=[(-.10,.60,.0),(-.18,.42,-.12)])
K['land']=mod('strike',hip=(.10,.60,-.16),hipR=(-26,-20,8),chest=(.10,.30,-.16),chestR=(-30,-34,-10),headR=(-10,-6,0),waist=(0,.02,.04),handR=(.50,.86,-.46),elbR=(.8,-.2,.6),handL=(.36,.84,-.50),elbL=(-.6,-.5,.2),
 footR=(.42,.08,-.56),kneeR=(.6,.4,-1),footL=(-.30,.12,.50),kneeL=(-.5,-.4,-1),toeL=(-.2,-.8,-.7),grip=(.46,.85,-.50),sword=(.74,-.44,-.34),flat=(.3,1,0),
 hair=[(.0,1.36,.14),(-.08,1.50,.26),(-.22,1.56,.34),(-.34,1.44,.36)],clothR=[(.12,.66,.26),(-.04,.74,.42)],clothL=[(-.10,.64,.22),(-.30,.70,.34)])
K['coil']=mod('idle',hip=(.08,.78,.04),hipR=(-10,-12,10),chest=(-.04,.33,-.08),chestR=(20,-16,-10),handR=(.30,.94,-.08),handL=(.05,.96,-.16),grip=(.26,.94,-.10),sword=(.70,-.40,.35))
def lerp(a,b,u):
    if isinstance(a,(int,float)):return a+(b-a)*u
    return type(a)(lerp(x,y,u) for x,y in zip(a,b))
SOFT={'hair','clothL','clothR'}
def mix(a,b,u,lag=.45):   # u>1で行き過ぎ(反動)
    a,b=K.get(a,a) if isinstance(a,str) else a,K.get(b,b) if isinstance(b,str) else b;o={}
    for k in b:
        x=a.get(k,b[k]);o[k]=lerp(x,b[k],max(0,u-lag) if k in SOFT and u<1 else u)
    return o
def arc(p,dirs,u):       # 剣の向きを通り道に沿わせる
    n=len(dirs)-1;i=min(n-1,int(u*n));q=dict(p);q['sword']=lerp(dirs[i],dirs[i+1],u*n-i);return q
def sway(q,ph,a=1):
    q=copy.deepcopy(q)
    for k,am in(('hair',.030),('clothL',.024),('clothR',.024)):
        n=len(q[k]);q[k]=[(p[0]+a*am*(i+1)/n*1.4*np.sin(ph-i*.9+(k!='hair')),p[1]+a*am*.5*(i+1)/n*np.cos(ph-i*.9),p[2]) for i,p in enumerate(q[k])]
    return q
TAU=2*np.pi;S={}
def seq(n,fr):S[n]=fr
fr=[]
for i in range(12):
    p=TAU*i/12;q=sway(K['idle'],p);b=np.sin(p);up=lambda v,k:(v[0],v[1]+k*b,v[2])
    q['hip']=up(q['hip'],.005);q['chest']=up(q['chest'],.008);q['chestR']=(q['chestR'][0],q['chestR'][1]+1.8*b,q['chestR'][2]);q['handL']=up(q['handL'],.012);q['handR']=up(q['handR'],.007);q['grip']=up(q['grip'],.007);fr.append((q,p,None))
seq('idle',fr)
for n in('parry','parryB'):   # 1コマ目が当たった瞬間
    seq(n,[(mix('idle',n,u,0),j*.8,None) for j,u in enumerate((1.16,1.12,.92,1.0,1.0))]+[(mix(n,'idle',u),3+j*.6,None) for j,u in enumerate((.3,.65,.9))])
seq('charge',[(mix('idle','charge',u),j*.6,None) for j,u in enumerate((.35,.75,1.08))]+[(sway(K['charge'],TAU*j/4,1.3),TAU*j/4,None) for j in range(4)])
UP=[(.10,-.27,1),(.62,-.52,.62),(1,-.10,.15),(.86,.46,-.05),(.30,.86,.05),(.02,1,.22)]
def tr(a,b,D,u0,u1):return [(lambda q:(q['grip'],q['sword']))(arc(mix(a,b,u,0),D,min(1,u))) for u in np.linspace(max(0,u0),u1,14)]
def sl(a,b,D,us):
    o=[];pv=0
    for j,u in enumerate(us):q=arc(mix(a,b,u,.3),D,min(1,u));o.append((q,j*.9,tr(a,b,D,pv-.12,u)));pv=u
    return o
E1=arc(mix('charge','strike',1.06,0),UP,1.);E1b=dict(K['strike'])
seq('strike',sl('charge','strike',UP,(.38,.80,1.0))+[(E1,3,tr('charge','strike',UP,.72,1.)),(mix(E1,E1b,.6),4,None),(sway(E1b,1),5,None),(sway(E1b,2.4),6,None)]+[(mix('strike','idle',u),6+j*.6,None) for j,u in enumerate((.3,.65,.9))])
seq('leap',[(mix('idle','coil',.9),0,None),(mix('coil','finisher',.62),1,None),(mix('coil','finisher',1.06),2,None),(sway(K['finisher'],1),3,None)])
DN=[(.74,.42,.42),(.55,.80,-.10),(.72,.55,-.55),(.80,.05,-.60),(.74,-.44,-.34)]
seq('land',sl('finisher','land',DN,(.35,.75,1.0))+[(mix('finisher','land',1.05,0),3,tr('finisher','land',DN,.6,1.)),(sway(K['land'],1),4,None),(sway(K['land'],2.6),5,None)]+[(mix('land','idle',u),6+j*.6,None) for j,u in enumerate((.3,.65,.9))])
for n in('dodgeR','dodgeL'):seq(n,[(mix('idle',n,u,.2),j*.7,None) for j,u in enumerate((.8,1.08,1.0))]+[(mix(n,'idle',u),3+j*.6,None) for j,u in enumerate((.4,.8))])
seq('hit',[(mix('idle','hit',u,.3),j,None) for j,u in enumerate((1.1,1.0,.95))]+[(mix('hit','idle',u),3+j*.6,None) for j,u in enumerate((.4,.8))])
FR=[(n,i,*f) for n,s in S.items() for i,f in enumerate(s)]
if __name__=='__main__':print({n:len(s) for n,s in S.items()},len(FR))
