"""武器を構えていない、普段の立ち姿(キャラ選び用)。動きは素材(人型・UE式の骨の名前)をそのまま写し、手で姿勢を作らない
WHOLE=全身のVRM KEN=動きのGLB PAINT=0 FRONT=角度 (ほか kama.py と同じ) python3 stand.py three.min.js 出力先 名前=動き:始め:長さ:コマ数:向き ...
→ 出力先/名前.png(320x384 が横並び)。コマ数1なら見本。2以上なら、終わりと始めをなじませて繰り返せるようにする"""
import os,sys
AR=sys.argv[1:];sys.argv=sys.argv[:2]+[AR[1]]
import vroid as v0
v0.ID.setdefault('C_UpperChest',v0.ID['C_Chest'])
WP=os.environ.get('HOLD','')     # 持たせる武器: katana(腰に差す) kama(立てて持つ) juu(立てて持つ) tate(剣を突き、盾は背中)。空なら素手
if WP in('katana','tate'):__import__(WP)
if WP=='juu':import juu_play
import ken as K
from ken import clip,hand,mixb,np,ID,P0,v,k,M,F,json,Image,Pool,u_
T3,D=AR[:2];SW=[]
V=lambda *a:np.array(a,float)
def HOLD(R,X):     # 骨の向き R と位置 X → 武器の三角形 [(点, 法線, 色か模様, 番号, 材質)]
    if not WP:return []
    at=lambda n:X[ID[n]]*v.FLIP;rt=lambda n:F[:,None]*R[ID[n]]*F;palm=lambda s:(at(s+'_Hand')+at(s+'_Middle1'))/2;fix=lambda o:[(*q[:3],-1,q[3]) for q in o]
    if WP=='katana':
        import katana as A,uchigatana as U
        if not SW:import anim8;I=A.pose0(anim8.S['idle'][0][0]);SW.append(I['Rh'].T@U.frame(I)[2])
        h=rt('C_Hips');G=U.worn(at('C_Hips')+h@A.SM,u_(h@A.SD),h@SW[0]);o=U.hilt(G)+U.saya(G,0);e=lambda l:U.arc(G,l)[0]
        return fix(o+[(*M.tube([e(.145),e(.18+.05*j)+V(0,-.10,0),e(.22+.09*j)+V(.02*j,-.26-.05*j,.02)],lambda u:.0085,lambda u:A.SHU),3) for j in(0,1)])
    g=palm('R')
    if WP=='kama':import reaper;d=u_(V(.04,1,.10));return fix(reaper.scythe(g-d*.19,d,V(*FLAT),M))
    if WP=='juu':import juu;d=u_(V(.05,1,.04));return fix(juu.musket(g+d*(GY-g[1]),d,V(*FLAT)))
    import tate as A;g=(g+palm('L'))/2;d=u_(V(0,-1,-.21));o=fix(A.sword(g+V(0,-.05,0),d,V(1,0,0)));r=rt('C_UpperChest');n=u_(r@V(0,0,1)+V(0,0,0));u=u_(V(.25,1,0)-n*(V(.25,1,0)@n));s=np.cross(u,n);q=(A.SP*A.SIZE)@np.stack([s,u,n],1).T+at('C_UpperChest')+n*.17
    return o+[(q.reshape(-1,3),np.array([[A.flat(*t)]*3 for t in q]).reshape(-1,3),A.SU.reshape(-1,2),100,3)]
FLAT=[float(x) for x in os.environ.get('FLAT','0,0,-1').split(',')];GY=float(os.environ.get('GY',.47))
def fingers(B,s,c):     # 手首の向きはそのまま、指だけ曲げる
    h=ID[s+'_Hand'];a=u_(P0[ID[s+'_Middle1']]-P0[h]);hand(B,s,B[h]@a,B[h]@np.array([0,-1.,0]),c)
def pose(c,t0,L,n,yaw,j):
    u=j/n;A=clip(c,t0+L*u,yaw);w=max(0,(u-.65)/.35);w=w*w*(3-2*w)
    if w and n>1:A=mixb(A,clip(c,max(0,t0+L*(u-1)),yaw),w)
    for s in 'LR':fingers(A,s,CURL[s])
    return grip(A)
NOG=os.environ.get('GRIP')=='0'
def grip(B):     # 武器を持つ腕だけ、柄を握れる所へ出す。体と脚は素材のまま。向きは(左, 上, 前)
    if NOG:return B
    if WP in('kama','juu'):K.aim(B,'R','ua',(-.50,-.80,.34));K.aim(B,'R','la',(-.34,.16,.92) if WP=='kama' else (-.22,.02,.97));hand(B,'R',(.0,.05,1),(1,0,0),.95)
    if WP=='tate':
        for s,g in(('L',1),('R',-1)):K.aim(B,s,'ua',(.42*g,-.72,.55));K.aim(B,s,'la',(-.66*g,.03*g,.80));hand(B,s,(-.25*g,-.1,1),(-g,0,-.25),.95)
    return B
CURL=dict(zip('LR',map(float,os.environ.get('CURL','.25,.25').split(','))))
def sim(a):
    n,c=a;q=c.split(':');c,t0,L,m,yaw=q[0],*(float(x) for x in q[1:]);m=int(m);g=v.Rig();g.__dict__.update(k.RIG if WP else dict(kh=.06,bend=.2,sbend=.1));P=[pose(c,t0,L,m,yaw,j) for j in range(m)];out=[]
    for _ in range(200):R,X=g.pose(None,RB=P[0])
    for lp in range(2 if m>1 else 1):
        for j in range(m):
            st=int(round(L/m*120)) if m>1 else 1
            for i in range(st):R,X=g.pose(None,RB=mixb(P[j],P[(j+1)%m],i/st))
            if lp or m==1:out.append(save(f'{n}{j}',R,X))
    return n,out
def save(n,R,X):
    grp=[];buf=[];ex=HOLD(R,X)
    for p,m,c,t,i in [(p*v.FLIP,m*F,c,t,i) for p,m,c,t,i in v.mesh(R,X)]+ex:c=np.asarray(c,float);grp.append(dict(n=len(p),tex=t if t>=0 else -1,id=i));buf.append(np.concatenate([p.ravel(),m.ravel(),(np.c_[c,np.zeros(len(c))] if c.shape[1]==2 else c).ravel()]))
    np.concatenate(buf).astype('f4').tofile(f'{D}/{n}.vbin');json.dump(grp,open(f'{D}/{n}.vjson','w'));return n
def main():
    os.makedirs(D,exist_ok=True)
    for i,a in K.TX.items():Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{D}/tex{60+i}.png')
    with Pool(4) as P:
        S=P.map(sim,[tuple(x.split('=')) for x in AR[2:]],chunksize=1);N=[f for _,l in S for f in l];json.dump([[n,[['f',1280,1536]],None] for n in N],open(D+'/jobs.json','w'));open(D+'/r.js','w').write(M.JS);k.subprocess.run(['node',D+'/r.js',T3,D],check=True);im=dict(zip(N,P.map(k.ps,[(f'{D}/{n}','f') for n in N])))
    for n,l in S:
        o=Image.new('RGBA',(320*len(l),384));[o.paste(Image.fromarray(im[f]),(i*320,0)) for i,f in enumerate(l)];o.save(f'{D}/{n}.png')
if __name__=='__main__':main()
