"""動きが付いた素材をそのまま使う敵(ochi 堕ちた聖騎士)。姿勢は1つも作らず、素材の時刻を選ぶだけ。 CG=購入素材の場所
python3 enemy_clip.py list 注文.json 敵.glb 姿勢.json ochi → glb_shot.js → python3 enemy_clip.py pack 絵 出力名 ochi
出力の sq: 動き→[[素材の秒, コマ, 前へ進んだ量], ...]  当たる瞬間の秒は week.js の MV に書く"""
import sys,os,json,glob
from enemy_knight import *
A=lambda s:[float(x) for x in s.split()]
SQ=dict(
 idle=('Idle',A('0 .5 1 1.5 2 2.5')),
 a1=('Attack_1',A('0 .1 .18 .26 .36 .46 .52 .58 .62 .66 .70 .74 .78 .84 .94 1.04 1.14 1.3 1.5 1.68 1.78 1.86 1.94 2.02 2.1 2.18 2.26 2.34 2.42 2.5')),
 a2=('Attack_2',A('.08 .2 .28 .34 .39 .43 .46 .49 .52 .56 .61 .67 .78 .94 1.06 1.14 1.2 1.3 1.4 1.5 1.6 1.7 1.8 1.9 2 2.1')),
 a3=('Attack_3',A('.1 .18 .26 .33 .38 .42 .46 .5 .54 .59 .65 .74 .82 .88 .93 .97 1.01 1.05 1.1 1.15 1.2 1.25 1.32 1.5 2.1 2.25 2.45 2.6 2.7 2.8 2.9 3 3.1 3.2 3.3 3.42')),
 low=('Sp_Idle',A('0 .5 1 1.5 2 2.5')),
 s1=('Sp_Skill_1',A('.08 .16 .26 .42 .54 .6 .65 .69 .73 .78 .85 .92 .98 1.1 1.25 1.4 1.48 1.6 1.72 1.8 1.85 1.89 1.93 1.98 2.3 2.6 2.75 2.9 3.02 3.16 3.35 3.6 3.9')),
 s2=('Sp_Skill_2',A('.08 .16 .26 .42 .52 .58 .62 .66 .7 .76 .83 .89 .93 .97 1.01 1.07 1.14 1.2 1.26 1.3 1.34 1.4 1.5 1.58 1.64 1.69 1.74 1.8 1.88 2.05 2.2 2.3 2.36 2.41 2.45 2.49 2.54 2.62 2.9 3.3 3.6 3.9 4.2 4.5')),
 hit=('Hit_L',A('.06 .14 .24 .36 .55 .8 1.05 1.3')),
 kneel=('Die',A('.1 .35 .6 .85 1 1.1')),death=('Die',A('1.2 1.3 1.4 1.5 1.6 1.7 1.85 2.1')),
 fwd=('Walk',[i*1.1333/8 for i in range(8)]),
 fwd2=('Sp_Walk_F',[i*1.1333/8 for i in range(8)]),back2=('SP_Walk_B',[i*1.1333/8 for i in range(8)]),side2=('SP_Walk_BL',[i*1.1333/8 for i in range(8)]))
WK=('fwd','fwd2','back2','side2')
if os.environ.get('TRY'):SQ={k:(c,[t[int(i)] for i in np.linspace(0,len(t)-1,min(len(t),5))]) for k,(c,t) in SQ.items()}
key=lambda c,t:f'{c}|{round(t,3):g}'
if sys.argv[1]=='list':
    from foe_motion import Mover
    cg=os.environ['CG'];m=Mover(sys.argv[3],glob.glob(cg+'/**/CombatGirl_GreatSword.fbx',recursive=True)[0],cg+'/**/GS_{}.fbx');B={};L=[]
    for k,(c,T) in SQ.items():
        for i,t in enumerate(T):x=m.at(c,t);x['o']=[x['hip'][0],x['hip'][2]];B[key(c,t)]=x;L.append([f'{k}_{i}',c,round(t,3)])
    json.dump(B,open(sys.argv[4],'w'));json.dump({'opt':{'w':N*SS,'h':N*SS,'span':SPAN,'cy':1.2,'pass':1,**BODY[KIND],'skin':sys.argv[3],'bake':sys.argv[4],'follow':[]},'list':L},open(sys.argv[2],'w'));print(len(L))
else:
    from multiprocessing import Pool
    D,O,Q=sys.argv[2:5];COL=16;I=json.load(open(D+'/info.json'));B=json.load(open(Q));nm=[f'{k}_{i}' for k,(c,T) in SQ.items() for i in range(len(T))]
    def g(x):return paint(D,x)
    with Pool(4) as P:im=P.map(g,nm,8)
    W=Image.new('RGBA',(N*COL,N*-(-len(nm)//COL)));[W.paste(x,(i%COL*N,i//COL*N)) for i,x in enumerate(im)];ix={n:i for i,n in enumerate(nm)}
    edge=[n for n,x in zip(nm,im) if (lambda a:a[0].any() or a[:,0].any() or a[:,-1].any() or a[-1].any())(np.array(x)[...,3]>0)];print('端で切れたコマ',edge)
    a=np.array(W);m=a[...,3]>127;pal=Image.fromarray(a[...,:3]).quantize(47,method=2,dither=0);r=np.array(pal);r[~m]=47;o=Image.fromarray(r,'P');pp=pal.getpalette()[:141];o.putpalette(pp+[0]*(768-len(pp)));o.save(O+'.png',transparency=47,optimize=True)
    sq={k:[[round(t,3),ix[f'{k}_{i}'],round(B[key(c,t)]['o'][1],3)] for i,t in enumerate(T)] for k,(c,T) in SQ.items()};mv={};fr={k:[q[1] for q in v] for k,v in sq.items()};fr['back']=fr['fwd'][::-1]
    for k in(*WK,'back'):     # 着いている足が動かないように、体の方を進める(foot lock)
        if k not in fr or fr[k][0] is None:continue
        f=[I[nm[i]]['ft'] for i in fr[k]];R=[]
        for i in range(len(f)):a,b=f[i-1],f[i];j=2 if a[3]+b[3]<a[6]+b[6] else 5;R.append([round(((a[j]-a[0])-(b[j]-b[0]))*1.5,3),round(((a[j+2]-a[1])-(b[j+2]-b[1]))*1.5,3),j//5])
        mv[k]=R;print(k,[round(sum(x[c] for x in R),2) for c in(0,1)])
    P=[[*I[n]['eye'],*I[n]['a'],*I[n]['b']] for n in nm];json.dump(dict(m=mv,a=fr,sq=sq,p=P,n=N,cols=COL,rows=-(-len(nm)//COL)),open(O+'.json','w'));print(len(nm),W.size)
