"""銃の子(試作): マスケット銃を教練のように縦に回し、持ち替え、止め、薙いで、構えて撃つ。体と足は KayKit(CC0) の回転斬り・構え・射撃、銃を回す腕と上体の倒しは手で付ける
WHOLE=全身のVRM PAINT=0 LEG=0 MOTION=anim7 (ほか kama.py と同じ) python3 juu.py three.min.js 出力先 [コマ番号 ...]"""
import sys;ARG=sys.argv[1:];sys.argv=sys.argv[:1]
import kama as k,anim6 as A
from kama import np,M,v,ID,DT,Pool,json,os,Image
from vita import V,unit,rot,HX,slerp
from mocap import euler
WOOD,DARK,SIL,GOLD=HX('4a2a26'),HX('231a24'),HX('c9c6d8'),HX('d9b45c');FPS=24;END=5.0
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
CROSS=[1.]     # 銃口の下の十字の大きさ
def musket(g,d,up):
    """g=握り d=銃口の向き up=上。黒い木の銃床、銀の銃身と帯、銃口の下に十字"""
    u=unit(up-d*(up@d));s=np.cross(d,u);p=lambda a,b=0,c=0:g+d*a+u*b+s*c;o=[];t=lambda L,r,c,i=3:o.append((*M.tube(L,r,c),i))
    t([p(.02,.030),p(.5,.030),p(1.02,.030)],lambda x:.0150+.004*(x>.97),lambda x:SIL*(1 if int(x*40)%13 else .6))
    t([p(-.06,-.002),p(.3,.0),p(.80,.004)],lambda x:.023-.006*x,lambda x:WOOD,2)
    for b in np.linspace(-.6,1,5):t([p(-.05,-.005),p(-.20,-.035+b*.012),p(-.44,-.075+b*.052)],lambda x:.021+.006*x,lambda x:WOOD if x<.93 else SIL,2)     # 銃床
    for a in(.16,.42,.68,.80):t([p(a-.014,.012),p(a+.014,.012)],lambda x:.031,lambda x:GOLD)
    t([p(-.02,.045,.014),p(.03,.085,.014),p(.075,.070,.014)],lambda x:.011,lambda x:SIL);t([p(-.02,-.03),p(.02,-.062),p(.08,-.03)],lambda x:.006,lambda x:GOLD)
    z=CROSS[0];t([p(.92,.01),p(.92,-.12*z)],lambda x:.009*z,lambda x:SIL);t([p(.92,-.045*z-.01*(1-z),-.04*z),p(.92,-.045*z-.01*(1-z),.04*z)],lambda x:.009*z,lambda x:SIL);return o
def blend(a,b,w):
    if w<=0:return a
    if w>=1:return b
    q=dict(a)
    for c in('hipR','chestR','headR'):q[c]=tuple(euler(slerp(rot(*a[c]),rot(*b[c]),w)))
    for c in('hip','chest','handR','handL','grip','footR','footL','elbR','elbL','kneeR','kneeL','toeR','toeL','sword','flat'):x=V(*a[c])*(1-w)+V(*b[c])*w;q[c]=tuple(unit(x) if c in('elbR','elbL','kneeR','kneeL','toeR','toeL','sword','flat') else x)
    q['slide']=a['slide']*(1-w)+b['slide']*w;q['left']=a.get('left',0)*(1-w)+b.get('left',0)*w;q['two']=(a if w<.5 else b).get('two',False);return q
YAW=32.;K=A.K
def gun(q,d,up,slide=0,two=False,g=None):
    q=dict(q,sword=tuple(unit(d)),flat=tuple(up),slide=slide,two=two)
    if g is not None:q['handR']=q['grip']=tuple(g)
    if two:q['handL']=tuple(V(*q['grip'])+unit(d)*.40)
    return q
def ready(t):     # 銃を右肩に担いで立つ
    q=K.pose('2H_Ranged_Aiming',.02,yaw=-8.);b=.012*np.sin(t*2.5);c=V(*q['hip'])+V(*q['chest']);return gun(q,V(.16,.74,.62),V(0,.6,-.7),g=c+V(.27,-.10+b,-.20))
