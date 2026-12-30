"""刀の子: VRoidで服まで着せたキャラを、居合の動き(anim8)で動かす。刀・柄・鞘は miko.py のものを使う
MOTION=anim8 WHOLE=全身のVRM PAINT=0 python3 katana.py three.min.js 出力先 [コマ名_番号 ...] [--cine]   出力は kama.py と同じ"""
import kama as k,uchigatana as U
from kama import np,M
from vita import V,unit
from reaper import HX
from miko import SM,SD,SHU,GLD,INK
k.low=lambda f:f     # 大鎌用の手の下げは使わない
M.RIM=np.array([.20,.16,.26]);M.TRAIL=(1.02,.42,1.10,'ff7a5a')
for t in {q['t'] for q in k.MS if q['id']==2}:     # 黒い布: 暗い背景に沈まないよう、紫がかった明るさを足してひだの濃淡を強める
    c=k.TX[t][...,:3];l=c.mean(-1,keepdims=True);w=np.clip((.42-l)/.2,0,1);k.TX[t]=np.dstack([np.clip(c*(1+.75*w)+np.array([.055,.045,.095])*w,0,1),k.TX[t][...,3]])
def sword(P,ph):     # 刀は右手の骨に固定した剛体(向きは uchigatana.frame)。カメラの位置では向きが変わらない
    q=P['q'];md=q.get('mode','held');out=q.get('out',0);F=U.frame(P);o=U.hilt(F)
    if md=='cut' or out>.002:o+=U.blade(F)
    if md=='cut':R=P['Rh'];G=U.worn(P['H']+R@SM,R@SD,R@V(0,1,0));z=0
    else:G=F;z=out
    o+=U.saya(G,z);at=lambda l:U.arc(G,z+l)[0]
    for j in(0,1):o.append((*M.tube([at(.145),at(.18+.05*j)+V(0,-.10,0),at(.22+.09*j)+V(.02*np.sin(ph+j),-.26-.05*j,.02)],lambda u:.0085,lambda u:SHU),3))     # 下げ緒
    return o
def extras(P,ph):return k.CUR.pop()+sword(P,ph)
M.extras=extras
for x in k.v.MS:     # 長袖の下の肩と二の腕の肌は描かない(腕を上げた時に服を突き抜けるため)
    if x['id']==1:
        h={k.v.ID[f'{a}_{b}'] for a in 'LR' for b in('UpperArm','Shoulder')};r=np.arange(len(x['v']));dj=x['j'][r,x['w'].argmax(1)];c=~np.isin(dj,list(h))[x['f']].all(1);x['f']=x['f'][c]
        if 'ink' in x:x['ink']=x['ink'][c]
if __name__=='__main__':k.main()
