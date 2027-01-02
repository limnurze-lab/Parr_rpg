"""決め技の姿勢づくり(共通の道具): 混ぜる・ずらす・数値から姿勢を作る"""
import numpy as np
from vita import V,unit,rot,slerp
from mocap import euler
from scipy.spatial.transform import Rotation as Ro
eu=lambda y,p,r:tuple(euler(Ro.from_euler('yxz',[y,p,r],degrees=True).as_matrix()))
VEC=('hip','chest','handR','handL','grip','footR','footL','elbR','elbL','kneeR','kneeL','toeR','toeL','sword','flat');DIR=VEC[7:];NUM=('out','close','ang','hold','mth')
def blend(a,b,w):
    if w<=0:return a
    if w>=1:return b
    q=dict(a)
    for c in('hipR','chestR','headR'):q[c]=tuple(euler(slerp(rot(*a[c]),rot(*b[c]),w)))
    for c in VEC:x=V(*a[c])*(1-w)+V(*b[c])*w;q[c]=tuple(unit(x) if c in DIR else x)
    for c in NUM:q[c]=a.get(c,0)*(1-w)+b.get(c,0)*w
    for c in('two','mode','rev'):q[c]=(a if w<.5 else b).get(c)
    return q
MOVE=('hip','handR','handL','grip','footR','footL')
at=lambda q,x,z,y=0:dict(q,**{c:(q[c][0]+x,q[c][1]+y*(c[:4]!='foot'),q[c][2]+z) for c in MOVE},**{c:[(p[0]+x,p[1]+y,p[2]+z) for p in q[c]] for c in('hair','clothL','clothR') if c in q})
def make(I0,hip,lean,yaw,roll,head,fR,fL,**x):
    """hip=腰 lean/yaw/roll=上体の倒し・ひねり・傾き head=(左右,上下,傾げ) fR/fL=足。手と武器は x で渡す"""
    q=dict(I0);R=lambda k,r:Ro.from_euler('yxz',[yaw*k,-lean*k,roll*r],degrees=True).as_matrix();q.update(hip=hip,hipR=eu(yaw*.5,-lean*.3,0),chestR=tuple(euler(R(1,1))),headR=eu(*head),chest=tuple(R(.7,.6)@V(0,np.linalg.norm(V(*I0['chest'])),0)),footR=(fR[0],I0['footR'][1]+fR[1],fR[2]),footL=(fL[0],I0['footL'][1]+fL[1],fL[2]),kneeR=(.1,.1,-1),kneeL=(-.1,.1,-1),toeR=(.12,-.1,-1),toeL=(-.12,-.1,-1));q.update(x);return q
