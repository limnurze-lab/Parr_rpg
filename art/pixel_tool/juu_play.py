"""銃の子: 試作ページ用の全コマ。白=左右交互に弾いて余韻で回す、最後の一撃=腰の周りから背中へ回す、反撃=腰だめで溜めて撃つ。決め技は仮
WHOLE=全身のVRM PAINT=0 MOTION=anim7 python3 juu_play.py three.min.js 出力先 [コマ名_番号 ...]   出力は vita.py と同じ"""
import juu
from juu import *
from juu import k,K,T1,T2,T4,FIRE
# 衣装(outfit.py で変換したGLB)の材質: 肌・金・透けるヴェール。ヴェールは、色は後ろの髪や体と混ぜ、輪郭は濃い所だけ前の物として扱う
for q in k.MS:
    if q['nm']=='SKIN':q['id']=1
    if 'GOLD' in q['nm']:q['id']=3
VEIL=[60+q['t'] for q in k.MS if 'Mist' in q['nm']]
if VEIL:
    a='const m=new THREE.Mesh(G,M);';assert M.JS.count(a)==1;M.JS=M.JS.replace(a,'''if(k.tex===%d){M.uniforms.lo={value:0};M.fragmentShader=M.fragmentShader.replace('uniform float D,','uniform float lo,D,').replace('if(a.a<.5)discard;if(D<.5){gl_FragColor=vec4(a.rgb,1.);return;}','if(D<.5){if(lo>.5||a.a<.02)discard;gl_FragColor=vec4(a.rgb,a.a);return;}if(lo>.5?(a.a>=.6||a.a<.1):a.a<.6)discard;');M.blending=THREE.NormalBlending;
const M2=M.clone();M2.uniforms.T.value=M.uniforms.T.value;M2.uniforms.lo.value=1;M2.depthWrite=false;const w=new THREE.Mesh(G,M2);w.frustumCulled=false;w.position.z=1;w.renderOrder=-9;S.add(w);ms.push(M2);M.veil=1}'''%VEIL[0]+a+'if(M.veil)m.renderOrder=9;')
    a='ms.forEach(m=>m.uniforms.D.value=d);';assert M.JS.count(a)==1;M.JS=M.JS.replace(a,'ms.forEach(m=>{m.uniforms.D.value=d;if(m.veil){m.transparent=d===0;m.depthWrite=d>0}});')
k.RIG.clear();k.RIG.update(kh=.05,bend=.1,sbend=.86,vbend=.95)
k.sys.argv[1:]=ARG;A7=k.importlib.import_module('anim7');IDLE=drill(0);OFF=-9;S={};DUR={}
# 当たった瞬間からの時間, あとは juu.KEY と同じ並び。画面から切れないよう、余韻は体の近くで回す
KP=np.array([
 [.00,-.05,-.07, 16,-10, 20,  .06, .22,-.48, -.44, .00, .08, -200,.26],
 [.08,-.05,-.08, 17,-10, 21,  .08, .20,-.46, -.44, .00, .08, -193,.26],
 [.22, .02,-.03,  4,  6, -4,  .34, .26,-.24, -.46, .06, .06, -330,.28],
 [.38, .05,-.01, -3, 10,-12,  .38, .06,-.12, -.42, .04, .02, -455,.28],
 [.54, .04,-.03,  2,  5, -6,  .30,-.06,-.28, -.38,-.04,-.02, -545,.28],
 [.70, .01,-.02,  2,  1, -7,  .28,-.10,-.22, -.32,-.24,-.05, -625,.12],
 [.86, .00, .00,  0,  0, -8,  .27,-.10,-.20, -.30,-.32,-.05, -642,.00]])
