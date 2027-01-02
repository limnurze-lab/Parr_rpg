"""主人公の3Dモデル。1コマ分のポーズ(辞書)から、材質番号付きの三角形を作る。座標の決まりは ../guide_tool/build.py と同じ"""
import sys,os,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../guide_tool'))
from build import V,rot,unit,ik,spline,cone,lift
from poses import BODY as B
from skimage.measure import marching_cubes
SKIN,SUIT,RED,HAIR,IVORY,GOLD,STEEL,LEATHER,TRAIL=range(1,10)
def sdf(prims,k,h=.0068):
    pts=np.array([q for p in prims for q in p[:2]]);m=max(max(p[2],p[3]) for p in prims)+.03;lo=pts.min(0)-m;hi=pts.max(0)+m
    ax=[np.arange(lo[i],hi[i],h) for i in range(3)];F=np.full([len(a) for a in ax],1.,np.float32)
    for a,b,r1,r2,c in prims:
        q=max(r1,r2)+.05;l=np.minimum(a,b)-q;u=np.maximum(a,b)+q
        s=tuple(slice(max(0,np.searchsorted(ax[i],l[i])),np.searchsorted(ax[i],u[i])) for i in range(3))
        d=cone(np.stack(np.meshgrid(*[ax[i][s[i]] for i in range(3)],indexing='ij'),-1),a,b,r1,r2);f=F[s];w=np.clip(.5+.5*(f-d)/k,0,1);F[s]=f+(d-f)*w-k*w*(1-w)
    v,f,n,_=marching_cubes(F,0,spacing=(h,)*3);v=v+lo;f=f[:,::-1];ce=v[f].mean(1)
    best=np.full(len(ce),9.);idm=np.zeros(len(ce))
    for a,b,r1,r2,c in prims:d=cone(ce,a,b,r1,r2);g=d<best;best[g]=d[g];idm[g]=c
    return v[f].reshape(-1,3),n[f].reshape(-1,3),np.repeat(idm,3)
def tri(v,f,mat):
    v=np.array(v);f=np.array(f);p=v[f];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;return p.reshape(-1,3),np.repeat(n,3,0),np.full(len(f)*3,float(mat))
def cloth(line,side,ph):
    L=spline(line,8);n=len(L);S=unit(side);v=[]
    for i in range(n):
        t=i/(n-1);T=unit(L[min(i+1,n-1)]-L[max(i-1,0)]);s=unit(S-T*S.dot(T));N=np.cross(T,s);w=.05+.075*t
        for u in np.linspace(-1,1,9):v.append(L[i]+s*u*w+N*.034*np.sin(u*5.2+ph+t*2.5)*(.25+t)-T*(-.05*u*t*t))
    f=[q for i in range(n-1) for j in range(8) for q in([i*9+j,i*9+j+1,i*9+j+9],[i*9+j+1,i*9+j+10,i*9+j+9])]
    v=np.array(v);f=np.array(f);nn=np.zeros_like(v);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3):np.add.at(nn,f[:,i],fn)
    nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;return v[f].reshape(-1,3),nn[f].reshape(-1,3),np.full(len(f)*3,float(RED))
def sword(g,d,flat):
    d=unit(V(*d));s=unit(V(*flat)-d*V(*flat).dot(d));n=np.cross(d,s);out=[]
    def prism(p0,p1,w0,w1,t0,t1,mat):
        r=lambda p,w,t:[p+s*w,p+n*t,p-s*w,p-n*t];v=r(p0,w0,t0)+r(p1,w1,t1);f=[]
        for i in range(4):j=(i+1)%4;f+=[[i,j,4+j],[i,4+j,4+i]]
        f+=[[0,2,1],[0,3,2],[4,5,6],[4,6,7]];p,q,m=tri(v,f,mat);c=(p0+p1)/2;ce=p.reshape(-1,3,3).mean(1)-c;fl=np.repeat((q[::3]*ce).sum(1)<0,3);q[fl]*=-1;out.append((p,q,m))
    prism(g-d*.20,g+d*.12,.017,.019,.017,.019,LEATHER);prism(g-d*.255,g-d*.19,.02,.034,.02,.034,GOLD)
    prism(g+d*.095,g+d*.15,.165,.14,.03,.034,GOLD);prism(g+d*.12,g+d*.19,.05,.03,.036,.02,GOLD)
    prism(g+d*.15,g+d*.98,.064,.078,.02,.017,STEEL);prism(g+d*.98,g+d*1.25,.078,.002,.017,.002,STEEL);return out
