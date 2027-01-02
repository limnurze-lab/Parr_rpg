"""町民の得物(自作): python3 farm_tools.py 出力の頭 → 出力の頭_fork.json(三つ又) _torch.json(松明) _cleaver.json(肉切り) _axe.json(処刑人の大斧) 並びは blade_json.js と同じ(x=握り→先、y=幅、z=厚み)"""
import sys,io,json,base64,math
from PIL import Image,ImageDraw
def make(name,guard,parts,tex):
    V=[];U=[]
    def quad(a,b,c,d,u,v):
        for p in(a,b,c,a,c,d):V.extend(round(x,4) for x in p);U.extend([round((p[0]+.5) if u is None else u,3),v])
    for P,n,u,v in parts:     # P=[(x,y,z,半径y,半径z),..] の輪をつないだ棒。n=角の数
        R=[[(x,y+ry*math.cos(a),z+rz*math.sin(a)) for a in[2*math.pi*(i+.5)/n for i in range(n)]] for x,y,z,ry,rz in P]
        for A,B in zip(R,R[1:]):
            for i in range(n):j=(i+1)%n;quad(A[i],B[i],B[j],A[j],u,v+.12*(i%2))
        for A in(R[0],R[-1]):
            for i in range(1,n-1):quad(A[0],A[i],A[i+1],A[i+1],u,v)
    q=io.BytesIO();tex.save(q,'PNG');json.dump(dict(v=V,uv=U,guard=guard,tex='data:image/png;base64,'+base64.b64encode(q.getvalue()).decode()),open(f'{sys.argv[1]}_{name}.json','w'));print(name,len(V)//9)
def tex(top,bot):     # 上半分=木や布、下半分=鉄。木目と錆を入れる
    T=Image.new('RGB',(256,64),top);d=ImageDraw.Draw(T);d.rectangle((0,32,256,64),fill=bot)
    for i in range(0,256,7):d.line((i,0,i+14,31),fill='#3a281c');d.point((i*3%256,40+i%20),fill='#7a4a2a')
    for i in range(5,256,37):d.rectangle((i,36,i+9,46),fill='#70452c')
    return T
W,I=.75,.2     # 絵の縦位置: 木 / 鉄 (GLBは上下そのままなので、v が小さい方が画像の下)
rod=lambda x0,x1,r,y=0:[(x0,y,0,r,r),(x1,y,0,r,r)]
fork=[(rod(-.5,.27,.0125),6,None,W),([(.24,0,0,.02,.02),(.3,0,0,.022,.022)],6,.5,I),([(.285,-.085,0,.011,.011),(.285,.085,0,.011,.011)],4,.4,I)]
fork[2]=([(.28,-.088,0,.001,.012),(.281,-.088,0,.001,.012)],4,.4,I)
def bar(x,y0,y1,r):return[(x+r*s,y0 if k else y1,0,0,0) for s in(-1,1) for k in(0,1)]
def box(x0,x1,y0,y1,z):     # 横木: x方向の輪2つで作る箱
    c,h=(y0+y1)/2,(y1-y0)/2;k=math.sqrt(2);return[(x0,c,0,h*k,z*k),(x1,c,0,h*k,z*k)]
fork[2]=(box(.285,.308,-.095,.095,.012),4,.4,I)
for y in(-.084,0,.084):fork.append(([(.3,y,0,.012,.012),(.4,y*1.06,0,.011,.011),(.5,y*.98,0,.002,.002)],5,.6,I))
make('fork',-.1,fork,tex('#6a4c34','#7d8492'))
torch=[([(-.5,0,0,.02,.02),(.2,0,0,.027,.027)],7,None,W),([(.16,0,0,.04,.04),(.24,0,0,.062,.062),(.42,0,0,.066,.066),(.5,0,0,.035,.035)],8,.5,I)]
for x in(.2,.28,.36):torch.append(([(x,0,0,.07,.07),(x+.025,0,0,.07,.07)],8,.3,W))
make('torch',-.1,torch,tex('#5f4530','#2e2a2c'))
cl=[([(-.5,0,0,.03,.022),(-.2,0,0,.024,.02),(-.16,0,0,.03,.024)],6,None,W)]
T=.011
cl.append((box(-.17,-.08,-.03,.03,.014),4,.4,I));cl.append(([(-.1,-.03,0,.11,T),(.1,-.045,0,.15,T),(.38,-.05,0,.17,T),(.5,-.035,0,.14,T*.6)],4,None,I))
make('cleaver',-.18,cl,tex('#4a3324','#8b909c'))

ax=[(rod(-.5,.5,.016),7,None,W),([(.43,0,0,.024,.024),(.52,0,0,.024,.024)],6,.5,I),([(-.5,0,0,.026,.026),(-.46,0,0,.026,.026)],6,.5,I)]
def axe():
    V=[];U=[]
    def q(a,b,c,d,v):
        for p in(a,b,c,a,c,d):V.extend(round(x,4) for x in p);U.extend([round(p[0]+.5,3),v])
    L=[(0,.27,.40,.022),(.06,.265,.405,.020),(.13,.235,.43,.014),(.19,.17,.475,.009),(.235,.12,.50,.001)]     # 三日月の刃
    B=[(0,.29,.38,.022),(-.05,.295,.375,.02),(-.10,.32,.35,.004)]     # 背の突起
    for X in(L,B):
        for (y0,a0,b0,t0),(y1,a1,b1,t1) in zip(X,X[1:]):
            m0,m1=(a0+b0)/2,(a1+b1)/2
            for s in(1,-1):q((a0,y0,s*t0*.5),(a1,y1,s*t1*.5),(m1,y1,s*t1),(m0,y0,s*t0),I);q((m0,y0,s*t0),(m1,y1,s*t1),(b1,y1,s*t1*.5),(b0,y0,s*t0*.5),I)
            q((a0,y0,t0*.5),(a0,y0,-t0*.5),(a1,y1,-t1*.5),(a1,y1,t1*.5),I);q((b0,y0,t0*.5),(b1,y1,t1*.5),(b1,y1,-t1*.5),(b0,y0,-t0*.5),I)
    return V,U
make('axe',-.1,ax,tex('#4a3526','#868c9a'))
f=sys.argv[1]+'_axe.json';j=json.load(open(f));V,U=axe();j['v']+=V;j['uv']+=U;json.dump(j,open(f,'w'));print('axe',len(j['v'])//9)

# 審問官の得物: 書記の大槌(裁きの木槌を鉄で固めた物)、捕り手の長柄の鉤
ring=lambda y,r:[(.40+r*math.cos(a),y,r*math.sin(a)) for a in[2*math.pi*(i+.5)/8 for i in range(8)]]
def head():
    V=[];U=[]
    def q(a,b,c,d,v):
        for p in(a,b,c,a,c,d):V.extend(round(x,4) for x in p);U.extend([round(p[0]+.5,3),v])
    P=[(-.22,.082),(-.185,.1),(-.16,.1),(-.15,.082),(.15,.082),(.16,.1),(.185,.1),(.22,.082)]
    for n,((y0,a),(y1,b)) in enumerate(zip(P,P[1:])):
        A,B=ring(y0,a),ring(y1,b)
        for i in range(8):j=(i+1)%8;q(A[i],B[i],B[j],A[j],W if n==3 else I)
    for y,r in(P[0],P[-1]):
        A=ring(y,r)
        for i in range(1,7):q(A[0],A[i],A[i+1],A[i+1],I)
    return V,U
make('tuchi',-.1,[(rod(-.5,.5,.019),7,None,W),([(-.5,0,0,.03,.03),(-.45,0,0,.03,.03)],6,.5,I),([(.25,0,0,.028,.028),(.31,0,0,.028,.028)],6,.5,I)],tex('#43382f','#858b98'))
f=sys.argv[1]+'_tuchi.json';j=json.load(open(f));V,U=head();j['v']+=V;j['uv']+=U;json.dump(j,open(f,'w'))
K_=[(.20,0),(.29,.03),(.40,.035),(.50,.0),(.555,-.065),(.55,-.14),(.49,-.185),(.42,-.17)]     # 先で大きく曲がる鉤
k=[(rod(-.5,.27,.0125),7,None,W),([(-.5,0,0,.02,.02),(-.46,0,0,.02,.02)],6,.5,I),([(.17,0,0,.021,.021),(.22,0,0,.021,.021)],6,.5,I)]
for n,((x0,y0),(x1,y1)) in enumerate(zip(K_,K_[1:])):
    r=lambda m:.021*(1-m/8.2)+.002;k.append(([(x0,y0,0,r(n)*1.5,r(n)*.8),(x1,y1,0,r(n+1)*1.5,r(n+1)*.8)],6,.5,I))
k.append(([(.27,.03,0,.02,.012),(.30,.13,0,.003,.003)],5,.5,I))
make('kagi',-.1,k,tex('#43382f','#858b98'))
