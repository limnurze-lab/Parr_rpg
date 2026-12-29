"""大鎌の子(デザインは未確定の試作)。CC0のドレス(Darkness_Shibu)を黒・銀・深紫に塗り替え、裾を裂いてスリットを入れ、銀髪・ヴェール・大鎌を足す
使い方: LOOK=reaper VITA=Darkness_Shibu.vrm BODY=素体.glb ... python3 dress.py ..."""
import numpy as np
from scipy.ndimage import gaussian_filter as GF
HX=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],float)/255
V=lambda *a:np.array(a,float);unit=lambda v:v/(np.linalg.norm(v)+1e-9);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
INK,VIO,LAV,SIL,BONE,HAI,HAD,GLO=[HX(c) for c in('221b36','5a3692','8a63c4','c8c9de','efe8d8','eceaf6','9d98bd','b98cff')];HEAD=1.10
def paint(a,mt):
    c=a[...,:3];y=c@V(.3,.59,.11);y=GF(y,4)*.8+y*.2;R,G,B=[c[...,k] for k in range(3)];al=a[...,3].copy()
    if 'Tops' in mt:
        t=ss(.10,.70,y)[...,None];o=INK+(VIO-INK)*np.clip(t*1.7,0,1);o=o+(LAV-o)*np.clip(t*1.7-1.05,0,1)*.8;red=ss(.05,.13,R-np.maximum(G,B))[...,None];o=o*(1-red)+(VIO*.35+LAV*.65)*red;cream=((R>B+.08)&(y>.42))[...,None];o=np.where(cream,BONE,o)
    elif 'Shoes' in mt:o=INK+(SIL-INK)*ss(.30,.75,y)[...,None]
    else:
        dark=y<.50;al=np.where(dark,al,0);o=INK*1.15+(VIO-INK)*np.clip((y-.08)/.4,0,1)[...,None]
    return np.dstack([o,al])
def hair(a):y=a[...,:3].mean(-1,keepdims=True);return np.dstack([HAD+(HAI-HAD)*np.clip((y-.45)/.45,0,1),a[...,3]])
def split(q,n):   # 三角形を細かく分ける(切り抜きをきれいにするため)
    for _ in range(n):
        f=q['f'];e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);u,iv=np.unique(e,axis=0,return_inverse=True);iv=iv.ravel();N=len(q['v']);m=N+iv.reshape(3,-1).T
        J=len(q['J']);w=np.zeros((N,J));np.add.at(w,(np.arange(N)[:,None],q['j']),q['w']);w=np.vstack([w,w[u].mean(1)]);j=np.argsort(-w,1)[:,:4];q['j']=j;q['w']=np.take_along_axis(w,j,1);q['w']/=q['w'].sum(1,keepdims=True)
        for k in('v','uv'):q[k]=np.vstack([q[k],q[k][u].mean(1)])
        a,b,c=f.T;x,y,z=m.T;q['f']=np.vstack([np.c_[a,x,z],np.c_[x,b,y],np.c_[z,y,c],np.c_[x,y,z]])
def cut(CL):
    for q in CL:
        if 'Tops' not in q['mt']:continue
        split(q,2);v=q['v'][q['f']].mean(1);sk=(v[:,1]<.93)&(abs(v[:,0])<.33);an=np.degrees(np.arctan2(v[:,0],v[:,2]));t=np.clip((.94-v[:,1])/.30,0,1)
        hem=.635+.075*abs(((an/360*17)%1)*2-1)**1.4*(.6+.4*np.sin(an*.13));sl=sk&(abs(an-72)<4+34*t**.75)&(v[:,1]<.93);q['f']=q['f'][~(sl|sk&(v[:,1]<hem))]
