"""大鎌の子: VRoidで服まで着せたキャラを、大鎌専用の動き(anim7: 横に刈る反撃・パリィ・決め技)で動かす。骨の長さは着せたキャラに合わせて計算し直すので、両手が柄に届く
MOTION=anim7 WHOLE=全身のVRM PAINT=0 (ほか vroid.py と anim7 の環境変数) python3 kama.py three.min.js 出力先 [コマ名_番号 ...] [--cine]
出力は vita.py と同じ(atlas_f/atlas_c/anim.json、--cine なら atlas_x/cine.json)"""
import os,sys,json,subprocess,importlib
os.environ.pop('VITA',None);A_=sys.argv[1:];sys.argv=sys.argv[:1]
import vroid as v,reaper
from vroid import np,ID,P0,ND,PA,MS,TX,DT,Image,Pool
from scipy.ndimage import gaussian_filter as GF
M=v.M;F=np.array([-1.,1,-1]);NM=[x['name'] if x.get('name','').startswith('J_Bip_') else f'n{i}' for i,x in enumerate(ND)]
M.G=M.Bones([{'name':n} for n in NM],PA);M.O={n:P0[i]*F/100 for i,n in enumerate(NM)};M.WD=dict(hip=1,th=1,sh=1,head=1.);M.IVORY=True;M.RIM=np.array([.16,.10,.24]);M.TRAIL=(1.06,.34,1.10,'7d4fd6')
def white(a):   # 白い布は、ひだの濃淡を強めて少し沈め、影との差を残す
    c=a[...,:3];l=c.mean(-1);w=np.clip((l-.55)/.2,0,1)*np.clip((.16-(c.max(-1)-c.min(-1)))/.08,0,1);m=a[...,3]>.5;b=GF(l*m,26)/(GF(m.astype(float),26)+1e-3);d=np.clip((l-b)*5.5,-.34,.06);n=(np.array([.86,.845,.88])+d[...,None]*np.array([1.05,1.1,.9]));return np.dstack([c*(1-w[...,None])+n*w[...,None],a[...,3]])
for t in {q['t'] for q in MS if q['id']==2}:TX[t]=white(TX[t])
for q in MS:     # 長い裾に隠れる脚は少し細くし、布から突き出ないようにする
    if q['id']==1 and os.environ.get('LEG','1')=='1':
        for s in 'LR':
            a,b=P0[ID[s+'_UpperLeg']],P0[ID[s+'_LowerLeg']];k=(q['v'][:,0]*a[0]>0)&(q['v'][:,1]<a[1]+6)&(q['v'][:,1]>b[1]-12)&(abs(q['v'][:,0])<30);u=np.clip((q['v'][k,1]-b[1])/(a[1]-b[1]),-.4,1.2);c=b+(a-b)*u[:,None];q['v'][k]=np.where(np.array([1,0,1])>0,c+(q['v'][k]-c)*.80,q['v'][k])
CUR=[None]
def low(f):   # 高く上げた手を少し下げ、ふくらんだ袖で頭が隠れないようにする(軌跡も同じだけ下げる)
    f=list(f);i=next(k for k,x in enumerate(f) if isinstance(x,dict));q=dict(f[i]);y=.55*np.clip(q['grip'][1]-(q['hip'][1]+q['chest'][1]+.02),0,.35)
    for k in('grip','handR')+(('handL',) if q.get('two') else ()):q[k]=(q[k][0],q[k][1]-y,q[k][2])
    f[i]=q;t=f[i+2]
    if t:f[i+2]=[((a[0],a[1]-y,a[2]),b) for a,b in t]
    return tuple(f)
def bones(q):
    T=M.pose(q)['T'];A=np.array([T[n][0] for n in NM]);t=np.array([T[n][2] for n in NM]);return A*F[None,:,None]*F[None,None,:],t*F*100
def body(P):
    o=v.mesh(*CUR[0]);CUR.append([(p*v.FLIP,n*F,c,i) for p,n,c,a,i in o if a<0]);return [(p*v.FLIP,n*F,c,a,i) for p,n,c,a,i in o if a>=0]
