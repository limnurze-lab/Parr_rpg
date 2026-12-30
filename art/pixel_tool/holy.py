"""大剣の聖騎士(デザインは未確定の比較用)。服のない共通の素体に、骨・服・鎧・髪・腰布・大剣をプログラムで付ける
使い方: BODY=素体.glb UAL2=.. KK=.. MOTION=anim6 python3 holy.py three.min.js 作業フォルダ [コマ名_番号 ...] [--cine]
素体のファイルは公開リポジトリに置かない"""
import os,json,struct,numpy as np
import vita as M
from vita import V,unit,HX,spline,smooth,tube,push,mesh,rot
SKIN,CR,CRD,CRL,IV,GO,GD,PA,HA,HB=[HX(c) for c in('f7d5c6','a3172a','640d22','c9323c','f6eedd','d9a24b','8c5a2b','ffe9ae','efe3c4','c9b48c')]
M.WD.update(hip=1.12,th=1.22,sh=1.15,head=1.0)   # 脚を伸ばした分だけ太さも足し、素体の本来の太さを保つ
M.IVORY=True;M.HAIRHI='fffdf2';M.BLACK=HX('6b1226');M.GOLD_=GO;M.GLOW=HX('ffd976')
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def load():
    b=open(os.environ['BODY'],'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    def acc(i,c,t):a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];return np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    p=j['meshes'][0]['primitives'][0];ty={5125:'<u4',5123:'<u2'}[j['accessors'][p['indices']]['componentType']];v=acc(p['attributes']['POSITION'],3,'<f4').astype(float)*[-1,1,-1];v[:,1]-=v[:,1].min()
    return v,acc(p['indices'],1,ty).reshape(-1,3).astype(int)
SIRO=None
if os.environ.get('SIRO'):   # CC0のしろいの素体を使う。骨と重みは素体に入っている物をそのまま使う
    M.WD.update(hip=1.0,th=1.08,sh=1.02,head=.87)   # 胴が短い素体なので、その分だけ頭と腰回りを戻して大人の頭身を保つ
    import siroino;_v,F0,_J,_W=siroino.load();_y=_v[:,2].min();_s=1.585/(_J['C_Neck'][1]-_y);v0=np.stack([-_v[:,0],_v[:,2]-_y,_v[:,1]],1)*_s;SIRO={k:(p-V(0,_y,0))*[-1,1,-1]*_s for k,p in _J.items()}
else:v0,F0=load()
ctr=lambda Y,sg,lo=.16:(lambda q:np.array([(q[:,0].min()+q[:,0].max())/2,Y,(q[:,2].min()+q[:,2].max())/2]))(v0[(abs(v0[:,1]-Y)<.006)&(v0[:,0]*sg>lo)])
RJ={'C_Hips':V(0,1.0,0),'C_Spine':V(0,1.10,.01),'C_Chest':V(0,1.25,.02),'C_UpperChest':V(0,1.38,.03),'C_Neck':V(0,1.585,.045),'C_Head':V(0,1.66,.03)};RR={};O={}
TB=unit(V(0,-.51,-.86)) if SIRO is None else unit(SIRO['R_ToeBase']-SIRO['R_Foot'])
if SIRO:RJ={**SIRO,'C_UpperChest':SIRO['C_Chest']*.55+SIRO['C_Neck']*.45}
for n,sg in() if SIRO else(('R',1),('L',-1)):
    e=ctr(1.285,sg,.25);w=ctr(1.10,sg,.35);ua=V(.178*sg,1.485,ctr(1.42,sg)[2]);d=unit(e-ua);hd=unit(V(.42*sg,-.9,-.05));l1=np.linalg.norm(e-ua);l2=np.linalg.norm(w-e);ex=V(sg,0,0)
    def al(a):x=np.cross(a,ex);c=a@ex;K=np.array([[0,-x[2],x[1]],[x[2],0,-x[0]],[-x[1],x[0],0]]);return np.eye(3)+K+K@K/(1+c)
    RJ[n+'_Shoulder']=V(.05*sg,1.53,.04)
    for b,j,t,D in(('UpperArm',ua,ua,d),('LowerArm',e,ua+ex*l1,unit(w-e)),('Hand',w,ua+ex*(l1+l2),hd)):RJ[f'{n}_{b}']=j;O[f'{n}_{b}']=t;RR[f'{n}_{b}']=al(D)
    for fi in('Index','Middle','Ring','Little'):
        for i,l in((1,.075),(2,.105),(3,.128)):k=f'{n}_{fi}{i}';RJ[k]=w+hd*l;O[k]=O[n+'_Hand']+ex*l;RR[k]=al(hd)
    RJ[n+'_UpperLeg']=V(.092*sg,.965,.0);RJ[n+'_LowerLeg']=V(.092*sg,.505,.02);RJ[n+'_Foot']=V(.080*sg,.0985,.050);RJ[n+'_ToeBase']=RJ[n+'_Foot']+TB*.15
for k in RJ:O.setdefault(k,RJ[k]);RR.setdefault(k,np.eye(3))
BN=list(RJ);IX={k:i for i,k in enumerate(BN)};PAR={'C_Spine':'C_Hips','C_Chest':'C_Spine','C_UpperChest':'C_Chest','C_Neck':'C_UpperChest','C_Head':'C_Neck'}
for n in 'LR':PAR.update({n+'_Shoulder':'C_UpperChest',n+'_UpperArm':n+'_Shoulder',n+'_LowerArm':n+'_UpperArm',n+'_Hand':n+'_LowerArm',n+'_UpperLeg':'C_Hips',n+'_LowerLeg':n+'_UpperLeg',n+'_Foot':n+'_LowerLeg',n+'_ToeBase':n+'_Foot'});[PAR.update({f'{n}_{f}{i}':f'{n}_{f}{i-1}' if i>1 else n+'_Hand'}) for f in('Index','Middle','Ring','Little') for i in(1,2,3)]
M.O={'J_Bip_'+k:O[k] for k in BN};M.G=M.Bones([{'name':'J_Bip_'+k} for k in BN],{IX[a]:IX[b] for a,b in PAR.items()})
WT=lambda n,**k:np.tile([k.get(b,0.) for b in BN],(n,1))
def weights(v,f):
    """部位ごとに塗り分けてから、表面に沿ってなじませる"""
    if SIRO:
        W=np.zeros((len(v),len(BN)))
        for k,x in _W.items():W[:,IX[k]]+=x
        u=ss(RJ['C_Chest'][1]+.04,RJ['C_UpperChest'][1]+.05,v[:,1]);c=IX['C_Chest'];W[:,IX['C_UpperChest']]+=W[:,c]*u;W[:,c]*=1-u;return W/W.sum(1,keepdims=True),{}
    x,Y,z=v.T;W=np.zeros((len(v),len(BN)));sg=np.sign(x);b=np.interp(Y,[1.0,1.2,1.35,1.462,1.47,1.58],[.30,.30,.25,.159,.170,.160]);arm=abs(x)>b;tor=~arm&(Y>.955);leg=~arm&~tor
    for k,a,c in(('C_Hips',.9,1.10),('C_Spine',1.10,1.22),('C_Chest',1.22,1.36),('C_UpperChest',1.36,1.59),('C_Neck',1.59,1.67),('C_Head',1.67,3)):W[tor&(Y>=a)&(Y<c),IX[k]]=1
    T={}
    for n,s in(('R',1),('L',-1)):
        m=sg==s;up,e,w=[RJ[f'{n}_{q}'] for q in('UpperArm','LowerArm','Hand')];d1,d2=unit(e-up),unit(w-e);te=((v-e)@unit(d1+d2));tw=(v-w)@unit(d2)
        W[arm&m&(te<0),IX[n+'_UpperArm']]=1;W[arm&m&(te>=0)&(tw<0),IX[n+'_LowerArm']]=1;W[arm&m&(tw>=0),IX[n+'_Hand']]=1;T[n]=(m&arm,(v-e)@d2/np.linalg.norm(w-e))
        W[leg&m&(Y>.505),IX[n+'_UpperLeg']]=1;W[leg&m&(Y<=.505),IX[n+'_LowerLeg']]=1
    import scipy.sparse as sp;from scipy.sparse.linalg import cg
    # 同じ位置の頂点をまとめて、表面のつながりを作る
    u,iv=np.unique(np.round(v,5),axis=0,return_inverse=True);iv=iv.ravel();g=iv[f];E=np.vstack([g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]);N=len(u);A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(N,N)).tocsr();A=((A+A.T)>0).astype(float);L=sp.diags(np.asarray(A.sum(1)).ravel())-A;S=(sp.identity(N)+45*L).tocsr();W1=np.zeros((N,len(BN)));W1[iv]=W
    for c in np.where(W1.any(0))[0]:W1[:,c]=cg(S,W1[:,c],x0=W1[:,c],rtol=1e-4)[0]
    W=np.clip(W1[iv],0,None);W/=W.sum(1,keepdims=True)
    for n in 'LR':
        h=IX[n+'_Hand'];t=(v-RJ[n+'_Hand'])@unit(RJ[n+'_Middle1']-RJ[n+'_Hand']);wh=W[:,h].copy();th=ss(.0,-.02,(v[:,2]-RJ[n+'_Hand'][2]+.03));th=np.where((v[:,2]-RJ[n+'_Hand'][2]<-.045)&(t<.10),0,1)
        c=[1-ss(.065,.085,t)*th,ss(.065,.085,t)*(1-ss(.097,.112,t))*th,ss(.097,.112,t)*(1-ss(.12,.135,t))*th,ss(.12,.135,t)*th]
        for q,k in zip(c,('_Hand','_Middle1','_Middle2','_Middle3')):W[:,IX[n+k]]=wh*q
    return W,T
