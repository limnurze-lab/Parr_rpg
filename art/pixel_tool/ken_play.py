"""拳の子の全部の動きをコマにする(素手)。環境変数は ken.py と同じ
python3 ken_play.py three.min.js 作業先 出力名(.png/.json) [--draft 動きの名前 ...] → コマのアトラスと [コマ番号, 時間, 手・肩・足の画面位置]"""
import sys
AR=sys.argv[1:];sys.argv=[sys.argv[0],AR[0],AR[1]]
import ken as K
from ken import clip,trunk,aim,hand,legs,mixb,np,ID,v,k,M,F,os,json,Image,Pool,eu,kamae,parry,kaihi,tetsuzan
D=AR[1];OUT=AR[2];ONLY=AR[4:] if '--draft' in AR else None
NM={i:n for n,i in ID.items()};SW={i:ID[('R' if n[0]=='L' else 'L')+n[1:]] if n[:2] in('L_','R_') else i for i,n in NM.items() if n[:2] not in('L_','R_') or ('R' if n[0]=='L' else 'L')+n[1:] in ID};FX_=np.diag([-1.,1,1])
mir=lambda B:{SW[i]:FX_@m@FX_ for i,m in B.items()}
def sway_(a):B=kamae();trunk(B,2.2*np.sin(a),1.6*np.cos(a),0);return B
def hiji():     # 右肘を外へ張り出し、刃を受ける。背中から見て隠れない右側へ
    B=clip('box_02',2.1);trunk(B,30,12,10,(6,4,2));legs(B,((.42,-.72,-.55),(.34,-.74,-.58),(.75,-.42,.40)),((-.50,-.50,.70),(-.06,-.99,-.12),(-.45,-.40,.80)));aim(B,'R','ua',(-.86,.34,.38));aim(B,'R','la',(.62,.42,.66));hand(B,'R',(.7,.3,.6),(0,-1,.2),1);aim(B,'L','ua',(.75,-.50,-.45));aim(B,'L','la',(.05,.10,1));hand(B,'L',(0,.1,1),(-.3,1,0),1);return B
def kuguri():     # 肘から背中へ: 沈みながら身を回す
    B=clip('km_shoulder_charge_inplace',.49,-105);trunk(B,-20,34,2,(-60,16,0));legs(B,((-.20,-.30,.90),(.05,-.96,-.28),(-.60,-.40,.60)),((.50,-.42,-.60),(.20,-.86,-.45),(-.60,-.42,-.40)));aim(B,'L','ua',(-.45,-.70,.45));aim(B,'L','la',(-.75,-.40,-.30));hand(B,'L',(-.7,-.5,-.2),(0,-1,0),.6);aim(B,'R','ua',(-.70,-.10,-.60));aim(B,'R','la',(-.55,.65,-.40));hand(B,'R',(-.4,.8,-.3),(0,-.2,1),.1);return B
def kou():     # 鉄山靠: 背中でぶつかり、後ろの手を高く張る
    B=tetsuzan();aim(B,'R','ua',(-.62,.62,-.45));aim(B,'R','la',(-.42,.88,-.15));hand(B,'R',(-.3,.95,-.1),(-.3,0,.9),.05);return B
def fumi():     # 踏み込みの直前: 膝を上げて身をひねる
    B=clip('km_shoulder_charge_inplace',.3,-40);trunk(B,-22,10,4,(-10,4,0));legs(B,((-.05,-.05,1),(.05,-.95,.15),(-.25,-.45,.85)),((.14,-.95,-.20),(.12,-.96,-.22),(-.45,-.42,.60)));aim(B,'L','ua',(.55,-.30,.70));aim(B,'L','la',(-.55,.75,.30));hand(B,'L',(-.5,.8,.2),(-.4,0,-.9),.1);aim(B,'R','ua',(-.80,-.20,-.50));aim(B,'R','la',(-.50,.70,.30));hand(B,'R',(-.4,.8,.2),(.4,0,.9),.1);return B
def tame():     # 決め技の溜め: 腰を落とし、両手の間に気を集める
    B=clip('km_shoulder_charge_inplace',.49,30);trunk(B,-8,14,0,(-4,2,0));legs(B,((.70,-.62,.40),(.10,-.98,-.12),(.45,-.42,.80)),((-.72,-.62,-.05),(-.16,-.95,-.22),(-.70,-.42,.50)));aim(B,'L','ua',(.85,-.40,.10));aim(B,'L','la',(-.55,-.10,.80));hand(B,'L',(-.6,.1,.8),(-.6,-.7,-.2),.12);aim(B,'R','ua',(-.90,-.28,.05));aim(B,'R','la',(-.20,.35,.90));hand(B,'R',(.1,.4,.9),(.6,-.6,-.2),.12);return B