def finish(CL,H,M,W,keep):
    """腰は黒い服、太ももは肌、ひざ上から黒いストッキング"""
    for q in CL:
        if 'Body' in q['mt'] and not q['shoe']:Y=q['x'][q['f']].mean(1)[:,1];q['f']=q['f'][~((Y>.655)&(Y<.86))]
        if 'Tops' in q['mt']:
            x,y=q['x'][:,0],q['x'][:,1];sk=(y<1.02)&(abs(x)<.42);lg=ss(1.0,.62,y)*.55*sk;R=ss(-.09,.09,x);w=q['W'];hp=np.zeros(len(H.BN));hp[H.IX['C_Hips']]=1;w[sk]=hp
            w[sk]*=(1-lg[sk])[:,None];w[sk,H.IX['R_UpperLeg']]+=lg[sk]*R[sk];w[sk,H.IX['L_UpperLeg']]+=lg[sk]*(1-R[sk]);q['sk']=sk
    M.RIM=V(.34,.27,.44);M.TRAIL=(1.06,.34,1.10,'7d4fd6')     # 暗い服が背景に沈まないように縁を明るく
    H.PIECES.clear();c=H.v0[H.F0].mean(1);arm=W[:,[i for i,k in enumerate(H.BN) if 'Arm' in k or 'Hand' in k or k[2:5] in('Mid','Ind','Rin','Lit')]].sum(1)[H.F0].mean(1)>.5;x,Y,z=c.T
    hand=W[:,[i for i,k in enumerate(H.BN) if 'Hand' in k or k[2:5] in('Mid','Ind','Rin','Lit')]].sum(1)[H.F0].mean(1)>.4;foot=(H.v0[:,1]<.13)[H.F0].any(1);head=(H.v0[:,1]>1.715)[H.F0].any(1);col=np.tile(H.SKIN,(len(c),1));ID=np.ones(len(c),int);body=~arm&(Y>.80)&(Y<1.50);col[body]=INK*1.1;ID[body]=2;sl=arm&~hand;col[sl]=INK*1.3;ID[sl]=2;st=~arm&(Y<.672);col[st]=INK*1.2;ID[st]=2;lace=~arm&(Y>.652)&(Y<.682);col[lace]=SIL;ID[lace]=2
    for i in(1,2):m=(ID==i)&~foot&~head&(keep|body|lace|sl);H.add(H.v0,H.F0[m],col[m],W,i)
def caps(P,H):
    hp=P['H']+V(0,-.05,0);R=P['Rh'];J=lambda k:P['T']['J_Bip_'+k][2];c=[(hp+R@V(-.055,.045,.022),hp+R@V(.055,.045,.022),.128,.128,1)]
    for n in 'LR':c+=[(J(n+'_UpperLeg'),J(n+'_LowerLeg'),.098,.072,1),(J(n+'_LowerLeg'),J(n+'_Foot'),.068,.045,1)]
    return c
def drape(q,x,P,H,M):
    if 'sk' in q:x=x.copy();x[q['sk']]=M.push(caps(P,H),x[q['sk']],.014)
    return x
def scythe(g,d,flat,M):
    s=-unit(flat-d*(flat@d));n=np.cross(d,s);o=[];tp=g+d*.98
    o.append((*M.tube([g-d*.72,g-d*.2,g+d*.4,g+d*1.02],lambda u:.0155,lambda u:INK*1.5 if int(u*22)%5 else SIL*.8),3))
    T=np.linspace(0,1,34);C=[];E=np.array([-1,-.62,-.30,.02,.45,1.]);v=np.zeros((2,34,6,3))
    for i,t in enumerate(T):
        a=.05+t*1.22;c=tp+s*(.80*np.sin(a)/np.sin(1.27)-.10)+d*(.02+.62*(np.cos(a)-1)+.06*np.sin(t*3.1));tn=unit(s*np.cos(a)*1.0-d*np.sin(a)*.78);up=unit(d-tn*(d@tn));w=.112*(1-t)**.62*(1+.25*np.sin(min(1,t*4)*np.pi))+.002
        for j,e in enumerate(E):
            for k,sg in enumerate((1,-1)):v[k,i,j]=c+up*e*w+n*sg*.016*(1-abs(e)**2)*(1-t*.7)
    co=[SIL*1.12,HX('f7f5ff'),GLO,VIO*.9,INK*1.4]   # 内側の刃は白、間に紫の光、背は黒
    for k in(0,1):vv,f,c=grid(v[k],lambda i,j:np.clip(co[j],0,1));p=M.smooth(vv,f,np.zeros((len(vv),3)));o.append((p[0],p[1],np.repeat(c,3,0),3))
    for a,l in((.35,.20),(.95,.17),(1.55,.13),(-.35,.14)):dr=-s*np.cos(a)+d*np.sin(a);o.append((*M.tube([tp-s*.01,tp+dr*l*.6-d*.01,tp+dr*l+d*.02],lambda u:.020*(1-u)**.7+.002,lambda u:BONE*(1-.15*u)),3))   # 骨の飾り
    p,nn,m=M.mesh([(tp-d*.05,tp+d*.03,.030,.034,1)],.002);o.append((p,nn,np.tile(BONE,(len(p),1)),3));o.append((*M.tube([g-d*.72,g-d*.80,g-d*.90],lambda u:.022*(1-u)+.001,lambda u:SIL),3));return o
def grid(g,cf):
    a,b=g.shape[:2];f=[];c=[]
    for i in range(a-1):
        for j in range(b-1):k=i*b+j;f+=[[k,k+1,k+b],[k+1,k+b+1,k+b]];c+=[cf(i,j)]*2
    return g.reshape(-1,3),np.array(f),np.array(c)