def nrm(v,f):
    n=np.zeros_like(v);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);[np.add.at(n,f[:,i],fn) for i in range(3)];return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
def hull_r(pts,th):  # 点の外側を包む形を、角度ごとの半径で返す
    from scipy.spatial import ConvexHull
    c=(pts.min(0)+pts.max(0))/2;h=pts[ConvexHull(pts).vertices]-c;r=[]
    for t in th:
        d=V(np.sin(t),np.cos(t));best=0
        for a,b in zip(h,np.roll(h,-1,0)):
            m=np.array([d,a-b]).T
            if abs(np.linalg.det(m))>1e-12:
                s,q=np.linalg.solve(m,a)
                if s>0 and -1e-9<=q<=1+1e-9:best=max(best,s)
        r.append(best)
    return c,np.array(r)
def grid(g,col,close=False):
    a,b=g.shape[:2];f=[];c=[]
    for i in range(a-1):
        for j in range(b if close else b-1):
            q=col(i,j)
            if q is None:continue
            k=(j+1)%b;f+=[[i*b+j,i*b+k,i*b+b+j],[i*b+k,i*b+b+k,i*b+b+j]];c+=[q,q]
    return g.reshape(-1,3),np.array(f),np.array(c,float)
PIECES=[]      # (頂点, 面, 面の色, 骨の重み, 材質)
def add(v,f,c,W,i):PIECES.append((np.asarray(v,float),np.asarray(f),np.asarray(c,float) if np.ndim(c)>1 else np.tile(c,(len(f),1)),W,i))
def soup(p,n,c,W,i):f=np.arange(len(p)).reshape(-1,3);add(p,f,c,W,i)
def build():
    v,f=v0.copy(),F0;W,T=weights(v,f);N=nrm(v,f);x,Y,z=v.T;ax=abs(x);arm=T['R'][0]|T['L'][0]
    disp=np.zeros(len(v));boot=.605-.030*np.exp(-(((ax-.095)/.022)**2))*(z<0);isb=~arm&(Y<boot);disp[isb]=.007
    tv=np.where(T['R'][0],T['R'][1],T['L'][1]);tp=.40-.14*np.exp(-((z-.05)/.03)**2);va=arm&(tv>tp)&(tv<.90);disp[va]=.009+.010*ss(.60,.30,tv[va])+.006*ss(.75,.9,tv[va])
    hl=np.interp(z,[-.11,-.06,-.02,.02,.06,.12],[1.875,1.855,1.79,1.735,1.675,1.655]);hair=~arm&(Y>hl);disp[hair]=.012
    vv=v+N*disp[:,None]
    # 塗り: 面の中心の位置で決める(境目がくっきりする)
    C=v[f].mean(1);cx,cy,cz=C.T;a=abs(cx);bk=cz>.02;fa=arm[f].sum(1)>1;col=np.tile(SKIN,(len(f),1));ID=np.ones(len(f),int)
    def P(m,c,i=2):col[m]=c;ID[m]=i
    shy=np.interp(cy,[1.40,1.46,1.52,1.60],[.30,.150,.128,.10]);dress=~fa&(cy>.765)&(cy<1.605)&(a<shy);P(dress,CR);P(dress&(cy>1.42)&(a>shy-.011),GO,3)
    ow=np.interp(cy,[1.155,1.24,1.40,1.50,1.525],[0,.052,.106,.086,.070]);op=dress&bk&(a<ow)&(cy>1.155)&(cy<1.525);rim=dress&bk&(a<ow+.013)&(cy>1.138)&(cy<1.538)&~op;P(op,SKIN,1);P(rim,GO,3)
    fr=dress&~bk;pw=np.interp(cy,[.7,1.15,1.35,1.58],[.050,.048,.066,.036]);P(fr&(a<pw+.011),GO,3);P(fr&(a<pw),IV)
    P(fr&((a<.007)&(cy>1.40)&(cy<1.52)|(a<.030)&(abs(cy-1.482)<.007)),GO,3);P(dress&(cy<1.0),CRD)
    bt=.605-.030*np.exp(-(((a-.095)/.022)**2))*(cz<0);b_=~fa&(cy<bt);P(b_,IV);P(b_&(cy>bt-.016),GO,3)
    ft=np.where(T['R'][0],T['R'][1],T['L'][1])[f].mean(1);tq=.40-.14*np.exp(-((cz-.05)/.03)**2);g_=fa&(ft>tq)&(ft<.90);P(g_,GO,3);P(g_&((ft<tq+.07)|(ft>.83)),PA*.6+GO*.4,3);P(g_&(abs(ft-tq-.095)<.025)|g_&(abs(ft-.79)<.03),GD,3)
    P(fa&(ft>-.10)&(ft<=tq),CRD*1.15);P(fa&(ft>-.10)&(ft<-.03),GO,3);P(fa&(ft>=.90),CRD*1.15);P(fa&(ft>.90)&(ft<.97),GO,3)
    hh=~fa&(cy>np.interp(cz,[-.11,-.06,-.02,.02,.06,.12],[1.875,1.855,1.79,1.735,1.675,1.655]));w=np.sin(np.arctan2(cx,cy-1.87+.02)*13+cz*20);P(hh,HA,4);col[hh]=HB+(HA-HB)*np.clip(.72+.5*w[hh],0,1)[:,None]
    face=~fa&(cz<-.05);P(face&(a>.018)&(a<.058)&(abs(cy-1.775-.12*(a-.038))<.0065),HX('43222c'),9);P(face&(a>.016)&(a<.060)&(abs(cy-1.802-.18*(a-.03))<.0035),HB*.8,9);P(face&(a<.019)&(abs(cy-1.708)<.0055),HX('c4504f'),9)
    keep=cy>.10
    for i in(1,2,3,4,9):
        m=keep&(ID==i)
        if m.any():add(vv,f[m],col[m],W,i)
    # 短いスカート
    th=np.linspace(0,2*np.pi,72,endpoint=False);YS=np.linspace(1.135,.715,30);R=[];ns=~arm
    for y in YS:c,r=hull_r(v[ns&(abs(Y-y)<.008)][:,[0,2]],th);R.append((c,r))
    r=np.array([q[1] for q in R]);cc=np.array([q[0] for q in R]);r=(np.roll(r,1,1)+2*r+np.roll(r,-1,1))/4
    for i in range(12,30):r[i]=np.maximum(r[i],r[i-1]*.992)     # 下へ行くほど細くしない
    r+=.012+.006*np.linspace(0,1,30)[:,None];g=np.stack([cc[:,None,0]+r*np.sin(th),np.repeat(YS[:,None],72,1),cc[:,None,1]+r*np.cos(th)],2)
    def sc(i,j):
        t=(th[j]+.043)%(2*np.pi);t=min(t,2*np.pi-t)
        return GO if i>=28 or i<1 else GD if i==27 else IV if t>2.80 else GO if t>2.70 else GO if abs(t-.62)<.05 and i>9 else CR
    sv,sf,sc_=grid(g,sc,True);sx,sy=sv[:,0],sv[:,1];lg=ss(.99,.76,sy)*.88;R_=ss(-.07,.07,sx);SW=np.zeros((len(sv),len(BN)));SW[:,IX['C_Hips']]=1-lg;SW[:,IX['R_UpperLeg']]=lg*R_;SW[:,IX['L_UpperLeg']]=lg*(1-R_);sp_=ss(1.06,1.13,sy)*.6;SW*=(1-sp_)[:,None];SW[:,IX['C_Spine']]+=sp_;gm=(abs(sc_-CR).sum(1)>.01)&(abs(sc_-IV).sum(1)>.01)
    add(sv,sf[~gm],sc_[~gm],SW,2);add(sv,sf[gm],sc_[gm],SW,3)
    # 立ち襟
    q=np.linspace(-2.62,2.62,40);g=np.array([[V((.064+.030*u**1.5)*np.sin(t),1.592+u*(.085+.02*np.cos(t)),.040+(.062+.030*u**1.5)*np.cos(t)) for t in q] for u in np.linspace(0,1,9)]);cv,cf,cc_=grid(g,lambda i,j:GO if i>=7 or j<2 or j>36 else CR);add(cv,cf,cc_,WT(len(cv),C_Neck=.6,C_UpperChest=.4),2)
    # 片側だけの肩鎧: 重なった板と、首側に立つ飾り
    e=unit(RJ['L_LowerArm']-RJ['L_UpperArm']);up=unit(V(-.75,.66,0)-e*(V(-.75,.66,0)@e));fw=np.cross(e,up);o=RJ['L_UpperArm']-up*.012;BG=1.16
    def lame(u0,u1,rf,pm,edge,n=9,wt=.55):
        ph=np.linspace(-pm,pm,34);g=np.array([[o+e*(u0+(u1-u0)*k-.030*np.cos(t)*0+.022*(1-abs(t)/pm)*k)+(up*np.cos(t)+fw*np.sin(t))*rf(k)*BG for t in ph] for k in np.linspace(0,1,n)]);a_,b__,c=grid(g,lambda i,j:PA*.7+GO*.3 if i>=n-2 else GD if i==n-3 else GO*.93+PA*.07 if (j//2)%8 else GO*.8);add(a_,b__,c,WT(len(a_),L_UpperArm=wt,L_Shoulder=1-wt),3)
    lame(.150,.225,lambda k:.068+.018*k,1.7,0,8,.95);lame(.095,.170,lambda k:.078+.020*k,1.8,0,8,.85);lame(.045,.118,lambda k:.088+.022*k,1.9,0,8,.7);lame(-.075,.068,lambda k:.036+.078*np.sin(min(1,k*1.15)*np.pi/2)**.8,2.0,0,14,.45)
    ph=np.linspace(-1.35,1.35,26);g=np.array([[o+e*(-.045-.050*k)+(up*np.cos(t)+fw*np.sin(t))*(.060+k*(.040+.110*max(0,1-abs(t)/1.1)**1.3)) for t in ph] for k in np.linspace(0,1,9)]);a_,b__,c=grid(g,lambda i,j:PA*.7+GO*.3 if i>6 else GD if i==6 else GO);add(a_,b__,c,WT(len(a_),L_UpperArm=.15,L_Shoulder=.85),3)
    for n,sg in(('R',1),('L',-1)):
        # 膝当て: 縦長のひし形
        k0=RJ[n+'_LowerLeg'];U=np.linspace(-1,1,21);g=np.zeros((25,21,3))
        for i,b in enumerate(np.linspace(-1,1,25)):
            wd=(1-abs(b))**.8;cy_=k0[1]+(.115*b if b<0 else .085*b)+.0;q_=ctrl(v,cy_,sg)
            for j,u in enumerate(U):t=u*wd*1.25+1e-6;g[i,j]=[q_[0]+np.sin(t)*(q_[2]+.012),cy_,q_[1]-np.cos(t)*(q_[3]+.014)-.020*(1-abs(u))*wd]
        a_,b__,c=grid(g,lambda i,j:PA*.7+GO*.3 if j<2 or j>17 else GD if j in(2,17) else GO if j<10 else GO*.86);add(a_,b__,c,WT(len(a_),**{n+'_UpperLeg':.4,n+'_LowerLeg':.6}),3)
        # ヒールのあるブーツの足
        j=RJ[n+'_Foot'];bl=j+TB*.15;gy=j[1]-.0985;tip=V(bl[0],gy+.022,bl[2]-.070);p,nn,m=mesh([(j+V(0,.03,0),j+V(0,-.012,.008),.044,.043,1),(j+V(0,-.012,.004),bl+V(0,.012,0),.041,.035,1),(bl+V(0,.010,0),tip+V(0,.004,0),.036,.022,1)],.02,.0055);cc_=p.reshape(-1,3,3).mean(1);so=cc_[:,1]<gy+.016;soup(p,nn,np.where(so[:,None],GO,IV),WT(len(p),**{n+'_Foot':1.}),2)
        p,nn,m=mesh([(j+V(0,-.035,.026),V(j[0],gy+.016,j[2]+.034),.026,.017,1)],.004,.0055);soup(p,nn,GO,WT(len(p),**{n+'_Foot':1.}),3)
    # 腰の後ろの大きな十字(腰布の留め具)
    zb=v[(abs(Y-1.14)<.01)&(ax<.02)][:,2].max()+.066
    def plate(P_,th,c,zo=0,W_=dict(C_Hips=.8,C_Spine=.2)):
        P_=np.array(P_);m=P_.mean(0);K=len(P_);vv_=[[a,b,zb+zo-.012] for a,b in P_]+[[a,b,zb+zo+th*.4] for a,b in P_]+[[m[0],m[1],zb+zo+th]];ff=[]
        for i in range(K):j=(i+1)%K;ff+=[[K+i,K+j,2*K],[i,j,K+i],[j,K+j,K+i]]
        vv_=np.array(vv_)[np.array(ff)].reshape(-1,3);add(vv_,np.arange(len(vv_)).reshape(-1,3),c,WT(len(vv_),**W_),3)
    for w_,c,zo in((1.,GD,-.004),(.74,PA*.45+GO*.55,.004)):
        q=lambda l,t:[(-t*w_,0),(-t*1.0*w_,l*.72),(-t*2.0*w_,l*.80),(0,l*(1 if w_==1 else .93)),(t*2.0*w_,l*.80),(t*1.0*w_,l*.72),(t*w_,0)]
        for l,a_ in((.095,0),(.085,90),(.170,180),(.085,270)):r_=np.radians(a_);plate([(x_*np.cos(r_)-y_*np.sin(r_),1.135+x_*np.sin(r_)+y_*np.cos(r_)) for x_,y_ in q(l,.0155)],.016,c,zo)
def ctrl(v,y,sg):
    q=v[(abs(v[:,1]-y)<.008)&(v[:,0]*sg>.01)&(abs(v[:,0])<.25)];a=q.min(0);b=q.max(0);return (a[0]+b[0])/2,(a[2]+b[2])/2,(b[0]-a[0])/2,(b[2]-a[2])/2
if not SIRO:build()
def mats(P):
    A=[];b=[]
    for k in BN:a,o,t=P['T']['J_Bip_'+k];m=a@RR[k];A.append(m);b.append(t-m@RJ[k])
    return np.array(A),np.array(b)
def body(P):return []
def panel(line,side,wf,L,cap,cf,ph,NT=84,NU=37,gap=.016,wave=.016):
    """腰布1枚。cf(先への割合, 横位置)が色を返す。Noneなら切り抜き"""
    l=spline(line,14);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))];l=np.stack([np.interp(np.linspace(0,min(L,t[-1]),NT),t,l[:,i]) for i in range(3)],1);U=np.linspace(-1,1,NU);g=np.zeros((NT,NU,3))
    for i in range(NT):u=i/(NT-1);dn=unit(l[min(i+1,NT-1)]-l[max(i-1,0)]);s=unit(side-dn*(side@dn));nn=np.cross(s,dn);g[i]=l[i]+U[:,None]*s*wf(u)+nn*(wave*np.sin(U*4+ph+u*4)*(.15+u))[:,None]
    g=push(cap,g.reshape(-1,3),gap).reshape(NT,NU,3);v,f,c=grid(g,lambda i,j:cf(i/(NT-1),(U[j]+U[j+1])/2));return smooth(v,f,np.zeros((len(v),3)))[:2]+(np.repeat(c,3,0),)
