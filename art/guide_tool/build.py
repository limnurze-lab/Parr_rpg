"""下絵用の体を作る。使い方: python3 build.py 出力フォルダ
座標: 足元の基準点=原点, x=右, y=上, z=手前(カメラ側)。敵は -z 方向。角度は度。"""
import sys,json,numpy as np
from multiprocessing import Pool
from skimage.measure import marching_cubes
from poses import POSES,BODY as B
V=lambda *a:np.array(a,float)
def rot(yaw,pitch,roll):
    y,p,r=np.radians([yaw,pitch,roll]);c,s=np.cos,np.sin
    return np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@np.array([[1,0,0],[0,c(p),-s(p)],[0,s(p),c(p)]])@np.array([[c(r),-s(r),0],[s(r),c(r),0],[0,0,1]])
unit=lambda v:v/(np.linalg.norm(v)+1e-9)
def ik(a,t,l1,l2,pole):
    d=t-a;L=np.linalg.norm(d);k=max(1,L/((l1+l2)*.995));l1*=k;l2*=k   # 届かない分は伸ばす(誇張)
    u=unit(d);x=(l1*l1-l2*l2+L*L)/(2*L);h=np.sqrt(max(0,l1*l1-x*x));p=V(*pole);p=unit(p-u*p.dot(u))
    return a+u*x+p*h
def spline(P,n=24):
    P=np.array(P,float);P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(P)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            a,b,c,d=P[i-1:i+3];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-2]])
SKIN,SUIT,PINK,HAIR,WHITE,GOLD,STEEL=range(7)
COL=np.array([[1,.80,.70],[.20,.21,.33],[1,.30,.55],[.93,.91,1],[.86,.85,.95],[1,.80,.30],[.80,.90,1]])
def cone(p,a,b,r1,r2):
    ba=b-a;t=np.clip(((p-a)@ba)/(ba@ba+1e-9),0,1);return np.linalg.norm(p-a-t[...,None]*ba,axis=-1)-(r1+(r2-r1)*t)
def sdf_mesh(prims,k,h=.0055):
    pts=np.array([q for a,b,r1,r2,c in prims for q in(a,b)]);m=max(max(q[2],q[3]) for q in prims)+.03
    lo=pts.min(0)-m;hi=pts.max(0)+m;ax=[np.arange(lo[i],hi[i],h) for i in range(3)]
    F=np.full([len(a) for a in ax],1.,np.float32)
    for a,b,r1,r2,c in prims:
        q=max(r1,r2)+.07;l=np.minimum(a,b)-q;u=np.maximum(a,b)+q
        s=[slice(max(0,np.searchsorted(ax[i],l[i])),np.searchsorted(ax[i],u[i])) for i in range(3)]
        g=np.stack(np.meshgrid(*[ax[i][s[i]] for i in range(3)],indexing='ij'),-1)
        d=cone(g,a,b,r1,r2);f=F[tuple(s)];w=np.clip(.5+.5*(f-d)/k,0,1);F[tuple(s)]=f+(d-f)*w-k*w*(1-w)
    v,f,n,_=marching_cubes(F,0,spacing=(h,)*3);v=v+lo
    D=np.stack([cone(v,a,b,r1,r2) for a,b,r1,r2,c in prims],1)
    return v,f[:,::-1],n,COL[np.array([q[4] for q in prims])[D.argmin(1)]]
def ribbon(line,side,w0,w1,col):
    L=spline(line,10);n=len(L);t=np.linspace(0,1,n);v=[];S=unit(V(*side))
    for i in range(n):
        T=unit(L[min(i+1,n-1)]-L[max(i-1,0)]);s=unit(S-T*S.dot(T));w=w0+(w1-w0)*t[i]
        for u in np.linspace(-1,1,7):v.append(L[i]+s*u*w+np.cross(T,s)*.025*np.sin(u*4+t[i]*5)*t[i])
    f=[q for i in range(n-1) for j in range(6) for q in([i*7+j,i*7+j+1,i*7+j+7],[i*7+j+1,i*7+j+8,i*7+j+7])]
    v=np.array(v);f=np.array(f);nn=np.zeros_like(v);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3):np.add.at(nn,f[:,i],fn)
    nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
    e=.007;m=len(v);b=[(i*7) for i in range(n)]
    return np.vstack([v+nn*e,v-nn*e]),np.vstack([f,f[:,::-1]+m]),np.vstack([nn,-nn]),np.tile(COL[col],(2*m,1))
