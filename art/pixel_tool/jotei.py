"""大剣の子(女帝騎士): ユーザー制作の衣装を着せた全身に、今までの大剣の動きをそのまま移して試作ページ用のコマにする。剣の軌道とタイミングは taiken.py と同じ
outfit.py で変換したGLBを WHOLE に、衣装の模様(brocade.png と inlay.png)のフォルダを ORN に入れる。ほかは taiken.py と同じ
CG=.. HAIR=.. HEAD=.. WHOLE=.. ORN=.. PAINT=0 python3 jotei.py three.min.js 出力先 [動き:番号 ...]   出力は taiken.py と同じ。動きの代わりに cut と書くと、カットインの目元 cut.png(180x90)だけを描く"""
import os,sys
ARGS=sys.argv[1:];sys.argv=sys.argv[:1]+ARGS[:2]
import vroid as v
from vroid import t,np,json,Image,M,FLIP,K,DT,Pool,ID,u_
ORN=os.environ['ORN']+'/';Image.MAX_IMAGE_PIXELS=None
H=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)])/255
GOLD,STEEL,HIDE,LACQ,WOOL=H('bb9050'),H('2e2d39'),H('3a2622'),H('292029'),H('6c1727')     # 敵の赤攻撃と紛れないよう、マントは暗い深紅
# 質感は同梱の設定(Knight_Final)に寄せる: 鋼は縁の光が強く、マントは起毛の鈍い光、髪と肌は縁と影が暖かい色
M.HAIRHI='fff0d8';M.TONE={1:((.065,.044,.039),(.93,.80,.80),(.80,.62,.66)),2:((.25,.25,.27),(.62,.60,.68),(.44,.42,.54)),4:((.15,.13,.10),(.76,.66,.63),(.56,.45,.45)),5:((.16,.06,.08),(.68,.56,.64),(.46,.34,.46))}
gray=lambda n,s:np.array(Image.open(ORN+n).convert('L').resize((s,s),Image.LANCZOS),float)/255
def inlay(base,g,k):g=np.clip(g*k,0,1)[...,None];a=base*(1-g)+GOLD*g;return np.dstack([a,np.ones(a.shape[:2])])
flat=lambda c:np.dstack([np.tile(c,(8,8,1)),np.ones((8,8))])
_i=gray('inlay.png',2048);y=(np.arange(256)+.5)/256;band=(abs(y-.89)<.03)|(abs(y-.735)<.02);hem=inlay(WOOL,np.tile(band[:,None].astype(float),(1,8)),1)
NEW={200:inlay(STEEL,_i,1.15),201:inlay(HIDE,_i,.8),202:flat(STEEL),203:flat(HIDE),204:flat(LACQ),205:inlay(WOOL,gray('brocade.png',2048),1.1),206:hem,207:flat(GOLD),208:flat(H('f2d28c'))}
L=[]
for q in v.MS:
    nm=q['nm'];x=q['uv'][q['f']][:,:,0].mean(1);c=None
    if nm=='SKIN':q['id']=1
    if 'GOLD_' in nm:c=[((x<-.5)&(x>-1.5),208,3),(~((x<-.5)&(x>-1.5)),207,3)]
    elif 'Black steel' in nm:c=[(x>.001,200,2),(x<=.001,202,2)]
    elif 'Lacquer' in nm:c=[(x>.001,201,2),(x<-2.5,203,2),((x>=-2.5)&(x<=.001),204,2)]
    elif 'Garnet' in nm:c=[(x<=1.5,205,5),(x>1.5,206,5)]
    if c is None:L.append(q);continue
    for m,tx,i in c:
        if m.any():uv=q['uv'];uv=uv.copy();uv[:,0]=np.clip(uv[:,0],0,1) if tx!=206 else .5;L.append({**q,'f':q['f'][m],'t':tx-60,'id':i,'uv':uv})
v.MS[:]=L
for i in {q['t'] for q in v.MS if q['id']==4}:     # 髪: 同梱の髪の設定と同じ、灰がかった淡い金髪
    a=v.TX[i];u=np.clip(.84+.95*(a[...,:1]-.57),.01,1);v.TX[i]=np.dstack([H('47342f')*(1-u)+H('efdcc0')*u,a[...,3]])
for i in {q['t'] for q in v.MS if 'Brow' in q['nm']}:a=v.TX[i];l=a[...,:3].mean(-1,keepdims=True);v.TX[i]=np.dstack([H('4f3b34')*(1-l)+H('b59a82')*l,a[...,3]])     # 眉も髪に合わせる
CAPE=np.array(['Cape' in v.ND[c[0]]['name'] for c in v.CH]);v.CH[CAPE,3]=2     # マントは髪と別の硬さで揺らす
RIG=dict(kh=.085,bend=.45,vbend=.93,vtop=(3,.985));TAU=2*np.pi     # マントは肩側の3節を固め、裾側だけ遅らせる(同梱の drape.gd と同じ考え)
SOLE=v.P0[ID['L_ToeBase']][1]-min(q['v'][:,1].min() for q in v.MS);BALL=v.BD['ball_l'][1,3]
def ground(X,W):     # 新しい靴の底を、前の姿の足の高さに合わせる
    d=min(W[k][1,3] for k in('ball_l','ball_r'))-BALL+SOLE-min(X[ID[k]][1] for k in('L_ToeBase','R_ToeBase'));return {i:x+[0,d,0] for i,x in X.items()}
