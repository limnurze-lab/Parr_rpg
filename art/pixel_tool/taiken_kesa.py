"""大剣の子の決め技の動き: 投球のように体をひねり、右手一本で背後に円弧を描いて袈裟斬りにつなげる
溜めの終わり(既存)から始め、骨盤→胸→腕→剣の順に時間差で動かし、最後は待機へ戻る。足は接地点を固定し、手首と肘は無理が最小になる形を全コマ通しで選ぶ
座標は素材と同じcm: +z=敵の側、-x=本人の右"""
from taiken import *
import taiken as T
from scipy.interpolate import PchipInterpolator as PC
T_CUT,T_HIT,T_END=.92,1.045,2.20
LEAN=os.environ.get('LEAN','40');lb=lambda a,b:a if LEAN=='40' else b     # 振り抜きの深さ: 40=自然な踏み込み, 55=深い沈み込み
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
N_=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
A0=at('charge',.45);I_=at('idle',0.);B_=BODY.bind;TR=('pelvis','spine_01','spine_02','spine_03','neck_01','head')
Ry=lambda a:Ro.from_euler('y',a,degrees=True).as_matrix()
def tilt(z,x):   # 上向きの軸を、敵の側へz度・本人の左へx度倒す
    a=np.hypot(z,x);return Ro.from_rotvec(np.radians(np.array([z,0,-x]))).as_matrix() if a>1e-6 else np.eye(3)
def ty(R):       # 向きを(前傾, 左傾, 左向き)に分ける
    y=R[:,1];a=np.degrees(np.arccos(np.clip(y[1],-1,1)));h=np.hypot(y[0],y[2])+1e-9;z,x=a*y[2]/h,a*y[0]/h;f=tilt(z,x).T@R;return z,x,np.degrees(np.arctan2(f[0,2],f[2,2]))
rel=lambda W,b:N_((W[b][:3,:3]@B_[b][:3,:3].T).T).T
def keys(rows):r=np.array(rows,float);return PC(r[:,0],r[:,1:])
def ch(b,rows):  # 体の部位の向き。最初は溜め、最後は待機の実際の値
    a,z=ty(rel(A0,b)),ty(rel(I_,b));return keys([(0,*a),*rows,(T_END,*z)])
# 秒, 前傾, 左傾, 向き(左がプラス。胸が-90を超えると背中が敵に見える)
ORI=dict(pelvis=ch('pelvis',[(.26,2,-4,-60),(.48,-4,-3,-92),(.60,-7,-1,-86),(.72,-6,4,-56),(.81,2,9,-12),(.90,10,11,22),(T_HIT,18,8,42),(1.13,*lb((24,7,45),(31,8,46))),(1.19,*lb((28,6,47),(39,7,49))),(1.40,*lb((27,5,47),(38,6,49))),(1.66,14,2,36)]),
 spine_03=ch('spine_03',[(.26,12,-12,-80),(.46,-4,-10,-121),(.60,-15,-9,-138),(.71,-22,-4,-130),(.80,-25,8,-92),(.87,-14,17,-46),(.94,9,20,2),(T_HIT,31,18,33),(1.13,*lb((43,16,54),(53,18,55))),(1.19,*lb((47,13,62),(64,15,64))),(1.40,*lb((45,11,63),(62,13,65))),(1.68,28,4,52)]),
 head=ch('head',[(.26,2,-6,-46),(.50,-2,-6,-38),(.66,-5,-9,-34),(.77,-6,2,-27),(.86,-1,10,-12),(.95,12,12,5),(T_HIT,18,8,12),(1.13,*lb((27,8,20),(33,9,22))),(1.20,*lb((33,7,24),(44,8,26))),(1.40,*lb((30,6,20),(41,7,22))),(1.68,12,0,6)]))
PEL=keys([(0,*A0['pelvis'][:3,3]),(.24,-7,61,-16),(.48,-10,63,-24),(.60,-7,61,-16),(.72,0,57,3),(.82,4,55,16),(.92,5,55,20),(T_HIT,6,54,23),(1.13,*lb((8,49.5,29),(8,45.5,31))),(1.19,*lb((9,47,32),(9,41,35))),(1.40,*lb((9,47.5,32),(9,41.5,35))),(1.68,11,63,15),(T_END,*I_['pelvis'][:3,3])])
# 手の位置: 肩から見た、胸の向きでの(左, 上, 前)
def loc(W,s):F=rel(W,'spine_03');return F.T@(W['hand_'+s][:3,3]-W['upperarm_'+s][:3,3])
HR=keys([(0,*loc(A0,'r')),(.14,-8,-40,-4),(.28,-20,-39,4),(.42,-28,-28,17),(.55,-27,-18,29),(.67,-28,-11,30),(.76,-36,-6,18),(.83,-41,1,-2),(.88,-39,5,-3),(.93,-33,9,19),(1.00,-20,9,38),(T_HIT,-13,1,43),(1.11,2,-14,41),(1.18,20,-28,30),(1.30,28,-32,18),(1.55,20,-26,28),(1.75,2,-22,34),(T_END,*loc(I_,'r'))])
HL=keys([(0,*loc(A0,'l')),(.12,8,-26,26),(.28,30,-26,14),(.46,35,-27,-4),(.62,33,-28,-10),(.74,30,-26,6),(.84,20,-20,22),(.94,8,-26,14),(1.11,24,-27,-16),(1.19,31,-24,-27),(1.40,31,-26,-25),(1.68,20,-33,4),(T_END,*loc(I_,'l'))])
def world(K_,s,rows):     # 直撃の後の手は、体が大きく倒れるので画面の座標で決める(肩から見た位置へ直す)
    global HR,HL
    A,o=(HR,HL),[]
    for t,*q in rows:
        v=K_(t)
        for _ in range(6):
            HR,HL=((lambda _t:v),A[1]) if s=='r' else (A[0],(lambda _t:v));W,F=trunk(t);v=F.T@(np.array(q)-W['upperarm_'+s][:3,3])
        o.append((t,*v))
    HR,HL=A;return o
