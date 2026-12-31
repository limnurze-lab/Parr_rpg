# 効果音を組む: 素材を頭出しして重ね、32kHz・16bitの短い音にまとめる。 python3 se_build.py 素材の場所 出力.json
# 素材はCC0(OpenGameArt)。_o の付く音だけ、作者自作の音を混ぜた版。素材そのものはこのリポジトリに置かない
import sys,subprocess,json,base64,glob,numpy as np
SRC,OUT=sys.argv[1:3];SR=32000
A={'cl':'20-sword*/sword_clash.%s.ogg','sw':'20-sword*/sword - StarNinjas/sword.%s.ogg','im':'10-impact*/impact.%s.ogg','h':'37-hits*/hits/hit%s.mp3.flac','p':'punch/*/qubodupPunch%s.flac','b':'swish-bamboo*/**/swosh-%s.flac','x':'100-cc0-sfx-2/**/sfx100v2_%s.ogg','r':'80-cc0*/**/%s.ogg','f':'75-cc0*/**/bfh1_%s.ogg','m':'magic*/magical_%s.ogg','d':'muffled*/*%s.wav','o':'own/*%s.wav','l':'lab/%s.mp3'}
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
def plate(f0,d,n,sd):     # 厚い鉄板の鳴り。音程の合わない響きを重ね、弾かれて一瞬せり上がる(音程を落とすと太鼓になる)
    t=np.arange(int(n*SR))/SR;ph=2*np.pi*np.cumsum(1-.07*np.exp(-t/.03))/SR;g=np.random.default_rng(sd);y=0
    for k,q in enumerate((1,1.47,2.09,2.56,3.39,4.08,5.23,6.4,7.75)):
        for u in(-1,1):y=y+np.sin(ph*f0*q*(1+u*.0022*(1+k*.3))+g.uniform(0,6.28))*(.75 if k==0 else 1)/(1+k*.28)*np.exp(-t/(d/(1+k*.22)))
    return y/np.abs(y).max()*np.minimum(1,t/.0008)
def hall(y,d,f,v,n,sd):     # 広い石の間の響き
    t=np.arange(int(n*SR))/SR;r=np.random.default_rng(sd).normal(size=len(t))*np.exp(-t/d)*np.minimum(1,t/.02);r=lp(r,f);N=len(y)+len(r)
    z=np.fft.irfft(np.fft.rfft(y,N)*np.fft.rfft(r,N),N)[:int(n*SR)];q=int(.2*SR);z[-q:]*=np.linspace(1,0,q);return z/np.abs(z).max()*v
def par(m,i,just):     # パリィ: 鉄が弾ける当たり → 鉄板の鳴り残り → 外へ払う擦れ → 響き
    hit=mix(one('f','metal_hit_03',.7,rate=.8*m,end=.25),lp(one('im',i,.8,rate=m,end=.12),6000),one('x','metal_hit_01',.6,rate=1.1*m,end=.15),g=1)
    ring=plate(430*m,.34 if just else .07,1.2 if just else .3,int(m*100))
    slide=lp(one('sw','8',1,at=.015,rate=.8*m,end=.4 if just else .15),5000)
    y=mix(hit*.8,ring*.75,slide*(.45 if just else .3),g=1)
    if just:y=mix(y,hall(y[:int(.3*SR)],.3,4500,.28,1.3,int(m*100)),g=1)
    else:y=y[:int(.34*SR)];y[-1500:]*=np.linspace(1,0,1500)
    w=np.fft.rfftfreq(len(y),1/SR);y=np.fft.irfft(np.fft.rfft(y)*(w**2/(w**2+220**2)),len(y));y=np.tanh(y/np.abs(y).max()*1.6);return y/np.abs(y).max()*(.95 if just else .6)
def fon(m,sd,n=.34):     # 回避: フォン。風の音の高さが、すっと上がって抜ける
    N=int(n*SR);t=np.arange(N)/N;f=m*(330+620*np.sin(np.pi*np.minimum(1,t*1.15))**1.5);x=np.random.default_rng(sd).normal(size=N);y=np.zeros(N);a=b=0.
    for k in range(N):c=2*np.sin(np.pi*f[k]/SR);h=x[k]-a-.22*b;b+=c*h;a+=c*b;y[k]=b
    e=np.minimum(1,t/.2)**1.6*np.clip((1-t)/.8,0,1)**1.7;ph=2*np.pi*np.cumsum(f)/SR;y=y/np.abs(y).max()+.35*np.sin(ph)+.12*np.sin(2*ph);y=lp(y*e,3800);return y/np.abs(y).max()