def extras(P,ph,H,M):
    q=P['q'];dy=P['dy'];Rh=P['Rh'];out=scythe(P['grip']-P['d']*q.get('slide',0),P['d'],P['flat'],M);hp=P['H']+V(0,-.05,0);X=Rh@V(1,0,0);cap=caps(P,H);h=lambda x,y,z:hp+Rh@V(x,y,z)
    cl={k:[V(*x)+dy for x in q['cloth'+k]] for k in 'LR'};mid=[(a+b)/2 for a,b in zip(cl['L'],cl['R'])];ex=lambda l,k:l+[l[-1]+(l[-1]-l[-2])*k]
    tl=lambda x,k,m:ex([h(x*.8,.130,.125-abs(x)*.3),h(x,.03,.215-abs(x)*.3)]+[a*(1-m)+b*m+Rh@V(x*.6,0,.05) for a,b in zip(cl[k],mid)],2.0)
    def rag(seed,c0,c1):
        y=np.where(np.arange(9)%2,0,np.random.default_rng(seed).uniform(.35,1,9))
        def cf(u,a):
            e=1-.24*np.interp(a,np.linspace(-1,1,9),y)
            if u>e:return None
            c=c0+(c1-c0)*ss(.35,1,u);c=c*(.72 if np.sin(a*7+u*3+seed)>.5 else 1);return SIL*.85 if e-u<.022 or abs(a)>.93 else c
        return cf
    for x,k,m,L,sd,w in((0,'L',1.,.92,2,.10),(-.13,'L',.15,.84,5,.075)):out.append((*H.panel(tl(x,k,m),X,lambda u,w=w:w+.055*u,L,cap,rag(sd,INK*1.2,VIO*1.15),ph+sd,gap=.045),2))
    # 長い銀髪: 背中へまっすぐ落ちる
    A,o_,t=P['T']['J_Bip_C_Head'];hh=lambda x,y,z:t+A@V(x,y,z);K=[V(*x)+dy for x in q['hair']];K=[k-K[0] for k in K];sd=unit(A@V(1,0,0)*V(1,.2,1))
    for i in range(34):
        a=(i/33*2-1);le=[1,.82,.93,.74,.97,.86,.90,.70][i%8];r0=hh(a*.088,.165-.05*abs(a),.045+.075*np.sqrt(max(0,1-a*a)));r1=hh(a*.108,.03,.055+.080*np.sqrt(max(0,1-a*a)));L=[hh(a*.05,.235,.02),r0,r1]
        for j,k in enumerate(K[1:]):tt=(j+1)/4;L.append(r1+k*V(.75,.78,.75)*1.0+sd*a*(.05+.05*tt)+V(0,.0,.03+.03*tt)+sd*.018*np.sin(ph+j*1.5+i)*tt)
        L=M.spline(L,6);L=L[:max(8,int(len(L)*le))];c0=HAD+(HAI-HAD)*[.35,.9,1.,.6,.85][i%5];out.append((*M.tube(L,lambda u,m=.022 if i%3 else .015:m*np.sin(np.pi*min(1,.25+u*.75))**.7+.001,lambda u,c0=c0:c0*(1-.0*u)+(LAV-c0)*.45*ss(.7,1,u)),4))
    # 短いヴェール: 頭の後ろを包んで肩まで。縁は銀
    U=np.linspace(-1,1,31);g=np.zeros((22,31,3))
    for i,u in enumerate(np.linspace(0,1,22)):
        for j,a in enumerate(U):
            th=a*(1.35+.10*u);yy=.262-.055*(1-np.cos(a*1.2))*(1-u)-.50*u;r=.098+.055*np.sin(min(1,u*2.2)*np.pi/2)+.045*u;g[i,j]=hh(np.sin(th)*r*1.02,yy+.0,.028+np.cos(th)*r+.006*np.sin(a*9)*u)
    y=np.abs(((U*3.5)%1)*2-1)
    vv=[];f=[];c=[]
    for i in range(21):
        for j in range(30):
            e=(1-.50*abs(U[j])**1.2)-.05*y[j]
            if i/21>e:continue
            k=i*31+j;f+=[[k,k+1,k+31],[k+1,k+32,k+31]];c+=[SIL if i<1 or j in(0,29) or i/21>e-.055 else INK*1.35+(VIO-INK)*.55*max(0,np.sin(U[j]*9+.8))]*2
    f=np.array(f);p=M.smooth(g.reshape(-1,3),f,np.zeros((31*22,3)));out.append((p[0],p[1],np.repeat(np.array(c),3,0),2))
    for k,(a,l) in enumerate(((-.9,.085),(-.45,.115),(0,.15),(.45,.115),(.9,.085))):b=hh(np.sin(a)*.085,.245-.03*a*a,-.005);dr=unit(A@V(np.sin(a)*.6,1,.12));out.append((*M.tube([b-dr*.01,b+dr*l*.5,b+dr*l],lambda u:.0115*(1-u)**.6+.0015,lambda u:SIL+(BONE-SIL)*u),3))   # 銀の冠
    return out
