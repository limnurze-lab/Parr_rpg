# 効果音を組む: 素材を頭出しして重ね、32kHz・16bitの短い音にまとめる。 python3 se_build.py 素材の場所 出力.json
# 素材はCC0(OpenGameArt)。_o の付く音だけ、作者自作の音を混ぜた版。素材そのものはこのリポジトリに置かない
import sys,subprocess,json,base64,glob,numpy as np
SRC,OUT=sys.argv[1:3];SR=32000
A={'cl':'20-sword*/sword_clash.%s.ogg','sw':'20-sword*/sword - StarNinjas/sword.%s.ogg','im':'10-impact*/impact.%s.ogg','h':'37-hits*/hits/hit%s.mp3.flac','p':'punch/*/qubodupPunch%s.flac','b':'swish-bamboo*/**/swosh-%s.flac','x':'100-cc0-sfx-2/**/sfx100v2_%s.ogg','r':'80-cc0*/**/%s.ogg','f':'75-cc0*/**/bfh1_%s.ogg','m':'magic*/magical_%s.ogg','d':'muffled*/*%s.wav','o':'own/*%s.wav'}
C={}
def load(k,n):
    if (k,n) not in C:
        g=glob.glob(f'{SRC}/'+A[k]%n,recursive=True);assert len(g)==1,(k,n,g);C[k,n]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',g[0],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float)
    return C[k,n]
def one(k,n,v=1,at=0,rate=1,end=None,raw=0):     # 頭の無音を切り、音量を揃える。at=ずらす秒 rate=速さ end=長さ
    x=load(k,n);e=np.convolve(np.abs(x),np.ones(64)/64,'same')
    if not raw:x=x[max(0,int(np.argmax(e>e.max()*.12))-40):]
    if rate!=1:x=np.interp(np.arange(0,len(x)-1,rate),np.arange(len(x)),x)
    if end:x=x[:int(end*SR)].copy()
    q=min(len(x),int(.03*SR));x=x.copy();x[-q:]*=np.linspace(1,0,q);x[:20]*=np.linspace(0,1,min(20,len(x)));return np.r_[np.zeros(int(at*SR)),x/np.abs(x).max()*v]
def cut(k,n,a,v,end):     # a秒から先だけ使う(当たる瞬間を頭に合わせる)
    x=load(k,n)[int(a*SR):int((a+end)*SR)].copy();q=int(.25*SR);x[-q:]*=np.linspace(1,0,q);x[:60]*=np.linspace(0,1,60);return x/np.abs(x).max()*v
def mix(*L,g=.9):
    n=max(map(len,L));y=sum(np.pad(x,(0,n-len(x))) for x in L);y=np.tanh(y*1.15);return y/np.abs(y).max()*g
def lp(y,f,p=2):     # f Hzより上をなだらかに削る
    w=np.fft.rfftfreq(len(y),1/SR);return np.fft.irfft(np.fft.rfft(y)/(1+(w/f)**(2*p))**.5,len(y))
def body(f0,d,n):     # 打たれた大盾のような、こもった胴鳴り。弾かれて音程が少し落ちる
    t=np.arange(int(n*SR))/SR;ph=2*np.pi*np.cumsum(f0*(1+.35*np.exp(-t/.045)))/SR
    return sum(a*np.sin(ph*k+k)*np.exp(-t/(d*q)) for k,a,q in((1,1,1),(1.52,.7,.8),(2.31,.55,.6),(3.17,.35,.42),(4.6,.2,.25)))*np.minimum(1,t/.002)
def hall(y,d,f,v,n,sd):     # 広い石の間の響き
    t=np.arange(int(n*SR))/SR;r=np.random.default_rng(sd).normal(size=len(t))*np.exp(-t/d)*np.minimum(1,t/.02);r=lp(r,f);N=len(y)+len(r)
    z=np.fft.irfft(np.fft.rfft(y,N)*np.fft.rfft(r,N),N)[:int(n*SR)];q=int(.2*SR);z[-q:]*=np.linspace(1,0,q);return z/np.abs(z).max()*v
def par(m,i,just):     # パリィ: こもった重い当たり → 払いのける風 → 響き。刃の擦れる音は入れない
    hit=mix(lp(one('f','metal_hit_05',.8,rate=m),2500),lp(one('x','metal_hit_01',.9,rate=.9*m,end=.3),4200),lp(one('f','metal_hit_02',.9,rate=.9*m,end=.25),4500),lp(one('im',i,.7,rate=.8*m,end=.2),2600),one('p','04',.35),body(235*m,.13 if just else .06,.8 if just else .3)*.32,g=1)
    air=lp(one('b','13' if just else '08',.75 if just else .5,at=.03,rate=.85*m),3500)
    y=mix(hit,air,hall(hit[:int(.25*SR)],.28,2600,.3,1.3,int(m*100)),g=1) if just else mix(hit[:int(.3*SR)],air,g=1)
    if not just:y=y[:int(.36*SR)];y[-1500:]*=np.linspace(1,0,1500)
    y=np.tanh(y*(1.25 if just else 1.1));return y/np.abs(y).max()*(.98 if just else .6)