HITKEY=[(1.075,28,*lb((59,85),(57,86))),(1.105,36,*lb((53,85),(47,86))),(1.14,42,*lb((49,83),(40,84))),(1.19,45,*lb((47,81),(35,82))),(1.40,44,*lb((48,81),(37,82))),(1.46,43,*lb((53,79),(45,81))),(1.54,42,*lb((62,72),(60,73))),(1.64,39,67,57)]     # 右腕は、曲げた左膝の前を通す
d0=lambda W:N_((BLADE@W['add_weapon_r'].T)[1,:3]-(BLADE@W['add_weapon_r'].T)[0,:3])
# 剣の向き: 背中の左上から、背後の低い所を通って右後ろへ振り出し、右肩の後ろへ上がって、右上から左下へ落ちる
DIR=keys([(0,*d0(A0)),(.10,.70,.50,-.40),(.19,.34,.14,-.93),(.28,-.24,-.27,-.93),(.35,-.44,-.17,-.88),(.43,-.28,.01,-.96),(.54,.10,.07,-.99),(.64,.42,.08,-.90),(.72,.54,.05,-.84),(.79,.38,.05,-.92),(.85,-.06,.11,-.99),(.90,-.58,.22,-.78),(.94,-.86,.31,-.40),(.985,-.92,.37,.12),(1.015,-.74,.34,.58),(T_HIT,-.32,.23,.92),(1.075,.10,-.02,1.),(1.105,.46,-.26,.86),(1.14,.70,-.34,.66),(1.19,.77,-.34,.56),(1.40,.76,-.34,.58),(1.54,.62,-.22,.76),(1.68,.16,-.12,.98),(1.82,-.40,-.14,.90),(1.94,-.74,-.22,.62),(2.07,-.80,-.28,.0),(T_END,*d0(I_))])
# 足: つま先の付け根の位置、向きの変化、かかとの上がり
FR0,FL0,FR1,FL1=[W['ball_'+s][:3,3] for W in(A0,I_) for s in('r','l')]
fy=lambda W,s:np.degrees(np.arctan2(*(W['ball_'+s][:3,3]-W['foot_'+s][:3,3])[[0,2]]))
yr0,yl0,yr1,yl1=[fy(W,s) for W in(A0,I_) for s in('r','l')]
gy=FR0[1]
FR2=FR0+[2,0,30]     # 振り抜きに引かれて、右足は一歩前へ出る
BR=keys([(0,*FR0),(.74,*FR0),(.90,FR0[0]+1,gy+4,FR0[2]+14),(1.05,*FR2),(1.52,*FR2),(1.68,(FR2[0]+FR1[0])/2,gy+6,(FR2[2]+FR1[2])/2),(1.84,*FR1),(T_END,*FR1)]);PRy=keys([(0,yr0,0),(.20,yr0,0),(.70,yr0,0),(.86,yr0+22,28),(1.06,yr0+42,52),(1.35,yr0+44,50),(1.68,(yr0+yr1)/2,24),(1.84,yr1,0),(T_END,yr1,0)])
BL=keys([(0,*FL0),(.08,*FL0),(.26,13,17,44),(.42,9,24,26),(.56,13,17,48),(.70,15,FL0[1],72),(1.86,15,FL0[1],72),(1.97,(15+FL1[0])/2,6,(72+FL1[2])/2),(2.07,*FL1),(T_END,*FL1)]);PLy=keys([(0,yl0,0),(.08,yl0,0),(.26,yl0-25,24),(.42,yl0-35,30),(.56,0,8),(.70,4,0),(1.86,4,0),(T_END,yl1,0)])
def bone(p,x,n):  # 骨の座標: x=骨の向き、-z=曲がる軸
    z=N_(-(n-x*(n@x)));m=np.eye(4);m[:3,:3]=np.stack([x,np.cross(z,x),z],1);m[:3,3]=p;return m
def ik(p,q,a,b,pole):
    """2本の骨で p から q へ届かせる。pole=曲がりの出る向き"""
    d=q-p;L=min(np.linalg.norm(d),(a+b)*.998);u=N_(d);h=N_(pole-u*(pole@u));c=(a*a+L*L-b*b)/(2*a*L);m=p+u*a*c+h*a*np.sqrt(max(0,1-c*c));e=p+u*L;n=np.cross(N_(m-p),N_(e-m));n=N_(n) if np.linalg.norm(n)>1e-5 else N_(np.cross(h,u));return m,e,n
LEN={b:np.linalg.norm(B_[b][:3,3]-B_[c][:3,3]) for b,c in(('upperarm_r','lowerarm_r'),('lowerarm_r','hand_r'),('thigh_r','calf_r'),('calf_r','foot_r'))}
CH={}
for b,u in UP.items():CH.setdefault(u,[]).append(b)
RHR=np.linalg.inv(B_['lowerarm_r'])@B_['hand_r'];RHL=np.linalg.inv(B_['lowerarm_l'])@B_['hand_l']
def kids(W,b,src):   # 指やひねり骨など、残りの子は元の姿勢の付き方のまま付いて行く
    for c in CH.get(b,[]):
        if c not in W:W[c]=W[b]@np.linalg.inv(src[b])@src[c]
        kids(W,c,src)
def trunk(t):
    W={'root':np.eye(4)};P=ORI['pelvis'](t);H=ORI['spine_03'](t);D=ORI['head'](t);p=np.eye(4);p[:3,:3]=tilt(P[0],P[1])@Ry(P[2])@B_['pelvis'][:3,:3];p[:3,3]=PEL(t);W['pelvis']=p
    for b,a,k in(('spine_01','pelvis',.30),('spine_02','spine_01',.66),('spine_03','spine_02',1.),('neck_01','spine_03',None),('head','neck_01',None)):
        q=P*(1-k)+H*k if k else (H*.45+D*.55 if b=='neck_01' else D);m=W[a]@np.linalg.inv(B_[a])@B_[b];m[:3,:3]=tilt(q[0],q[1])@Ry(q[2])@B_[b][:3,:3];W[b]=m
    F=rel(W,'spine_03')
    for s in 'rl':
        v=(HR if s=='r' else HL)(t);c=W['spine_03']@np.linalg.inv(B_['spine_03'])@B_['clavicle_'+s];sg=-1 if s=='r' else 1     # 鎖骨は手の向きへ少し付いて行く(上げる・前へ出す)
        c[:3,:3]=F@Ro.from_euler('zy',[sg*np.clip(v[1]*.55+8,0,24),-sg*np.clip(v[2]*.5,-16,16)],degrees=True).as_matrix()@F.T@c[:3,:3];W['clavicle_'+s]=c;W['upperarm_'+s]=c@np.linalg.inv(B_['clavicle_'+s])@B_['upperarm_'+s]
    return W,F