def extras(P,ph):return CUR.pop()+reaper.scythe(P['grip']-P['d']*P['q'].get('slide',0),P['d'],P['flat'],M)
M.body=body;M.extras=extras
RIG=dict(kh=.10,bend=.45)     # 髪と裾の硬さ・角度の上限
def sim(a):
    """つながった一続きの動き。髪と裾を1/120秒ずつ進めながら、欲しいコマだけ書き出す"""
    pre,L,D=a;g=v.Rig();g.__dict__.update(RIG);B=[(bones(q),d) for q,d in pre]+[(bones(x[1]),x[4]) for x in L];o=None
    for i,((A,X),d) in enumerate(B):
        A0,X0=o or (A,X);k=max(1,int(round(d/DT)))
        for j in range(k):
            u=(j+1)/k;R=dict(enumerate(A0+(A-A0)*u));Y=dict(enumerate(X0+(X-X0)*u));R,Y=g.sway(R,Y)
        o=(A,X)
        if i>=len(pre):
            n,q,ph,tr,_,w=L[i-len(pre)]
            if w:CUR[:]=[(R,Y)];M.export(q,ph,f'{D}/{n}',tr)
def ps(a):return M.post(*a)
def main():
    sys.argv[1:]=A_
    T3,D,*N=[a for a in A_ if a[:2]!='--'];CN='--cine' in A_;os.makedirs(D,exist_ok=True);an=importlib.import_module(os.environ.get('MOTION','anim7'))
    an.FR=[low(f) for f in an.FR];an.CINE=[low(f) for f in an.CINE]
    G={};[G.setdefault(f[0],[]).append(f) for f in an.FR];idl=[(f[2],2.5/12) for f in G['idle']];J=[]
    if CN:
        FR=[f'cine_{i:02d}' for i in range(len(an.CINE))];r=lambda a,b:[(FR[i],*an.CINE[i][:3],an.CINE[i][4],not N or FR[i] in N) for i in range(a,b)];s,j=an.CINE_SHORT,an.CINE_JOIN;full=r(0,s)+r(j,len(FR));J=[(idl[:6],full,D),(idl[:6],r(s,j),D)]
    else:
        FR=[f'{f[0]}_{f[1]:02d}' for f in an.FR]
        for n,l in G.items():
            d=[2.5/12]*12 if n=='idle' else [min(x,.3) for x in an.DUR.get(n,[])];d+=[.075]*(len(l)-len(d));p=idl+(idl if n=='idle' else []);b={'strike':'charge','land':'leap'}.get(n);p=p+([(f[2],.08) for f in G[b]] if b else [])
            J.append((p,[(f'{n}_{f[1]:02d}',*f[2:5],x,not N or f'{n}_{f[1]:02d}' in N) for f,x in zip(l,d)],D))
    if N:FR=[f for f in FR if f in N];J=[j for j in J if any(x[-1] for x in j[1])]
    for i,a in TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    json.dump([[n,[['x',1080,1688]] if CN else [['f',1280,1536],['c',800,960]],an.CINE[int(n[5:])][3] if CN else None] for n in FR],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS)
    with Pool(4) as P:
        P.map(sim,J,chunksize=1);subprocess.run(['node',D+'/r.js',T3,D],check=True)
        for t in('x' if CN else 'fc'):M.atlas(P.map(ps,[(f'{D}/{n}',t) for n in FR]),f'{D}/atlas_{t}.png')
    if CN:
        for c in an.CINE:P=M.pose(c[0]);c[3]['g']=[round(float(x),3) for x in P['grip']+P['d']*(.10+c[0].get('out',0)*.5)+np.array([0,0,1])]
        json.dump({'cam':[c[3] for c in an.CINE],'dur':[c[4] for c in an.CINE],'hit':an.CINE_HIT,'short':an.CINE_SHORT,'join':an.CINE_JOIN,'step':an.CINE_STEP,'x':getattr(an,'CINE_X',None)},open(D+'/cine.json','w'))
    else:
        j={};[j.setdefault(f.rsplit('_',1)[0],[]).append(i) for i,f in enumerate(FR)];json.dump(j,open(D+'/anim.json','w'));json.dump(an.DUR,open(D+'/dur.json','w'))
    print(len(FR),'コマ')
if __name__=='__main__':main()
