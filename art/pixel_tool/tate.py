"""片手剣+盾の子: 剣と盾を持たせて、盾専用の動き(anim_tate)でコマにする
WHOLE=全身のVRM PAINT=0 LEG=0 CETH=盾のobjとtextures(CC0, Cethiel) python3 tate.py three.min.js 出力先 [コマ名_番号 ...]
SHEET="U:クリップ名:始め:終わり:枚数,K:..." を付けると、素材の動きをそのまま並べて描く(選ぶための見本)
出力は vita.py と同じ + shield.json(コマごとの盾の画面位置と大きさ。盾の光を重ねる所)"""
import os,sys,json
ARG=sys.argv[1:];sys.argv=sys.argv[:1];os.environ.setdefault('MOTION','anim_tate')
import kama as k
from kama import np,M,v,ID,Image
from vita import V,unit,rot,HX
k.RIG.clear();k.RIG.update(kh=.055,bend=.32,sbend=.86);k.low=lambda f:f
if 'J_Bip_C_UpperChest' not in M.O:M.O['J_Bip_C_UpperChest']=M.O['J_Bip_C_Chest']*.55+M.O['J_Bip_C_Neck']*.45     # 胸の骨が1本少ない体を補う(姿勢の計算だけに使う)
C=os.environ['CETH']+'/';SILV,EDGE,GOLD,NAVY=HX('8f97b4'),HX('e6ebf7'),HX('d9b45c'),HX('2c3560')
def obj(n):
    P,T,F=[],[],[]
    for l in open(C+n+'.obj'):
        w=l.split()
        if not w:continue
        if w[0]=='v':P.append([float(x) for x in w[1:4]])
        elif w[0]=='vt':T.append([float(x) for x in w[1:3]])
        elif w[0]=='f':
            q=[[int(y)-1 for y in x.split('/')[:2]] for x in w[1:]];F+=[[q[0],q[i],q[i+1]] for i in range(1,len(q)-1)]
    P,T,F=np.array(P),np.array(T),np.array(F);p=P[F[...,0]];p=(p-(P.max(0)+P.min(0))/2)/(P.max(0)-P.min(0))[1];return p,T[F[...,1]]*[1,-1]+[0,1]
SP,SU=obj('shield_a');v.TX[40]=np.array(Image.open(C+'textures/shield_a_2.png').convert('RGBA').resize((512,512)),float)/255;v.TX[40][...,3]=1
if abs(SP[...,2].max())<abs(SP[...,2].min()):SP=SP*[1,1,-1]
SIZE=.64     # 盾の直径
def flat(a,b,c):n=unit(np.cross(b-a,c-a)+1e-9);return n
def shield(P):
    """盾は左の前腕に付ける。向きはコマごとの shN(表の向き)を優先し、無ければ前腕の外側"""
    q=P['q'];T=P['T'];e,h=T['J_Bip_L_LowerArm'][2],T['J_Bip_L_Hand'][2];a=unit(h-e);n=V(*q['shN']) if q.get('shN') else V(-.55,.12,-1);n=unit(n-a*(n@a)*.35);u=unit(V(0,1,0)-n*n[1]);s=np.cross(u,n)
    c=e*.25+h*.75+n*(.15 if os.environ.get('FRONT') else .07);R=np.stack([s,u,n],1);p=(SP*SIZE)@R.T+c;N=np.array([[flat(*t)]*3 for t in p]);P['shC']=c;P['shA']=n;return (p.reshape(-1,3),N.reshape(-1,3),SU.reshape(-1,2),100,3)
