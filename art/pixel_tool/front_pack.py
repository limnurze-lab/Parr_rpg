"""キャラ選び用の、こちら向きの姿をまとめる。FRONT=角度 を付けて各キャラの構えを描き出した後に使う
python3 front_pack.py 描き出しの親フォルダ(fr_種類F/) 出力先 → front_種類.png(300x280 が4列3段、構え12コマ)、front.json(顔の位置)"""
import sys,json,numpy as np
from PIL import Image
S,O=sys.argv[1:3]
HEAD=dict(taiken=(162,189),katana=(144,145),kama=(153,142),ken=(165,172),juu=(156,145),tate=(149,135))     # 描き出したコマの中の、顔の位置
J={}
for w,(hx,hy) in HEAD.items():
    a=Image.open(f'{S}/fr_{w}F/atlas_f.png').convert('RGBA');fr=[a.crop((i%8*320,i//8*384,i%8*320+320,i//8*384+384)) for i in range(12)]
    al=np.stack([np.array(f)[...,3]>0 for f in fr]);low=np.where(al.any(0).any(1))[0].max();ix=np.where(al[0][low-100:low].any(0))[0];c=int(round((hx+(ix.min()+ix.max())/2)/2));dx,dy=150-c,276-low     # 顔と足元の中間を真ん中へ、足を下へそろえる
    o=Image.new('RGBA',(1200,840))
    for i,f in enumerate(fr):q=Image.new('RGBA',(300,280));q.paste(f,(dx,dy));o.paste(q,(i%4*300,i//4*280))
    o.save(f'{O}/front_{w}.png');J[w]=[int(hx+dx),int(hy+dy)];bb=np.where(al.any(0));print(w,J[w],'上',bb[0].min()+dy,'左右',bb[1].min()+dx,bb[1].max()+dx)
json.dump(J,open(O+'/front.json','w'))
