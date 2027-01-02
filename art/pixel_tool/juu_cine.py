"""銃の子の決め技: 腰だめのまま大きく踏み込み、ひざまずいた敵の顎へ銃口を下から突きつけて撃つ → 腰だめに戻る(次の反撃へ続く)
python3 juu_cine.py three.min.js 出力先 [cine_番号 ...]   出力は atlas_x.png と cine.json"""
import os;os.environ['MORPH']='Fcl_EYE_Highlight_Hide,Fcl_BRW_Angry,Fcl_EYE_Angry,Fcl_MTH_Fun,Fcl_EYE_Sorrow'
from juu_play import *
GRIP,EYE=V(.25,1.0,-1.24),V(.205,1.93,-2.75)     # 銃の握りと、銃口を向ける先=寄った時のカメラ(体の座標。画面では z+1)
def stab(u,rec=0.,up=0.):
    """u=0 腰だめ → 1 踏み込みきって顎の下。up=突き上げの足し rec=反動"""
    a=hipfire(0,-.25);w=ss(0,1,u);q=K.pose('2H_Ranged_Aiming',.02,yaw=0.);h=q['hip']
    q['hip']=(h[0]+.03,.60+.03*up-.02*rec,-.86-.05*up+.13*rec);q=lean(q,26-6*up-20*rec,3,-34-6*rec);q['headR']=tuple(euler(Ro.from_euler('yxz',[4,-12+19*up+3*rec,15*up],degrees=True).as_matrix()))     # 顎は引いたまま首だけ傾げる。目は look が上へ向ける
    q['footL']=(-.17,a['footL'][1],-1.24);q['footR']=(.20,a['footR'][1]+.05,-.16+.04*rec);q['toeR']=tuple(unit(V(.25,-.75,-.6)));q['kneeL']=tuple(unit(V(-.2,.2,-1)));q['kneeR']=tuple(unit(V(.25,-.35,-.9)))
    g=GRIP+V(0,.04*up+.02*rec,.10*rec);d=unit(EYE-g+V(0,.45*rec,0));q=gun(q,d,unit(V(0,1,.5)),g=g);q['handL']=tuple(g+d*.42+V(0,-.03,0));q['two']=True;q['elbR']=tuple(unit(V(.75,.1,.8)));q['elbL']=tuple(unit(V(-.7,-.7,.1)))
    o=blend(a,q,w);l=np.sin(np.pi*np.clip((u-.05)/.75,0,1));o['footL']=tuple(V(*o['footL'])+V(0,.16*l,0));return o
EYES=[i for i,x in enumerate(v.ND) if x.get('name','').endswith('FaceEye')];bd0=M.body
def look(P):     # 表情: 瞳の光を消し、目だけで上を見る
    e=P['q'].get('eye');v.EX.clear()
    if e:
        v.EX.update(FACE);R=dict(k.CUR[0][0]);X_=Ro.from_euler('x',-e,degrees=True).as_matrix()
        for i in EYES:R[i]=R[i]@X_
        k.CUR[0]=(R,k.CUR[0][1])
    return bd0(P)
FACE={'Fcl_EYE_Highlight_Hide':1.,'Fcl_BRW_Angry':.35,'Fcl_EYE_Angry':.25,'Fcl_MTH_Fun':.35};M.body=look
ex0=M.extras
def ex(P,ph):     # 銃口が正面を向くので、口の縁と黒い穴を足す
    c=P['q'].get('bore',0);juu.CROSS[0]=1-.55*c;o=ex0(P,ph);d=P['d'];u=P['flat'];u=unit(u-d*(u@d));s=np.cross(d,u);g=P['grip']+u*.03
    if c:     # 丸い銃身と、奥まで黒い穴
        K_=22;pr=[(.10,.0235,1),(.93,.0235,1),(.945,.029,.75),(1.045,.031,1.05),(1.06,.029,1.1),(1.06,.021,.9),(1.055,.0195,0),(1.0,.018,0),(1.0,.0005,0)];an=np.arange(K_)/K_*2*np.pi
        v_=[g+d*x+(s*np.cos(z)+u*np.sin(z))*r for x,r,_ in pr for z in an];cl=[juu.SIL*b if b else V(.012,.01,.02) for *_,b in pr for z in an];f=[t for i in range(len(pr)-1) for j in range(K_) for p,q_ in[(i*K_+j,i*K_+(j+1)%K_)] for t in([p,q_,p+K_],[q_,q_+K_,p+K_])]
        n=6*2*K_-2*K_;o+=[(*M.smooth(v_,f[:n],cl),3),(*M.smooth([g+d*1.05]+[g+d*1.05+(s*np.cos(z)+u*np.sin(z))*.0212 for z in an],[[0,1+j,1+(j+1)%K_] for j in range(K_)],[V(.012,.01,.02)]*(K_+1)),2)]
    return o
M.extras=ex
# カメラ: 時間, 位置, 見る所, 画角, 傾き。横の低い所 → 敵の目線(上から見下ろす) → 寄る → 発砲で弾かれる → 後ろへ戻る
CK=np.array([
 [.00, 3.60,.62, .10,  .10,.78, .52, 46, .05],
 [.26, 3.30,.70,-.60,  .10,.80, .28, 46, .03],
 [.46, 1.60,1.65,-2.05, .06,1.02,-.20, 46,-.02],
 [.62, .32,2.05,-1.92, .08,1.05,-.08, 34, .06],
 [.98, .24,1.95,-1.75, .08,1.09,-.05, 26, .10],
 [1.04,.28,2.05,-1.95, .08,1.03,-.10, 42, .15],
 [1.24,.50,2.05,-2.00, .07,1.04,-.14, 43, .11],
 [1.42,2.60,1.50,-.20, .08,1.00, .10, 54,-.02],
 [1.60,2.10,1.70,2.90, .12,1.12, .00, 52,-.01],
 [1.80,1.05,2.05,4.70, .15,1.25,-.60, 50, 0]])