def bend(W,s):
    p,m,e=[W[b+s][:3,3] for b in('thigh_','calf_','foot_')];u=N_(e-p);m=m-p;return N_(m-u*(m@u))
def legs(W,t):
    for s,b,y in(('r',BR,PRy),('l',BL,PLy)):
        ball=b(t);yaw,up=y(t);src=A0;y0=yr0 if s=='r' else yl0;R=Ry(yaw)@Ro.from_euler('x',up,degrees=True).as_matrix()@Ry(-y0);f=np.eye(4);f[:3,:3]=R@src['foot_'+s][:3,:3];f[:3,3]=ball+R@(src['foot_'+s][:3,3]-src['ball_'+s][:3,3])
        th=W['pelvis']@np.linalg.inv(B_['pelvis'])@B_['thigh_'+s];py=np.degrees(np.arctan2(*(rel(W,'pelvis')@[0,0,1.])[[0,2]]));sg=-1 if s=='r' else 1;d=(yaw-py+180)%360-180;pole=Ry(py+d*.65+sg*6)@[0,.12,1.];ka,kz=1-ss(.02,.30,t),ss(T_END-.40,T_END-.04,t);pole=N_(N_(pole)*(1-ka-kz)+bend(A0,s)*ka+bend(I_,s)*kz)
        m,e,n=ik(th[:3,3],f[:3,3],LEN['thigh_r'],LEN['calf_r'],pole);W['thigh_'+s]=bone(th[:3,3],N_(m-th[:3,3]),n);W['calf_'+s]=bone(m,N_(e-m),n);f[:3,3]=e;W['foot_'+s]=f
def arm(W,s,q,pole):
    p=W['upperarm_'+s][:3,3];m,e,n=ik(p,q,LEN['upperarm_r'],LEN['lowerarm_r'],pole);return bone(p,N_(m-p),n),bone(m,N_(e-m),n),e
def grip(d,e):   # 剣の向きdと刃の向きeから、握る手の向き
    z=d;y=N_(e-z*(e@z));return np.stack([np.cross(y,z),y,z],1)
FPS=120;TS=np.arange(0,T_END+1e-6,1/FPS);SW,RL=30,30
def solve():
    """右腕: 肘の回り具合と剣の軸回りを、手首の曲げ・肘の向き・刃筋・なめらかさの合計が最小になるよう全コマ通しで選ぶ"""
    TR_=[trunk(t) for t in TS];P=[];Q=[]
    for t,(W,F) in zip(TS,TR_):
        p=W['upperarm_r'][:3,3];q=p+F@HR(t);d=N_(DIR(t));v=q-p;L=np.linalg.norm(v);q=p+v*min(1,(LEN['upperarm_r']+LEN['lowerarm_r'])*.99/L);lo=-(q[1]-7)/(150 if t<T_HIT else 130)   # 切先が床より下へ行かないように
        if d[1]<lo:d=N_(np.array([d[0],0,d[2]]))*np.sqrt(1-lo*lo)+[0,lo,0]
        P.append(q);Q.append(d)
    P=np.array(P);Q=np.array(Q);v=np.gradient(P+Q*110,1/FPS,axis=0);C=[];st=[]
    sa=np.arange(SW)*TAU/SW;ra=np.arange(RL)*TAU/RL;prev=None;back=[]
    dif=lambda n:(lambda k:np.minimum(k,n-k)*360/n)(abs(np.arange(n)[:,None]-np.arange(n)));ds,dr=dif(SW),dif(RL);TC=lambda x:(x/14)**2*.5
    a0=N_(A0['add_weapon_r'][:3,1]);g0=None
    for i,t in enumerate(TS):
        W,F=TR_[i];p=W['upperarm_r'][:3,3];u=N_(P[i]-p);d=Q[i]
        g1=np.cross(u,[0,1.,0]) if abs(u[1])<.95 else np.cross(u,[0,0,1.])
        g1=N_(g1) if g0 is None else N_(g0-u*(g0@u));g0=g1;g2=np.cross(u,g1);e1=N_(a0-d*(a0@d));a0=e1;e2=np.cross(d,e1);cost=np.zeros((SW,RL));pref=N_(F@N_(np.array([-.55,-.65,-.45] if t<.72 or t>1.0 else [-.95,.05,-.25])))
        LG=None
        if T_HIT-.02<t<1.9:LG=dict(W);legs(LG,t);LG=[(LG[a][:3,3],LG[b][:3,3]) for a,b in(('thigh_l','calf_l'),('calf_l','foot_l'))]
        G=np.stack([grip(d,e1*np.cos(r)+e2*np.sin(r)) for r in ra])
        for j,a in enumerate(sa):
            pole=g1*np.cos(a)+g2*np.sin(a);U,Lw,e=arm(W,'r',P[i],pole);cost[j]+=1.6*(1-pole@pref);el=Lw[:3,3]
            for b0,b1,r in(('pelvis','spine_03',15),('spine_03','neck_01',13),('neck_01','head',11)):   # 肘が体に入らない
                A,B=W[b0][:3,3],W[b1][:3,3];k=np.clip((el-A)@(B-A)/((B-A)@(B-A)),0,1);cost[j]+=max(0,r-np.linalg.norm(el-A-(B-A)*k))**2*.05
            if LG:cost[j]+=sum(max(0,11.5-min(seg(p,el,a,b),seg(el,P[i],a,b)))**2 for a,b in LG)*.12     # 右腕が左脚に入らない
            R=Ro.from_matrix(np.einsum('ij,njk->nik',(Lw[:3,:3]@RHR[:3,:3]).T,G)).as_rotvec(degrees=True);sw=np.hypot(R[:,1],R[:,2]);tw=abs(R[:,0]);cost[j]+=(sw/50)**2*.7+np.maximum(0,sw-62)**2*.012+(tw/80)**2*.5+np.maximum(0,tw-95)**2*.006
        vv=v[i]-d*(v[i]@d);sp=np.linalg.norm(vv);w=np.interp(t,[0,.86,.97,1.18,1.3],[.0,.0,5,5,0]);cost+=w*(1-np.abs(np.cos(ra)*(e1@vv)+np.sin(ra)*(e2@vv))/(sp+1e-6))[None]
        if i==0:cost+=np.minimum(ra,TAU-ra)[None]**2*6
        if prev is not None:
            M_=(prev[:,None,:]+TC(ds)[:,:,None]).min(0);bs=(prev[:,None,:]+TC(ds)[:,:,None]).argmin(0);X=M_[:,:,None]+TC(dr)[None];br=X.argmin(1);prev=X.min(1);back.append((bs,br));cost=cost+prev
        prev=cost;st.append((g1,g2,e1,e2))
    j,r=np.unravel_index(prev.argmin(),prev.shape);path=[(j,r)]
    for bs,br in back[::-1]:r2=br[j,r];j2=bs[j,r2];j,r=j2,r2;path.append((j,r))
    path=np.array(path[::-1]);un=lambda k,n:np.unwrap(k*TAU/n);from scipy.ndimage import gaussian_filter1d as gf;sw=gf(un(path[:,0],SW),5);rl=gf(un(path[:,1],RL),5);o=[]
    for i in range(len(TS)):g1,g2,e1,e2=st[i];o.append((P[i],Q[i],g1*np.cos(sw[i])+g2*np.sin(sw[i]),e1*np.cos(rl[i])+e2*np.sin(rl[i])))
    return o
