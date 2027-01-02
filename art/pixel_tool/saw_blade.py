"""使い方: python3 saw_blade.py 出力.json → 狩人のノコギリ鉈の形(自作)。blade_json.js と同じ並び(x=握り→刃先、y=幅、z=厚み)"""
import sys,io,json,base64
from PIL import Image,ImageDraw
G=-.13;P=[]     # (x, 峰側y, 歯側y, 厚み)
for x in(-.5,-.47,-.46,-.2,-.19,G):P.append((x,.022 if x in(-.5,-.47) else .014,-.022 if x in(-.5,-.47) else -.014,.013))
n=7;x0,x1=G+.005,.5
P+=[(x0,.03,-.045,.012)]
for i in range(n):     # 歯: 根元へ引っかかる向きの三角
    a=x0+(x1-x0)*(i+.12)/n;b=x0+(x1-x0)*(i+.85)/n;w=.062+.045*min(1,i/3);P+=[(a,.032+.012*i/n,-w-.05,.007),(b,.032+.012*i/n,-w,.011)]
P[-1]=(.5,-.01,-.075,.004)
V=[];U=[]
def tri(*q):
    for x,y,z,u,v in q:V.extend([round(x,4),round(y,4),round(z,4)]);U.extend([u,v])
def quad(a,b,c,d):tri(a,b,c);tri(a,c,d)
for(a,at,al,az),(b,bt,bl,bz) in zip(P,P[1:]):
    m=lambda x,y,z,e:(x,y,z,x+.5,e);ha,hb=(at+al)/2,(bt+bl)/2
    for s in(1,-1):     # 中央が厚く、縁が薄い
        quad(m(a,at,s*az*.8,.95),m(b,bt,s*bz*.8,.95),m(b,hb,s*bz,.5),m(a,ha,s*az,.5));quad(m(a,ha,s*az,.5),m(b,hb,s*bz,.5),m(b,bl,s*bz*.15,.05),m(a,al,s*az*.15,.05))
    quad(m(a,at,az*.8,.95),m(b,bt,bz*.8,.95),m(b,bt,-bz*.8,.95),m(a,at,-az*.8,.95))
T=Image.new('RGB',(256,64),'#5b5f6b');d=ImageDraw.Draw(T);h=int((G+.5)*256)     # 画像の上=峰、下=歯
d.rectangle((h,44,256,64),fill='#c9ccd2');d.rectangle((h,0,256,8),fill='#33353f');d.rectangle((0,0,h,64),fill='#4a3426')
for i in range(0,h,9):d.line((i,0,i+5,64),fill='#8a7258',width=2)     # 柄の革巻き
for x in(110,150,195):d.ellipse((x,18,x+9,34),fill='#23242c')     # 留め具の穴
q=io.BytesIO();T.save(q,'PNG');json.dump(dict(v=V,uv=U,guard=G,tex='data:image/png;base64,'+base64.b64encode(q.getvalue()).decode()),open(sys.argv[1],'w'));print(len(V)//9)