def model(q,ph=0.,trail=None):
    q=lift(dict(q));H=V(*q['hip']);Rh=rot(*q['hipR']);Ch=H+V(*q['chest']);Rc=rot(*q['chestR']);Rn=rot(*q['headR'])
    h=lambda x,y,z:H+Rh@V(x,y,z);c=lambda x,y,z:Ch+Rc@V(x,y,z);nb=c(0,.17,0);hd=nb+unit(Rc@V(0,1,0)+Rn@V(0,1,0))*.17;hh=lambda x,y,z:hd+Rn@V(x,y,z)
    wa=(h(0,.1,0)+c(0,-.16,0))/2+V(*q.get('waist',(0,0,0)));P=[];add=lambda a,b,r1,r2,m:P.append((np.array(a),np.array(b),r1,r2,m));w=B['hip_w']
    add(h(-w*.6,.02,0),h(w*.6,.02,0),B['hip_r'],B['hip_r'],SUIT)
    for s in(-1,1):add(h(s*w,-.045,.025),h(s*w*1.05,-.005,.012),B['hip_r']*.92,B['hip_r']*.84,SUIT)
    add(h(0,.08,0),wa,.10,B['waist_r'],SUIT);add(wa,c(0,-.08,0),B['waist_r'],.103,SUIT)
    for s in(-1,1):
        add(c(s*.045,-.05,0),c(s*.07,.07,.01),.093,.09,SUIT);add(c(s*.065,0,-.075),c(s*.07,.01,-.08),.066,.064,SUIT)
        add(c(s*.05,-.05,.062),c(s*.095,.09,.062),.034,.046,SUIT)                       # 肩甲骨
    add(c(0,.13,0),nb+(hd-nb)*.35,.06,.053,SUIT);add(nb+(hd-nb)*.3,hd,.046,.042,SKIN);add(c(0,.10,.078),c(0,.165,.052),.012,.022,SKIN)   # 襟と首元のV
    ARM=[]
    for s,n in((-1,'L'),(1,'R')):
        sh=c(s*.185,.115,0)+V(*q.get('sh'+n,(0,0,0)));ha=V(*q['hand'+n]);el=ik(sh,ha,.285,.27,q['elb'+n])
        add(c(s*.07,.1,.01),sh,.075,.056,SUIT);add(sh,sh+(el-sh)*.32,.058,.054,SUIT);add(sh+(el-sh)*.32,el,.051,.04,SKIN)
        o=unit(sh-c(0,.02,0))
        ARM.append((sh+o*.03+V(0,.012,0),sh+o*.04+(el-sh)*.12,.083,.079,GOLD));ARM.append((sh+o*.036+(el-sh)*.24,sh+o*.03+(el-sh)*.32,.076,.066,GOLD))
        add(el-(el-sh)*.12,el+(ha-el)*.4,.05,.05,SUIT);add(el+(ha-el)*.4,ha,.048,.029,SUIT);ARM.append((el+(ha-el)*.76,el+(ha-el)*.86,.043,.043,STEEL));k=unit(ha-el);add(ha-k*.01,ha+k*.035,.04,.037,SUIT)
        hj=h(s*w*1.12,-.05,0);an=V(*q['foot'+n]);kn=ik(hj,an,B['leg'],B['leg'],q['knee'+n]);T=B['thigh'];D=kn-hj
        add(hj,hj+D*.36,T,T*.88,SUIT);add(hj+D*.36,hj+D*.68,T*.84,T*.66,SKIN);add(hj+D*.66,kn,T*.72,.062,IVORY)
        cb=np.cross(np.cross(an-kn,D),an-kn);cb=unit(-cb) if np.linalg.norm(cb)>1e-4 else V(0,0,1)
        if cb@unit(hj-kn+an-kn)<0:cb=-cb
        m=kn+(an-kn)*.32+cb*.016;add(kn,m,.061,B['calf'],IVORY);add(m,an,B['calf']*.97,.036,IVORY)
        up=unit(kn-an);to=unit(V(*q['toe'+n]));add(an-up*.02,an+to*.10-up*.035,.04,.036,IVORY);add(an+to*.09-up*.035,an+to*.17-up*.03,.036,.022,IVORY);add(an-to*.03-up*.03,an-to*.035-up*.085,.028,.022,LEATHER)
    ms=[sdf(P,.024),sdf(ARM,.004)]
    # ベルトと留め具
    E=[h((w*.72+B['hip_r'])*np.cos(a)*.97,.085-.02*np.cos(a),(B['hip_r']+.004)*np.sin(a)) for a in np.linspace(0,2*np.pi,19)];BL=[(E[i],E[i+1],.016,.016,LEATHER) for i in range(18)]
    A=[(h(s*.13,.06,.112),h(s*.13,.10,.108)) for s in(-1,1)];BL+=[(a,b,.026,.026,GOLD) for a,b in A];ms.append(sdf(BL,.003))
    # 髪: 頭を包む部分、横髪、房に分かれた長い髪
    K=[(hh(0,.045,.012),hh(0,.0,.035),.112,.10,HAIR),(hh(0,.03,.05),hh(0,.08,.09),.09,.05,HAIR)];K+=[(hh(s*.09,.04,-.05),hh(s*.105,-.13,-.035),.034,.006,HAIR) for s in(-1,1)]
    root=hh(0,.095,.13);KP=[V(*p) for p in q['hair']];rng=np.random.default_rng(3);sd=unit(np.cross(KP[-1]-root,V(0,.3,1)))
    for i in range(8):
        a=i/8*2*np.pi;ln=[1,.72,.93,.6,.86,.78,.97,.66][i];sp=.022+.018*(i%3);L=[root]
        for j,p in enumerate(KP):
            t=(j+1)/len(KP);L.append(p+(sd*np.cos(a)+V(0,.35,.94)*np.sin(a)*.8)*(sp+.075*t)+V(0,1,0)*.018*np.sin(ph+j*1.3+i*2.1)*t+sd*.022*np.sin(ph*1.+j*1.7+i)*t)
        L=spline(L,5);L=L[:max(5,int(len(L)*ln))];n=len(L);r=lambda t:.040*np.sin(np.pi*min(1,.30+t*.70))**.75+.002
        K+=[(L[j],L[j+1],r(j/(n-1)),r((j+1)/(n-1)),HAIR) for j in range(n-1)]
    ms.append(sdf(K,.007));ms.append(sdf([(root-unit(root-hd)*.03,root+unit(root-hd)*.012,.058,.052,RED)],.002))
    for s,n in((-1,'L'),(1,'R')):ms.append(cloth([h(s*.13,.07,.125),h(s*.165,-.08,.17)]+[V(*x) for x in q['cloth'+n]],Rh@V(1,0,0),ph*1.+s))
    ms+=sword(V(*q['grip']),q['sword'],q['flat'])
    if trail:   # 剣の通った跡。(握り,向き)の列
        g=[(V(a[0],a[1]+B['lift'],a[2]),unit(V(*b))) for a,b in trail];v=[];f=[];n=len(g)
        for i,(a,b) in enumerate(g):t=i/(n-1);v+=[a+b*(1.24-.75*t**1.3),a+b*1.25]
        for i in range(n-1):f+=[[2*i,2*i+1,2*i+3],[2*i,2*i+3,2*i+2]]
        p,nn,_=tri(v,f,TRAIL);u=np.array([[i/(n-1) for i in(a//2,b//2,c//2)] for a,b,c in f]).reshape(-1);ms.append((p,nn,TRAIL+u*.9))
    p,n,m=[np.concatenate(x) for x in zip(*ms)];return p.astype('f4'),n.astype('f4'),m.astype('f4')