def yarare():     # 被弾: のけぞる
    B=clip('box_03',0.,-20);trunk(B,-18,-22,10,(-20,-14,8));aim(B,'L','ua',(.85,.10,.45));aim(B,'L','la',(.35,.75,.50));hand(B,'L',(.3,.9,.2),(-.3,-.2,.9),.2);aim(B,'R','ua',(-.85,-.15,.35));aim(B,'R','la',(-.60,.45,.55));hand(B,'R',(-.5,.7,.4),(.3,0,.9),.2);return B
def hip(B,y,p,r):B[ID['C_Hips']]=eu(y,p,r)@B[ID['C_Hips']]     # 腰ごと傾ける(脚はあとで決め直す)
def arms(B,L,R):     # 腕を決め直す。1本ごとに (二の腕, 前腕, 指先, 手のひら, 握り)
    for s_,q in(('L',L),('R',R)):aim(B,s_,'ua',q[0]);aim(B,s_,'la',q[1]);hand(B,s_,*q[2:])
def wa(k):     # パリィ: 右手で大きな輪を描いて払う。0=下から 1=外へ払う 2=頭の上 3=反対側へ降ろす。左手は逆回り
    B=clip('box_03',0.,[-6,14,8,-8][k]);trunk(B,*[(-14,8,4),(22,-2,-6),(14,-8,-3),(-16,4,5)][k],(0,1,0))
    arms(B,[((.70,-.10,.70),(-.35,.75,.55),(-.3,.85,.4),(-.6,-.2,.8),.05),((.80,-.52,.20),(.30,-.35,.88),(.3,-.2,.9),(-.5,-.8,0),.08),((.85,-.45,-.10),(.70,-.55,.45),(.7,-.5,.5),(0,-1,.2),.05),((.75,.15,.62),(.20,.80,.55),(.1,.9,.3),(-.3,-.2,.9),.05)][k],
        [((-.62,-.72,.30),(.10,-.55,.83),(.1,-.5,.85),(.4,-.7,0),.05),((-.86,.20,.47),(-.70,.52,.48),(-.7,.6,.3),(-.45,-.2,.87),.03),((-.52,.82,.22),(-.20,.96,.18),(-.05,1,.1),(0,0,1),.03),((-.35,.45,.82),(.40,.45,.80),(.6,.4,.7),(.3,-.6,.7),.05)][k]);return B
def sway(u):     # 回避: 両手を後ろで組み、足は動かさず上体だけで外す
    B=clip('box_03',0.,-4);hip(B,0,-3*u,15*u);trunk(B,-8*u,-6*u,44*u,(4,2,30*u));legs(B,((.16,-.98,.10),(.04,-.99,-.06),(.40,-.42,.82)),((-.22,-.96,.12),(-.04,-.99,-.12),(-.40,-.42,.82)))
    T=eu(-8*u,-9*u,59*u);v_=lambda *d:tuple(T@np.array(d,float));arms(B,(v_(.50,-.78,-.38),v_(-.72,-.38,-.58),v_(-.9,-.3,-.2),v_(0,0,-1),.25),(v_(-.50,-.78,-.38),v_(.72,-.30,-.62),v_(.9,-.3,-.2),v_(0,0,-1),.25));return B