_r=[x for x in zip(HR.x,*HR(HR.x).T)];HR=keys([x for x in _r if x[0]<=T_HIT+1e-6]+world(HR,'r',HITKEY)+[x for x in _r if x[0]>1.7])
SOL=None
def pose(t):
    global SOL
    if SOL is None:SOL=solve()
    t=min(max(t,0),T_END);x=t*FPS;i=min(int(x),len(TS)-2);f=x-i;q,d,pole,e=[a*(1-f)+b*f for a,b in zip(SOL[i],SOL[i+1])];W,F=trunk(t);legs(W,t)
    U,Lw,h=arm(W,'r',q,N_(pole));W['upperarm_r'],W['lowerarm_r']=U,Lw;H=np.eye(4);H[:3,:3]=grip(N_(d),N_(e));H[:3,3]=h;W['hand_r']=H
    v=HL(t);pl=F@np.array([.45,-.85,-.35]);U,Lw,h=arm(W,'l',W['upperarm_l'][:3,3]+F@v,pl);W['upperarm_l'],W['lowerarm_l']=U,Lw;H=Lw@RHL;H[:3,3]=h;W['hand_l']=H
    for s,Rr in(('r',RHR),('l',RHL)):   # 手首のひねりを前腕へ分ける
        q=Ro.from_matrix((W[f'lowerarm_{s}'][:3,:3]@Rr[:3,:3]).T@W[f'hand_{s}'][:3,:3]).as_rotvec();b=f'lowerarm_twist_01_{s}';m=W[f'lowerarm_{s}']@np.linalg.inv(B_[f'lowerarm_{s}'])@B_[b];m[:3,:3]=m[:3,:3]@Ro.from_rotvec([np.clip(q[0],-1.6,1.6)*.6,0,0]).as_matrix();W[b]=m
    for b in('hand_r','foot_r','foot_l'):kids(W,b,A0)
    fist=.25+.75*ss(.70,.84,t)*(1-ss(1.5,1.9,t));Fa,Fb={'hand_l':W['hand_l']},{'hand_l':W['hand_l']};kids(Fa,'hand_l',B_);kids(Fb,'hand_l',A0)
    for b in Fa:
        if b!='hand_l':
            u=UP[b];q=[Ro.from_matrix((np.linalg.inv(X[u])@X[b])[:3,:3]) for X in(Fa,Fb)];m=np.linalg.inv(Fa[u])@Fa[b];m[:3,:3]=(q[0]*Ro.from_rotvec((q[0].inv()*q[1]).as_rotvec()*fist)).as_matrix();W[b]=W[u]@m
    kids(W,'pelvis',B_)
    for k0,X in((1-np.clip(t/.16,0,1),A0),(np.clip((t-(T_END-.34))/.30,0,1),I_)):     # 溜めの実際の姿勢から抜け、待機の実際の姿勢へ入る
        if k0>0:
            k=k0*k0*(3-2*k0);W=blend({**W,'root':np.eye(4)},{**X,'root':np.eye(4)},k)
            if k<1:
                Y=dict(W);[Y.pop(b) for b in list(Y) if b.split('_')[0] in('thigh','calf','foot','ball')];legs(Y,t);kids(Y,'foot_r',A0);kids(Y,'foot_l',A0);kids(Y,'pelvis',B_);W=Y if X is I_ or t>.0 else W
    W['add_weapon_r']=W['hand_r'].copy();W['root']=np.eye(4);return W
def seg(a,b,c,d):   # 線分どうしの距離
    k=np.linspace(0,1,41)[:,None];P=a+(b-a)*k;u=d-c;s=np.clip(((P-c)@u)/(u@u+1e-9),0,1)[:,None];return np.linalg.norm(P-c-u*s,axis=1).min()
