"""使い方: python3 bg_paint.py 元の絵 出力.png [消失点x,消失点y,敵が立つy 横長の絵の時だけ] → 写真調の背景を、主人公の1.5倍の大きさのドットと段のある塗りに描き直す"""
import sys,numpy as np
from PIL import Image
A,O=sys.argv[1:3];TATE=sys.argv[3:];H=300     # 主人公の1.5倍の粗さ
DARK=.86
im=Image.open(A).convert('RGB')
if TATE:     # 横長の絵: 手前の床を遠近に合わせて折り返して描き足し、縦長に切る。赤い布は合図の赤と紛れるので青紫に
    cx,yh,ys=map(float,TATE[0].split(','));s=np.array(im).astype(float);h,w0,_=s.shape;T=int(ys/.665);W=int(T*2/3);y,x=np.mgrid[0:T,0:W].astype(float);x+=cx-W/2;b=h-1-yh;o=np.maximum(y-yh,1);q=np.where(y<h,y,yh+1/(2/b-1/np.maximum(o,b)));x=np.where(y<h,x,cx+(x-cx)*(q-yh)/o)
    s=s[np.clip(q.round().astype(int),0,h-1),np.clip(x.round().astype(int),0,w0-1)];red=np.clip((s[...,0]-s[...,1]*1.75-8)/14,0,1)[...,None];g=s@[.5,.4,.1];s=s*(1-red)+red*g[...,None]*[.8,.72,1.12];s=255*(s/255)**.8;f=np.clip((y-600)/30,0,1)[...,None]     # 床は色と明暗のむらを抑え、手前ほど沈める。布は石より少し明るく、縁を残す
    l=s@[.3,.59,.11];bl=np.asarray(Image.fromarray(l.astype(np.uint8)).resize((W//24,T//24),Image.BOX).resize((W,T),Image.BICUBIC)).astype(float);wx=np.abs(x-cx)/np.maximum(y-yh,1);cl=np.where(wx<.93,64,46)+np.where(np.abs(wx-.86)<.035,22,0);fl=(cl*.62+bl*.2+(l-bl)*.75)*np.clip(1.12-(y-600)/900,.5,1.12);s=s*(1-f)+f*fl[...,None]*[.92,.97,1.12];im=Image.fromarray(s.clip(0,255).astype(np.uint8))
w=round(im.width/im.height*H);a=np.array(im.resize((w*2,H*2),Image.BOX)).astype(float)
def kuwa(a,r):     # 細かいざらつきを、筆で置いたような面にまとめる
    P=np.pad(a,((r,r),(r,r),(0,0)),'edge');l=P@[.3,.59,.11];h,w,_=a.shape
    def box(x):
        c=np.pad(np.cumsum(np.cumsum(x,0),1),((1,0),(1,0)) + ((0,0),)*(x.ndim-2));n=r+1;return(c[n:,n:]-c[:-n,n:]-c[n:,:-n]+c[:-n,:-n])/n/n
    m=box(P);v=box(l*l)-box(l)**2;o=[(0,0),(0,r),(r,0),(r,r)];V=np.stack([v[y:y+h,x:x+w] for y,x in o]);M=np.stack([m[y:y+h,x:x+w] for y,x in o]);i=V.argmin(0);return np.take_along_axis(M,i[None,...,None],0)[0]
raw=a.reshape(H,2,w,2,3).mean((1,3));f=kuwa(a,2).reshape(H,2,w,2,3).mean((1,3))
Y=np.linspace(0,1,H)[:,None,None];a=np.where(Y<.47,raw*.55+f*.45,f)     # 窓と柱は形を残し、床はざらつきを消す
def soft(x,r):
    for ax in(0,1):x=np.mean([np.roll(x,k,ax) for k in range(-r,r+1)],0)
    return x
L=lambda x:x@[.3,.59,.11]
line=np.clip((soft(L(raw),3)-soft(L(raw),0))/16-.25,0,1);line=line*(soft(line,1)>.22)     # 石畳の継ぎ目・柱の溝
edge=np.clip((soft(L(raw),0)-soft(L(raw),3))/22-.3,0,1);edge=edge*(soft(edge,1)>.2)     # 角に当たる光
l=a@[.3,.59,.11]/255;y=np.linspace(0,1,H)[:,None];v=np.clip((l-.035)/.62,0,1)**.62
v=np.where(y>.46,v*.86+.02,v);g=np.where(y>.47,.55,1);v=np.clip(v-.17*line*g+.12*edge*g*g,0,1)
RAMP=np.array([[12,10,26],[21,19,42],[31,30,60],[43,45,79],[58,63,99],[77,86,121],[103,116,146],[139,154,175],[184,199,206],[232,238,226]],float)
B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47;d=np.tile(B,(H//4+1,w//4+1))[:H,:w]
q=v*(len(RAMP)-1);i=np.clip(np.floor(q+.5+d*.22),0,len(RAMP)-1).astype(int)     # 網目は段の境目にだけ薄く
for _ in range(2):
    P=np.pad(i,1,'edge');n=np.stack([P[:-2,1:-1],P[2:,1:-1],P[1:-1,:-2],P[1:-1,2:]]);i=np.where((n!=i).sum(0)>=4,np.sort(n,0)[1],i)
warm=(a[...,0]-a[...,2]>2)&(i>1)&(i<8);o=i.astype(np.uint8)+warm*10     # がれきと土だけ、わずかに茶
pal=(np.concatenate([RAMP,RAMP*[1.12,.98,.80]])*DARK).clip(0,255).astype(int).ravel().tolist();r=Image.fromarray(o.astype(np.uint8),'P');r.putpalette(pal+[0]*(768-len(pal)));r.save(O,optimize=True);print(r.size)
