"""試し: 反撃だけ、Quaternius の Universal Animation Library 2 (CC0) の動きを移したもの。UAL2 に素材フォルダの場所を渡す"""
import os
from anim2 import *
from mocap import Glb,to_pose
D_=os.environ['UAL2'];A_=Glb(D_+'/Unreal-Godot/UAL2_Standard.glb');F_g=Glb(D_+'/Female Mannequin/Unreal-Godot/Mannequin_F.glb');W0=F_g.world()
def cap(n,t,soft=None,**k):
    q=to_pose(F_g.world(A_.tracks(n),t,A_),W0,B,rot,unit);q=pose(I,**{**q,**k});dh=np.array(q['hip'])-np.array(I['hip']);hd=np.array(q['hip'])+np.array(q['chest'])-np.array(I['hip'])-np.array(I['chest'])
    q['hair']=[tuple(np.array(p)+hd) for p in I['hair']];m=.06
    for c in('clothL','clothR'):q[c]=[tuple(np.array(p)+dh+np.array([0,m*j,0])) for j,p in enumerate(I[c])]
    return q
sp0=spine
import anim2
anim2.spine=lambda q:sp0(q,26,62,55)      # 人の動きなので、背骨の制限はゆるめる
N1,N2='Sword_Regular_B','Sword_Regular_B_Rec'
M=Move([(-.2,C),(0,C),(.030,cap(N1,.19)),(.055,cap(N1,.24)),(.085,cap(N1,.30)),(.17,cap(N1,.36)),(.30,cap(N1,.53)),(.38,cap(N2,.12)),(.50,cap(N2,.40)),(.62,cap(N2,.68)),(.80,pose(I))],.35)
d=[.034]*3+[.08]+[.045]*3+[.10]+[.05]*8;c=np.cumsum([0]+d)
bake('strike',M,d,[.034,.068,.102]+[c[i]+d[i]/2 for i in range(3,len(d))],{0:(.0,.034),1:(.028,.068),2:(.058,.102),3:(.090,.120)})
FR=[(n,i,*f) for n,s in S.items() for i,f in enumerate(s)]