KB=np.array([
 [.00,-.09,-.08, 16,-15, 36,  .42,-.08, .08, -.30, .20,-.46, -850,.26],
 [.08,-.09,-.08, 17,-15, 36,  .42,-.08, .08, -.32, .18,-.44, -843,.26],
 [.24,-.08,-.03,  0,-12, 28,  .44,-.02, .06, -.46, .20,-.20, -985,.28],
 [.42,-.08,-.02, -4,-11, 24,  .44,-.04, .06, -.46, .08,-.10,-1110,.28],
 [.56,-.04,-.04,  4, -4, 10,  .24,-.06,-.30, -.24,-.02,-.36,-1200,.28],
 [.68, .01,-.03,  6,  2, -4,  .14,-.10,-.38, -.12,-.10,-.38,-1285,.26],
 [.84, .01,-.01,  2,  1, -8,  .27,-.10,-.22, -.26,-.26,-.10,-1350,.08],
 [.96, .00, .00,  0,  0, -8,  .27,-.10,-.20, -.30,-.32,-.05,-1362,.00]])
def swing(X,t,left=0.):
    a=PC(X[:,0],X[:,1:])(min(t,X[-1,0]));w=ss(X[-3,0],X[-1,0],t);q=K.pose('2H_Ranged_Aiming',.02,yaw=0.);q['hip']=(q['hip'][0]+a[0],q['hip'][1]+a[1],q['hip'][2]);q=lean(q,*a[2:5]);th=np.radians(a[11]);e=unit(V(0,1,.85*w-.12));return put(q,a[5:8],a[8:11],V(np.cos(th),0,0)+e*np.sin(th),V(-np.sin(th),0,0)+e*np.cos(th),a[12],left)
def step(q,t,to,mv,out):
    """弾いた反動の踏み込み。to=足の置き場(左, 右) mv=上げる足 out=戻し始めと終わり"""
    q=dict(q);u=np.clip((t+.05)/.14,0,1);w=ss(0,1,u);b=1-ss(*out,t);r_=np.sin(np.pi*np.clip((t-out[0])/(out[1]-out[0]),0,1));a=t-.07;dip=(-.10*np.exp(-a*7)*min(1,a/.03) if a>0 else .02*w)-.03*w
    for n,c in zip('LR',to):f=q['foot'+n];q['foot'+n]=(f[0]+c[0]*w*b,f[1]+(.17*np.sin(np.pi*u)**.8 if n==mv else 0)+(.07*r_ if n==mv else 0),f[2]+c[1]*w*b)
    m=(np.array(to[0])+to[1])/2*w*b;e=V(m[0],dip*b,m[1])
    for c in('hip','grip','handR','handL'):q[c]=tuple(V(*q[c])+e)
    return q
def cut(n,L,d):S[n]=L;DUR[n]=[round(float(x),3) for x in d]
def times(t):return list(np.diff(t))+[t[-1]-t[-2]]
S['idle']=[(dict(IDLE,**{c:tuple(V(*IDLE[c])+V(.004*np.cos(z),.012*np.sin(z),0)) for c in('hip','grip','handR','handL')},sword=tuple(unit(V(*IDLE['sword'])+V(.03*np.sin(z-.8),0,0)))),OFF) for z in np.linspace(0,2*np.pi,12,endpoint=False)]
t=[0,.05,.10,.15,.20,.26,.32,.38,.45,.52,.60,.69,.78]
cut('parry',[(step(swing(KP,x),x,FT[0],'L',(.55,.84)),OFF) for x in t],times(t))
t=[0,.05,.10,.15,.21,.28,.35,.42,.50,.57,.64,.72,.80,.88]
cut('parryB',[(step(swing(KB,x,1-ss(.60,.76,x)),x,FT[1],'R',(.62,.92)),OFF) for x in t],times(t))
H=.17;t=[.17,.21,.26,.32,.38,.44,.50,.56,.62,.68,.74,.80,.86,.92,.98,1.04,1.09,1.14,1.19,1.24,1.29,1.34]     # 腰の周りから背中へ → そのまま小脇へ
END_=T4-T1;cut('spin',[(step(move(T1+x),x-H,FT[2],'L',(T2-T1-H,END_-H)),OFF) for x in t]+[(blend(hipfire(0),IDLE,w),OFF) for w in(.3,.65,.9)],times(t)[:-1]+[.45,.06,.06,.06])
cut('charge',[(blend(IDLE,hipfire(0),.4),OFF),(blend(IDLE,hipfire(0),.8),OFF)]+[(hipfire(0,-r),-20-c) for r,c in((0,0),(.08,.15),(.16,.35),(.22,.6),(.25,.85))]+[(hipfire(0,-.25-.03*np.sin(z)),-21-.15*np.sin(z)) for z in np.linspace(0,2*np.pi,4,endpoint=False)],[.05,.05,.06,.08,.10,.10,.10])
def shot(n,big,tail,td):     # 撃つ: 最初の4コマは閃光。画面が止まる間も光が残る
    L=[(dict(hipfire(0,r),big=big),FIRE+a) for r,a in((.45,.01),(1,.03),(.95,.05),(.85,.078),(.62,.13),(.44,.19),(.30,.26),(.20,.34),(.12,.43),(.06,.53))];cut(n,L+tail,[.034,.034,.034,.06,.06,.06,.07,.08,.09,.09]+td)
