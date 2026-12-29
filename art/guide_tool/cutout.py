"""緑背景の絵を透過PNGにする。使い方: python3 cutout.py 入力.png 出力.png
背景色は自動で測る(四隅は背景だけにする)。必要: numpy scipy pillow。透過済みのPNGなら、その旨を出して何もしない。"""
import sys,numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion,distance_transform_edt
def cut(a):
    a=a.astype(float);ex=a[...,1]-np.maximum(a[...,0],a[...,2])            # 緑の余り
    c=np.concatenate([ex[:24,:24],ex[:24,-24:],ex[-24:,:24],ex[-24:,-24:]]);full=np.median(c)
    near=lambda m:a[tuple(distance_transform_edt(~m,return_distances=False,return_indices=True))]
    back=binary_erosion(ex>full*.85,iterations=2,border_value=1);body=binary_erosion(ex<full*.06,iterations=2)
    B=near(back);F=near(body)                                              # 最寄りの背景色と、最寄りの体の色
    al=np.clip(((a-B)*(F-B)).sum(-1)/np.maximum(((F-B)**2).sum(-1),1),0,1)  # その2色の混ざり具合=透明度
    al[back]=0;al[body]=1;al[al<.02]=0
    fg=np.where(body[...,None],a,F);fg[al==0]=0
    return np.dstack([np.clip(fg,0,255),al*255]).round().astype(np.uint8)
if __name__=='__main__':
    im=Image.open(sys.argv[1])
    if im.mode in('RGBA','LA') and np.array(im.convert('RGBA'))[...,3].min()<10:sys.exit('この画像は最初から透過しています。切り抜きは不要です')
    Image.fromarray(cut(np.array(im.convert('RGB')))).save(sys.argv[2])