def aim(t,rec=0):
    q=K.pose('2H_Ranged_Shoot' if rec else '2H_Ranged_Aiming',1.0,yaw=YAW,z=-.04+.16*rec,rise=13.*rec);c=V(*q['hip'])+V(*q['chest']);Rc=rot(*q['chestR']);d=unit(V(-.20,.10+.45*rec,-1));return gun(q,d,V(0,1,0),two=True,g=c+V(.36,.10+.06*rec,-.22+.12*rec))
from scipy.interpolate import PchipInterpolator as PC
from scipy.spatial.transform import Rotation as Ro
# 教練の型: 縦に大きく一回転 → 体の前で左手へ持ち替え → 左へ突き出して止める → 深く沈んで体ごと薙ぐ → 両手で掲げる → 構えて撃つ
# t, 腰x, 腰y, 前傾, 横傾き(右+), ひねり(左+), 右手xyz, 左手xyz(胸から), 銃の角度(0=銃口が右 90=上), 手から銃の釣り合い点までの長さ
KEY=np.array([
 [.00, .00, .00,  0,  0, -8,  .27,-.10,-.20, -.30,-.32,-.05,   78,.00],
 [.10, .03,-.03, -6, 12,-24,  .42, .34, .02, -.44,-.04, .02,   40,.22],
 [.20, .02,-.02,  4,  4, -6,  .30, .46,-.22, -.46, .04, .06,  -90,.28],
 [.30,-.05,-.07, 16,-10, 20,  .06, .22,-.48, -.44, .00, .08, -200,.26],   # 1回目に当たる
 [.40,-.05,-.08, 17,-10, 21,  .08, .20,-.46, -.44, .00, .08, -193,.26],
 [.54, .03,-.03,  4,  6, -4,  .40, .28,-.20, -.46, .06, .06, -330,.28],   # ここから余韻
 [.72, .08, .00, -4, 12,-16,  .54, .06, .00, -.42, .04, .02, -455,.28],
 [.94, .07,-.02,  0,  9,-12,  .50,-.08,-.04, -.38,-.04,-.02, -535,.28],
 [1.16,.05,-.02,  3,  6, -8,  .44,-.10,-.10, -.34,-.10,-.08, -562,.28],
 [1.32,-.02,-.07, 16,  0,  8,  .06,-.04,-.42, -.04,-.02,-.42, -650,.28],   # 体の前で持ち替え
 [1.42,-.07,-.03,  2,-10, 26,  .30,-.10,-.06, -.38, .40,-.20, -745,.28],
 [1.52,-.09,-.08, 16,-15, 36,  .42,-.08, .08, -.30, .20,-.46, -850,.26],   # 2回目に当たる
 [1.62,-.09,-.08, 17,-15, 36,  .42,-.08, .08, -.32, .18,-.44, -843,.26],
 [1.78,-.10,-.03,  0,-14, 30,  .46,-.02, .06, -.52, .20,-.18, -985,.28],
 [1.96,-.11,-.02, -5,-14, 30,  .46,-.04, .06, -.56, .08,-.06,-1110,.28],
 [2.10,-.10,-.03, -3,-13, 31,  .44,-.08, .06, -.55, .04,-.08,-1174,.28],
 [2.20,-.10,-.03, -2,-13, 32,  .43,-.09, .06, -.55, .03,-.09,-1168,.28],
 [2.38,-.10,-.03, -2,-13, 32,  .43,-.09, .06, -.55, .03,-.09,-1170,.28]])
