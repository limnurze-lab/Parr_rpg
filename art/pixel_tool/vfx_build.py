"""使い方: python3 -I vfx_build.py "Super Pixel Effects Gigapackのフォルダ" 魔法陣の18x18の絵.png 素材フォルダ → 使うコマだけ横に並べて vfx.png と vfx.json({名前:[左端,幅,高さ,コマ数]})を作る
絵は「Super Pixel Effects Gigapack - Will Tice / unTied Games」。ゲームに入れて配るのは可、素材だけの配布は不可なのでリポジトリには載せない"""
import sys,glob,json,numpy as np
from PIL import Image
G,C,O=sys.argv[1:];L=dict(H='symmetrical_impact_003',D='directional_impact_002',S='scifi_spark_burst_001',P='symmetrical_impact_002',Q='symmetrical_impact_002:small',B='symmetrical_impact_006',T='round_sparkle_burst_001')     # H=芯の閃き(輪が出る前の2コマだけ) D=左右へ噴く火花 S=散る火花
K=dict(H=2);M={};I=[]
x=0
for k,n in L.items():
    n,z=(n+':large').split(':')[:2];F=[Image.open(f).convert('RGBA') for f in sorted(glob.glob(f'{G}/PNG/*/{n}/{n}_{z}_*/*.png'))];assert F,n;F=F[:K.get(k)]
    w,h=F[0].size;M[k]=[x,w,h,len(F)];I+=[(m,x+i*w) for i,m in enumerate(F)];x+=w*len(F)
# 拳の蓮: 滑らかな魔法陣を、数色のドット絵に直して足元に寝かせる。G=普段 L=決め技
A=Image.open(C).convert('RGBA');PAL=np.array([[24,40,120],[46,84,200],[82,140,240],[140,205,255],[205,236,255],[255,255,255]]);T=[10,14,18,24,32,60,120,200,244,258,268,278,288]
def lotus(q,W):
    a=np.array(A.crop((q%18*256,q//18*256,q%18*256+256,q//18*256+256))).astype(float);a[...,:3]*=a[...,3:]/255;k=W/224;H=int(W*.5)
    m=Image.fromarray(a.astype('uint8')).transform((W*3,H*3),Image.AFFINE,(1/k/3,0,128-W/k/2,0,1/k/3,132-H/k/2),Image.BICUBIC).resize((W,H),Image.BOX)
    a=np.array(m).astype(float);on=a[...,3]>95;l=a[...,0]*.55+a[...,1]*.45;i=np.digitize(l,[38,75,112,150,190]);o=np.zeros((H,W,4),'uint8');o[...,:3]=PAL[i];o[...,3]=on*255
    return Image.fromarray(o)
for k,W in(('G',150),('L',220)):
    F=[lotus(q,W) for q in T];M[k]=[x,*F[0].size,len(F)];I+=[(m,x+i*W) for i,m in enumerate(F)];x+=W*len(F)
V=Image.new('RGBA',(x,max(v[2] for v in M.values())))
for m,a in I:V.paste(m,(a,0))
V.save(O+'/vfx.png');json.dump(M,open(O+'/vfx.json','w'));print(M,V.size)
