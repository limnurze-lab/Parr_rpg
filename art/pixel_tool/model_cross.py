"""衣装案「十字」。黒革・深紅の破れ布・金具・高い位置の一つ結び。骨組みとポーズは model.py と共通(デザインは未確定の試作)"""
import numpy as np
from model import *
from model import sdf as mesh
CLOTH=IVORY   # この案では象牙色の枠を黒布に使う
RAMPS={1:'6a3a4c b0707a e0a898 f8d6c4 fff2e8',2:'08070f 15131f 2a2738 555370 a9a8cc',3:'1a050d 380914 5f101e 8c1c2a c4443e',4:'08070f 14131f 262638 4a4d6c a6aed2',5:'0a0810 171320 272132 3e3650 6a6084',6:'2a1a10 5a3c20 8f6a36 c49a55 f6e0a0',7:'2a2a44 53567a 8d95b8 ccd4e6 ffffff',8:'0a0810 1a1620 302a38 5a5268 9a92ae'}
RIMS={1:'ffc0c8',2:'8a7ae0',3:'ff7080',4:'98a0f0',5:'7a6acc',8:'8a7ae0'}
def field(P,p,k=.02):
    F=np.full(len(p),1.)
    for a,b,r1,r2,_ in P:d=cone(p,a,b,r1,r2);w=np.clip(.5+.5*(F-d)/k,0,1);F=F+(d-F)*w-k*w*(1-w)
    return F
def push(P,p,gap):       # 体にめり込んだ点を表面の外へ出す
    p=p.copy();e=.004
    for _ in range(4):
        d=field(P,p);g=np.stack([field(P,p+np.eye(3)[i]*e)-d for i in range(3)],-1);g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;p+=g*np.maximum(0,gap-d)[:,None]
    return p
def onto(P,p,dr,gap=0.): # 外からdrの向きへ進め、体の表面に載せる。外れた点は一番近い表面へ寄せる
    p=np.array(p,float);tr=np.zeros(len(p));e=.004
    for _ in range(30):s=np.clip(field(P,p)-gap,0,.3-tr)*.9;tr+=s;p+=np.array(dr)*s[:,None]
    for _ in range(5):
        d=field(P,p)-gap;g=np.stack([field(P,p+np.eye(3)[i]*e)-gap-d for i in range(3)],-1);g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;p-=g*np.clip(d,-.05,.05)[:,None]
    return p
def strip(p,r,mat):return [(p[i],p[i+1],r,r,mat) for i in range(len(p)-1)]
def sheet(G,mats,keep):  # 点の格子を布にする
    a,b=G.shape[:2];v=G.reshape(-1,3);f=[];m=[]
    for i in range(a-1):
        for j in range(b-1):
            if keep[i,j]:q=i*b+j;f+=[[q,q+1,q+b],[q+1,q+b+1,q+b]];m+=[mats[i,j]]*2
    f=np.array(f);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);nn=np.zeros_like(v)
    for i in range(3):np.add.at(nn,f[:,i],fn)
    nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;return v[f].reshape(-1,3),nn[f].reshape(-1,3),np.repeat(np.array(m,float),3)
def torn(u,n,seed):      # 破れた裾。0〜1の深さ
    r=np.random.default_rng(seed);x=np.linspace(-1,1,2*n+1);y=np.where(np.arange(2*n+1)%2,0,r.uniform(.35,1,2*n+1));return np.interp(u,x,y)
def cross(c,up,rt,out,s):
    c=c+out*.012;return [(c-up*s*1.5,c+up*s,.004,.015*s/.08,GOLD),(c-rt*s*.62+up*s*.25,c+rt*s*.62+up*s*.25,.012*s/.08,.012*s/.08,GOLD),(c+up*s*.25,c+up*s*.26,.024*s/.08,.024*s/.08,GOLD)]