PASS=1.32;HIT=(.30,1.52,2.38+(.17 if os.environ.get('TURN','waist')=='waist' else .30));KF=PC(KEY[:,0],KEY[:,1:]);T1=2.38;TURN=os.environ.get('TURN','waist')     # waist=銃だけ腰の周りを回す body=体ごと薙ぐ
D_=1.42 if TURN=='waist' else .64;BT=PC([0,.15,.32,.44,.58,.92,1.08,1.42],[0,90,195,250,272,308,350,372]);PS=PC([0,.34,.56,.66,.80,.96,1.42],[0,0,90,165,290,360,360]);T2=T1+(1.04 if TURN=='waist' else D_);T4=T2+.30;FIRE=T4+.17
def lean(q,f,side,tw):     # 腰から上を、骨盤を支点に倒す・ひねる
    R=Ro.from_euler('yxz',[tw,-f,-side],degrees=True).as_matrix();q=dict(q);q['chest']=tuple(R@V(*q['chest']))
    q['chestR']=tuple(euler(R@rot(*q['chestR'])));q['hipR']=tuple(euler(Ro.from_euler('yxz',[tw*.45,-f*.25,-side*.3],degrees=True).as_matrix()@rot(*q['hipR'])));q['headR']=tuple(euler(Ro.from_euler('yxz',[tw*.35,-f*.55,-side*.4],degrees=True).as_matrix()@rot(*q['headR'])));return q
def put(q,R,L,d,up,sl,left,Y=np.eye(3)):
    c=V(*q['hip'])+V(*q['chest']);q=gun(q,d,up,slide=sl,g=c+Y@V(*R));q['handL']=tuple(c+Y@V(*L));q['elbR']=tuple(unit(Y@V(.7,-.5,.5)));q['elbL']=tuple(unit(Y@V(-.7,-.5,.5)));q['left']=left;q['two']=left>.5;return q
def drill(t):
    a=KF(min(t,T1));q=K.pose('2H_Ranged_Aiming',.02,yaw=0.);q['hip']=(q['hip'][0]+a[0],q['hip'][1]+a[1],q['hip'][2]);q=lean(q,*a[2:5]);th=np.radians(a[11]);w=1-ss(0,.3,t);e=unit(V(0,1,.85*w-.12));d=V(np.cos(th),0,0)+e*np.sin(th);up=V(-np.sin(th),0,0)+e*np.cos(th);return put(q,a[5:8],a[8:11],d,up,a[12],float(t>PASS))
def sweep(t):
    u=np.clip((t-T1)/(T2-T1),0,1);w=u**1.35*(1-.0*u);y=-360*w;Y=rot(y,0,0);q=K.pose('2H_Melee_Attack_Spinning',(w%1)*.667,x=.02,z=-.06);q['hip']=(q['hip'][0]*.4,q['hip'][1]-.02,q['hip'][2]*.4);q['chest']=tuple(Y@Ro.from_euler('x',-26*np.sin(np.pi*min(1,u*1.05)),degrees=True).as_matrix()@Y.T@V(*q['chest']))
    d=unit(Y@V(-1,-.10-.16*np.sin(np.pi*u),-.25));return put(q,V(.40,-.02,.12)*(1-ss(.7,1,u))+V(.05,-.05,-.40)*ss(.7,1,u),V(-.52,-.06,-.14)*(1-ss(.7,1,u))+V(-.10,-.02,-.42)*ss(.7,1,u),d,V(0,1,0),.28,float(u<.93),Y)
def around(b):     # 腰の周りの通り道。b=0 左, 90 前, 180 右, 270 背中
    b=np.radians(b);return V(-np.cos(b)*.47,-.21,-np.sin(b)*.42 if np.sin(b)>0 else .40*(-np.sin(b))**.6)