GL=((.75,-.55,-.38),(.20,.35,.92),(.2,.35,.92),(-.3,1,0),1);GR=((-.75,-.58,-.35),(-.15,.30,.94),(-.15,.3,.94),(.3,1,0),1)
def atk(k):     # 連打の6つ。体全体を使って大きく。手足は横ではなく敵(前)へ伸ばす。向きの前の成分を大きく、右へは背中から見える分だけ
    y=[8,-10,0,4,8,30][k];B=clip('box_02',2.1,y)
    if k==0:trunk(B,34,14,2,(0,2,0));legs(B,((.42,-.62,-.66),(.34,-.68,-.66),(.70,-.42,.50)),((-.34,-.46,.82),(.0,-.99,-.12),(-.30,-.40,.87)));arms(B,((.80,.05,-.60),(.72,.40,-.55),(.7,.5,-.5),(0,-1,0),.05),((-.52,.30,.80),(-.30,.34,.89),(-.30,.34,.89),(0,-1,.2),1))     # 踏み込んで伸び切る突き
    if k==1:trunk(B,-34,10,-4,(-4,2,0));legs(B,((.22,-.50,.84),(.04,-.99,-.10),(.25,-.40,.88)),((-.42,-.62,-.66),(-.34,-.70,-.64),(-.7,-.42,.4)));arms(B,((.30,.80,.52),(-.40,.44,.80),(-.4,.4,.8),(0,-.8,.6),1),((-.74,-.30,-.60),(-.70,.30,-.65),(-.7,.4,-.6),(0,-1,0),.05))     # 頭の上から振り下ろす
    if k==2:hip(B,-6,-20,-6);trunk(B,-10,-30,-12,(0,-14,-6));legs(B,((.12,-.98,.14),(.04,-.99,.02),(.40,-.42,.82)),((-.40,.50,.77),(-.32,.56,.76),(-.30,.93,.10)));arms(B,((.86,-.10,-.10),(.70,.60,.35),(.6,.7,.3),(-.3,-.2,.9),.05),((-.80,-.52,-.25),(-.70,-.10,.70),(-.6,.1,.75),(.3,-.8,.4),.1))     # 上体を手前へのけぞらせ、足の裏を敵へ突き出す蹴り
    if k==3:trunk(B,22,14,0,(0,1,0));legs(B,((.62,-.52,-.58),(.36,-.84,-.42),(.70,-.42,.50)),((-.50,-.46,.73),(-.04,-.99,-.12),(-.45,-.40,.80)));arms(B,((.88,.36,-.30),(.80,.60,-.05),(.7,.7,0),(0,-.2,1),.03),((-.56,.14,.82),(-.34,.24,.91),(-.15,.95,.25),(-.1,-.2,.97),.03))     # 低く入って掌を打ち出す
    if k==4:trunk(B,30,-14,-6,(0,-8,0));legs(B,((.22,-.94,-.26),(.14,-.96,-.24),(.5,-.6,.62)),((-.28,-.50,.82),(-.06,-.98,-.18),(-.25,-.42,.87)));arms(B,GL,((-.50,.40,.77),(-.18,.88,.44),(-.15,.9,.4),(.2,-.4,.9),1))     # 伸び上がる突き上げ
    if k==5:hip(B,26,-6,-16);trunk(B,14,-14,-34,(0,-4,-14));legs(B,((.16,-.98,.06),(.04,-.99,-.04),(.70,-.42,.55)),((-.52,.34,.78),(-.42,.42,.80),(-.86,.50,.10)));arms(B,((.80,-.30,-.40),(.75,-.60,.10),(.7,-.7,.1),(0,-.3,1),.05),((-.55,.10,-.80),(-.75,.35,-.55),(-.8,.4,-.4),(0,0,-1),.05))     # 体を倒し切り、かかとから突き抜く蹴り
    return B
