"""刀の子「異端の巫女」(デザインは未確定の試作)。CC0のドレス(HairSample_Female)を白・朱・黒に塗り分け、黒い帯、長い袖、紙垂、黒髪、狐面、鞘と刀を足す
使い方: LOOK=miko VITA=HairSample_Female.vrm BODY=素体.glb ... python3 dress.py ..."""
import numpy as np
from reaper import HX,V,unit,ss,GF,split,grid,caps,drape
WHT,SHD,SHU,SHD2,BLK,INK,GLD,HAI,HAD=[HX(c) for c in('f6f1ee','b9aecb','d8321f','7d1420','1c1722','2b2233','d9a441','7466a6','30284a')];HEAD=1.10
def paint(a,mt):
    y=GF(a[...,:3]@V(.3,.59,.11),2);h,w=y.shape;al=np.ones((h,w));v=(np.arange(h)/h)[:,None]*np.ones((1,w))
    if 'Tops' in mt:
        t=ss(.62,.93,y)[...,None];top=SHD+(WHT-SHD)*t;sk=SHD2+(SHU-SHD2)*t;o=np.where((v>.525)[...,None],sk,top);b=(v>.93)&(v<.965);o=np.where(b[...,None],BLK,o);o=np.where(((v>.915)&(v<=.93))[...,None],WHT,o)   # すそに白と黒の線
        o=np.where(((v>.18)&(v<.245)&(abs(np.linspace(0,1,w)[None]-.5)<.2))[...,None],BLK,o)
    elif 'Shoes' in mt:o=SHD+(WHT-SHD)*ss(.6,.93,y)[...,None]
    else:o=a[...,:3];al=al*0
    return np.dstack([o,al])
def hair(a):y=a[...,:3].mean(-1,keepdims=True);return np.dstack([HAD+(HAI-HAD)*np.clip((y-.08)/.22,0,1),a[...,3]])
def head(HD):   # 猫耳と二つ結びは使わない
    def ok(q):
        if q['id']!=4:return True
        x,y,z=q['v'].T;ear=(y.max()>1.60)&(y.min()>1.50)&(abs(x.mean())>.035)&(x.max()-x.min()<.15)&(z.max()-z.min()<.11)&(y.max()>1.645)
        return y.min()>1.395 and not ear and 'HAIR_02' not in q['mt']
    return [q for q in HD if ok(q)]
VH=[]     # VRoidの頭を使っている時の目印
def vhead(path,M,anchor,size=1.16,cut=.02):
    """VRoidで作った頭(顔・目・髪)。髪型は変えず、あごより下の髪だけ揺らす印(low=cm数ではなくm)を付ける"""
    import io;from PIL import Image
    G=type(M.G)(path);o=[];k=size/HEAD;hb=next(G.nw(i) for i,x in enumerate(G.n) if x['name']=='J_Bip_C_Head') if hasattr(G,'nw') else jhead(G);VH.append(1)
    for m in G.j['meshes']:
        for p in m['primitives']:
            mt=G.j['materials'][p['material']];n=mt['name']
            if not any(a in n for a in('FACE','EYE','Face','HAIR')):continue
            t=mt['pbrMetallicRoughness']['baseColorTexture']['index'];u,f=np.unique(G.acc(p['indices'])[:,0].astype(int),return_inverse=True);v=(G.acc(p['attributes']['POSITION']).astype(float)[u]-hb)*k+anchor;hr='HAIR' in n
            q=dict(v=v,f=f.reshape(-1,3),uv=G.acc(p['attributes']['TEXCOORD_0']).astype(float)[u],t=200+t,mt=n,id=4 if hr else 6 if 'line' in n or 'Brow' in n else 7 if '_EYE' in n else 9)
            if hr:q['low']=np.maximum(0,anchor[1]-cut-v[:,1])*HEAD
            if 200+t not in M.TEX:b=G.j['bufferViews'][G.j['images'][G.j['textures'][t]['source']]['bufferView']];s=b.get('byteOffset',0);M.TEX[200+t]=np.array(Image.open(io.BytesIO(G.b[s:s+b['byteLength']])).convert('RGBA').resize((1024,1024),Image.LANCZOS),float)/255
            o.append(q)
    return o
def jhead(G):
    par={c:i for i,x in enumerate(G.n) for c in x.get('children',[])};i=next(i for i,x in enumerate(G.n) if x['name']=='J_Bip_C_Head');p=V(0,0,0)
    while i is not None:p=p+V(*G.n[i].get('translation',(0,0,0)));i=par.get(i)
    return p