def slow(m):     # JUST回避に足す音: 低くひと押し、澄んだ響きが広がって消える
    t=np.arange(int(1.1*SR))/SR;lo=np.sin(2*np.pi*np.cumsum(95+130*np.exp(-t/.05))/SR)*np.exp(-t/.13)
    be=sum(a*np.sin(2*np.pi*m*g*(1+.0025*np.sin(2*np.pi*5*t+k))*t)*np.exp(-t/d) for k,(g,a,d) in enumerate(((1175,1,.3),(1760,.7,.26),(2349,.4,.2),(3520,.2,.14))))*np.minimum(1,t/.012)
    be/=np.abs(be).max();return .5*lo+.42*be+hall(be[:int(.3*SR)],.35,5200,.28,1.1,7)
P=dict(
 good=[cut('l','lab2',.08,.6,.8)],noto=[cut('l','lab7',0,.5,.45)],tame=[cut('l','lab4',.03,.7,1.65)],jiku=[cut('l','lab3',.13,.95,2.05)],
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
P['shot']=[mix(one('l','lab6',1,rate=r,end=.6),lp(one('d','Explosion',.5,rate=2.4,end=.4),900),g=.8) for r in(.82,.86,.79)]     # 銃の普段の一発(仮): 預かった銃声を少し低く、短く
P['fb']=[mix(one('l','lab6',1,rate=.7,end=1.1),one('d','Explosion',.8,rate=1.6,end=1),g=.95)]     # まとめ撃ち・散弾
P['juuF']=[mix(one('l','lab6',1,rate=2**(-7/12)),one('d','Explosion',.7,rate=1.2,end=2),g=1)]     # 決め技: 7半音下げた銃声
P['empty']=[one('l','lab10',.6,end=.5)];P['load']=[mix(one('x','switch_02',.9,rate=.8,end=.12),one('r','blade_01',.35,rate=1.4,end=.2),g=.4)]     # 弾切れ、弾が戻る音
P['just']=[mix(one('l','lab1',1),par(m,i,0)*1.1,g=.95) for m,i in((1,'1'),(.95,'4'),(1.05,'9'))]     # JUST: 効果音ラボの重い弾き音(素材はリポジトリに置かない)の頭に、鉄板の短い当たりを重ねる
P['tateG']=[mix(one('im',i,.9,rate=.85*m,end=.4),one('h','10',.5,rate=1.2,end=.2),one('f','metal_hit_02',.3,end=.2),g=.7) for i,m in(('2',1),('5',.95),('8',1.05))]     # 盾で弾く(仮): 厚い盾の鈍い当たり
P['tateJ']=[mix(one('im',i,1,rate=.8*m),one('h','12',.7,rate=.9,end=.4),plate(300*m,.4,1.1,j)*.45,g=.95) for j,(i,m) in enumerate((('1',1),('4',.95),('9',1.05)))]     # 盾のJUST(仮): 重い当たりに、低い鉄の鳴り残り
P['wall']=[mix(one('d','Explosion',.8,rate=1.4,end=1.4),one('im','3',1,rate=.65),plate(240,.8,1.8,9)*.5,one('x','glass_01',.25,at=.05),g=1)]     # 聖壁の反射(仮)
def mp3(x):     # 頭の無音は読み込んだ側で切る
    return base64.b64encode(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','96k','-write_xing','0','-f','mp3','-'],input=np.clip(x,-1,1).astype('<f4').tobytes(),capture_output=True,check=True).stdout).decode()
o={k:[mp3(x) for x in v] for k,v in P.items()};json.dump(o,open(OUT,'w'))
for k,v in P.items():print(k,[f'{len(x)/SR:.2f}s 山{np.argmax(np.abs(x))/SR*1000:.0f}ms' for x in v])
print('合計KB',sum(len(b) for v in o.values() for b in v)//1024)