Z=(0,0,0);k0=kamae();HJ=[.034,.034,.034,.05,.05,.05,.05,.05,.09,.06,.06,.06,.06,.07,.07,.07,.07,.07];HS=[.034,.034,.034,.08,.06,.06,.06,.06,.06,.06]
# 動き: (通しの姿勢 [(秒, 姿勢, 踏み込みcm)], コマの長さ, 鏡写しか)
PD=[.05,.05,.05,.055,.055,.055,.055,.06,.06,.06];SD=[.034,.034,.034,.1,.06,.06,.06,.06,.06,.06,.06,.06,.06,.06,.06];DD=[.045,.045,.055,.055,.055,.055,.055,.06,.06];HD=[.06]+[.07]*7;CD=[.05,.06,.07]
def mk():
    A={}
    A['idle']=([(i*2.5/12,sway_(i/12*6.2832),Z) for i in range(13)],[2.5/12]*12,0)
    w=[wa(i) for i in range(4)];p=[(-.05,w[0],Z),(.0,mixb(w[0],w[1],.6),(0,0,8)),(.05,w[1],(0,0,14)),(.12,w[1],(0,0,13)),(.24,w[2],(0,0,9)),(.36,w[3],(0,0,5)),(.62,k0,Z)];A['parry']=(p,PD,0);A['parryB']=(p,PD,1)
    h=hiji();u=kuguri();z=kou();st=[(-.04,k0,Z),(.0,mixb(k0,h,.45),(0,0,16)),(.034,mixb(k0,h,.8),(-6,0,44)),(.068,h,(-12,0,66))]
    A['hiji']=(st+[(.20,h,(-12,0,68)),(.27,u,(-18,0,84)),(.31,u,(-20,0,90)),(.36,z,(-26,0,114)),(.64,z,(-26,0,110)),(1.02,k0,Z)],HJ,0);A['hijiS']=(st+[(.26,h,(-12,0,66)),(.60,k0,Z)],HS,0)
    f=fumi();A['strike']=([(-.04,k0,Z),(.0,mixb(k0,f,.8),(0,0,18)),(.034,f,(-10,0,50)),(.068,mixb(f,z,.75),(-20,0,86)),(.102,z,(-26,0,108)),(.40,z,(-26,0,106)),(.80,k0,Z)],SD,0)
    e=sway(1);p=[(-.05,k0,Z),(.0,mixb(k0,e,.7),(-10,0,0)),(.045,e,(-18,0,0)),(.32,sway(.88),(-16,0,0)),(.50,k0,Z)];A['dodgeR']=(p,DD,0);A['dodgeL']=([(t,mixb(k0,b,.86) if b is not k0 else b,(o_[0]*-1.6 if o_[0] else 0,0,0)) for t,b,o_ in p],DD,1)
    y=yarare();A['hit']=([(-.04,k0,Z),(.0,mixb(k0,y,.7),(0,0,-10)),(.07,y,(4,0,-24)),(.24,y,(4,0,-24)),(.55,k0,Z)],HD,0)
    r=[atk(i) for i in range(6)];o=[82,80,74,84,78,72];ox=[8,4,14,8,6,16];ks=[]
    for i in range(-12,14):
        q=i%12;n=q//2;ks.append((i*.1,r[n],(ox[n],0,o[n])) if q%2 else (i*.1,mixb(r[n-1],r[n],.5),(8,0,64)))
    A['rush']=(ks,[.1]*12,0)
    c=tame();A['charge']=([(-.04,k0,Z),(.0,mixb(k0,c,.4),Z),(.11,c,Z),(1.,c,Z)],[.05,.06,.07,.09,.09,.09,.09],0);return A
def sim(a):
    n,(ks,du,m)=a;g=v.Rig();g.__dict__.update(kh=.06,bend=.2,sbend=.1);S=[(t,mir(b) if m else b,np.array(o,float)*([-1,1,1] if m else 1)) for t,b,o in ks];key=set.intersection(*[set(b) for _,b,_ in S]);S=[(t,{i:b[i] for i in key},o) for t,b,o in S];out=[]
    k0_={i:k0[i] for i in key if i in k0};first=S[0][1]
    for _ in range(170):R,X=g.pose(None,RB=k0_ if len(k0_)==len(key) and n!='rush' else first)
    T=np.cumsum([0]+du[:-1]);loops=2 if n=='idle' else 1;t=S[0][0];end=S[-1][0];w=0
    for lp in range(loops):
        j=0;t=S[0][0]
        while j<len(du):
            i=max(0,sum(t+1e-6>=q[0] for q in S)-1);i=min(i,len(S)-2);u=np.clip((t-S[i][0])/(S[i+1][0]-S[i][0]),0,1);u=u if n=='idle' else u**.8 if n=='rush' else u*u*(3-2*u);B=mixb(S[i][1],S[i+1][1],u);o=S[i][2]*(1-u)+S[i+1][2]*u;R,X=g.pose(None,RB=B)
            if t+1e-6>=T[j]:
                if lp==loops-1:out.append((f'{n}{j}',save(f'{n}{j}',R,{q:x+o for q,x in X.items()})))
                j+=1
            t+=1/120
    return n,out
def save(n,R,X):
    grp=[];buf=[]
    for p,m,c,t,i in v.mesh(R,X):c=np.asarray(c,float);p=p*v.FLIP;m=m*F;grp.append(dict(n=len(p),tex=t if t>=0 else -1,id=i));buf.append(np.concatenate([p.ravel(),m.ravel(),(np.c_[c,np.zeros(len(c))] if c.shape[1]==2 else c).ravel()]))
    np.concatenate(buf).astype('f4').tofile(f'{D}/{n}.vbin');json.dump(grp,open(f'{D}/{n}.vjson','w'));P=lambda x:[round(float(q),1) for q in scr(x*v.FLIP)]
    return [P((X[ID[s+'_Hand']]+X[ID[s+'_Middle2']])/2) for s in 'LR']+[P(X[ID[s+'_UpperArm']]) for s in 'LR']+[P(X[ID[s+'_Foot']]) for s in 'LR']+[P(X[ID['R_LowerArm']])]
