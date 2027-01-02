"""使い方: python3 -I vfx_build.py "Super Pixel Effects Gigapackのフォルダ" "Trails VFXのTexturesフォルダ" 素材フォルダ → 使うコマだけ横に並べて vfx.png と vfx.json({名前:[左端,幅,高さ,コマ数]})を作る
絵は「Super Pixel Effects Gigapack - Will Tice / unTied Games」。ゲームに入れて配るのは可、素材だけの配布は不可なのでリポジトリには載せない"""
import sys,glob,json
from PIL import Image
G,V_,O=sys.argv[1:];L=dict(H='symmetrical_impact_003',D='directional_impact_002',S='scifi_spark_burst_001',P='symmetrical_impact_002',Q='symmetrical_impact_002:small')     # H=芯の閃き(輪が出る前の2コマだけ) D=左右へ噴く火花 S=散る火花
K=dict(H=2);M={};I=[]
x=0
for k,n in L.items():
    n,z=(n+':large').split(':')[:2];F=[Image.open(f).convert('RGBA') for f in sorted(glob.glob(f'{G}/PNG/*/{n}/{n}_{z}_*/*.png'))];assert F,n;F=F[:K.get(k)]
    w,h=F[0].size;M[k]=[x,w,h,len(F)];I+=[(m,x+i*w) for i,m in enumerate(F)];x+=w*len(F)
# 軌跡の帯の模様(Vefects Trails VFX。公開の場所に絵を置くのは規約違反なので、試作だけ): 0=太い流れ 1=絡む細い筋 2=1本のうねり 3=煙 4=欠けさせる模様
F=[Image.open(f'{V_}/T_VFX_{n}.tga').convert('L').resize((192,64),Image.BOX).convert('RGBA') for n in ('Trail_01','Trail_02','Trail_03','Trail_04','Noise_04')];M['R']=[x,192,64,5];I+=[(m,x+i*192) for i,m in enumerate(F)];x+=960
V=Image.new('RGBA',(x,max(v[2] for v in M.values())))
for m,a in I:V.paste(m,(a,0))
V.save(O+'/vfx.png');json.dump(M,open(O+'/vfx.json','w'));print(M,V.size)