def fon(m,sd,n=.34):     # 回避: フォン。風の音の高さが、すっと上がって抜ける
    N=int(n*SR);t=np.arange(N)/N;f=m*(330+620*np.sin(np.pi*np.minimum(1,t*1.15))**1.5);x=np.random.default_rng(sd).normal(size=N);y=np.zeros(N);a=b=0.
    for k in range(N):c=2*np.sin(np.pi*f[k]/SR);h=x[k]-a-.22*b;b+=c*h;a+=c*b;y[k]=b
    e=np.minimum(1,t/.2)**1.6*np.clip((1-t)/.8,0,1)**1.7;ph=2*np.pi*np.cumsum(f)/SR;y=y/np.abs(y).max()+.35*np.sin(ph)+.12*np.sin(2*ph);y=lp(y*e,3800);return y/np.abs(y).max()
def slow(m):     # JUST回避に足す音: 低くひと押し、澄んだ響きが広がって消える
    t=np.arange(int(1.1*SR))/SR;lo=np.sin(2*np.pi*np.cumsum(95+130*np.exp(-t/.05))/SR)*np.exp(-t/.13)
    be=sum(a*np.sin(2*np.pi*m*g*(1+.0025*np.sin(2*np.pi*5*t+k))*t)*np.exp(-t/d) for k,(g,a,d) in enumerate(((1175,1,.3),(1760,.7,.26),(2349,.4,.2),(3520,.2,.14))))*np.minimum(1,t/.012)
    be/=np.abs(be).max();return .5*lo+.42*be+hall(be[:int(.3*SR)],.35,5200,.28,1.1,7)
P=dict(
 just=[par(1,'1',1),par(.94,'4',1),par(1.06,'9',1)],good=[par(1.25,'1',0),par(1.18,'4',0),par(1.32,'9',0)],
 dodge=[fon(1,1)*.62,fon(1.08,2)*.62,fon(.94,3)*.62],dodgeJ=[mix(fon(m,k,.42)*.8,np.r_[np.zeros(int(.05*SR)),slow(m)],g=.85) for m,k in((1,4),(1.06,5))],
 punch=[mix(one('p','01',.9,end=.26),one('f','hit_05',.35),g=.7),mix(one('p','05',.9,end=.26),one('f','hit_09',.35),g=.7),mix(one('p','04',.9,end=.26),one('x','hit_03',.35),g=.7)],
 kick=[mix(one('h','10',.8,end=.35),one('p','03',.9),one('x','hit_02',.5),g=.9),mix(one('h','15',.8,end=.35),one('p','02',.9),one('x','hit_01',.5),g=.9)],
 elbow=[mix(one('cl','1',.7),one('p','04',.9),one('f','metal_hit_05',.6),g=.95)],
 kou=[mix(one('d','Explosion',1,rate=1.7,end=1.1),one('h','10',.6),one('f','rock_breaking_01',.4),g=.98)],quake=[mix(one('d','Explosion',1,rate=1.5,end=.9),one('f','rock_falling_02',.4),g=.8)],
 heavy=[mix(one('sw','5',.7),one('d','Explosion',.8,rate=2,end=.8),one('f','metal_hit_02',.5),g=.95)],slash=[mix(one('sw','6',.8),one('b','08',.6),g=.65),mix(one('sw','8',.8),one('b','12',.6),g=.65)],
 iai=[mix(one('sw','6',.9,rate=1.1),one('cl','10',.5,at=.03),one('x','glass_05',.2,at=.03),g=.9)],reap=[mix(one('sw','2',.8,rate=.85),one('b','13',.8,rate=.8),one('h','12',.5),g=.9)],
 rise=[mix(one('b','29',1,end=.45),g=.8)],fin=[mix(one('d','Explosion',1,rate=1.2,end=2),one('h','10',.7),one('h','02',.5),one('f','rock_breaking_01',.3),g=1)],finK=[mix(one('sw','6',.7,rate=.9),one('d','Explosion',.9,rate=1.2,end=2),one('h','10',.5),one('cl','7',.5),g=1)],
 kill=[mix(one('f','rock_breaking_01',.6),one('d','Explosion',.7,rate=1.6,end=1.2),one('f','metal_falling_02',.5),one('p','03',.7),g=.9)],kneel=[mix(one('f','metal_falling_02',.7),one('h','27',.9),one('f','rock_falling_02',.4),g=.9)],
 hurt=[mix(one('h','02',1,end=.5),one('f','metal_hit_05',.6),one('p','02',.6),g=.9)],ready=[mix(one('x','glass_05',.8),one('x','glass_01',.4,at=.08,rate=1.2),g=.4)],
 mark=[mix(one('r','blade_01',.9),one('x','glass_06',.3),g=.45)],ui=[mix(one('x','switch_02',1,end=.12),g=.4)],boss=[mix(one('x','thunder_01',1,end=3),one('d','Explosion',.6,end=2),g=.9)])
for k in('fin','finK'):P[k+'_o']=[mix(P[k][0]*.7,cut('o','SR',.27,1,1.7),g=1)]     # 致命の一撃の音
P['boss_o']=[mix(cut('o','EPIC',.3,1,7),g=.95)]     # ドーン+鐘+悲鳴
o={k:[base64.b64encode((np.clip(x,-1,1)*32767).astype('<i2').tobytes()).decode() for x in v] for k,v in P.items()};json.dump(o,open(OUT,'w'))
for k,v in P.items():print(k,[f'{len(x)/SR:.2f}s 山{np.argmax(np.abs(x))/SR*1000:.0f}ms' for x in v])
print('合計KB',sum(len(b) for v in o.values() for b in v)//1024)
