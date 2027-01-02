"""決め技のカメラ(全キャラ共通): 道のりの表 CK と緩急の表 WARP から、コマごとのカメラ・背景の暗さ・残像を作る"""
import numpy as np
from scipy.interpolate import PchipInterpolator as PC
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
IO=lambda n:lambda u:.5*(2*u)**n if u<.5 else 1-.5*(2-2*u)**n
class Cam:
    """CK: [道のり, 位置xyz, 見る所xyz, 画角, 傾き]  WARP: (始め, 終わり, 道のりの始め, 終わり, 加速の形, 振る間に足す画角)"""
    def __init__(s,CK,WARP,dark):CK=np.array(CK,float);s.c=PC(CK[:,0],CK[:,1:]);s.w=WARP;s.dark=dark;s.DK=[];s.BL=[];s.end=CK[-1,0]
    def at(s,t):
        x,f=s.end,0
        for a,b,p,q,e,g in s.w:
            if t<=b:u=(t-a)/(b-a);w=float(e(u));x,f=p+(q-p)*w,g*np.sin(np.pi*w);break
        c=np.array(s.c(x));c[6]+=f;r=lambda v,n=4:[round(float(y),n) for y in v];return dict(p=r(c[:3]),l=r(c[3:6]),f=round(float(c[6]),3),r=round(float(c[7]),4))
    def shot(s,a,b):
        """コマ a〜b 秒のカメラ。背景の暗さと、振られた量(速い所だけの残像)も控える"""
        A,B=s.at(a),s.at(b);d=[np.array(x['l'])-x['p'] for x in(A,B)];y=[np.arctan2(e[0],-e[2]) for e in d];e=[np.arctan2(e[1],np.hypot(e[0],e[2])) for e in d];h=np.radians(B['f']);x=(y[1]-y[0]+np.pi)%(2*np.pi)-np.pi;z=np.array([x/(h*.5),(e[1]-e[0])/h])*.45;n=np.linalg.norm(z)
        s.BL.append([round(float(c),4) for c in z*min(1,.13/n)] if n>.03 else [0,0]);s.DK.append(round(float(s.dark((a+b)/2)),3));return s.at((a+b)/2)
    def out(s):B=s.BL;return dict(dark=s.DK,blur=[b if any(B[max(0,i-1)]) or any(B[min(len(B)-1,i+1)]) else [0,0] for i,b in enumerate(B)])     # 1コマだけの残像はちらつくので消す