shot('strike',2.,[(blend(hipfire(0),IDLE,w),FIRE+a) for w,a in((.25,.62),(.6,.69),(.88,.74))],[.06,.06,.06])
cut('leap',[(move(T1+x),OFF) for x in(1.02,1.14,1.24)]+[(hipfire(0,-.3),-21)],[.05,.06,.06,9])
shot('land',3.,[(blend(hipfire(0),swing(KP,.38),ss(0,1,w)),FIRE+a) for w,a in((.35,.62),(.75,.70))]+[(swing(KP,x),OFF) for x in(.38,.47,.56,.66,.76,.86)],[.05,.05,.06,.06,.06,.06,.06,.06]);DUR['landHold']=17
for n in('dodgeR','dodgeL','hit'):     # 体は anim7 のまま、銃を胸の前に抱える
    qs=[f[0] for f in A7.S[n]];L=[]
    for i,q in enumerate(qs):
        c=V(*q['hip'])+V(*q['chest']);sg=dict(dodgeR=1,dodgeL=-1,hit=.4)[n];d=unit(V(.45*sg,.80,-.45 if n!='hit' else -.2));q=gun(q,d,unit(V(0,.5,-.8)),two=True,g=c+V(.16,-.20,-.28));q['left']=0.;q['slide']=0;L.append((blend(q,IDLE,{len(qs)-2:.5,len(qs)-1:.85}.get(i,0)),OFF))
    cut(n,L,A7.DUR[n])
DUR.pop('idle',None)
if __name__=='__main__':
    T3,D,*N=ARG;os.makedirs(D,exist_ok=True);idl=[(f[0],2.5/12) for f in S['idle']];J=[];FR=[f'{n}_{i:02d}' for n,s in S.items() for i in range(len(s))]
    for n,s in S.items():
        d=[2.5/12]*12 if n=='idle' else [min(x,.3) for x in DUR[n]];d+=[.075]*(len(s)-len(d));p=idl+(idl if n=='idle' else []);b={'strike':'charge','land':'leap'}.get(n);p=p+([(f[0],.08) for f in S[b]] if b else [])
        J.append((p,[(f'{n}_{i:02d}',q,ph,None,None,x,not N or f'{n}_{i:02d}' in N) for i,((q,ph),x) in enumerate(zip(s,d))],D))
    J=[(p,[(a,q,ph,tr,x,w) for a,q,ph,tr,_,x,w in l],D) for p,l,D in J]
    if N:FR=[f for f in FR if f in N];J=[j for j in J if any(x[-1] for x in j[1])]
    for i,a in v.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    json.dump([[n,[['f',1280,1536],['c',800,960]],None] for n in FR],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS)
    with Pool(4) as P:
        P.map(k.sim,J,chunksize=1);k.subprocess.run(['node',D+'/r.js',T3,D],check=True)
        for t in 'fc':M.atlas(P.map(k.ps,[(f'{D}/{n}',t) for n in FR]),f'{D}/atlas_{t}.png')
    j={};[j.setdefault(f.rsplit('_',1)[0],[]).append(i) for i,f in enumerate(FR)];json.dump(j,open(D+'/anim.json','w'));json.dump(DUR,open(D+'/dur.json','w'));print(len(FR),'コマ')
