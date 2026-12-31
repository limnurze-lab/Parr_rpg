"""使い方: python3 ken_glow.py ken.pyの出力先 → 拳の子の静止画に、手の光と蓮の形の光を付けて1枚にまとめる"""
import json,numpy as np
from PIL import Image
import sys;S=sys.argv[1]+'/';H=json.load(open(S+'fist.json'));N=['kamae','parry','kaihi','rush','tetsuzan','sunkei']
c=np.array([1.05,2.05,4.7]);z=c-np.array([.15,1.25,-.6]);z/=np.linalg.norm(z);x=np.cross([0,1,0],z);x/=np.linalg.norm(x);y=np.cross(z,x);f=1/np.tan(np.radians(25))
def pr(p):d=np.array(p)-c;w=-(d@z);return np.array([(d@x)*f/w/(780/1688)*.5+.5,.5-(d@y)*f/w*.5])*[780,1688]
O=pr([0,0,1])-[656,1330];P=lambda p:(pr(np.array(p)+[0,0,1])-O)/4
RP=np.array([[255,250,226],[255,226,150],[150,214,255],[92,140,240]]);rng=np.random.default_rng(3);yy,xx=np.mgrid[0:384,0:320]+.5
def aura(a,q,r):     # 手を包む光: 外ほど青く、市松でほどける
    d=np.hypot(xx-q[0],(yy-q[1])*1.0+0)/r+.10*np.sin(np.arctan2(yy-q[1],xx-q[0])*5+q[0]);b=(xx.astype(int)+yy.astype(int))%2==0;m=(d<1)&(a[...,3]==0);k=np.clip((d*4).astype(int),0,3);m&=~((k==3)&b);a[m,:3]=RP[k][m];a[m,3]=255
    h=(d<.8)&(a[...,3]>0)&~m;a[h,:3]=(a[h,:3]*.6+np.array([255,244,214])*.4).astype(np.uint8)
def lotus(a,q,R,rot=0,sq=.8,n3=3):     # 蓮の花びらの形に開く光
    dx,dy=xx-q[0],(yy-q[1])/sq;d=np.hypot(dx,dy);t=np.arctan2(dy,dx)+rot
    for r0,n,ph,col in((R,8,0,(92,140,240)),(R*.72,8,np.pi/8,(150,214,255)),(R*.46,8,0,(255,226,150)))[:n3]:
        u=np.abs(((t+ph)*n/(2*np.pi))%1-.5)*2;e=r0*(.50+.50*(1-u)**.55);b=(xx.astype(int)+yy.astype(int))%2==0;m=((abs(d-e)<.9)|((d<e)&(d>e*.74)&b))&(a[...,3]==0);a[m]=(*col,255)
A=Image.new('RGBA',(320*8,384))
for i,n in enumerate(N):
    a=np.array(Image.open(S+n+'.png'));l,r=P(H[n]['L']),P(H[n]['R'])
    if n=='kamae':aura(a,r,8);aura(a,l,9)
    if n=='parry':lotus(a,r,26);aura(a,r,10)
    if n=='kaihi':aura(a,l,6);aura(a,r,6)
    if n=='rush':lotus(a,r,17,.2);aura(a,r,11);aura(a,l,7)
    if n=='tetsuzan':
        q=(P(H[n]['L'])+P(H[n]['R']))/2+[8,-22];lotus(a,q,44,.2,.95,2);g=(P(H[n]['F']['L'])+[0,2]);lotus(a,g,24,.2,.32)
    if n=='sunkei':aura(a,r,15);lotus(a,r,24,.1);aura(a,l,7)
    A.paste(Image.fromarray(a),(i*320,0))
A.save(S+'atlas.png')