CP=PC(CK[:,0],CK[:,1:])
# カメラの緩急: (始め, 終わり, 道のりの始め, 終わり, 加速の形, 振る間に足す画角)。CK の時間を「道のり」として読み替える
IO=lambda n:lambda u:.5*(2*u)**n if u<.5 else 1-.5*(2-2*u)**n
WARP=[(0,.26,0,.18,lambda u:u**2.2,0),(.26,.50,.18,.62,IO(2.6),9),(.50,.68,.62,.68,lambda u:u,0),(.68,1.0,.68,.98,lambda u:u**3,0),(1.0,1.07,.98,1.04,lambda u:1-(1-u)**3,0),(1.07,1.20,1.04,1.18,lambda u:u,0),(1.20,1.52,1.18,1.80,IO(2.6),10)]
def warp(t):
    for a,b,p,q,e,f in WARP:
        if t<=b:u=(t-a)/(b-a);w=float(e(u));return p+(q-p)*w,f*np.sin(np.pi*w)
    return 1.8,0
def shot_(t):
    x,f=warp(t);c=np.array(CP(x));c[6]+=f
    return dict(p=[round(float(x),4) for x in c[:3]],l=[round(float(x),4) for x in c[3:6]],f=round(float(c[6]),3),r=round(float(c[7]),4))
def dark(t):return round(float(.80*ss(.38,.60,t)*(1-ss(1.0,1.03,t))+.45*ss(1.03,1.08,t)*(1-ss(1.18,1.40,t))),3)     # 寄っている間は背景を落とす
def blur(a,b):     # カメラが振られた量(画面に対する割合)。速い所だけ残像にする
    A,B=shot_(a),shot_(b);d=[np.array(x['l'])-x['p'] for x in(A,B)];y=[np.arctan2(e[0],-e[2]) for e in d];e=[np.arctan2(e[1],np.hypot(e[0],e[2])) for e in d];h=np.radians(B['f']);x=(y[1]-y[0]+np.pi)%(2*np.pi)-np.pi;z=np.array([x/(h*.5),(e[1]-e[0])/h])*.45;n=np.linalg.norm(z);return [round(float(c),4) for c in z*min(1,.13/n)] if n>.03 else [0,0]
DK=[];BL=[]
def body(t):
    if t<.26:return hipfire(0,-.25-.10*ss(0,.26,t)),OFF
    if t<.50:return dict(stab((t-.26)/.24),bore=max(.02,float(ss(.28,.46,t))),eye=.1),OFF
    if t<1.0:return dict(stab(1,up=ss(.54,.72,t)),bore=1,eye=.1+6*ss(.62,.74,t)),OFF
    a=t-1.0;r=np.exp(-a*5)*min(1,(a+.02)/.04);return blend(dict(stab(1,rec=r,up=1),big=.36,bore=max(.02,1-float(ss(.19,.42,a))),eye=6),hipfire(0),ss(.19,.46,a)),FIRE+a
CINE=[]
def play(ts,sq=None):
    ts=np.array(ts)
    for a,b in zip(ts[:-1],ts[1:]):
        DK.append(dark((a+b)/2));BL.append(blur(a,b));q,ph=body(a if abs(a-1)<1e-6 else (a+b)/2);CINE.append((q,ph,None,shot_((a+b)/2),round(float(b-a) if sq is None else sq,4)))
play(np.linspace(0,.26,6));play(np.linspace(.26,.50,7));play(np.linspace(.50,1.0,9))
SHORT=len(CINE);play([.30,.355,.40,.45,.56,.90,1.0],.042);JOIN=len(CINE);play([1.0,1.03,1.065,1.11,1.16,1.20,1.24,1.28,1.315,1.35,1.385,1.42,1.46,1.52]);HIT_=JOIN
LT='L=normalize(vec3(-.55,.72,.62))';assert LT in M.JS
M.JS=M.JS.replace(LT,'L=normalize(mix(vec3(-.55,.72,.62),vec3(.75,.55,-.62),smoothstep(2.4,-.2,cameraPosition.z)))')     # 前から写す間は、顔に光が当たる向きへ
if __name__=='__main__':
    T3,D,*N=ARG;os.makedirs(D,exist_ok=True);FR=[f'cine_{i:02d}' for i in range(len(CINE))];pre=[(S['charge'][7][0],2.5/12)]*6
    r=lambda a,b:[(FR[i],*CINE[i][:3],CINE[i][4],not N or FR[i] in N) for i in range(a,b)];J=[(pre,r(0,SHORT)+r(JOIN,len(FR)),D),(pre,r(SHORT,JOIN),D)]
    if N:FR=[f for f in FR if f in N]
    for i,a in v.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    json.dump([[n,[['x',1080,1688]],CINE[int(n[5:])][3]] for n in FR],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS)
    with Pool(4) as P:P.map(k.sim,J,chunksize=1);k.subprocess.run(['node',D+'/r.js',T3,D],check=True);M.atlas(P.map(k.ps,[(f'{D}/{n}','x') for n in FR]),f'{D}/atlas_x.png')
    json.dump({'cam':[c[3] for c in CINE],'dur':[c[4] for c in CINE],'hit':HIT_,'short':SHORT,'join':JOIN,'step':-9,'x':None,'solo':1,'dark':DK,'blur':[b if any(BL[max(0,i-1)]) or any(BL[min(len(BL)-1,i+1)]) else [0,0] for i,b in enumerate(BL)]},open(D+'/cine.json','w'));print(len(FR),'コマ',SHORT,JOIN)