def check():
    X=[pose(t) for t in TS];g=lambda b:np.array([W[b][:3,3] for W in X]);tip=np.array([(BLADE@W['add_weapon_r'].T)[1,:3] for W in X]);bs=np.array([(np.array([0,0,18,1.])@W['add_weapon_r'].T)[:3] for W in X]);v=np.linalg.norm(np.gradient(tip,1/FPS,axis=0),axis=1)/100
    print('切先の最低',tip[:,1].min().round(1),'秒',TS[tip[:,1].argmin()].round(2));print('切先の速さ m/s',[(round(t,2),round(float(v[int(t*FPS)]),1)) for t in np.arange(.05,2.1,.1)],'最高',v.max().round(1),TS[v.argmax()].round(3));k=(TS>.1)&(TS<1.1);print('背後での最低速度',v[k].min().round(2),TS[k][v[k].argmin()].round(2))
    lim=[('head','head',9.5),('neck_01','head',6),('spine_03','neck_01',11),('spine_01','spine_03',11.5),('pelvis','spine_01',12),('thigh_l','calf_l',8),('thigh_r','calf_r',8),('calf_l','foot_l',5.5),('calf_r','foot_r',5.5),('upperarm_l','lowerarm_l',4),('lowerarm_l','hand_l',3.5),('upperarm_r','lowerarm_r',4)]
    for a,b,r in lim:
        z=[]
        for i,W in enumerate(X):
            A,B=W[a][:3,3],W[b][:3,3]
            if a==b:A=B=(W['head']@np.linalg.inv(B_['head'])@np.r_[0,np.mean(HEADC),2,1])[:3];B=A+[0,.1,0]
            z.append(seg(bs[i],tip[i],A,B)-r)
        z=np.array(z)
        if z.min()<0:print('剣が当たる',a,b,'最も深い %.1fcm %.2f秒'%(z.min(),TS[z.argmin()]),'範囲',TS[z<0].min().round(2),TS[z<0].max().round(2))
    w=[Ro.from_matrix((W['lowerarm_r'][:3,:3]@RHR[:3,:3]).T@W['hand_r'][:3,:3]).as_rotvec(degrees=True) for W in X];w=np.array(w);s=np.hypot(w[:,1],w[:,2]);print('手首の曲げ 最大%.0f度 %.2f秒 ひねり最大%.0f度 %.2f秒'%(s.max(),TS[s.argmax()],abs(w[:,0]).max(),TS[abs(w[:,0]).argmax()]))
    print('手首',[(round(t,2),int(s[int(t*FPS)]),int(w[int(t*FPS),0])) for t in np.arange(0,2.1,.1)])
    for s_,q in(('r',BR),('l',BL)):
        z=np.array([np.linalg.norm(X[i]['ball_'+s_][:3,3]-q(t)) for i,t in enumerate(TS)]);print('足が届かない',s_,'最大%.1fcm'%z.max(),'範囲',(TS[z>.3].min().round(2),TS[z>.3].max().round(2)) if (z>.3).any() else 'なし')
        r=[np.degrees(Ro.from_matrix(X[i]['thigh_'+s_][:3,:3].T@X[i+1]['thigh_'+s_][:3,:3]).magnitude()) for i in range(len(X)-1)];print('  腿の急回転',[(round(TS[i],3),round(float(x))) for i,x in enumerate(r) if x>9])
    fr=(TS<.74);print('右足の滑り %.2fcm'%np.linalg.norm(g('ball_r')[fr]-g('ball_r')[0],axis=1).max());fl=(TS>.71)&(TS<1.85);b=g('ball_l')[fl];print('左足の滑り %.2fcm'%np.linalg.norm(b-b[0],axis=1).max())
    J=max(np.linalg.norm(X[i+1][b][:3,3]-X[i][b][:3,3])*FPS/100 for i in range(len(X)-1) for b in('hand_l','lowerarm_l','lowerarm_r','head','calf_l','calf_r'));print('関節の最高速 %.1f m/s'%J)
    ex=[(b,max(np.degrees(Ro.from_matrix(X[i][b][:3,:3].T@X[i+1][b][:3,:3]).magnitude()) for i in range(len(X)-1))) for b in('upperarm_r','lowerarm_r','upperarm_l','thigh_l','thigh_r','hand_r')];print('1/120秒の最大回転',[(b,round(float(x),1)) for b,x in ex])
    print('敵の手前(z=100)での切先側の高さと左右',[(round(t,3),(tip[int(t*FPS)]).round(0).tolist()) for t in np.arange(.9,1.3,.04)])
HEADC=(150,160)
# ---- 表情: 顔のモデルが持つ表情の差分を重ねる。look=目玉の向き(左右の度, 上下の度)
HD0=HD
def face(w,look=(0,0)):
    F=[]
    for (v,f,uv,ti,kd),(nm,d) in zip(HD0[0],vrmhead.FT):
        v=v.astype(float).copy()
        for k,x in w.items():
            if k in d and x:v+=d[k]*x
        if 'Iris' in nm or 'Highlight' in nm:
            for sg in(-1,1):
                k=v[:,0]*sg>0;c=v[k].mean(0)-[0,0,2.2];R=Ro.from_euler('yx',[look[0],-look[1]],degrees=True).as_matrix();v[k]=(v[k]-c)@R.T+c
        F.append((v,f,uv,ti,kd))
        if 'Face_00_SKIN' in nm:face.lip=v[LIP()]
    T.HD=(F,)+tuple(HD0[1:])
def LIP():     # 口の縁の輪(肌の面の穴のふち)を順にたどる
    if not hasattr(LIP,'v'):
        i=next(i for i,(n,_) in enumerate(vrmhead.FT) if 'Face_00_SKIN' in n);v,f=HD0[0][i][:2];c=vrmhead.FT[i][1]['Fcl_MTH_A'];_,g=np.unique(np.round(np.c_[v,v+c],3),axis=0,return_inverse=True);g=g.ravel();E={}
        for a in f:
            for x,y in((a[0],a[1]),(a[1],a[2]),(a[2],a[0])):E.setdefault(tuple(sorted((g[x],g[y]))),[]).append((x,y))
        e=[q[0] for q in E.values() if len(q)==1];e=[(x,y) for x,y in e if 147<v[x][1]<153 and 147<v[y][1]<153 and abs(v[x][0])<5 and v[x][2]>6];N={}
        for x,y in e:N.setdefault(g[x],[]).append((g[y],x));N.setdefault(g[y],[]).append((g[x],y))
        st=max(N,key=lambda k:v[N[k][0][1]][0]);o=[st];pr=None
        while True:
            nx=[k for k,_ in N[o[-1]] if k!=pr]
            if not nx or nx[0]==st or len(o)>400:break
            pr=o[-1];o.append(nx[0])
        LIP.v=np.array([N[k][0][1] for k in o])
    return LIP.v