def sword(g,d,flat):
    d=unit(V(*d));s=unit(V(*flat)-d*V(*flat).dot(d));n=np.cross(d,s);v=[];f=[];c=[]
    def poly(A,B,C,col):
        i=len(v);v.extend([A,B,C]);f.append([i,i+1,i+2]);c.extend([COL[col]]*3)
    def prism(p0,p1,w0,w1,t,col):
        r=lambda p,w:[p+s*w,p+n*t,p-s*w,p-n*t];a=r(p0,w0);b=r(p1,w1)
        for i in range(4):
            j=(i+1)%4;poly(a[i],a[j],b[j],col);poly(a[i],b[j],b[i],col)
        for q,o in((a,-d),(b,d)):poly(q[0],q[2],q[1],col);poly(q[0],q[3],q[2],col)
    prism(g-d*.19,g+d*.12,.018,.02,.018,PINK);prism(g-d*.24,g-d*.18,.03,.03,.03,GOLD)
    prism(g+d*.10,g+d*.15,.15,.13,.03,GOLD);prism(g+d*.15,g+d*.98,.062,.075,.014,STEEL);prism(g+d*.98,g+d*1.25,.075,.002,.014,STEEL)
    v=np.array(v);f=np.array(f);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ce=(v[f].mean(1)-(g+d*.5));ce-=np.outer(ce@d,d)*.98
    fl=(fn*ce).sum(1)<0;f[fl]=f[fl][:,::-1];fn[fl]*=-1;nn=np.zeros_like(v)
    for i in range(3):nn[f[:,i]]=fn/(np.linalg.norm(fn,axis=1)[:,None]+1e-9)
    return v,f,nn,np.array(c)
def lift(q):   # 脚を長くした分だけ、腰から上をまとめて持ち上げる
    u=lambda p:(p[0],p[1]+B['lift'],p[2])
    for k in('hip','handL','handR','grip'):q[k]=u(q[k])
    for k in('hair','clothL','clothR'):q[k]=[u(p) for p in q[k]]
    return q