def sway(q,x,P,M):   # 長い髪: 根元は頭に固定、下へ行くほど、遅れて動く髪の線に沿わせる
    l=q['low'];m=l>0
    if not m.any():return x
    A,_,t=P['T']['J_Bip_C_Head'];K=np.array([V(*k)+P['dy'] for k in P['q']['hair']]);K=K-K[0];K=K*V(.8,1,.8);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))];L=l[m];c=np.stack([np.interp(L,s,K[:,i]) for i in range(3)],1)
    r=(x[m]-t)@A;w=ss(0,.16,L)*np.where(r[:,2]<.0,.55,1);b=np.c_[r[:,0],r[:,1]+L,r[:,2]]@A.T+t;y=x[m]*(1-w[:,None])+(b+c)*w[:,None];J=lambda k:P['T']['J_Bip_'+k][2]
    x=x.copy();x[m]=M.push([(J('C_Spine'),J('C_Neck'),.125,.075,1),(J('L_UpperArm'),J('R_UpperArm'),.062,.062,1)],y,.012);return x
def cut(CL):
    for q in CL:
        if 'Tops' not in q['mt']:continue
        split(q,2);v=q['v'][q['f']].mean(1);sk=(v[:,1]<.93)&(abs(v[:,0])<.33);an=np.degrees(np.arctan2(v[:,0],v[:,2]));t=np.clip((.94-v[:,1])/.30,0,1);q['f']=q['f'][~(sk&(abs(an-74)<4+32*t**.75))]    # 右わきのスリット
def finish(CL,H,M,W,keep):
    """胴は白い襦袢と黒い帯、太ももは肌、ひざ上から黒い足袋"""
    import reaper;I0,V0,S0=reaper.INK,reaper.VIO,reaper.SIL;add=H.add
    def ad(v,f,c,w,i):
        if i==2:Y=v[f].mean(1)[:,1];c=np.where(((Y>.652)&(Y<.682))[:,None],SHU,np.where((Y>1.12)[:,None],WHT*.95,BLK*1.25))
        add(v,f,c,w,i)
    H.add=ad;reaper.finish(CL,H,M,W,keep);H.add=add;M.RIM=V(.30,.20,.30);M.HAIRHI='7f95dc' if VH else M.HAIRHI;M.TRAIL=(1.02,.42,1.10,'ff7a5a')
SM,SD=V(-.155,.085,-.10),unit(V(-.42,-.26,.86))    # 鞘の口と向き(腰から見て)
def katana(g,d,s,M,L=.88,tip=1):
    """反りのある細身の刀。s=刃の側"""
    n=np.cross(d,s);T=np.linspace(0,1,14);v=np.zeros((2,14,3,3));o=[]
    for i,t in enumerate(T):
        c=g+d*(.10+L*t)-s*(.07*((t*L/.88)**2-(0 if tip else t*(L/.88)**2)));w=.026*(1-ss(.88,1.,t)*.95*tip)*(1 if tip else .82)
        for j,e in enumerate((-1,.15,1)):
            for k,sg in enumerate((1,-1)):v[k,i,j]=c+s*e*w+n*sg*.013*(j==1)
    for k in(0,1):vv,f,c=grid(v[k],lambda i,j:(HX('8f8fae'),HX('ffffff'))[j] if i else GLD);p=M.smooth(vv,f,np.zeros((len(vv),3)));o.append((p[0],p[1],np.repeat(c,3,0),3))
    return o
def hilt(g,d,M):
    o=[(*M.tube([g-d*.14,g-d*.03,g+d*.09],lambda u:.0165,lambda u:WHT*.95 if int(u*14)%2 else BLK),3)];p,n,m=M.mesh([(g+d*.092,g+d*.104,.040,.040,1)],.002);o.append((p,n,np.tile(GLD,(len(p),1)),3));o.append((*M.tube([g-d*.14,g-d*.155],lambda u:.019,lambda u:GLD),3));return o