def lipline(W,cl=0):     # 口の縁の線。上唇と口角を太く
    A=W['head']@np.linalg.inv(BODY.bind['head']);v=face.lip;n=len(v);c=v.mean(0);w=np.ptp(v[:,0])/2+1e-6;o=[]
    for i in range(n):
        a,b=v[i],v[(i+1)%n];d=N_(b-a);s_=np.cross(d,[0,0,1.]);q=lambda x:(.028+.030*(x[1]>c[1])+.035*abs((x[0]-c[0])/w)**2);z=np.array([0,0,.10]);o+=[a+s_*q(a)+z,a-s_*q(a)+z,b+s_*q(b)+z,b+s_*q(b)+z,a-s_*q(a)+z,b-s_*q(b)+z]
    if cl>.15:     # 食いしばった歯: 口の縁の内側を白で埋め、
        M_=int(np.argmax(v[:,0]));L=int(np.argmin(v[:,0]));r=np.roll(v,-L,0);M_=(M_-L)%n;up,dn=r[:M_+1],np.r_[r[M_:],r[:1]][::-1];X=np.linspace(v[:,0].min(),v[:,0].max(),25)[1:-1];iq=lambda a:np.array([[x,*[np.interp(x,np.maximum.accumulate(a[:,0]),a[:,j]) for j in(1,2)]] for x in X]);a_,b_=iq(up),iq(dn)
        if a_[:,1].mean()<b_[:,1].mean():a_,b_=b_,a_
        zf=np.array([0,0,.05]);a_=a_+zf;b_=b_+zf;w0=len(o)
        for i in range(len(X)-1):o+=[a_[i],b_[i],a_[i+1],a_[i+1],b_[i],b_[i+1]]
        w1=len(o)
        col=np.tile((.20,.07,.12),(len(o),1));col[w0:w1]=(.93,.91,.90);o=(np.c_[np.array(o),np.ones(len(o))]@A.T)[:,:3];return (o,np.tile(A[:3,:3]@N_(np.array([0,.5,1.])),(len(o),1)),col,-1,6)
    o=(np.c_[np.array(o),np.ones(len(o))]@A.T)[:,:3];return (o,np.tile(A[:3,:3]@[0,0,1.],(len(o),1)),np.tile((.20,.07,.12),(len(o),1)),-1,6)
def heads(W,m):
    express(m);sh=float(EX(m)[7]);R=(W['head']@np.linalg.inv(BODY.bind['head']))[:3,:3];up=R@[0,1.,0];o=[]
    for (p,n,uv,t,i),(nm,_) in zip(head(W),vrmhead.FT+[('',{})]*99):
        if 'Face_00_SKIN' in nm:n=N_(n*(.22+.78*sh)+(up*.42+R@[0,0,1.]*.35)*(1-sh))     # 顔の陰の出方を場面で変える(アップでは明るく、ひねりでは濃く)
        o.append((p,n,uv,t,i))
    return o+[lipline(W,float(EX(m)[5]))]
# ---- 書き出し
def frames(F):
    """F=[(動きの秒,名前)]。布は溜めの間から通しで計算し、コマが計算の刻みの間に来る時は前後をつないで補う(スロー中も1コマずつ動く)"""
    D,T_,FR,part=F;T.T_=T_;C=cloths();H=None;ix=0;wd=np.array([0,0,-200.])
    for k in range(int(1.0/DT)):
        if k%2==0:W=at('charge',.45)
        advance(C,W,np.array([0,0,-260.]),k*DT/2.5%1)
    def hal(W,H):h=W['head'][:3,3]*.7+W['spine_03'][:3,3]*.3+[0,17,-17];return h if H is None else H+(h-H)*.22
    n=0;W=pose(0);advance(C,W,wd,.4);H=hal(W,None);P0=[c.p.copy() for c in C];H0=H
    while ix<len(FR):
        while ix<len(FR) and FR[ix][0]<=n*DT+1e-9:
            t=FR[ix][0]
            if part(ix):
                f=np.clip(t/DT-(n-1),0,1) if n else 1.;W=pose(t);keep=[c.p for c in C]
                for c,a in zip(C,P0):c.p=a*(1-f)+keep[C.index(c)]*f
                ex=[q for c in C for q in c.out()]+clasp(W)+[halo(W,H0*(1-f)+H*f)]+heads(W,t);writes(finish(W,ex),f'{D}/{FR[ix][1]}')
                for c,a in zip(C,keep):c.p=a
            ix+=1
        n+=1;P0=[c.p.copy() for c in C];H0=H;W=pose(n*DT);g_=ss(1.36,1.50,n*DT)*(1-ss(1.75,2.0,n*DT));advance(C,W,wd+np.array([0,500.,-1500.])*g_,(1.0+n*DT)/2.5%1)     # 起き上がる時、前へ流れたマントを背中へ戻す
        H=hal(W,H)
class Part:
    def __init__(s,k,n):s.k,s.n=k,n
    def __call__(s,i):return i%s.n==s.k
def setup(D):
    """taiken.py と同じ模様の用意"""
    T_=textures(D,1);op=lambda n:Image.open(find(n)).convert('RGBA').resize((1024,1024),Image.LANCZOS);op('GreatSword_Hair_5.png').save(D+'/tex2.png');op('Face.png').save(D+'/tex5.png');recolor(D);fabric.make(D,Image.open(D+'/tex1.png'));fabric.shoes(Image.open(D+'/tex1.png')).save(D+'/tex1.png')
    def white(im):
        a=np.array(im.resize((1024,1024),Image.LANCZOS)).astype(float)/255;l=a[...,:3].mean(-1);q=np.percentile(l[a[...,3]>.5],[3,97]);l=np.clip((l-q[0])/(q[1]-q[0]),0,1)[...,None];a[...,:3]=np.array([.80,.76,.83])*(1-l)+np.array([.97,.95,.92])*l;return Image.fromarray((a*255).astype(np.uint8))
    white(HIMG).save(D+'/tex7.png')
    if HD:
        for i,im in HD[3].items():
            if any(x[3]==i and 'Brow' in n for x,(n,_) in zip(HD[0],vrmhead.FT)):a=np.array(im).astype(float);a[...,:3]*=.50;im=Image.fromarray(a.astype(np.uint8))     # 眉の動きが読めるよう少し濃く
            (white(im) if i==HD[2][0][3] else im.resize((1024,1024),Image.LANCZOS)).save(f'{D}/tex{20+i}.png')
        T_={k:v for k,v in T_.items() if k not in('Face','Eye')}
    return T_
def render(T3,D,FR,jobs,raw_=()):
    """FR=[(秒,名前)] jobs=[(出力名,元の名前,大きさ,カメラ)]。同じ姿勢を何方向からでも写せる"""
    import shutil;T_=setup(D);pose(0)
    with Pool(4) as P:
        P.map(frames,[(D,T_,FR,Part(k,4)) for k in range(4)],chunksize=1)
        for o,n,_,_ in [*jobs,*raw_]:
            for e in('.vbin','.vjson'):os.path.exists(f'{D}/{o}{e}') or os.link(f'{D}/{n}{e}',f'{D}/{o}{e}')
        json.dump([[o,[z],c] for o,_,z,c in [*jobs,*raw_]],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS);subprocess.run(['node',D+'/r.js',T3,D],check=True)
        X=P.map(ps,[(f'{D}/{o}',z[0]) for o,_,z,_ in jobs]);return (X,len(raw_)) if raw_!=() else X