def blade(g,d,flat):   # 黒と金の十字の大剣
    d=unit(V(*d));s=unit(V(*flat)-d*V(*flat).dot(d));n=np.cross(d,s);out=[]
    def pr(p0,p1,w0,w1,t0,t1,mat,ax=None):
        a,b=ax or(s,n);r=lambda p,w,t:[p+a*w,p+b*t,p-a*w,p-b*t];v=r(p0,w0,t0)+r(p1,w1,t1);f=[]
        for i in range(4):j=(i+1)%4;f+=[[i,j,4+j],[i,4+j,4+i]]
        f+=[[0,2,1],[0,3,2],[4,5,6],[4,6,7]];p,q,m=tri(v,f,mat);fl=np.repeat((q[::3]*(p.reshape(-1,3,3).mean(1)-(p0+p1)/2)).sum(1)<0,3);q[fl]*=-1;out.append((p,q,m))
    pr(g-d*.20,g+d*.12,.018,.020,.018,.020,LEATHER);pr(g-d*.05,g-d*.035,.026,.026,.026,.026,GOLD);pr(g-d*.27,g-d*.225,.004,.040,.004,.032,GOLD);pr(g-d*.225,g-d*.19,.040,.016,.032,.016,GOLD)
    c=g+d*.135
    for k in(-1,1):pr(c,c+s*k*.15+d*.012,.020,.024,.026,.022,GOLD,(d,n));pr(c+s*k*.145+d*.012,c+s*k*.205+d*.03,.046,.003,.022,.006,GOLD,(d,n))
    pr(c-d*.03,c+d*.05,.052,.052,.040,.036,GOLD)
    for k in(-1,1):pr(c+n*k*.036+d*.01,c+n*k*.050+d*.01,.022,.006,.022,.006,RED,(d,s))
    pr(g+d*.17,g+d*.34,.096,.066,.024,.020,GOLD);pr(g+d*.17,g+d*1.02,.066,.080,.018,.014,STEEL);pr(g+d*1.02,g+d*1.28,.080,.002,.014,.002,STEEL)
    pr(g+d*.20,g+d*.90,.030,.022,.0245,.0205,SUIT);x=g+d*.46   # 黒い樋と金の十字
    pr(x-d*.09,x+d*.055,.009,.009,.028,.028,GOLD);pr(x+d*.0-s*.036,x+d*.0+s*.036,.009,.009,.028,.028,GOLD,(d,n));return out
