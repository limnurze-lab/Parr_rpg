# 仕様書(docs/spec.md)のバランス計算。倒すまでのループ数を腕前3段階で比べる簡易版
# 枝・異界の神・装備・聖遺物・立て直しの加速は入っていない。使い方: python3 docs/balance_sim.py
import random,math
# 1ループ=連撃1〜4発→全部さばけば反撃。腕前: J=JUST率 K=カス率 残り=失敗, D=苦手は白を回避(失敗しにくい) T=一瞬を狙って成功 L=欲張って遅れる
SK={'上手い':(.75,.22,.80,.04),'普通':(.35,.53,.45,.08),'苦手':(.12,.68,.15,.0)}
B=['大剣 素','大剣 粉砕','大剣 蓄勢','大剣 残響','刀 素','刀 見送り','刀 心眼','刀 花散らし','大鎌 素','大鎌 大収穫','大鎌 死の舞','盾 素','盾 満溢','盾 不退','盾 聖壁','拳 素','拳 連環','拳 震脚','拳 内勁','銃 素','銃 フルバ','銃 強化弾','銃 散弾']
PW=0;SG=0;KD=1.5  # KD=与ダメージをゲージへ変える倍率
def run(b,s,HP=250,GA=250):
    J,K,T,L=SK[s];w,p=b.split();hp=HP;ga=0;lo=0;g=0;seal=0;combo=0;ammo=2 if p=='散弾' else 6;enh=0;pet=0;safe=s=='苦手';dt=0
    while hp>0 and ga<GA*max(0,hp/HP)**PW and lo<60:
        lo+=1;n=random.choice((1,2,2,3,3,4));clean=True;jn=0
        for _ in range(n):
            red=random.random()<.25;r=random.random()
            if red and p!='不退' or w=='大鎌' and (p!='死の舞' or r>J):
                if random.random()<(.97 if s=='上手い' else .9 if s=='普通' else .82):
                    if w=='大鎌':seal=min(8 if p=='大収穫' else 5,seal+1)
                    if red and random.random()<J*.7:ga+=15
                else:clean=False;combo=0;g=max(0,g-30);dt+=20;enh=0
                continue
            if r<J:
                jn+=1;ga+=14;combo=max(1,combo)*2;g+=40 if red else 20
                if p=='死の舞':seal=min(5,seal+1)
                if p=='聖壁':hp-=8;ga+=8*KD
                if w=='銃':
                    if p=='強化弾':ammo=min(6,ammo+2);enh=min(6,enh+1)
                    else:ammo=min(2 if p=='散弾' else 6,ammo+(1 if p=='散弾' else 2))
            elif r<J+K:
                ga+=8;combo+=1;g+=-20 if red else 6
                if p=='聖壁':hp-=3;ga+=3*KD
                if w=='銃':ammo=min(2 if p=='散弾' else 6,ammo+1)
            else:
                if p=='聖壁' and g>=100:hp-=50;ga+=50*KD;g=0;continue
                clean=False;combo=0;dt+=20;enh=0;g=g*.5 if p=='満溢' else max(0,g-30)
            g=max(0,min(200 if p=='満溢' else 100,g))
        if not clean:continue
        t=random.random();ok=t<T;late=not safe and t>1-L;d=0;a=25
        if w=='大剣':
            d=32 if ok else 0 if late else 22
            if p=='粉砕' and ok:d+=22
            if p=='蓄勢' and not ok and not late:d=26
            if p=='残響':d=0 if late else 22+12 if not ok else 32+6
            if ok:a=35
        elif w=='刀':
            wn=min(1,T*(1+.15*jn)) if p=='心眼' else T;ok=t<wn;d=30 if ok else 0 if late else 14;a=35 if ok else 25
            if p=='見送り' and ok:d=42
            if p=='花散らし' and ok:
                pet+=1
                if pet==3:pet=0;d+=40
        elif w=='大鎌':
            d=0 if late else 10+10*seal+(16 if p=='大収穫' and seal>=5 else 0)
            a=0 if late else 25+SG*seal
            seal=0
        elif w=='盾':
            if p=='聖壁':d=0 if late else 22
            elif late:d=0
            else:d=22+g*.2;d*=1.5 if g>=100 else 1;g=0
        elif w=='拳':
            k=8 if s=='上手い' else 6 if s=='普通' else 4
            if p=='連環':k+=1
            d=k*2+(0 if late else 6+2*k)
            if p=='震脚' and k>=6 and not late:d+=14
            if p=='内勁':d=0 if late else d*1.3
            if p=='連環':combo+=k+1;d*=1+min(1,.05*math.log2(max(1,combo)))
            if ok:a=40
        else:
            if p=='フルバ':d=0 if late else 7*ammo;ammo=ammo if late else 0
            elif p=='散弾':d=15*ammo;a=17*ammo;ammo=0
            else:
                d=6*ammo+6*min(enh,ammo) if p=='強化弾' else 6*ammo;a=7*ammo;ammo=0;enh=0
        if late:clean=False;combo=0;dt+=20;enh=0;a=0
        hp-=d;ga+=d*KD
    return lo,dt
random.seed(1);N=6000
print('%-10s'%'',*SK)
R={}
for b in B:
    v=[]
    for s in SK:
        x=[run(b,s) for _ in range(N)];v+=[sum(i[0] for i in x)/N]
    R[b]=v;print('%-10s'%b,*['%5.1f'%i for i in v],' 差%.1f倍'%(v[2]/v[0]))
R={k:v for k,v in R.items() if '素' not in k}
for i,s in enumerate(SK):
    c=[r[i] for r in R.values()];print(s,'最速%.1f 最遅%.1f 比%.2f'%(min(c),max(c),max(c)/min(c)))
