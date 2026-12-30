"""銃の子(試作): マスケット銃を片手で回しながら舞い、そのまま構えて撃つ。体と足は KayKit(CC0) の回転斬り・構え・射撃、足すのは「片手を上げて銃を回す」所だけ
WHOLE=全身のVRM PAINT=0 LEG=0 MOTION=anim7 (ほか kama.py と同じ) python3 juu.py three.min.js 出力先 [コマ番号 ...]"""
import sys;ARG=sys.argv[1:];sys.argv=sys.argv[:1]
import kama as k,anim6 as A
from kama import np,M,v,ID,DT,Pool,json,os,Image
from vita import V,unit,rot,HX,slerp
from mocap import euler
WOOD,DARK,SIL,GOLD=HX('4a2a26'),HX('231a24'),HX('c9c6d8'),HX('d9b45c');FPS=24;END=3.5
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def musket(g,d,up):
    """g=握り d=銃口の向き up=上。黒い木の銃床、銀の銃身と帯、銃口の下に十字"""
    u=unit(up-d*(up@d));s=np.cross(d,u);p=lambda a,b=0,c=0:g+d*a+u*b+s*c;o=[];t=lambda L,r,c,i=3:o.append((*M.tube(L,r,c),i))
    t([p(.02,.030),p(.5,.030),p(1.02,.030)],lambda x:.0150+.004*(x>.97),lambda x:SIL*(1 if int(x*40)%13 else .6))
    t([p(-.06,-.002),p(.3,.0),p(.80,.004)],lambda x:.023-.006*x,lambda x:WOOD,2)
    for b in np.linspace(-.6,1,5):t([p(-.05,-.005),p(-.20,-.035+b*.012),p(-.44,-.075+b*.052)],lambda x:.021+.006*x,lambda x:WOOD if x<.93 else SIL,2)     # 銃床
    for a in(.16,.42,.68,.80):t([p(a-.014,.012),p(a+.014,.012)],lambda x:.031,lambda x:GOLD)
    t([p(-.02,.045,.014),p(.03,.085,.014),p(.075,.070,.014)],lambda x:.011,lambda x:SIL);t([p(-.02,-.03),p(.02,-.062),p(.08,-.03)],lambda x:.006,lambda x:GOLD)
    t([p(.92,.01),p(.92,-.12)],lambda x:.009,lambda x:SIL);t([p(.92,-.045,-.04),p(.92,-.045,.04)],lambda x:.009,lambda x:SIL);return o
def blend(a,b,w):
    if w<=0:return a
    if w>=1:return b
    q=dict(a)
    for c in('hipR','chestR','headR'):q[c]=tuple(euler(slerp(rot(*a[c]),rot(*b[c]),w)))
    for c in('hip','chest','handR','handL','grip','footR','footL','elbR','elbL','kneeR','kneeL','toeR','toeL','sword','flat'):x=V(*a[c])*(1-w)+V(*b[c])*w;q[c]=tuple(unit(x) if c in('elbR','elbL','kneeR','kneeL','toeR','toeL','sword','flat') else x)
    q['slide']=a['slide']*(1-w)+b['slide']*w;q['two']=(a if w<.5 else b).get('two',False);return q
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
T0,T1,N=.42,1.72,2     # 回り始め, 回り終わり, 回る数
def dance(t):
    u=np.clip((t-T0)/(T1-T0),0,1);w=u*u*(3-2*u)*.6+u*.4;q=K.pose('2H_Melee_Attack_Spinning',(w*N%1)*.667,x=.02,z=-.06);y=np.radians(-360*N*w);c=V(*q['hip'])+V(*q['chest']);Rc=rot(np.degrees(y),0,0)
    q['hip']=(q['hip'][0]*.35,q['hip'][1]+.07,q['hip'][2]*.35);c=V(*q['hip'])+V(*q['chest'])
    for a in('footR','footL'):q[a]=(q[a][0]*.72,q[a][1]+.05*max(0,np.sin(2*np.pi*(w*N*2+(.5 if a[-1]=='L' else 0)))),q[a][2]*.72)
    ph=np.radians(-360*4*w+60);d=unit(V(np.cos(ph),.20*np.sin(ph+.6),np.sin(ph)))     # 銃は体の2倍の速さで回る
    q=gun(q,d,V(0,1,0),slide=.26,g=c+Rc@V(.13,.60,-.06));q['handL']=tuple(c+Rc@V(-.60,.02,.10));q['elbR']=tuple(unit(Rc@V(.8,.1,.5)));q['elbL']=tuple(unit(Rc@V(-.2,-.6,.5)));return q
FIRE=2.45
def at(t):
    if t<T0+.02:return blend(ready(t),dance(t),ss(.20,T0+.02,t))
    if t<T1-.10:return dance(t)
    r=lambda t:np.exp(-(t-FIRE)*5.5)*min(1,(t-FIRE)/.035) if t>FIRE else 0
    if t<FIRE:return blend(dance(t),aim(t),ss(T1-.10,T1+.22,t))
    return blend(aim(t,r(t)),ready(t),ss(2.95,3.35,t))
SMK=[np.random.default_rng(i).normal(0,1,3) for i in range(9)]
def extras(P,ph):
    t=ph;d=P['d'];g=P['grip']-d*P['q'].get('slide',0);o=k.CUR.pop()+musket(g,d,P['flat']);m=g+d*1.05;a=t-FIRE
    if 0<=a<.085:
        for j in range(8):
            z=j*np.pi/4;s=np.cross(d,V(0,1,0));w=unit(d*(1.1 if j%2 else .4)+s*np.cos(z)+V(0,1,0)*np.sin(z));o.append((*M.tube([m,m+w*(.30 if j%2 else .20)],lambda u:.035*(1-u)+.002,lambda u:HX('fff6d8')*(1-u)+HX('ffb04a')*u),8))
        o.append((*M.tube([m,m+d*.5],lambda u:.06*(1-u)+.004,lambda u:HX('ffffff')*(1-u)+HX('ffd070')*u),8))
    if .04<=a<.75:
        for j,r in enumerate(SMK):
            l=.115*min(1,(a+.05)/.25)*(1-a/.8)*(1+.25*r[0]);c=m-d*0+V(-.10,.05,-1)*(.10+.35*(1-np.exp(-a*5))*(j/9))+r*.055*(1+a*2)+V(0,.30*a,0)
            if l>.012:o.append((*M.tube([c+V(0,l*y,0) for y in np.linspace(-1,1,9)],lambda u,l=l:l*np.sqrt(max(.02,1-(2*u-1)**2)),lambda u:HX('d9d4e4')*(.86+.14*u)),8))
    return o
M.extras=extras;M.RIM=np.array([.24,.18,.32]);M.IVORY=False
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
