"""刀の子の決め技: 正面から目元へ寄る。刀を目の高さへ掲げて鯉口を切り、刃に光が走る → 目を閉じた瞬間に消える → 白い一閃 → 敵の向こう側で、目を閉じたまま静かに納める → 鍔が鳴った瞬間、背後の敵ごと空間が割れる → 背面へ戻る
MOTION=anim8 WHOLE=全身のVRM PAINT=0 python3 katana_cine.py three.min.js 出力先 [cine_番号 ...]"""
import os,sys;os.environ['MORPH']='Fcl_EYE_Close,Fcl_BRW_Angry,Fcl_MTH_Close'
ARG=sys.argv[1:];sys.argv=sys.argv[:1]
import katana as K,anim8 as A
from katana import k,np,M
from cinepose import *
from cinecam import Cam,IO,ss
v,json,Image,Pool=k.v,k.json,k.Image,k.Pool
OFF=.6;F0=dict(out=0,close=0,ang=0,mode='sheath')
I0=dict(A.FR[0][2],**F0,);I0['mode']='held'
H=I0['hip'][1];ps0=M.pose;hd=lambda q:np.array(ps0(q)['T']['J_Bip_C_Head'][2])
def hold(m,d,out,**x):     # m=鞘の口 d=切っ先の向き。右手が柄を引いた分だけ刃がのぞく
    d=unit(V(*d));g=V(*m)-d*(.10+out);w=.10+out+.07;return dict(grip=tuple(g),handR=tuple(g),sword=tuple(d),handL=tuple(g+d*w),two=w,out=out,mode='sheath',flat=(0,-1,0),**x)
EL=dict(elbR=tuple(unit(V(.9,-.55,.15))),elbL=tuple(unit(V(-.9,-.55,.15))))
base=lambda y,lean,head,**x:make(I0,(.0,H+y,0),lean,0,0,head,(.10,0,.06),(-.12,0,-.12),**x)
q0=base(.0,4,(0,-2,0),**hold((0,1.3,-.3),(-1,.1,0),0),**EL);EY=hd(q0)[1]+.035     # 目の高さ
def aim(q,m):     # 手のひらの実際の位置から逆算して、鞘の口が m(実際の高さ)に来るようにする
    d=unit(V(*q['sword']));T=V(*m)-d*(.10+q['out'])
    for _ in range(4):
        e=T-ps0(q)['grip'];q=dict(q,**{c:tuple(V(*q[c])+e) for c in('grip','handR','handL')})
    return q
m0=(-.048,EY-.100,-.30);dr=(-1,.13,-.02)
W0=base(-.10,12,(6,-14,-4),**hold((-.10,EY-.52,-.20),(-.85,-.45,.25),.0),**EL,close=.25,ang=.4)
R0=aim(base(-.02,4,(0,-3,0),**hold(m0,dr,.004),**EL,close=.0,ang=.6),m0)
R1=aim(base(-.025,5,(0,-4,-2),**hold(m0,dr,.085),**EL,close=.0,ang=.6),m0)
R2=aim(base(-.03,6,(0,-7,-2),**hold(m0,dr,.088),**EL,close=1.,ang=.2),m0)
VA,LN,SL,HT=.76,.81,.87,1.62     # 消える, 一閃, 向こう側, 鍔が鳴る
Z=-4.25
def fin(t):     # 向こう側: 抜き終えて滑り込み、静かに納める。最後の5cmで一度止まる
    u=t-SL;z=Z+.75*max(0,1-u/.26)**2.2
    if u<.20:q=dict(A.MD.at(.16+.26*u/.20),mode='cut',out=0,two=False)
    else:
        x=np.interp(u,[.20,.30,.38,.58,.70,HT-SL-.004,HT-SL],[.0,.16,.28,.56,.64,.67,.70]);o=float(np.interp(x,[.16,.28,.56,.66,.70],[.60,.42,.10,.05,0.]));q=A.tag(A.MB.at(x),'cut' if x<.13 else 'sheath',o)
        if q['mode']=='sheath':w=q['two']+.08;q['two']=w;q['handL']=tuple(V(*q['grip'])+unit(V(*q['sword']))*w)
    if u>=.20:q['elbR']=tuple(unit(V(1,-.35,.45)))
    s=float(ss(.0,.30,u));e=float(ss(HT+.02,HT+.14,t));q=dict(q,close=1-.72*e,ang=.35,headR=eu(-4-10*s*(1-e),-10-6*s*(1-e)+2*e,-3*s));return at(q,.06,z)
KEY=[(0,W0),(.22,R0),(.34,R0),(.60,R1),(.70,R2),(VA,R2)]
def body(t):
    if t<VA:
        for (a,p),(b,q) in zip(KEY[:-1],KEY[1:]):
            if t<=b:u=(t-a)/(b-a);return blend(p,q,1-(1-u)**3 if a==0 else u*u*(3-2*u)),OFF
    if t<SL:return at(R2,0,40),OFF
    if t<BK:return fin(t),OFF
    return I0,OFF
BK=2.06
def face(P):
    q=P['q'];v.EX.clear();v.EX.update({'Fcl_EYE_Close':q.get('close',0),'Fcl_BRW_Angry':q.get('ang',0),'Fcl_MTH_Close':.0});return bd0(P)
