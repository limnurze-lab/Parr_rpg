"""使い方: python3 enemy_knight.py list 注文.json / pack 絵のフォルダ 出力名 → 重装の騎士のコマ一覧と、1枚へのまとめ"""
import json,sys,numpy as np
from PIL import Image
OV,SL,HF,KN,DE='km_attack_overhead','km_attack_slash_sword','km_hit_front','km_kneel_oath','km_death_backward_inplace'
F=dict(idle=[('km_warrior_idle_b_sword',x) for x in(0,1.3,2.6,4,5.3,6.6)],up=[(OV,x) for x in(.3,.45,.6,.8,1.0)],cut=[(SL,x) for x in(.93,1.02,1.16)],rec=[(SL,x) for x in(1.4,1.65,1.9)],
 redup=[(SL,x) for x in(.05,.2)],redcut=[(SL,x) for x in(.62,.8,.93,1.02,1.16)],hit=[(HF,x) for x in(.3,.55,.8,1.05,1.5)],raise_=[('km_spin_slash',.1)],kneel=[(KN,x) for x in(.9,1.25,1.5,1.75,2.1,2.6)],death=[(DE,x) for x in(.1,.35,.6,.85,1.1,1.4,1.7,2.1)])
N=448;COLS=8
if sys.argv[1]=='list':json.dump({'opt':{'w':N,'h':N,'span':3.4,'cy':1.2,'sword':1.6,'key':2.9,'rim':3.2,'amb':1.15,'warm':1.4},'list':[[f'{k}{i}',*x] for k,v in F.items() for i,x in enumerate(v)]},open(sys.argv[2],'w'))
else:
    D,O=sys.argv[2:];I=json.load(open(D+'/info.json'));A={};P=[];n=sum(map(len,F.values()));W=Image.new('RGBA',(N*COLS,N*-(-n//COLS)));q=0
    for k,v in F.items():
        A[k]=[]
        for i,_ in enumerate(v):W.paste(Image.open(f'{D}/{k}{i}.png'),(q%COLS*N,q//COLS*N));A[k].append(q);z=I[f'{k}{i}'];P.append([*z['eye'],*z['a'],*z['b']]);q+=1
    a=np.array(W);m=a[...,3]>127;c=a[...,:3].astype(float);l=c@[.3,.59,.11];c=c+(c-l[...,None])*.25;c=255*np.clip(c/255,0,1)**.92     # 少し鮮やかに、暗部を持ち上げる
    im=Image.fromarray(np.dstack([np.where(m[...,None],c,0).astype(np.uint8)]));pal=im.quantize(95,method=2,dither=0);r=np.array(pal);r[~m]=95;o=Image.fromarray(r,'P');pp=pal.getpalette()[:95*3];o.putpalette(pp+[0]*(768-len(pp)));o.save(O+'.png',transparency=95,optimize=True)
    json.dump(dict(a=A,p=P,cols=COLS,rows=-(-n//COLS)),open(O+'.json','w'));print(n,W.size)