def build(it):
    name,q=it;q=lift(dict(q));H=V(*q['hip']);Rh=rot(*q['hipR']);Ch=H+V(*q['chest']);Rc=rot(*q['chestR']);Rn=rot(*q['headR'])
    h=lambda x,y,z:H+Rh@V(x,y,z);c=lambda x,y,z:Ch+Rc@V(x,y,z)
    nb=c(0,.17,.0);hd=nb+unit(Rc@V(0,1,0)+Rn@V(0,1,0))*.17;hh=lambda x,y,z:hd+Rn@V(x,y,z)
    waist=(h(0,.1,0)+c(0,-.16,0))/2+V(*q.get('waist',(0,0,0)))
    P=[];add=lambda a,b,r1,r2,col:P.append((np.array(a),np.array(b),r1,r2,col))
    w=B['hip_w'];add(h(-w*.6,.02,0),h(w*.6,.02,0),B['hip_r'],B['hip_r'],SUIT);[add(h(s*w,-.045,.025),h(s*w*1.05,-.005,.012),B['hip_r']*.92,B['hip_r']*.84,SUIT) for s in(-1,1)]
    add(h(0,.08,0),waist,.10,B['waist_r'],SUIT);add(waist,c(0,-.08,0),B['waist_r'],.105,SUIT)
    [add(c(s*.045,-.05,0),c(s*.07,.07,.01),.095,.092,SUIT) for s in(-1,1)];[add(c(s*.065,.0,-.075),c(s*.07,.01,-.08),.066,.064,SUIT) for s in(-1,1)]
    add(c(0,.12,0),hd,.052,.042,SKIN)
    J=dict(hip=H,chest=Ch,waist=waist,head=hd,neck=nb)
    for s,n in((-1,'L'),(1,'R')):
        sh=c(s*.185,.115,.0)+V(*q.get('sh'+n,(0,0,0)));ha=V(*q['hand'+n]);el=ik(sh,ha,.285,.27,q['elb'+n]);J['sh'+n]=sh;J['hand'+n]=ha
        add(c(s*.07,.1,.01),sh,.075,.058,SUIT);add(sh,el,.056,.041,SKIN);add(sh+(sh-c(0,.05,0))*.08,sh+(el-sh)*.16,.071,.064,PINK)
        add(el,el+(ha-el)*.35,.041,.045,SUIT);add(el+(ha-el)*.35,ha+(el-ha)*.12,.046,.026,SUIT);add(el+(ha-el)*.68,el+(ha-el)*.8,.041,.041,WHITE)
        k=unit(ha-el);add(ha,ha+k*.05,.036,.032,SUIT)
        hj=h(s*B['hip_w']*1.12,-.05,0);an=V(*q['foot'+n]);kn=ik(hj,an,B['leg'],B['leg'],q['knee'+n]);J['hj'+n]=hj;J['foot'+n]=an
        add(hj,hj+(kn-hj)*.42,B['thigh'],B['thigh']*.86,SUIT);add(hj+(kn-hj)*.42,kn,B['thigh']*.80,.060,SKIN);add(hj+(kn-hj)*.40,hj+(kn-hj)*.46,B['thigh']*.865,B['thigh']*.84,PINK)
        cb=np.cross(np.cross(an-kn,kn-hj),an-kn);cb=unit(-cb) if np.linalg.norm(cb)>1e-4 else V(0,0,1)
        if cb@unit(hj-kn+an-kn)<0:cb=-cb
        add(kn,kn+(an-kn)*.32+cb*.014,.061,B['calf'],WHITE);add(kn+(an-kn)*.32+cb*.014,an,B['calf']*.97,B['ankle'],WHITE);add(kn,kn+(an-kn)*.05,.066,.064,PINK)
        toe=an+unit(V(*q['toe'+n]))*.17;heel=an+unit(an-kn)*.05;add(heel,toe,B['ankle']*1.05,.024,WHITE);add(heel,heel+unit(an-kn)*.035,.026,.018,PINK)
    add(hh(0,.02,-.01),hh(0,-.045,-.045),.1,.066,SKIN);add(hh(0,-.03,-.10),hh(0,-.032,-.105),.014,.01,SKIN)
    meshes=[sdf_mesh(P,.028)]
    # 髪: 頭を包む部分 + しっぽ状の長い房
    K=[(hh(0,.045,.02),hh(0,.0,.045),.112,.10,HAIR)]+[(hh(s*.085,.03,-.03),hh(s*.095,-.09,-.03),.035,.012,HAIR) for s in(-1,1)]
    for off,sc in((0,1),(-.05,.78),(.05,.86)):
        L=spline([hh(off*.6,.07,.09)]+[V(*p)+V(off*(i+1)*.8,abs(off)*i*.5,0) for i,p in enumerate(q['hair'])],6);n=len(L)
        for i in range(n-1):
            r=lambda t:sc*(.062*np.sin(np.pi*min(1,.28+t*.75))**.8+.004);K.append((L[i],L[i+1],r(i/(n-1)),r((i+1)/(n-1)),HAIR))
    K.append((hh(0,.07,.085),hh(0,.075,.1),.05,.046,PINK));meshes.append(sdf_mesh(K,.02))
    for s,n in((-1,'L'),(1,'R')):
        p=[h(s*.13,.06,.125),h(s*.165,-.08,.165)]+[V(*x) for x in q['cloth'+n]];meshes.append(ribbon(p,Rh@V(1,0,.0),.045,.095,PINK))
    J['grip']=V(*q['grip']);meshes.append(sword(J['grip'],q['sword'],q['flat']));J['tip']=J['grip']+unit(V(*q['sword']))*1.25
    out=sys.argv[1];o=0;vs,ns,cs,fs=[],[],[],[]
    for v,f,n,cc in meshes:vs.append(v);ns.append(n);cs.append(cc);fs.append(f+o);o+=len(v)
    v=np.vstack(vs).astype('f4');n=np.vstack(ns).astype('f4');cc=np.vstack(cs).astype('f4');f=np.vstack(fs).astype('u4')
    import base64;e=lambda a:base64.b64encode(a.tobytes()).decode()
    json.dump(dict(v=e(v),n=e(n),c=e(cc),f=e(f),J={k:list(x) for k,x in J.items()},label=q['label']),open(f'{out}/{name}.json','w'))
    return name,len(f)
if __name__=='__main__':
    with Pool() as p:print(p.map(build,POSES.items()))