def sword(g,d,fl):
    """まっすぐな片手剣。銀の刃に金の鍔"""
    f=unit(fl-d*(fl@d));s=np.cross(d,f);o=[]
    def loft(rows,col):
        pr=[np.array(r) for r in rows];tri=[]
        for a,b in zip(pr,pr[1:]):
            m=len(a)
            for i in range(m):j=(i+1)%m;tri+=[[a[i],a[j],b[i]],[a[j],b[j],b[i]]]
        t=np.array(tri);n=np.array([[flat(*x)]*3 for x in t]);o.append((t.reshape(-1,3),n.reshape(-1,3),np.tile(col,(len(t)*3,1)),3))
    q=lambda l,w,h:[g+d*l+f*w,g+d*l+s*h,g+d*l-f*w,g+d*l-s*h]
    loft([q(.07,.034,.011),q(.55,.030,.010),q(.74,.026,.008),q(.86,.001,.001)],EDGE)
    loft([q(.07,.012,.014),q(.50,.010,.0125),q(.60,.002,.009)],SILV)
    x=lambda w,a:[g+d*(.055+a)+f*w+s*.016,g+d*(.055+a)+f*w-s*.016,g+d*(.030+a)+f*w-s*.016,g+d*(.030+a)+f*w+s*.016]
    loft([x(-.115,.02),x(-.06,.0),x(.06,.0),x(.115,.02)],GOLD);loft([q(.04,.014,.013),q(-.10,.012,.011)],NAVY);loft([q(-.09,.004,.004),q(-.115,.024,.020),q(-.14,.004,.004)],GOLD);return o
kb=k.body
def body(P):return kb(P)+[shield(P)]
CAM=(V(1.05,2.05,4.7),V(.15,1.25,-.6))
def scr(p):     # コマの中(320x384)での位置
    e,l=CAM;f=unit(l-e);r=unit(np.cross(f,V(0,1,0)));u=np.cross(r,f);t=np.tan(np.radians(25));z=lambda w:(lambda c:np.array([(c@r)/(c@f)/t*844,-(c@u)/(c@f)/t*844]))(np.array(w)-e);o=z(V(0,0,1));a=z(p+V(0,0,1))-o;return a+[656,1330]
PLACE={}
def extras(P,ph):return k.CUR.pop()+sword(P['grip'],P['d'],P['flat'])
M.body=body;M.extras=extras;M.IVORY=False;M.RIM=np.array([.20,.20,.34]);M.TRAIL=(.88,.40,.92,'8fb4ff')
ex0=M.export
def export(q,ph,f,trail=None):
    ex0(q,ph,f,trail);P=M.pose(q);shield(P);c=scr(P['shC']);w=scr(P['shC']+V(0,SIZE/2,0));json.dump([round(float(x)/4,1) for x in(*c,np.hypot(*(w-c)))]+[round(float(P['shA'][2]),2)]+[round(float(x)/4,1) for x in scr(P['grip'])],open(f+'.sh','w'))     # 盾の位置・大きさ・向き、剣を握る手の位置
M.export=export
for q in v.MS:     # 首から下の肌は黒い上着とタイツで覆う(顔と手だけ出す)
    if q['id']==1:c=q['v'][q['f']].mean(1);q['sock']=(c[:,1]<v.P0[ID['C_Neck']][1]+3)&(abs(c[:,0])<abs(v.P0[ID['L_Hand']][0])-3)
if __name__=='__main__':
    D=ARG[1];sh=os.environ.get('SHEET')
    if sh:
        import anim_tate as an
        L=[]
        for i,c in enumerate(sh.split(',')):
            s,n,a,b,m=c.split(':');src=dict(U=an.U,K=an.K,F=an.N_)[s];L+=[(f'c{i}{"" if m=="1" else ""}',j,an.spine(src.pose(n,t)),0,None) for j,t in enumerate(np.linspace(float(a),float(b),int(m)))]
        for f in L:an.DUR.setdefault(f[0],[]).append(.1)
        an.FR=[f for f in an.FR if f[0]=='idle']+L
    k.A_[:]=ARG;k.main();json.dump({os.path.basename(f)[:-3]:json.load(open(D+'/'+f)) for f in sorted(os.listdir(D)) if f.endswith('.sh')},open(D+'/shield.json','w'))
