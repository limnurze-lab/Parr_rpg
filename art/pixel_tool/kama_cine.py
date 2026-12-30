"""大鎌の子の決め技: うつむいて歩み寄る → 相手の首へ刃を回して掛け、頬へ手を伸ばして微笑む → 引いて刈る → 構えへ戻る
MOTION=anim7 WHOLE=全身のVRM PAINT=0 python3 kama_cine.py three.min.js 出力先 [cine_番号 ...]   出力は atlas_x.png と cine.json"""
import os,sys;os.environ['MORPH']='Fcl_EYE_Highlight_Hide,Fcl_EYE_Close,Fcl_EYE_Joy,Fcl_MTH_Fun,Fcl_MTH_U,Fcl_BRW_Sorrow'
ARG=sys.argv[1:];sys.argv=sys.argv[:1]
import kama as k,anim7 as A
from kama import np,M,v,Pool,json,Image
from vita import V,unit,rot,slerp
from mocap import euler
from scipy.spatial.transform import Rotation as Ro
from cinecam import Cam,IO,ss
I0=dict(k.low(next(f for f in A.FR if f[0]=='idle'))[2]);OFF=-9
eu=lambda y,p,r:tuple(euler(Ro.from_euler('yxz',[y,p,r],degrees=True).as_matrix()))
VEC=('hip','chest','handR','handL','grip','footR','footL','elbR','elbL','kneeR','kneeL','toeR','toeL','sword','flat');DIR=VEC[7:]
def blend(a,b,w):
    if w<=0:return a
    if w>=1:return b
    q=dict(a)
    for c in('hipR','chestR','headR'):q[c]=tuple(euler(slerp(rot(*a[c]),rot(*b[c]),w)))
    for c in VEC:x=V(*a[c])*(1-w)+V(*b[c])*w;q[c]=tuple(unit(x) if c in DIR else x)
    for c in('slide','eye','close','smile','lip'):q[c]=a.get(c,0)*(1-w)+b.get(c,0)*w
    q['two']=(a if w<.5 else b).get('two',False);return q
def P_(hip,lean,yaw,roll,head,g,d,fl,hand,fR,fL,**x):
    """hip=腰 lean/yaw/roll=上体の倒し・ひねり・傾き head=(左右,上下,傾げ) g=握り d=柄の先 fl=刃の反対側 hand=左手 fR/fL=足"""
    q=dict(I0);c=Ro.from_euler('yxz',[yaw,-lean,roll],degrees=True);q.update(hip=hip,hipR=eu(yaw*.5,-lean*.3,0),chestR=tuple(euler(c.as_matrix())),headR=eu(*head),chest=tuple(Ro.from_euler('yxz',[yaw*.7,-lean*.7,roll*.6],degrees=True).as_matrix()@V(0,np.linalg.norm(V(*I0['chest'])),0)))
    q.update(handR=g,grip=g,sword=tuple(unit(V(*d))),flat=tuple(unit(V(*fl))),handL=hand,footR=(fR[0],I0['footR'][1]+fR[1],fR[2]),footL=(fL[0],I0['footL'][1]+fL[1],fL[2]),kneeR=(.1,.1,-1),kneeL=(-.1,.1,-1),toeR=(.12,-.1,-1),toeL=(-.12,-.1,-1),elbR=tuple(unit(V(.8,-.6,.3))),elbL=tuple(unit(V(-.6,-.8,.1))),slide=0,two=False,eye=0,close=0,smile=0,lip=0);q.update(x);return q
H=I0['hip'][1]
# 歩み寄る: 鎌を右肩へ担ぎ、うつむく
W0=P_((.0,H-.02,-.10),4,-6,0,(0,-20,-4),(.24,1.06,-.22),(.25,.80,.55),(.55,.35,-.75),(-.24,.86,-.14),(.11,0,.16),(-.10,0,-.34),slide=.12,close=1.,smile=.2)
W1=P_((.02,H-.01,-.42),6,4,0,(2,-18,-4),(.25,1.06,-.52),(.25,.80,.55),(.55,.35,-.75),(-.24,.86,-.46),(.10,0,-.74),(-.11,.04,-.26),slide=.12,close=1.,smile=.2)
# 刃を相手の首の後ろへ回し込む
HK=P_((.02,H-.04,-.60),12,10,-3,(4,-8,-8),(.50,1.50,-.95),(.02,-.62,-.78),(1,0,0),(-.26,1.10,-1.02),(.12,0,-.74),(-.12,0,-.62),slide=.30,close=1.,smile=.45)
# 顔を寄せ、頬へ手を伸ばして微笑む
SM=P_((.00,H-.06,-.70),17,8,-4,(5,2,-15),(.44,1.62,-1.00),(.0,-.62,-.78),(1,.10,0),(-.27,1.10,-1.28),(.12,0,-.74),(-.12,0,-.66),slide=.36,close=.35,smile=.8,eye=2)
# 引き刈る: 体ごと右へ回り、刃が手前を横切る
RP=P_((.05,H-.12,-.46),6,-30,5,(-6,-12,8),(.44,1.20,-.30),(.34,.90,-.10),(.9,-.4,.1),(-.44,.92,-.40),(.22,0,.06),(-.16,0,-.78),slide=.08,close=1.,smile=.2)
RE=P_((.06,H-.10,-.44),5,-36,5,(-8,-16,9),(.46,1.18,-.26),(.20,.97,-.06),(.95,-.28,.1),(-.46,.88,-.36),(.22,0,.06),(-.16,0,-.78),slide=.08,close=1.,smile=.2)
HT=1.30
KEY=[(0,W0),(.40,W1),(.72,HK),(1.0,SM),(HT-.05,SM),(HT+.06,RP),(HT+.24,RE),(HT+.62,I0)]
def body(t):
    for (a,p),(b,q) in zip(KEY[:-1],KEY[1:]):
        if t<=b:
            w=ss(a,b,t) if a not in(HT-.05,) else ((t-a)/(b-a))**1.6;o=blend(p,q,w)
            if b==.40:o['footR']=tuple(V(*o['footR'])+V(0,.07*np.sin(np.pi*w),0))
            if b==.72:o['footL']=tuple(V(*o['footL'])+V(0,.05*np.sin(np.pi*w),0));o['sword']=tuple(unit(V(*o['sword'])+V(.6,0,0)*np.sin(np.pi*w)))     # 刃は外から回し込む
            o['lip']=.55*max(0,np.sin((t-1.02)*30)) if 1.02<t<1.23 else 0;return o,OFF
    return I0,OFF