# ---- 演出の時間: 動きの秒mごとの再生の速さ(1=元の速さ)。なめらかな曲線でつなぎ、実際の秒uとの対応表を作る
SPD=PC(*np.array([(0,1.18),(.36,1.20),(.50,.80),(.60,.58),(.70,.58),(.75,.95),(.785,1.30),(.812,.60),(.836,.39),(.857,.30),(.888,.255),(.903,.35),(.914,1.0),(.926,1.6),(1.02,1.8),(T_HIT,1.9),(1.12,1.9),(1.17,1.0),(1.21,.86),(1.38,.86),(1.55,.95),(1.85,1.),(T_END,1.)]).T)
_m=np.linspace(0,T_END,4401);_u=np.r_[0,np.cumsum(np.diff(_m)*.5*(1/SPD(_m[1:])+1/SPD(_m[:-1])))]
U=lambda m:float(np.interp(m,_m,_u));MO=lambda u:float(np.interp(u,_u,_m))
# ---- 演出のカメラ: 体の回転を追って側面へ回り込み、解放で逆へ振れ、顔→右肩→右手と進んで画面を覆ったら背後へ切り替える
BACK=dict(p=[1.05,2.05,4.7],l=[.15,1.25,-.6],f=50,r=0)
wp=lambda v:np.asarray(v)*FLIP*K+[0,0,1]     # 素材の座標→画面の座標
def COVER():
    """切り替え直前に画面を覆う物(右手・前腕・柄)の中心と、それに触れない一番手前のカメラの位置"""
    if not hasattr(COVER,'v'):
        W=pose(T_CUT-.006);A=W['add_weapon_r'];P=np.array([wp(W['hand_r'][:3,3]*(1-k)+W['lowerarm_r'][:3,3]*k) for k in(0,.25,.5)]);q=wp((A@[0,0,2,1])[:3])*.6+wp(W['hand_r'][:3,3]*.75+W['lowerarm_r'][:3,3]*.25)*.4;q=q-[.006,.022,0];COVER.v=q,np.array([q[0]-.022,q[1]-.024,P[:,2].min()-.060])
    return COVER.v
# 動きの秒, 回り込み(度・本人の左がプラス), 距離, 高さ, 頭を見る割合, 横ずらし, 縦ずらし, 画角, 傾き(度), 右手への移り
CK=np.array([(0,16,1.45,.98,.92,.00,-.02,44,0,0),(.24,9,1.40,.86,.84,.00,.00,44,-3,0),(.48,-6,1.26,.78,.72,.02,.05,44,-9,0),(.62,-15,1.04,.86,.90,.03,.05,45,-15,0),(.70,-17,.96,.92,.96,.03,.06,47,-16,0),(.765,-22,.80,1.06,1.,.01,.09,56,-8,0),
 (.815,-20,.53,1.15,1.,.02,.085,70,3,0),(.845,-13,.43,1.175,1.,.03,.055,76,8,.02),(.866,-10,.40,1.18,1.,.05,.03,78,6,.14),(.888,-9,.40,1.18,1.,.06,.01,82,10,.52),(.904,-9,.40,1.18,1.,.06,0,78,19,.90),(.914,-9,.40,1.18,1.,.06,0,54,22,1.)],float)
CP=PC([U(m) for m in CK[:,0]],CK[:,1:])
def cam(u):
    m=MO(u);r=lambda v:[round(float(x),4) for x in v]
    if m>=T_CUT:
        h=u-U(T_HIT);pr=ss(0,U(T_HIT)-U(T_CUT),u-U(T_CUT));p,l=np.array(BACK['p']),np.array(BACK['l']);d=N_(l-p);rl=-.022*pr
        if h>0:     # 直撃: 後ろへ弾かれ、斬った向きへ傾き、短く強く震えて元へ戻る
            k=(1-np.exp(-h/.018))*np.exp(-h/.20);q=np.exp(-h/.075);p=p-d*.34*k+[-.05*k,.07*k,0];l=l+[-.10*k,-.05*k,0];s_=.045*q*np.array([np.sin(h*190),np.cos(h*233),0]);p=p+s_;l=l+s_*1.4;rl=-.022*np.exp(-h/.22)-.050*k
        else:p=p+d*.12*pr
        if h>0:p=p+d*.12*np.exp(-h/.10)
        pan=ss(.0,.26,h)*(1-ss(.44,1.12,h));p=p+[-1.95*pan,-.30*pan,-.30*pan];l=l+[-.50*pan,-.30*pan,.20*pan]     # 斬った向きへ流れて左後ろへ回り、振り抜いた剣と前傾を見せてから戻る
        return dict(p=r(p),l=r(l),f=50.,r=round(float(rl),4))
    th,d,y,hm,ox,oy,f,ro_,k=CP(min(u,U(.914)));W=pose(m);h=wp((W['head']@[8,0,0,1])[:3]);b=wp(W['spine_03'][:3,3]);t=h*hm+b*(1-hm)+[0,oy,0];a=np.radians(th);p=np.array([t[0]-d*np.sin(a),y,t[2]-d*np.cos(a)]);t=t+np.array([np.cos(a),0,-np.sin(a)])*ox
    q,e=COVER();p=p*(1-k)+e*k;l=t+(q-t)*min(1,k*1.0);return dict(p=r(p),l=r(l),f=round(float(f),3),r=round(float(np.radians(ro_)),4))
# ---- 表情の流れ(動きの秒): 眉, 目の険しさ, 瞼を下げる, 見開き, 口を結ぶ, 食いしばり, 視線(左), 顔の陰
EX=PC(*(lambda a:(a[:,0],a[:,1:]))(np.array([(0,.25,.25,.10,0,.15,0,0,.6),(.30,.60,.45,.10,0,.55,0,6,.7),(.55,1.0,.90,.16,0,.80,0,14,.9),(.72,1.1,1.0,.18,0,.75,.05,15,.9),(.757,1.12,.85,.10,.15,.60,.20,12,.85),(.79,1.15,.60,0,.45,.35,.55,8,.0),(.835,1.25,.30,0,1.0,.15,1.0,2,0),(.93,1.25,.30,0,1.0,.15,1.0,0,0),(1.10,1.1,.4,0,.7,.2,.9,0,.3),(1.45,.7,.4,.05,.2,.4,.25,0,.6),(1.80,.25,.15,0,0,.1,0,0,.6),(T_END,0,0,0,0,0,0,0,.6)],float)))
def express(m):
    b,e,c,o,sh,cl,lk,_=EX(m);face({'Fcl_BRW_Angry':b,'Fcl_EYE_Angry':e*(1-.6*o),'Fcl_EYE_Close':c,'Fcl_EYE_Spread':o*.95,'Fcl_EYE_Surprised':o*.20,'Fcl_MTH_Angry':sh*.8*(1-cl)+cl*.51,'Fcl_MTH_I':cl*.86,'Fcl_MTH_E':cl*.71,'Fcl_MTH_Large':cl*.14},(lk,0))