def waist(t):
    """体は前を向いたまま、銃だけ腰の周りを1周と少し。前と背中で左右の手に渡す。腰は銃と反対へ逃がして重さを出す
    背中では銃を縦に起こして渡し、そのまま縦に1回転させてから前へ戻す"""
    u=np.clip((t-T1)/D_,0,1);s_=u*D_;b=float(BT(s_));p=around(b);q=K.pose('2H_Ranged_Aiming',.02,yaw=0.);w=np.sin(np.pi*min(1,u*1.02))**.5
    q['hip']=(q['hip'][0]-p[0]*.20,q['hip'][1]-.05*w,q['hip'][2]-p[2]*.12);q=lean(q,-p[2]*28+3,p[0]*-30,-p[0]*42)
    R=b if 90<=b<=270 else (90+(90-b)*.5 if b<90 else 540-b);L=b if b<90 or b>270 else 180-b;B=np.radians(b);d=V(np.sin(B),.10*np.cos(B)-.06,-np.cos(B));ps_=np.radians(float(PS(s_)));w2=ss(205,240,b)*(1-ss(312,352,b));d=unit(d*(1-w2)+V(-np.cos(ps_),-np.sin(ps_),.0)*w2);up=unit(V(0,1,0)*(1-w2)+V(-np.sin(ps_),np.cos(ps_),0)*w2);k_=ss(80,100,b)*(1-ss(260,280,b))
    q=put(q,around(R),around(L),d,up,.28,1-k_);q['elbR']=tuple(unit(V(.8,.1,.6)));q['elbL']=tuple(unit(V(-.8,.1,.6)));return q
def flow(a,b,w):     # 回ってきた勢いのまま構えへ。銃床が体に当たらないよう、銃口を上げながら体の前を通し、片足を踏み込む
    q=blend(a,b,w);k_=np.sin(np.pi*w**.62)
    if 0<w<1:
        q['sword']=tuple(unit(V(*q['sword'])+V(0,1.5*k_,0)));q['flat']=tuple(unit(V(*q['flat'])+V(0,0,.6*k_)))
        for c in('grip','handR','handL'):q[c]=tuple(V(*q[c])+V(0,.10,-.20)*k_)
        for c in('footR','footL'):q[c]=tuple(V(*q[c])+V(0,.35*k_*min(.2,np.linalg.norm(V(*a[c])-V(*b[c]))),0))
    return q
def hipfire(t,rec=0):
    """腰だめ。左足を前に腰を落とし、銃床を右の小脇に挟んで左手で銃身を下から支える。撃つと銃口が跳ね、体が押し戻される"""
    q=K.pose('2H_Ranged_Aiming',.02,yaw=0.);h=q['hip'];q['hip']=(h[0]+.02,h[1]-.11-.03*rec,h[2]-.05+.12*rec);q=lean(q,13-15*rec,4,-30-8*rec)
    f=q['footL'];q['footL']=(f[0]-.02,f[1],f[2]-.30);f=q['footR'];q['footR']=(f[0]+.08,f[1],f[2]+.16+.05*rec)
    c=V(*q['hip'])+V(*q['chest']);d=unit(V(-.13,.05+.42*rec,-1));g=c+V(.37,-.27+.03*rec,.02+.13*rec);q=gun(q,d,V(0,1,0),g=g)
    q['handL']=tuple(g+d*.42+V(0,-.03,0));q['two']=True;q['elbR']=tuple(unit(V(.75,-.1,.8)));q['elbL']=tuple(unit(V(-.7,-.7,.1)));return q
SW=waist if TURN=='waist' else sweep
FT=[((-.15,-.34),(.02,.05)),((-.02,.06),(.17,-.34)),((-.17,-.36),(.04,.06))]     # 弾くたびの足の置き場(左, 右)の x,z
def stomp(q,t):
    """弾いた反動で片足を前へ踏み込み、着地で腰が沈む。もう片足は床を擦って下がる"""
    q=dict(q);z=np.zeros(2);D=dict(L=z,R=z);y=dict(L=0,R=0);dip=0
    for i,(h,(l,r_)) in enumerate(zip(HIT,FT)):
        u=(t-h)/.14
        if u<=0:break
        w=ss(0,1,u)
        for n,to,mv in(('L',l,i!=1),('R',r_,i==1)):
            D[n]=D[n]+(np.array(to)-D[n])*w;y[n]=.17*np.sin(np.pi*min(1,u))**.8 if mv else 0
        a=t-h-.12;dip=-.10*np.exp(-a*7)*min(1,a/.03) if a>0 else .02*w
    k_=1-ss(T2,T4,t)
    for n in 'LR':f=q['foot'+n];q['foot'+n]=(f[0]+D[n][0]*k_,f[1]+y[n]*k_,f[2]+D[n][1]*k_)
    m=(D['L']+D['R'])/2*k_;e=V(m[0],dip*k_-.03*k_*(t>HIT[0]),m[1])
    for c in('hip','grip','handR','handL'):q[c]=tuple(V(*q[c])+e)
    return q
