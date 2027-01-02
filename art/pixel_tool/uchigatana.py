"""刀(刀身・はばき・鍔・柄)と鞘のメッシュ。刀身と鞘は同じ円弧の上に作るので、どこまで納めても曲線が一致する
刀の座標: 原点=鯉口が当たる面(鍔の刃側), d=柄から切先への向き, s=刃の向き。向きは右手の骨だけから決まり、カメラには依存しない"""
import numpy as np
V=lambda *a:np.array(a,float);unit=lambda v:v/(np.linalg.norm(v)+1e-12)
HX=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],float)/255
R0=3.2;LB,LS=.80,.84           # 反りの半径, 刀身と鞘の長さ(m)
WB,TB=.044,.012                # 身幅, 重ね(ドット絵で読めるよう、実物より少し広い)
GAP=.0025;WALL=.004            # 鞘の内側のすき間, 鞘の肉厚
EDGE,HAMON,RIDGE,MUNE=.60,.34,-.24,-.40     # 断面の位置(身幅を1として、+が刃側)。稜線は峰寄り、峰は平ら
COL=dict(ha=HX('ffffff'),ji=HX('b9bdd6'),shinogi=HX('6d6c92'),mune=HX('3d3a5c'),habaki=HX('d9a441'),tsuka=HX('eceaf2'),ito=HX('2a2136'),kin=HX('d9a441'),saya=HX('2b2234'),shu=HX('c8261e'))
def frame(P):     # 右手の骨 → 刀の置き方。柄は手のひらを通り、刃は指の付け根の向き(手首から遠い側)を向く
    d=P['d'];A=P['T']['J_Bip_R_Hand'][0];s=A@V(1,0,0);s=unit(s-d*(s@d));return P['grip']+d*(P['q'].get('hold',0)+.10),d,s
def arc(F,l):     # 円弧の上の点と、そこでの(進む向き, 刃の向き)
    o,d,s=F;a=l/R0;return o+d*R0*np.sin(a)-s*R0*(1-np.cos(a)),d*np.cos(a)-s*np.sin(a),s*np.cos(a)+d*np.sin(a)
def section(l,L=LB,gap=0.):     # 刀身の断面 [(刃の向き, 厚みの向き)]。刃→片面→峰→もう片面
    w=WB*(1-.22*l/L);t=TB*(1-.25*l/L);k=np.clip((L-l)/.055,0,1);e=MUNE*w+(EDGE-MUNE)*w*np.sin(k*np.pi/2)**.75;c=lambda x:min(x*w,e)
    r=c(RIDGE);h=c(HAMON);y=lambda x:t/2*(e-x)/max(e-r,1e-6);m=MUNE*w
    p=[(e+gap*1.5,0),(h,y(h)+gap),(r,y(r)+gap),(m-gap,t*.36*min(1,k*4)+gap)];return p+[(x,-y_) for x,y_ in p[:0:-1]]
def sweep(F,ls,sec,col,cap=True):
    n=np.cross(F[1],F[2]);P=[];C=[]
    for l in ls:c,t,s=arc(F,l);P.append([c+s*x+n*y for x,y in sec(l)])
    P=np.array(P);m=P.shape[1];T=[]
    for i in range(len(ls)-1):
        for j in range(m):a,b,c_,d_=P[i,j],P[i,(j+1)%m],P[i+1,(j+1)%m],P[i+1,j];T+=[(a,b,c_),(a,c_,d_)];C+=[col((ls[i]+ls[i+1])/2,j)]*2
    if cap:
        for i in(0,-1):
            o=P[i].mean(0)
            for j in range(m):T.append((o,P[i,j],P[i,(j+1)%m]));C.append(col(ls[i],-1))
    return finish(np.array(T),np.array(C),F,n)
def finish(T,C,F,n):
    N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-15;return T.reshape(-1,3),np.repeat(N,3,0),np.repeat(C,3,0),3
SEC=['ha','ji','shinogi','mune','shinogi','ji','ha']
def blade(F):
    ls=np.r_[np.linspace(0,LB-.06,16),LB-.06+.06*np.sin(np.linspace(0,1,8)[1:]*np.pi/2)]
    return [sweep(F,ls,section,lambda l,j:COL[SEC[j]] if j>=0 else COL['mune']),sweep(F,[0,.028],lambda l:section(0,gap=.0018),lambda l,j:COL['habaki'])]
ell=lambda a,b,o=0,k=12:[(o+a*np.cos(x),b*np.sin(x)) for x in np.arange(k)*2*np.pi/k]
def straight(F,ls,sec,col):     # 柄と鍔(まっすぐな部分)
    o,d,s=F;n=np.cross(d,s);P=np.array([[o+d*l+s*x+n*y for x,y in sec(l)] for l in ls]);m=P.shape[1];T=[];C=[]
    for i in range(len(ls)-1):
        for j in range(m):a,b,c_,d_=P[i,j],P[i,(j+1)%m],P[i+1,(j+1)%m],P[i+1,j];T+=[(a,b,c_),(a,c_,d_)];C+=[col((ls[i]+ls[i+1])/2)]*2
    for i in(0,-1):
        q=P[i].mean(0)
        for j in range(m):T.append((q,P[i,j],P[i,(j+1)%m]));C.append(col(ls[i]))
    return finish(np.array(T),np.array(C),F,n)
def hilt(F):     # 柄(楕円の断面で、長い方が刃と峰の向き)・巻き・鍔・柄頭
    o=[straight(F,[-.250,-.009],lambda l:ell(.0175,.0130),lambda l:COL['tsuka'])]
    for i in range(8):a=-.232+i*.0285;o.append(straight(F,[a,a+.0145],lambda l:ell(.0192,.0147),lambda l:COL['ito']))
    return o+[straight(F,[-.009,-.002],lambda l:ell(.040,.036),lambda l:COL['kin']),straight(F,[-.262,-.246],lambda l:ell(.0205,.0160),lambda l:COL['kin'])]
def saya(F,out=0.):     # 鞘。刀と同じ円弧の、鯉口が out だけ離れた所から始まる
    a=WB*(EDGE-MUNE)/2+GAP+WALL;b=TB/2+GAP+WALL;c=WB*(EDGE+MUNE)/2;ls=out+np.r_[0,.045,np.linspace(.08,.17,3),np.linspace(.25,LS-.05,9),LS]
    return [sweep(F,ls,lambda l:ell(a,b,c,16),lambda l,j:COL['kin'] if l-out<.045 or l-out>LS-.05 else COL['shu'] if .12<l-out<.17 else COL['saya'])]
def cavity(F,out=0.):     # 鞘の内側の空洞(検証用)。刀身の断面を、すき間の分だけ広げた形
    return sweep(F,out+np.linspace(0,LB+.004,24),lambda l:section(min(max(l-out,0),LB-.02),gap=GAP),lambda l,j:COL['shu'])
def worn(m,d,up):     # 腰に差した鞘: 刃を上に向けて差す
    s=unit(up-d*(up@d));return (m,d,s)