def sim(a):
    n,D,want=a;g=v.Rig();g.__dict__.update(RIG);F=[];ph=[0.]
    def step(W,wind):
        if g.p is not None:
            r=(v.CH[CAPE,2]+1)/7;g.p[CAPE]+=(np.outer(r,wind)+np.stack([np.sin(ph[0]*TAU+r*3)*34,0*r,np.cos(ph[0]*TAU+r*2)*20],1)*r[:,None])*DT*DT
        ph[0]=(ph[0]+DT/2.5)%1;return g.pose(W)
    def play(m,end,cb=None,w=np.zeros(3)):
        for i in range(int(round(end/DT))):
            if i%2==0 or cb:W=t.at(m,i*DT)
            P=step(W,w);cb and cb((i+1)*DT,W,P)
    play('idle',2.5)
    if n in t.PREV:play(t.PREV[n],.66 if t.PREV[n]=='charge' else .45)
    if n=='idle':T=[(i+.5)*2.5/12 for i in range(12)]
    else:d=t.DUR[n][:]+([.075]*4 if n=='charge' else []);d=[min(x,.3) for x in d];T=list(np.cumsum(d)-np.array(d)*(.15 if n in('strike','land','parry','parryB') else .5))
    ix=[0]
    def cb(u,W,P):
        while ix[0]<len(T) and u>=T[ix[0]]-DT/2:
            i=ix[0];ix[0]+=1
            if want and str(i) not in want:continue
            R,X=P;X=ground(X,W);o=v.scene(W,R,X);a,b=t.TRAIL.get(n,(0,0));tn=u-DT
            if a<=i<b:p,m,c,x,y=t.trail(n,tn-(.075 if i<3 else .11),tn);o.append(((p+X[ID['R_Hand']]-W['hand_r'][:3,3])*FLIP*K,m*[-1,1,-1],c,x,y))
            t.writes(o,f'{D}/{n}_{i:02d}');F.append(f'{n}_{i:02d}')
    wd=np.array([0,0,-170.]);wd[0]={'dodgeR':500,'dodgeL':-500}.get(n,0);play(n,T[-1]+DT*2,cb,wd*(n!='idle'));return F
def cut(D):     # 決め技のカットイン(目元)。構えのまま、顔の正面から寄って撮る
    g=v.Rig();g.__dict__.update(RIG);W=t.at('idle',0)
    for _ in range(200):R,X=g.pose(W)
    h=ID['C_Head'];T=np.array([-1,1,-1]);w=lambda q:[float(x) for x in (X[h]+R[h]@np.array(q,float))*FLIP*K*T+[0,0,1]];t.writes([(p*T,n*T,*r) for p,n,*r in v.scene(W,R,X)],D+'/cut');e=np.array(json.loads(os.environ.get('CUT','[[-9,3,38],[0,8.2,0]]')));return [['cut',[['x',720,360]],dict(p=w(e[0]),l=w(e[1]),f=23,r=-.10)]]
def ps(a):return M.post(*a)
if __name__=='__main__':
    T3,D,*only=ARGS;sys.argv[1:]=ARGS[:2];os.makedirs(D,exist_ok=True);t.textures(D,1)
    for i,a in {**{60+i:a for i,a in v.TX.items()},**NEW}.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{i}.png')
    if only==['cut']:json.dump(cut(D),open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS);t.subprocess.run(['node',D+'/r.js',T3,D],check=True);Image.fromarray(ps((D+'/cut','x'))).save(D+'/cut.png');sys.exit()
    O=['idle','charge','strike','parry','parryB','dodgeR','dodgeL','hit','land','leap'];w={}
    for x in only:k,_,i=x.partition(':');w.setdefault(k,[]).append(i)
    with Pool(4) as P:
        names=sum(P.map(sim,[(n,D,w.get(n)) for n in(w or O)],chunksize=1),[]);sz=[['f',1280,1536]]
        json.dump([[n,sz,None] for n in names],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS);t.subprocess.run(['node',D+'/r.js',T3,D],check=True)
        for s,_,_ in sz:M.atlas(P.map(ps,[(f'{D}/{n}',s) for n in names]),f'{D}/atlas_{s}.png')
    j={}
    for i,n in enumerate(names):j.setdefault(n.rsplit('_',1)[0],[]).append(i)
    json.dump(j,open(D+'/anim.json','w'));json.dump(t.DUR,open(D+'/dur.json','w'));print(len(names),'コマ')