def at(t):return stomp(move(t),t)
def move(t):
    if t<T1:return drill(t)
    if t<T2:return blend(drill(T1),SW(t),ss(T1,T1+.10,t))
    r=lambda t:np.exp(-(t-FIRE)*5.5)*min(1,(t-FIRE)/.035) if t>FIRE else 0
    if t<FIRE:return flow(SW(t),hipfire(t),ss(T2,T4,t))
    return blend(hipfire(t,r(t)),drill(0),ss(FIRE+.50,FIRE+.90,t))
def palm(P):A,_,h=P['T']['J_Bip_L_Hand'];return h+A@V(-.075,-.026,0)
SMK=[np.random.default_rng(i).normal(0,1,3) for i in range(9)]
def extras(P,ph):
    t=ph;d=P['d'];l=P['q'].get('left',0);g=(P['grip']*(1-l)+palm(P)*l)-d*P['q'].get('slide',0);o=k.CUR.pop()+musket(g,d,P['flat']);f_=V(*P['flat']);m=g+d*1.05+unit(f_-d*(f_@d))*.03;a=t-FIRE
    for h in HIT:     # 弾いた火花
        e=t-h
        if 0<=e<.13:
            c=(g+d*.30 if h<2 else g+d*.75)+V(0,.02,-.05)
            for j,x in enumerate(SMK*2):z=j*2.4;w=unit(V(np.cos(z),np.sin(z),.25*x[2]));l=(.20+.16*abs(x[0]))*(1 if e<.05 else .8);b=e*1.9;o.append((*M.tube([c+w*b,c+w*(b+l*.5),c+w*(b+l)],lambda u:.016*(1-u)+.002,lambda u:HX('ffffff')*(1-u)+HX('ffc24a')*u),8))
    if t<-19:     # 溜め: 銃口に光が集まる
        c=(-20-t)*.16+.03;s=np.cross(d,V(0,1,0))
        for w in(s,-s,V(0,1,0),V(0,-1,0)):o.append((*M.tube([m,m+w*c*(1.6 if w[1] else 1)],lambda u:.016*(1-u)+.002,lambda u:HX('ffffff')*(1-u)+HX('b48cff')*u),8))
    B=P['q'].get('big',1)
    if 0<=a<.085:
        f=a/.085;R=np.random.default_rng(int(a*200)+7);s=np.cross(d,V(0,1,0));s=unit(s) if np.linalg.norm(s)>.1 else V(1,0,0);h=np.cross(s,d)     # 長さも太さもばらばらの火。芯は白く、すぐ千切れて飛ぶ
        for j in range(17):
            z=(j+R.random()*.8)*2*np.pi/17;L=B*(.13+.30*R.random()**2)*(.8+.6*f);w=unit(d*R.uniform(.1,1.3)+s*np.cos(z)+h*np.sin(z));b=m+w*L*.75*f;r_=B*(.012+.020*R.random())*(1-.55*f)
            o.append((*M.tube([b,b+w*L*.3,b+w*L],lambda u,r_=r_:r_*(1-u)**.8*(.5+.5*min(1,u*4+(f<.3)))+.001,lambda u:HX('fffbea')*(1-u)**1.5+HX('ff8a2a')*(1-(1-u)**1.5)),8))
        r_=.085*B*(1-.75*f);o.append((*M.tube([m+d*.05*B+h*r_*y for y in np.linspace(-1,1,9)],lambda u:r_*np.sqrt(max(.02,1-(2*u-1)**2)),lambda u:HX('ffffff')),8))
        o.append((*M.tube([m,m+d*.25*B,m+d*.6*B],lambda u:.05*B*(1-u)*(1-.5*f)+.003,lambda u:HX('ffffff')*(1-u)+HX('ffb84a')*u),8))
    if .02<=a<.30:     # 飛び散る火の粉
        R=np.random.default_rng(3);s=unit(np.cross(d,V(.05,1,.02)));h=np.cross(s,d);e=1-a/.30
        for j in range(12):w=unit(d*R.uniform(.2,1.4)+s*R.normal()*.8+h*R.normal()*.8);b=m+w*B**.5*(.12+1.5*a*R.uniform(.5,1.2))-V(0,1.6*a*a,0);o.append((*M.tube([b,b+w*.05*e],lambda u:.007*e*(1-u)+.001,lambda u:HX('fff0b0')*(1-u)+HX('ff7a2a')*u),8))
    if .04<=a<.75:
        for j,r in enumerate(SMK):
            l=.115*(.7+.3*B if B>=1 else B)*min(1,(a+.05)/.25)*(1-a/.8)*(1+.25*r[0]);c=m-d*0+V(-.10,.05,-1)*(.10+.35*(1-np.exp(-a*5))*(j/9))+r*.055*(1+a*2)+V(0,.30*a,0)
            if l>.012:o.append((*M.tube([c+V(0,l*y,0) for y in np.linspace(-1,1,9)],lambda u,l=l:l*np.sqrt(max(.02,1-(2*u-1)**2)),lambda u:HX('d9d4e4')*(.86+.14*u)),8))
    return o