def extras(P,ph,H,M):
    q=P['q'];dy=P['dy'];Rh,Rc=P['Rh'],P['Rc'];g,d=P['grip'],P['d'];fl=P['flat'];s=-unit(fl-d*(fl@d));vw=unit(V(*q.get('eye',(1.05,2.05,5.7)))-g-d*.5);s1=unit(np.cross(d,vw));s=unit(s*.35+s1*(1 if s1@s>0 else -1));s=unit(s-d*(s@d));hp=P['H']+V(0,-.05,0);X=Rh@V(1,0,0);cap=caps(P,H);h=lambda x,y,z:hp+Rh@V(x,y,z);out=hilt(g,d,M)
    md=q.get('mode','held' if q.get('in') else 'cut')
    if md=='cut' or q.get('out',0)>.03:out+=katana(g,d,s,M) if md=='cut' else katana(g,d,s,M,min(.86,q['out']+.06),0)
    # 鞘: 黒漆に朱の下げ緒
    sm,sd=(P['H']+Rh@SM,Rh@SD) if md=='cut' else (g+d*(.10+q.get('out',0)),d);up=Rh@V(0,1,0);L=[sm+sd*a+up*.05*a*a for a in(0,.25,.5,.75,.88)];out.append((*M.tube(L,lambda u:.0235,lambda u:GLD if u<.05 or u>.95 else SHU if .15<u<.22 else INK*1.35),3))
    for k in(0,1):out.append((*M.tube([sm+sd*.16,sm+sd*(.20+.05*k)+V(0,-.10,0),sm+sd*(.24+.09*k)+V(.02*np.sin(ph+k),-.26-.05*k,.02)],lambda u:.0085,lambda u:SHU),3))
    # 帯と、後ろの大きな結び
    p,n,m=M.mesh([(h(-.045,.155,.0),h(.045,.155,.0),.118,.118,1),(h(-.045,.205,.0),h(.045,.205,.0),.112,.112,1)],.010);out.append((p,n,np.where((abs((p-h(0,.18,0))@(Rh@V(0,1,0)))<.012)[:,None],SHU,BLK*1.25),2))
    k0=h(0,.19,.125)
    for sg in(-1,1):
        a=[k0,h(sg*.09,.245,.155),h(sg*.185,.225,.165),h(sg*.20,.165,.165)];out.append((*H.panel(a,Rh@V(0,1,.25),lambda u:.045+.030*np.sin(np.pi*min(1,u*1.1)),1.,[],lambda u,a:SHU if abs(a)>.8 else INK*1.3,ph,gap=0.),2))
    p,n,m=M.mesh([(h(-.018,.19,.135),h(.018,.19,.135),.030,.034,1)],.004);out.append((p,n,np.tile(SHU,(len(p),1)),2))
    cl={k:[V(*x)+dy for x in q['cloth'+k]] for k in 'LR'};mid=[(a+b)/2 for a,b in zip(cl['L'],cl['R'])];ex=lambda l,k:l+[l[-1]+(l[-1]-l[-2])*k]
    tl=lambda x,k,m:ex([h(x*.8,.150,.125-abs(x)*.3),h(x,.03,.215-abs(x)*.3)]+[a*(1-m)+b*m+Rh@V(x*.6,0,.05) for a,b in zip(cl[k],mid)],2.0)
    def fold(seed,c0,c1,e1):
        y=np.where(np.arange(9)%2,0,np.random.default_rng(seed).uniform(.3,1,9))
        def cf(u,a):
            e=1-.16*np.interp(a,np.linspace(-1,1,9),y)
            if u>e:return None
            c=c0+(c1-c0)*ss(.55,1,u);return e1 if e-u<.03 else c*(.74 if np.sin(a*8+seed)>.45 else 1)
        return cf
    out.append((*H.panel(tl(0,'L',1.),X,lambda u:.115+.06*u,.86,cap,fold(3,SHU,SHD2*.8,BLK),ph,gap=.045+.035*bool(H.SIRO)),2))    # 緋袴の後ろ布
    for x,k,m in((-.055,'L',.7),(.075,'R',.6)):    # 帯の垂れ
        out.append((*H.panel([z+Rh@V(0,0,.035) for z in tl(x,k,m)],X,lambda u:.030+.012*u,.70,cap,fold(7,INK*1.3,INK,SHU),ph+x*20,gap=.075+.035*bool(H.SIRO)),2))
    for x,k,m in((-.135,'L',.25),(.135,'R',.25)):    # 紙垂: 稲妻形の白い紙
        pts=[z+Rh@V(0,0,.02) for z in tl(x,k,m)][:5];pp=M.spline(pts,8)
        for i in range(4):
            a=pp[min(len(pp)-1,6+i*4)];b=pp[min(len(pp)-1,10+i*4)];sx=X*(.016*(1 if i%2 else -1));w=X*.027;v=np.array([[a+sx-w,a+sx+w],[b+sx-w,b+sx+w]]);vv,f,c=grid(v,lambda i,j:WHT);p=M.smooth(vv,f,np.zeros((4,3)));out.append((p[0],p[1],np.repeat(c,3,0),2))
    # 長い袖: 手首から下げる。先は黒く焦げたように、朱の糸
    for n_,sg in(('L',-1),('R',1)):
        A,o_,t=P['T'][f'J_Bip_{n_}_LowerArm'];w=P['T'][f'J_Bip_{n_}_Hand'][2];f=unit(w-t);G=np.linspace(0,1,9);v=np.zeros((9,7,3));sw=V(.03*np.sin(ph+sg),0,.05)
        for i,u in enumerate(G):
            for j,e in enumerate(np.linspace(0,1,7)):v[i,j]=t+f*(np.linalg.norm(w-t)*(.12+.80*e))+V(0,-1,0)*(.035+(.30+.10*e)*u)+sw*u*u+V(0,0,.012*np.sin(e*9+sg)*u)
        vv,ff,c=grid(v,lambda i,j:BLK*1.2 if i==7 else SHU if i==6 or j==5 else WHT-(WHT-SHD)*(.75 if (j%3==1) else .1));p=M.smooth(vv,ff,np.zeros((len(vv),3)));out.append((p[0],p[1],np.repeat(c,3,0),2))
    # 黒髪: 低い位置で白い紙と朱の紐で結び、まっすぐ垂らす
    A,o_,t=P['T']['J_Bip_C_Head'];hh=lambda x,y,z:t+A@V(x,y,z);K=[V(*x)+dy for x in q['hair']];K=[k-K[0] for k in K];sx=unit(A@V(1,0,0)*V(1,.2,1));tie=hh(0,-.045,.125)
    for i in range(0 if VH else 28):
        a=i/27*2-1;c0=HAD+(HAI-HAD)*[.15,.8,.4,1.,.25][i%5];le=[1,.9,.96,.84][i%4]
        out.append((*M.tube(M.spline([hh(a*.075,.235-.03*a*a,.03),hh(a*.108,.12,.105-.045*abs(a)),hh(a*.075,.02,.130-.02*abs(a)),tie+sx*a*.022],5),lambda u:.021,lambda u,c0=c0:c0),4))
        T=[tie+sx*a*.022]+[tie+k*V(.8,.92,.8)+sx*a*(.060+.045*np.sin((j+1)/4*np.pi))+V(0,0,.03) for j,k in enumerate(K[1:])];T=M.spline(T,6);T=T[:int(len(T)*le)];out.append((*M.tube(T,lambda u:.023*np.sin(np.pi*min(1,.3+u*.7))**.7+.001,lambda u,c0=c0:c0),4))
    ddn=unit(K[1]+1e-6);p,n,m=M.mesh([(tie-ddn*.012,tie+ddn*.055,.036,.040,1)],.004);e=(p-tie)@ddn;VH or out.append((p,n,np.where(((e>.012)&(e<.030))[:,None],SHU,WHT),2))
    # 狐面: 後ろ頭の右に掛ける。白地に朱の隈取り
    c=hh(.082,.150,.098);nr=unit(A@V(.62,.10,.78));u1=unit(A@V(0,1,0)-nr*(A@V(0,1,0)@nr));r1=np.cross(u1,nr);gx=np.linspace(-1,1,13);v=np.zeros((13,13,3))
    for i,b in enumerate(gx):
        for j,a in enumerate(gx):wd=.064*np.sqrt(max(0,1-b*b*.85))*(1 if b>-.1 else 1+.35*(b+.1));v[i,j]=c+u1*b*.080+r1*a*wd+nr*(.042*(1-a*a)*(1-.5*b*b)+.030*np.exp(-((b+.35)/.25)**2-(a/.3)**2))
    def fc(i,j):
        a=(j+.5)/6-1;b=(i+.5)/6-1;aa=abs(a)
        if .02<b<.28 and .28<aa<.75:return BLK
        if b>.45 and aa<.2 or -.35<b<-.05 and aa>.55 or b<-.72:return SHU
        return WHT
    vv,f,cc=grid(v,fc);p=M.smooth(vv,f,np.zeros((len(vv),3)));out.append((p[0],p[1],np.repeat(cc,3,0),3))
    for sg in(-1,1):
        b=c+u1*.062+r1*sg*.040+nr*.018;tp=b+u1*.078+r1*sg*.018
        for wd,cl_,of in((.026,WHT,0),(.013,SHU,.010)):v=np.array([[b-r1*wd+nr*of,b+nr*(.012+of),b+r1*wd+nr*of],[tp-u1*of*2+nr*of*.5]*3]);vv,f,cc=grid(v,lambda i,j,cl_=cl_:cl_);p=M.smooth(vv,f,np.zeros((len(vv),3)));out.append((p[0],p[1],np.repeat(cc,3,0),3))
    return out