# 画面の位置(320x384 の中)
c_=np.array([1.05,2.05,4.7]);z_=c_-np.array([.15,1.25,-.6]);z_/=np.linalg.norm(z_);x_=np.cross([0,1,0],z_);x_/=np.linalg.norm(x_);y_=np.cross(z_,x_);f_=1/np.tan(np.radians(25))
def pr(p):d=np.array(p)-c_;w=-(d@z_);return np.array([(d@x_)*f_/w/(780/1688)*.5+.5,.5-(d@y_)*f_/w*.5])*[780,1688]
O_=pr([0,0,1])-[656,1330];scr=lambda p:(pr(np.array(p)+[0,0,1])-O_)/4
RP=np.array([[255,250,226],[255,226,150],[150,214,255],[92,140,240]]);yy,xx=np.mgrid[0:384,0:320]+.5
def aura(a,q,r,s=0):     # 手を包む光: 外ほど青く、市松でほどける
    d=np.hypot(xx-q[0],yy-q[1])/r+.12*np.sin(np.arctan2(yy-q[1],xx-q[0])*5+s);b=(xx.astype(int)+yy.astype(int))%2==0;m=(d<1)&(a[...,3]==0);c=np.clip((d*4).astype(int),0,3);m&=~((c==3)&b);a[m,:3]=RP[c][m];a[m,3]=255;h=(d<.8)&(a[...,3]>0)&~m;a[h,:3]=(a[h,:3]*.6+np.array([255,244,214])*.4).astype(np.uint8)
AU=dict(idle=lambda j:(6+.8*np.sin(j/12*6.28),6.5),rush=lambda j:((11 if j==3 else 6),(11 if j in(1,7,9) else 6)),charge=lambda j:(8+j%2,8+(j+1)%2))
if __name__=='__main__':
    os.makedirs(D,exist_ok=True);A=mk();A={n:A[n] for n in (ONLY or A)}
    for i,a in K.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    with Pool(4) as P:
        S=dict(P.map(sim,list(A.items()),chunksize=1));print('sim');N=[x for n in A for x in S[n]];open(D+'/r.js','w').write(M.JS);C=[N[i::3] for i in range(3)];ps=[]
        for i,c in enumerate(C):
            d=f'{D}/p{i}';os.makedirs(d,exist_ok=True)
            for f in os.listdir(D):
                if f[:3]=='tex' and not os.path.exists(f'{d}/{f}'):os.symlink(f'{D}/{f}',f'{d}/{f}')
            for n,_ in c:
                for e in('vbin','vjson'):os.replace(f'{D}/{n}.{e}',f'{d}/{n}.{e}')
            json.dump([[n,[['f',1280,1536]],None] for n,_ in c],open(d+'/jobs.json','w'));ps.append(k.subprocess.Popen(['node',D+'/r.js',AR[0],d]))
        assert not any([p.wait() for p in ps]);print('draw');wh={n:f'{D}/p{i}/{n}' for i,c in enumerate(C) for n,_ in c};im=P.map(k.ps,[(wh[n],'f') for n,_ in N])
    fr={};pt=[];W=Image.new('RGBA',(320*8,384*-(-len(N)//8)))
    for i,((n,q),x) in enumerate(zip(N,im)):
        a=np.array(Image.fromarray(x).convert('RGBA'));an=n.rstrip('0123456789');j=int(n[len(an):]);fr.setdefault(an,[]).append(i);pt.append(q)
        if an in AU:
            for h,r in zip(q[:2],AU[an](j)):aura(a,h,r,j*1.3)
        W.paste(Image.fromarray(a),(i%8*320,i//8*384))
    W=W.quantize(255,method=Image.Quantize.FASTOCTREE,dither=0) if 0 else W;W.save(OUT+'.png')
    du={n:A[n][1] for n in A if n not in('idle','rush')};du['charge']=[.05,.06,.07];json.dump([fr,du,pt],open(OUT+'.json','w'));print(len(N))