CHEEK=float(os.environ.get('CHEEK',.3)) if 'os' in globals() else .3
for q in v.MS:     # チークだけを薄くする(目の下から頬の、肌より赤い所)
    if 'Face_00_SKIN' in q['nm']:
        a=v.TX[q['t']];y,x=np.mgrid[:a.shape[0],:a.shape[1]]*1024/a.shape[0];z=V(.996,.945,.894);w=sum(np.clip(1.6-np.hypot((x-c)/150,(y-655)/105),0,.6)/.6 for c in(345,680)).clip(0,1)*np.clip((y-592)/14,0,1);n=z+(a[...,:3]-z)*CHEEK;a[...,:3]=a[...,:3]*(1-w[...,None])+n*w[...,None]
M.extras=extras;M.RIM=np.array([.24,.18,.32]);M.IVORY=False
for q in v.MS:     # 脚は黒いタイツで覆う(回った時に肌が見えないように)
    if q['id']==1:q['sock']=q['v'][q['f']].mean(1)[:,1]<v.P0[ID['C_Hips']][1]+4
def run(a):
    D,want=a;g=v.Rig();g.kh=.05;g.bend=.1;g.sbend=.86;i=0;n=int(END*FPS)
    for j in range(int(-1.2/DT),int(END/DT)+1):
        t=j*DT
        if j%2==0 or t>=i/FPS:P=k.bones(at(max(0,t)))
        R,X=g.sway(dict(enumerate(P[0])),dict(enumerate(P[1])))
        if i<n and t>=i/FPS-1e-6:
            if i in want:k.CUR[:]=[(R,X)];M.export(at(max(0,t)),t,f'{D}/f_{i:03d}')
            i+=1
def ps(a):Image.fromarray(M.post(a,'f')).save(a+'.png')
if __name__=='__main__':
    T3,D,*w=ARG;os.makedirs(D,exist_ok=True);w=[int(x) for x in w] or list(range(int(END*FPS)));F=[f'f_{i:03d}' for i in w]
    for i,a in v.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    json.dump([[n,[['f',1280,1536]],None] for n in F],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS)
    with Pool(4) as P:P.map(run,[(D,set(w[i::4])) for i in range(4)]);k.subprocess.run(['node',D+'/r.js',T3,D],check=True);P.map(ps,[f'{D}/{n}' for n in F])
