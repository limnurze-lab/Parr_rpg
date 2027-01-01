"""町民の得物(自作): python3 farm_tools.py 出力の頭 → 出力の頭_fork.json(三つ又) _torch.json(松明) _cleaver.json(肉切り) 並びは blade_json.js と同じ(x=握り→先、y=幅、z=厚み)"""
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