def plan():
    """コマ割り(実際の秒): 前半40、ひねり〜直撃〜揺れは60、余韻は24コマ毎秒"""
    F=[]
    def add(a,b,fps,n):
        k=max(1,int(round((b-a)*fps)));e=np.linspace(a,b,k+1);F.extend([((x+y)/2,y-x,n) for x,y in zip(e[:-1],e[1:])])
    add(0,U(.46),40,'f');add(U(.46),U(T_CUT),60,'f');J=len(F);add(U(T_CUT),U(T_HIT),60,'b');add(U(T_HIT),U(T_HIT)+.20,60,'b');add(U(T_HIT)+.20,U(T_END),24,'b');return F,J
COLS=15
def pack(F,f,cols=COLS):   # 色数をそろえて1枚に並べる
    from bake import save;px=np.concatenate([x[x[...,3]>0][:,:3][::7] for x in F]);px=px[:len(px)//512*512].reshape(-1,512,3);pal=np.array(Image.fromarray(px).quantize(200,method=Image.Quantize.MEDIANCUT,dither=0).getpalette()[:600]).reshape(-1,3);pal=np.vstack([pal,[[14,9,30]]]);t=cKDTree(pal);h,w=F[0].shape[:2];o=np.zeros((h*((len(F)+cols-1)//cols),w*cols,4),np.uint8)
    for i,x in enumerate(F):y=x.copy();m=x[...,3]>0;y[m,:3]=pal[t.query(x[m][:,:3])[1]];o[i//cols*h:i//cols*h+h,i%cols*w:i%cols*w+w]=y
    save(o,f)
NF,NH=15,5
def inks(F,J):   # 線画にするコマ: 顔が迫る途中から、右肩→右腕へ移る途中まで(最長0.25秒。短い案は後ろ側だけ使う)と、直撃の1コマ(衝撃線を描き直した5枚)
    k=int(np.argmin([abs(MO(f[0])-.8895) for f in F[:J]]));return list(range(k-NF+1,k+1)),next(i for i,f in enumerate(F) if i>=J and f[0]>U(T_HIT))
def cine(T3,D,only=(),base=None):     # base=直撃までを流用する、もう一方の案のフォルダ
    import kesa_ink
    F,J=plan();only=[int(x) for x in only];n=len(F);C=[cam(f[0]) for f in F];fi,hit=inks(F,J);use=only or list(range(hit+1 if base else 0,n));o=sorted(set(use)|(set(fi+[hit]) if not base and not only or 'INK' in os.environ else set()));FR=[(MO(F[i][0]),f'c{i:03d}') for i in o]
    jb=[(f'x_{i:03d}',f'c{i:03d}',['x',1080,1688],C[i]) for i in use];ij=[(f'i_{i:03d}',f'c{i:03d}',['i',1080,1688],C[i]) for i in(fi+[hit]) if i in o]
    X,Y=render(T3,D,FR,jb,ij);
    if Y==NF+1:
        Q=kesa_ink.run(D,fi,hit,NH);kesa_ink.sheet(Q,D+'/atlas_i.png')
    if base:
        import shutil;X=list(np.load(base+'/x.npz')['X'][:hit+1])+list(X);shutil.copy(base+'/atlas_i.png',D+'/atlas_i.png')
    if not only:np.savez_compressed(D+'/x.npz',X=np.array(X))
    if only:Image.fromarray(np.concatenate(X,1)).save(D+'/part.png');return
    pack(X,D+'/atlas_x.png')
    json.dump(dict(cam=C,dur=[round(f[1],4) for f in F],hit=hit,short=J,join=J,step=-9,x=None,n=n,lean=LEAN,cols=COLS,plain=1,cut=J,en=[int(f[2]!='f') for f in F],dark=[.30 if f[2]=='f' else 0 for f in F],blur=[[0,0]]*n,pre=0,ink={str(i):k for k,i in enumerate(fi)},inkhit=NF,icols=kesa_ink.COLS,var=dict(A=[9,.10],B=[12,.13],C=[15,.16])),open(D+'/cine.json','w'));print('コマ',n,'切り替え',J,'直撃',hit,'線画',fi,'直撃まで%.2f秒 全体%.2f秒'%(U(T_HIT),U(T_END)));return X
VIEW=dict(front=dict(p=[0,1.0,-5.2],l=[0,1.25,1],f=30,r=0),side=dict(p=[6.2,1.15,.8],l=[0,1.15,.8],f=30,r=0),top=dict(p=[0,7.2,.72],l=[0,0,.70],f=30,r=0),back=dict(p=[1.05,2.05,4.7],l=[.15,1.25,-.6],f=50,r=0))
if __name__=='__main__':
    if len(sys.argv)<2:check();sys.exit()
    T3,D,*t=sys.argv[1:];os.makedirs(D,exist_ok=True)
    if t[:1]==['cine']:cine(T3,D,[x for x in t[1:] if x[:5]!='base='],next((x[5:] for x in t if x[:5]=='base='),None));sys.exit()
    ts=[float(x) for x in t];FR=[(x,f'k{i:02d}') for i,x in enumerate(ts)];J=[(f'{v}_{i:02d}',f'k{i:02d}',['x',1200,1200],VIEW[v]) for v in VIEW for i in range(len(ts))];X=render(T3,D,FR,J)
    n=len(ts);o=np.zeros((300*len(VIEW),300*n,4),np.uint8)
    for i,x in enumerate(X):r,c=divmod(i,n);o[r*300:r*300+300,c*300:c*300+300]=x
    b=Image.new('RGBA',(300*n,300*len(VIEW)),(70,66,92,255));b.alpha_composite(Image.fromarray(o));b.convert('RGB').save(D+'/keys.png')
