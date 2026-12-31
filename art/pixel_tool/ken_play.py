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
def soft():     # 力を抜いて払い終えた手
    B=clip('box_03',0.,4);trunk(B,14,0,-5,(0,1,2));aim(B,'R','ua',(-.85,.05,.50));aim(B,'R','la',(-.62,.62,.45));hand(B,'R',(-.7,.6,.2),(-.5,-.1,.85),.05);aim(B,'L','ua',(.80,-.50,-.45));aim(B,'L','la',(.25,-.05,1));hand(B,'L',(.1,.05,1),(-.3,1,0),1);return B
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
G_R=dict(ua=(-.72,-.62,-.30),la=(-.20,.25,.95));G_L=dict(ua=(.75,-.60,-.35),la=(.20,.30,.93))
def guard(B,s):q=G_R if s=='R' else G_L;aim(B,s,'ua',q['ua']);aim(B,s,'la',q['la']);hand(B,s,q['la'],(.3 if s=='R' else -.3,1,0),1)
def punch(s,u):     # u=1 伸ばし切り 0 引き。体の外側へ散らす
    B=clip('box_02',2.1);g=1 if s=='R' else -1;trunk(B,g*(12 if u else -10),5,0,(0,2,0));guard(B,'L' if s=='R' else 'R')
    if u:q=(-.52,.36,.76) if s=='R' else (.40,.42,.80);aim(B,s,'ua',(q[0]*1.35,q[1]*.8,.62));aim(B,s,'la',q);hand(B,s,q,(0,-1,.2),1)
    else:guard(B,s);aim(B,s,'ua',(-g*.80,-.35,-.60));aim(B,s,'la',(-g*.10,.15,1));hand(B,s,(-g*.1,.15,1),(g*.3,1,0),1)
    return B
def kick(u):     # 右の中段蹴り。膝を畳んで→外へ払う
    B=clip('box_02',2.1);trunk(B,-6 if u else 8,-4 if u else 4,14 if u else 4,(0,2,0));guard(B,'L');guard(B,'R')
    if u:aim(B,'R','ua',(-.75,-.50,-.45));aim(B,'R','la',(-.45,-.10,.80));hand(B,'R',(-.4,-.1,.8),(.3,1,0),1)
    legs(B,((.10,-.98,-.10),(.06,-.99,-.12),(.35,-.42,.82)),((-.62,.02,.78),(-.50,.20,.84),(-.45,.55,.70)) if u else ((-.62,-.35,.70),(-.20,-.90,-.38),(-.30,-.80,.50)));return B
Z=(0,0,0);k0=kamae();HJ=[.034,.034,.034,.05,.05,.05,.05,.05,.09,.06,.06,.06,.06,.07,.07,.07,.07,.07];HS=[.034,.034,.034,.08,.06,.06,.06,.06,.06,.06]
# 動き: (通しの姿勢 [(秒, 姿勢, 踏み込みcm)], コマの長さ, 鏡写しか)
PD=[.05,.05,.05,.055,.055,.055,.055,.06,.06,.06];SD=[.034,.034,.034,.1,.06,.06,.06,.06,.06,.06,.06,.06,.06,.06,.06];DD=[.045,.045,.055,.055,.055,.055,.055,.06,.06];HD=[.06]+[.07]*7;RD=[.05]*6;CD=[.05,.06,.07]
def mk():
    A={}
    A['idle']=([(i*2.5/12,sway_(i/12*6.2832),Z) for i in range(13)],[2.5/12]*12,0)
    p=[(-.05,k0,Z),(.0,mixb(k0,parry(),.7),(0,0,8)),(.05,parry(),(0,0,14)),(.13,parry(),(0,0,12)),(.24,soft(),(0,0,6)),(.36,soft(),(0,0,3)),(.60,k0,Z)];A['parry']=(p,PD,0);A['parryB']=(p,PD,1)
    h=hiji();u=kuguri();z=kou();st=[(-.04,k0,Z),(.0,mixb(k0,h,.45),(0,0,16)),(.034,mixb(k0,h,.8),(-6,0,44)),(.068,h,(-12,0,66))]
    A['hiji']=(st+[(.20,h,(-12,0,68)),(.27,u,(-18,0,84)),(.31,u,(-20,0,90)),(.36,z,(-26,0,114)),(.64,z,(-26,0,110)),(1.02,k0,Z)],HJ,0);A['hijiS']=(st+[(.26,h,(-12,0,66)),(.60,k0,Z)],HS,0)
    f=fumi();A['strike']=([(-.04,k0,Z),(.0,mixb(k0,f,.8),(0,0,18)),(.034,f,(-10,0,50)),(.068,mixb(f,z,.75),(-20,0,86)),(.102,z,(-26,0,108)),(.40,z,(-26,0,106)),(.80,k0,Z)],SD,0)
    e=kaihi();p=[(-.05,k0,Z),(.0,mixb(k0,e,.45),(-8,0,0)),(.09,e,(-22,0,0)),(.24,e,(-22,0,0)),(.48,k0,Z)];A['dodgeR']=(p,DD,0);A['dodgeL']=(p,DD,1)
    y=yarare();A['hit']=([(-.04,k0,Z),(.0,mixb(k0,y,.7),(0,0,-10)),(.07,y,(4,0,-24)),(.24,y,(4,0,-24)),(.55,k0,Z)],HD,0)
    r=[(punch('R',0),12),(punch('R',1),24),(punch('L',0),16),(punch('L',1),26),(kick(0),16),(kick(1),20)];A['rush']=([(i*.1-1.2,r[i%6][0],(0,0,r[i%6][1])) for i in range(19)],[.1]*6,0)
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
AU=dict(idle=lambda j:(6+.8*np.sin(j/12*6.28),6.5),rush=lambda j:((11 if j==3 else 7),(11 if j==1 else 7)),charge=lambda j:(8+j%2,8+(j+1)%2))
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