EYES=[i for i,x in enumerate(v.ND) if x.get('name','').endswith('FaceEye')];bd0=M.body
def face(P):
    q=P['q'];v.EX.clear();c=q.get('close',0);v.EX.update({'Fcl_EYE_Highlight_Hide':1.,'Fcl_EYE_Close':c,'Fcl_MTH_Fun':q.get('smile',0),'Fcl_MTH_U':q.get('lip',0),'Fcl_BRW_Sorrow':.35 if 'smile' in q else 0});e=q.get('eye',0)
    if e:
        R=dict(k.CUR[0][0])
        for i in EYES:R[i]=R[i]@Ro.from_euler('x',-e,degrees=True).as_matrix()
        k.CUR[0]=(R,k.CUR[0][1])
    return bd0(P)
M.body=face
# 正面の遠くから一緒に下がる → 刃越しの顔へゆっくり寄る → 刈られて弾かれる → 後ろへ
CK=[[.00,-.55,1.05,-2.60, .02,1.10, .60, 40,-.05],
 [.40,-.40,1.20,-2.55, .02,1.16, .40, 40,-.03],
 [.72,-.16,1.46,-2.10, .00,1.40, .15, 36, .03],
 [1.25,-.05,1.55,-1.62, .02,1.51, .10, 24, .08],
 [1.36,-.35,.95,-2.60, .10,1.38, .40, 48, .20],
 [1.50,-.45,.85,-2.65, .10,1.40, .40, 48, .14],
 [1.68,-3.0,1.50,.20, .10,1.05, .20, 52, .02],
 [1.80,-1.6,1.80,3.30, .12,1.15,-.10, 52, .01],
 [1.92,1.05,2.05,4.70, .15,1.25,-.60, 50, 0]]
CAM=Cam(CK,[(0,.72,0,.72,lambda u:u,0),(.72,HT,.72,1.25,lambda u:1-(1-u)**1.5,0),(HT,HT+.10,1.25,1.36,lambda u:1-(1-u)**3,0),(HT+.10,HT+.28,1.36,1.50,lambda u:u,0),(HT+.28,HT+.62,1.50,1.92,IO(2.4),8)],
 lambda t:.70*ss(.30,.72,t)*(1-ss(HT,HT+.04,t))+.45*ss(HT+.03,HT+.08,t)*(1-ss(HT+.25,HT+.5,t)))
CINE=[]
def play(ts,sq=None):
    for a,b in zip(ts[:-1],ts[1:]):q,ph=body((a+b)/2);CINE.append((q,ph,None,CAM.shot(a,b),round(float(b-a) if sq is None else sq,4)))
play(np.linspace(0,.40,8));play(np.linspace(.40,.72,8));play(np.linspace(.72,HT-.05,9));play([HT-.05,HT-.015,HT+.015])
SHORT=JOIN=HIT_=len(CINE);play([HT+.015,HT+.04,HT+.07,HT+.11,HT+.16,HT+.22,HT+.28]+list(HT+.28+.34*np.arange(1,10)/9))
LT='L=normalize(vec3(-.55,.72,.62))';assert LT in M.JS
M.JS=M.JS.replace(LT,'L=normalize(mix(vec3(-.55,.72,.62),vec3(-.70,.62,-.55),smoothstep(2.4,-.2,cameraPosition.z)))')
if __name__=='__main__':
    sys.argv[1:]=ARG;T3,D,*N=ARG;os.makedirs(D,exist_ok=True);FR=[f'cine_{i:02d}' for i in range(len(CINE))]
    J=[([(W0,2.5/12)]*6,[(FR[i],*CINE[i][:3],CINE[i][4],not N or FR[i] in N) for i in range(len(FR))],D)]
    if N:FR=[f for f in FR if f in N]
    for i,a in v.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    json.dump([[n,[['x',1080,1688]],CINE[int(n[5:])][3]] for n in FR],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS)
    with Pool(4) as P:P.map(k.sim,J,chunksize=1);k.subprocess.run(['node',D+'/r.js',T3,D],check=True);M.atlas(P.map(k.ps,[(f'{D}/{n}','x') for n in FR]),f'{D}/atlas_x.png')
    json.dump({'cam':[c[3] for c in CINE],'dur':[c[4] for c in CINE],'hit':HIT_,'short':SHORT,'join':JOIN,'step':-9,'x':None,'solo':1,**CAM.out()},open(D+'/cine.json','w'));print(len(FR),'コマ',len(CINE),HIT_,round(sum(c[4] for c in CINE),2),'秒')