def extras(P,ph):
    q=P['q'];H,Rh,dy,s=P['H'],P['Rh'],P['dy'],P['s'];A,b=mats(P);out=[]
    for v,f,c,W,i in PIECES:
        m=np.einsum('vk,kij->vij',W,A);x=np.einsum('vij,vj->vi',m,v)+W@b;n=nrm(x,f) if len(x)<len(f)*3 else None
        p=x[f].reshape(-1,3)
        if n is None:e=p.reshape(-1,3,3);fn=np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]);n=np.repeat(fn/(np.linalg.norm(fn,axis=1)[:,None]+1e-12),3,0)
        else:n=n[f].reshape(-1,3)
        out.append((p,n,np.repeat(c,3,0),i))
    out+=[(p,n,c,3) for p,n,c in M.blade(P['grip'],P['d'],P['flat'])]
    # 腰布
    hp=H+V(0,-.05,0);J=lambda k:P['T']['J_Bip_'+k][2];cap=[(hp+Rh@V(-.055,.045,.022),hp+Rh@V(.055,.045,.022),.122,.122,1)]
    for n in 'LR':cap+=[(J(n+'_UpperLeg'),J(n+'_LowerLeg'),.088,.064,1),(J(n+'_LowerLeg'),J(n+'_Foot'),.064,.045,1)]
    h=lambda x,y,z:hp+Rh@V(x,y,z);X=Rh@V(1,0,0);cl={k:[V(*x)+dy for x in q['cloth'+k]] for k in 'LR'};mid=[(a+b_)/2 for a,b_ in zip(cl['L'],cl['R'])];ex=lambda l,k:l+[l[-1]+(l[-1]-l[-2])*k]
    tl=lambda x,k,m,z=.0:ex([h(x*.75,.115,.125-abs(x)*.35+z),h(x,.05,.165-abs(x)*.35+z)]+[a*(1-m)+b_*m+Rh@V(x*.55,0,.02+z) for a,b_ in zip(cl[k],mid)],2.0)
    rag=lambda seed,n:(lambda y:lambda a:np.interp(a,np.linspace(-1,1,2*n+1),y))(np.where(np.arange(2*n+1)%2,0,np.random.default_rng(seed).uniform(.3,1,2*n+1)))
    def long_(seed,n=4,dark=0.):
        rg=rag(seed,n)
        def cf(u,a):
            if u>1-.17*rg(a):return None
            c=CR*(1-dark)+CRD*dark;c=c+(CRD-c)*.55*ss(.45,1.,u);c=c*(.74 if np.sin(a*6.5+u*2.5+seed)>.55 else 1.);return c if abs(a)<.86 else GO if u<.8 else GD
        return cf
    def petal(cc=CRL):
        def cf(u,a):
            e=1-.62*abs(a)**1.15
            if u>e:return None
            return GO if e-u<.055 or abs(a)>.88 else GD if e-u<.080 else (cc*.75+CR*.25)*(.80 if abs(abs(a)-.38)<.09 else 1.)
        return cf
    B2=lambda *a,**k:out.append((*panel(*a,**k),2))
    B2(tl(.0,'L',1.),X,lambda u:.085+.040*u,.80,cap,long_(3,4,.35),ph)
    B2(tl(-.125,'L',.15),X,lambda u:.060+.055*u,.86,cap,long_(5,3),ph+1,gap=.020);B2(tl(.125,'R',.15),X,lambda u:.060+.055*u,.86,cap,long_(8,3),ph+2,gap=.020)
    B2(tl(-.105,'L',.2,.012),X,lambda u:.075+.02*u,.36,cap,petal(CR),ph,gap=.030,wave=.006);B2(tl(.105,'R',.2,.012),X,lambda u:.075+.02*u,.36,cap,petal(CR),ph,gap=.030,wave=.006)
    B2(tl(.0,'L',1.,.02),X,lambda u:.085+.012*u,.42,cap,petal(),ph,gap=.040,wave=.006)
    kf=(J('L_LowerLeg')+J('R_LowerLeg'))/2;fr=[h(0,.140,-.085),h(0,.02,-.118),(h(0,-.16,-.13)*.6+(kf+Rh@V(0,.12,-.12))*.4),h(0,-.36,-.13)*.6+(kf+Rh@V(0,-.08,-.14))*.4]
    def tab(u,a):
        e=1-.16*abs(a)
        if u>e:return None
        return GO if abs(a)>.80 or e-u<.05 or (abs(a)<.10 and .62<u<.90) or (abs(a)<.42 and .72<u<.76) else IV
    B2(fr,X,lambda u:.046+.012*u,.46,cap,tab,ph,gap=.022,wave=.005)
    # 長い一つ結びと金の髪飾り
    a_,o,t=P['T']['J_Bip_C_Head'];hh=lambda x,y,z:t+a_@V(x,y,z);root=hh(0,.232,.085);K=[root+(V(*x)-V(*q['hair'][0]))*V(.8,1.0,.9)+V(0,-.02,.055) for x in q['hair']][1:];K.append(K[-1]+(K[-1]-K[-2])*.35);sd=unit(np.cross(K[-1]-root,V(0,.3,1)));ur=unit(root-hh(0,.10,0))
    hc=lambda u,i:(HX('a98c62')+(HA-HX('a98c62'))*(.30,.85,1.05,.60,.95)[i%5])*(1-.10*np.clip((u-.7)/.3,0,1))+V(.06,.05,.05)*np.exp(-((u-.25-.03*(i%2))/.05)**2)
    for i in range(30):
        an=i*2.4;le=[1,.66,.88,.56,.95,.74,.83,.62,1.04,.70,.91,.52,.79][i%13];r_=(.25+.75*(i%5)/4);L=[root+sd*np.cos(an)*.02,root+ur*.060+sd*np.cos(an)*.024*r_+V(0,0,.025)]
        for j,x in enumerate(K):tt=(j+1)/len(K);x=x-Rh@V(.125*np.sin(np.pi*min(1,tt*.60)),0,0);x=x+V(0,0,.055*tt)+sd*.035*np.sin(tt*5.0+ph*.5);L.append(x+(sd*np.cos(an)*1.1+V(0,.3,.9)*np.sin(an)*.7)*(.020+.060*np.sin(np.pi*min(1,.12+tt*.80)))*r_+sd*.022*np.sin(ph+j*1.6+i)*tt)
        L=spline(L,6);L=L[:max(6,int(len(L)*le))];out.append((*tube(L,lambda u,m=.025 if i%3 else .017:m*np.sin(np.pi*min(1,.22+u*.78))**.8+.0012,lambda u,i=i:hc(u,i)),4))
    for k in(-1,1):L=[hh(k*.075,.185,-.055),hh(k*.100,.12,-.060),hh(k*.095,.03,-.055),hh(k*.080,-.02,-.05)];out.append((*tube(spline(L,5),lambda u:.013*np.sin(np.pi*min(1,.3+u*.7))+.001,lambda u:HA),4))
    p,n,m=mesh([(root-ur*.018,root+ur*.022,.042,.036,1)],.002);out.append((p,n,np.tile(GO,(len(p),1)),3));xa=unit(a_@V(1,0,0));za=unit(np.cross(xa,ur))
    for k in(-1,1):
        for a0,le,w in((1.0,.115,.015),(.50,.095,.014),(.02,.070,.012)):dr=unit(xa*k*np.cos(a0)+ur*np.sin(a0)+za*.25);out.append((*tube([root+dr*.03,root+dr*le*.6,root+dr*le],lambda u,w=w:w*(1-u)**.6+.002,lambda u:GO*(1-u)+PA*u),3))
    return out
M.body=body;M.extras=extras
if __name__=='__main__':M.main()