def model(q,ph=0.,trail=None):
    q=lift(dict(q));H=V(*q['hip']);Rh=rot(*q['hipR']);Ch=H+V(*q['chest']);Rc=rot(*q['chestR']);Rn=rot(*q['headR'])
    h=lambda x,y,z:H+Rh@V(x,y,z);c=lambda x,y,z:Ch+Rc@V(x,y,z);nb=c(0,.17,0);hd=nb+unit(Rc@V(0,1,0)+Rn@V(0,1,0))*.17;hs=B.get('head',1);sw_=B.get('shoulder',.185);hh=lambda x,y,z:hd+Rn@V(x,y,z)*hs
    wa=(h(0,.1,0)+c(0,-.16,0))/2+V(*q.get('waist',(0,0,0)));w=B['hip_w'];P=[];add=lambda a,b,r1,r2,m:P.append((np.array(a),np.array(b),r1,r2,m))
    add(h(-w*.6,.02,0),h(w*.6,.02,0),B['hip_r'],B['hip_r'],SUIT)
    for s in(-1,1):add(h(s*w,-.045,.02),h(s*w*1.05,-.005,.01),B['hip_r']*.93,B['hip_r']*.85,SUIT)
    add(h(0,.08,0),wa,.10,B['waist_r'],LEATHER);add(wa,c(0,-.08,0),B['waist_r'],.103,LEATHER)
    for s in(-1,1):
        add(c(s*.045,-.05,0),c(s*.07,.07,.01),.093,.09,LEATHER);add(c(s*.07,0,-.078),c(s*.072,.01,-.085),.07,.068,LEATHER);add(c(s*.05,-.05,.058),c(s*.092,.085,.058),.034,.046,LEATHER)
    add(c(0,.13,0),nb+(hd-nb)*.35,.06,.05,LEATHER);add(nb+(hd-nb)*.3,hd,.046,.042,SKIN)
    core=list(P);D2=[];TR=[];SL=[]
    for s,n in((-1,'L'),(1,'R')):
        sh=c(s*sw_,.115,0)+V(*q.get('sh'+n,(0,0,0)));ha=V(*q['hand'+n]);el=ik(sh,ha,.285,.27,q['elb'+n]);U=el-sh;F=ha-el
        add(c(s*.07,.1,.01),sh,.075,.056,LEATHER);add(sh,sh+U*.32,.058,.054,SKIN);add(sh+U*.32,el-U*.12,.051,.042,SKIN);add(el-U*.14,el+F*.4,.048,.049,SUIT);add(el+F*.4,ha,.047,.029,SUIT);k=unit(F);add(ha-k*.01,ha+k*.035,.04,.037,SUIT)
        ou=unit(-unit(U)+unit(F)+V(0,0,1e-3));eo=unit(unit(U)-unit(F)+V(0,0,.25))
        D2+=[(el-U*.20+eo*.052,el+F*.10+eo*.034,.006,.030,GOLD),(el+F*.06+eo*.03,el+F*.62+eo*.026,.036,.026,STEEL),(el-U*.13,el-U*.10,.055,.054,GOLD),(ha-F*.17,ha-F*.12,.043,.042,GOLD)]
        # 肩から垂れる破れ布: 上腕を外側から包む
        ax=unit(U);o=unit(sh-c(0,.05,0));o=unit(o-ax*o.dot(ax));bk=np.cross(ax,o)*(-s);bk=bk if bk@(Rc@V(0,0,1))>0 else -bk;A=np.linspace(-1,1,33);T=np.linspace(0,1,20);G=np.zeros((20,33,3));hv=V(*q['hair'][1])-V(*q['hair'][0]);dn=unit(ax*.45+V(0,-1,.12)*.45+unit(hv)*.75)
        for i,t in enumerate(T):
            for j,a in enumerate(A):an=a*1.75;G[i,j]=sh+o*.012+(o*np.cos(an)+bk*np.sin(an))*(.066+.05*t+.010*np.sin(a*11+ph+t*2)*(.3+t))+(ax*(1-t*.5)+dn*t*.5)*(t*.275-.02)
        SL.append((G,A,T,n))
        TR+=[(sh+bk*.066+o*.0+V(0,.012,0),sh+bk*.076+V(0,.012,0),.030,.026,GOLD),(sh+bk*.078+V(0,.012,0),sh+bk*.09+V(0,.012,0),.013,.012,RED)]
        hj=h(s*w*1.12,-.05,0);an=V(*q['foot'+n]);kn=ik(hj,an,B['leg'],B['leg'],q['knee'+n]);T_=B['thigh'];D=kn-hj
        add(hj,hj+D*.17,T_,T_*.95,SUIT);add(hj+D*.17,hj+D*.42,T_*.94,T_*.85,SKIN);add(hj+D*.42,hj+D*.66,T_*.82,T_*.68,SKIN);add(hj+D*.66,kn,T_*.70,.061,SUIT)
        cb=np.cross(np.cross(an-kn,D),an-kn);cb=unit(-cb) if np.linalg.norm(cb)>1e-4 else V(0,0,1)
        if cb@unit(hj-kn+an-kn)<0:cb=-cb
        m=kn+(an-kn)*.32+cb*.016;add(kn,m,.060,B['calf'],SUIT);add(m,an,B['calf']*.97,.034,SUIT)
        up=unit(kn-an);to=unit(V(*q['toe'+n]));add(an-up*.02,an+to*.10-up*.035,.038,.034,SUIT);add(an+to*.09-up*.035,an+to*.17-up*.03,.034,.018,SUIT)
        D2.append((an-to*.035-up*.02,an-to*.045-up*.10,.016,.008,GOLD))
        d=unit(D);e1=unit(np.cross(d,V(0,0,1)+.01));e2=np.cross(d,e1);r=T_*.72+.006   # 靴の口の金の縁飾り(山形)
        ring=[hj+D*(.665-.035*(i%4==0))+(e1*np.cos(x)+e2*np.sin(x))*r for i,x in enumerate(np.linspace(0,2*np.pi,17))];D2+=strip(ring,.011,GOLD)
        D2+=[(kn-cb*.056+D*-.10,kn-cb*.058+(an-kn)*.10,.010,.022,GOLD),(an+up*.045,an+up*.02,.043,.041,GOLD),(an+up*.02-to*.036,an+up*.085-to*.036,.018,.003,GOLD)]
    p,n,m=mesh(P,.024);C=p.reshape(-1,3,3).mean(1);lc=(C-Ch)@Rc;low=((C-H)@Rh)[:,1];M=m[::3].copy();t=M==LEATHER   # 胴: 背中は素肌、脇から前は黒革
    side=lc[:,2]>.012-.04*np.clip(-lc[:,1]*3,0,1);M[t]=np.where(low[t]<.125,SUIT,np.where(side[t]|(lc[t,1]>.09),SKIN,SUIT));nk=t&(lc[:,1]>.185);M[nk]=SUIT;ms=[(p,n,np.repeat(M,3))]
    out=Rc@V(0,0,1);W=lambda a,b,k=13:onto(core,[c(*(np.array(a)+(np.array(b)-np.array(a))*u))+out*.3 for u in np.linspace(0,1,k)],-out,-.010)
    ST=[]
    for s in(-1,1):ST+=strip(W((s*.135,.155,0),(-s*.125,-.095,0)),.0225,SUIT)
    md=W((0,.045,0),(0,.045,.001),2)[0];X=Rc@V(1,0,0);Y=Rc@V(0,1,0);GD=[(md,md+out*.012,.044,.037,GOLD)]+[(md+out*.008,md+out*.008+(X*np.cos(a)+Y*np.sin(a))*.072,.012,.003,GOLD) for a in np.arange(8)*np.pi/4];GD.append((md+out*.03,md+out*.034,.019,.017,RED))
    ms.append(mesh(ST,.002,.0058));ms.append(mesh(GD+TR,.002,.0055))
    # 腰帯と鎖
    def loop(y,k,sag=0,gap=0):
        a=np.linspace(0,2*np.pi,k);dr=[-(Rh@V(np.cos(x),0,np.sin(x))) for x in a];st=np.array([h(0,y-sag*max(0,np.sin(x)),0)-d*.4 for x,d in zip(a,dr)]);return onto(core,st,dr,gap)
    ms.append(mesh(strip(loop(.115,29),.019,SUIT),.003));L=loop(.07,33,.035,.012);D2+=[(L[i],L[i+1],.017 if i%2 else .009,.017 if i%2 else .009,GOLD) for i in range(32)];lo=Rh@V(0,0,1)
    ms.append(mesh(D2,.003,.0062))
    body=P
    for s,n in((-1,'L'),(1,'R')):      # 腰から下がる鎖。腰布の動きに引かれて揺れる
        a=onto(core,[h(s*.155,.055,.16)],-lo,.01)[0];l=[V(*x) for x in q['cloth'+n]];v=unit(unit(l[0]-h(s*.13,.07,.125))+V(0,-.35,0));w2=unit(unit(l[-1]-l[0])+V(0,-.25,0));c_=[a+v*.030*i for i in range(5)];c_+=[c_[-1]+w2*.030*i for i in range(1,4)];c_=push(core,np.array(c_),.016)
        CH=[(c_[i],c_[i+1],.0115 if i%2 else .0055,.0115 if i%2 else .0055,GOLD) for i in range(7)];u_=unit(c_[-2]-c_[-1]);CH+=cross(c_[-1]-u_*.045,u_,unit(np.cross(u_,V(0,0,1))+V(1e-6,0,0)),V(0,0,1),.036);ms.append(mesh(CH,.002,.005))
    # 後ろの垂れ布: 左右の動きの線の間に張る。黒地に赤い帯、金の縁と十字
    NU,NT=45,44;U_=np.linspace(-1,1,NU);T=np.linspace(0,1,NT);ln={}
    for s,n in((-1,'L'),(1,'R')):
        r=[h(s*.095,.075,.13),h(s*.12,-.08,.185)]+[V(*x) for x in q['cloth'+n]];r.append(r[-1]+(r[-1]-r[-2])*.72);l=spline(r,12);ln[s]=l[np.linspace(0,len(l)-1,NT).round().astype(int)]
    mid=(ln[-1]+ln[1])/2;dv=ln[1]-ln[-1];sw=np.array([unit(x)*np.clip(np.linalg.norm(x),.20,.27+.10*t) for x,t in zip(dv,T)]);G=np.zeros((NT,NU,3))
    for i,t in enumerate(T):
        dn=unit(mid[min(i+1,NT-1)]-mid[max(i-1,0)]);nn=unit(np.cross(sw[i],dn));nn=nn if nn[2]>0 else -nn
        G[i]=mid[i]+U_[:,None]*sw[i]*.5+nn*(.016*np.sin(U_*8+ph+t*2.5)*(.15+t))[:,None]
    G=push(body,G.reshape(-1,3),.016).reshape(NT,NU,3);hem=.80+.12*(1-np.abs(U_))+.10*(1-torn(U_,7,4));a=np.abs(U_);mt=np.full((NT,NU),float(CLOTH));mt[:,(a>.50)]=RED;mt[T>.80]=RED;mt[:,(a>.44)&(a<.53)]=GOLD;mt[:,a>.96]=GOLD
    v=T[:,None]-.80+.32*a[None];mt[(v>-.02)&(v<.02)&(a<.5)]=GOLD;keep=T[:,None]<hem[None];ms.append(sheet(G,mt,keep))
    i=int(NT*.60);j=NU//2;up=unit(G[i-5,j]-G[i+5,j]);rt=unit(G[i,j+4]-G[i,j-4]);o=np.cross(rt,up);o=o if o[2]>0 else -o;CR=cross(G[i,j],up,rt,o,.105);i=4;u2=unit(G[1,j]-G[8,j]);CR+=cross(G[i,j]+o*.004,u2,rt,lo,.04);ms.append(mesh(CR,.003,.0055))
    # 脇の垂れ布
    for s,n in((-1,'L'),(1,'R')):
        l=ln[s];b0=h(s*.175,.085,.02);A=np.linspace(-1,1,19);G=np.zeros((NT,19,3))
        for i,t in enumerate(T):G[i]=b0+(l[i]-l[0])*np.array([.8,.86,.62])+Rh@V(s*.09*t,0,0)+A[:,None]*(Rh@V(-s*.070,0,.066))*(1+.5*t)+(Rh@V(s,0,.3))*(.012*np.sin(A*7+ph+t*3)*(.2+t))[:,None]
        G=push(body,G.reshape(-1,3),.014).reshape(NT,19,3);hm=.72+.26*(1-torn(A,4,9+s));mt=np.full((NT,19),float(CLOTH));mt[T>.42]=RED;ms.append(sheet(G,mt,T[:,None]<hm[None]))
    for G,A,T2,n in SL:G=push(core,G.reshape(-1,3),.010).reshape(G.shape);ms.append(sheet(G,np.full(G.shape[:2],float(RED)),T2[:,None]<(.62+.38*(1-torn(A,6,5)))[None]))
    # 髪: 高い位置の一つ結び。肩甲骨までの長さ
    K=[(hh(0,.045,.012),hh(0,.0,.035),.112*hs,.10*hs,HAIR),(hh(0,.03,.05),hh(0,.085,.08),.09*hs,.05*hs,HAIR)];K+=[(hh(s*.092,.04,-.05),hh(s*.108,-.15,-.03),.026,.004,HAIR) for s in(-1,1)]+[(hh(s*.07,-.06,.05),hh(s*.085,-.17,.05),.022,.003,HAIR) for s in(-1,1)]
    root=hh(0,.135,.085);KP=[root+(V(*x)-root)*np.array([.60,.62,.72]) for x in q['hair']];KP[0]=KP[0]+V(0,.035,.035);sd=unit(np.cross(KP[-1]-root,V(0,.3,1)));SV=[]
    for i in range(9):
        a=i/9*2*np.pi;le=[1,.74,.93,.68,.86,.80,.97,.70,.9][i];sp=.018+.012*(i%3);L=[root]
        for j,x in enumerate(KP):t=(j+1)/len(KP);L.append(x+(sd*np.cos(a)+V(0,.35,.94)*np.sin(a)*.8)*(sp+.042*t)+V(0,1,0)*.014*np.sin(ph+j*1.3+i*2.1)*t+sd*.018*np.sin(ph+j*1.7+i)*t)
        L=spline(L,5);L=L[:max(5,int(len(L)*le))];nn=len(L);r=lambda t:.033*np.sin(np.pi*min(1,.30+t*.70))**.75+.002
        K+=[(L[j],L[j+1],r(j/(nn-1)),r((j+1)/(nn-1)),HAIR) for j in range(nn-1)]
        if i==2:SV=[(x+V(0,.004,.012),y+V(0,.004,.012),.010*(1-j/nn)+.003,.010*(1-(j+1)/nn)+.003,STEEL) for j,(x,y) in enumerate(zip(L,L[1:]))]
    ms.append(mesh(K,.007));ms.append(mesh(SV,.003,.0055));u=unit(root-hd);ms.append(mesh([(root-u*.02,root+u*.012,.046,.040,GOLD)],.002))
    ms+=blade(V(*q['grip']),q['sword'],q['flat'])
    if trail:
        g=[(V(a[0],a[1]+B['lift'],a[2]),unit(V(*b))) for a,b in trail];v=[];f=[];n=len(g)
        for i,(a,b) in enumerate(g):t=i/(n-1);v+=[a+b*(1.24-.75*t**1.3),a+b*1.25]
        for i in range(n-1):f+=[[2*i,2*i+1,2*i+3],[2*i,2*i+3,2*i+2]]
        p,nn,_=tri(v,f,TRAIL);uu=np.array([[i/(n-1) for i in(a//2,b//2,c//2)] for a,b,c in f]).reshape(-1);ms.append((p,nn,TRAIL+uu*.9))
    p,n,m=[np.concatenate(x) for x in zip(*ms)];return p.astype('f4'),n.astype('f4'),m.astype('f4')