bd0=M.body;M.body=face
CK=[[.00,.42,1.36,-.95,.00,EY-.18,1, 44,.06],
 [.22,.16,EY+.00,-.62,.00,EY-.070,1, 26,.02],
 [.76,.03,EY+.01,-.50,.00,EY-.040,1, 15.5,0],
 [.861,.03,EY+.01,-.50,.00,EY-.040,1, 15.5,0],
 [.87,-.62,1.50,-5.75,.15,1.14,-3.1, 44,-.05],
 [1.10,-.50,1.46,-5.62,.14,1.27,-3.1, 35,-.03],
 [1.62,-.42,1.44,-5.35,.13,1.34,-3.1, 31,0],
 [2.055,-.40,1.44,-5.40,.13,1.33,-3.1, 32,0],
 [2.06,1.05,1.85,3.7,.15,1.25,-.6, 46,.03],
 [2.30,1.05,2.05,4.70,.15,1.25,-.60,50,0]]
CAM=Cam(CK,[(0,2.30,0,2.30,lambda u:u,0)],lambda t:.45+.30*ss(0,.25,t)-.35*(t>=SL)-.40*ss(BK,BK+.08,t))
CINE=[];GL=[];EN=[];LNF=[]
def play(ts):
    for a,b in zip(ts[:-1],ts[1:]):
        t=(a+b)/2;q,ph=body(t);c=CAM.shot(a+1e-5,b-1e-5);q=dict(q,eye=tuple(c['p']));CINE.append((q,ph,None,c,round(float(b-a),4)))
        g=1.35*np.exp(-((t-.30)/.045)**2)+.42*float(ss(.34,.46,t)*(1-ss(.60,.68,t)))+(.9*np.exp(-((t-HT)/.03)**2) if t>1.2 else 0);GL.append(round(float(g),3));EN.append(int(t>=SL));LNF.append(int(LN<=t<SL))
play(np.linspace(0,.22,8));play(np.linspace(.22,.60,11));play(np.linspace(.60,VA,6));J0=len(CINE);play([VA,(VA+LN)/2,LN]);play([LN,LN+.03,SL])
S0=len(CINE);play(np.linspace(SL,SL+.20,8));play(np.linspace(SL+.20,SL+.58,11));play([SL+.58,HT-.09,HT-.02,HT]);HIT=len(CINE);play([HT,HT+.12]);play(np.linspace(HT+.12,BK,7));B0=len(CINE);play(np.linspace(BK,2.30,7))
CAM.BL[J0:J0+2]=[[0,0,.10],[-.05,0,.22]];CAM.BL[S0:S0+4]=[[.12,.0],[.10,0],[.06,0],[.03,0]];CAM.BL[B0:B0+3]=[[0,0,.26],[0,0,.14],[0,0,.05]]
# 残像: 踏み込んで、カメラの脇を抜けていく
G1=at(blend(R2,dict(W0,close=1.),.6),.10,-.42,-.03);G2=at(blend(R2,dict(W0,close=1.),1.),-.30,-.86,-.06)
XT=[(dict(q,eye=tuple(CINE[J0][3]['p'])),OFF,None,CINE[J0][3],.03) for q in(G1,G2)];NC=len(CINE);GH={J0:[[J0-1,.55],[NC,.60]],J0+1:[[J0-1,.25],[NC,.35],[NC+1,.65]]}
LT='L=normalize(vec3(-.55,.72,.62))';assert LT in M.JS
M.JS=M.JS.replace(LT,'L=normalize(cameraPosition.z<2.4?vec3(-.60,.66,-.60):vec3(-.55,.72,.62))')
def outj():
    B=CAM.out()
    for i in range(len(CINE)):
        P=M.pose(CINE[i][0]);CINE[i][3]['g']=[round(float(x),3) for x in P['grip']+P['d']*(.10+CINE[i][0].get('out',0)*(.5 if i>=HIT-3 else float(np.interp(i,[8,17],[.15,.85]))))+V(0,0,1)]
    return {'cam':[c[3] for c in CINE],'dur':[c[4] for c in CINE],'hit':HIT,'short':HIT,'join':HIT,'step':-9,'x':None,'solo':1,'n':NC+len(XT),'ghost':GH,'rift':1,'gl':GL,'en':EN,'ln':LNF,**B}
if __name__=='__main__':
    sys.argv[1:]=ARG;T3,D,*N=ARG;os.makedirs(D,exist_ok=True);ALL=CINE+XT;FR=[f'cine_{i:02d}' for i in range(len(ALL))];w=lambda i:not N or FR[i] in N
    J=[([(CINE[a][0],2.5/12)]*6,[(FR[i],*CINE[i][:3],CINE[i][4],w(i)) for i in range(a,b)],D) for a,b in((0,J0),(S0,B0),(B0,NC))]+[([(CINE[J0-1][0],2.5/12)]*6,[(FR[i],*ALL[i][:3],.03,w(i)) for i in(*range(J0,S0),NC,NC+1)],D)]
    J=[j for j in J if any(x[-1] for x in j[1])]
    if N:FR=[f for f in FR if f in N]
    for i,a in v.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    json.dump([[n,[['x',1080,1688]],ALL[int(n[5:])][3]] for n in FR],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS)
    with Pool(4) as P:P.map(k.sim,J,chunksize=1);k.subprocess.run(['node',D+'/r.js',T3,D],check=True);M.atlas(P.map(k.ps,[(f'{D}/{n}','x') for n in FR]),f'{D}/atlas_x.png')
    json.dump(outj(),open(D+'/cine.json','w'));print(len(FR),'コマ',len(CINE),'J0',J0,'S0',S0,'HIT',HIT,'B0',B0,round(sum(c[4] for c in CINE),2),'秒')
