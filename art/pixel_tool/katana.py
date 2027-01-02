"""刀の子: VRoidで服まで着せたキャラを、居合の動き(anim8)で動かす。刀・柄・鞘は miko.py のものを使う
MOTION=anim8 WHOLE=全身のVRM PAINT=0 python3 katana.py three.min.js 出力先 [コマ名_番号 ...] [--cine]   出力は kama.py と同じ"""
import kama as k,uchigatana as U
from kama import np,M
from vita import V,unit
from reaper import HX
from miko import SM,SD,SHU,GLD,INK
k.low=lambda f:f     # 大鎌用の手の下げは使わない
M.RIM=np.array([.20,.16,.26]);M.TRAIL=(.94,.42,1.02,'ff7a5a')     # 軌跡の外側は、新しい刃の切先(握りから90cm)に合わせる

for t in {q['t'] for q in k.MS if q['id']==2}:     # 黒い布: 暗い背景に沈まないよう、紫がかった明るさを足してひだの濃淡を強める
    c=k.TX[t][...,:3];l=c.mean(-1,keepdims=True);w=np.clip((.42-l)/.2,0,1);k.TX[t]=np.dstack([np.clip(c*(1+.75*w)+np.array([.055,.045,.095])*w,0,1),k.TX[t][...,3]])
def away(P):     # 刀がまだ腰の鞘に戻っていない(鯉口が30cm以上離れている)
    return P['q'].get('mode','held')=='cut' or P['q'].get('mode')=='sheath' and not P['q'].get('rev0') and np.linalg.norm(U.arc(U.frame(P),P['q'].get('out',0))[0]-(P['H']+P['Rh']@SM))>.30
SW=[]     # 腰に差した鞘の、刃の向き(骨盤から見た向き)。構えの時の握りと同じにして、抜いている間も反りが裏返らないようにする
def sword(P,ph):     # 刀は右手の骨に固定した剛体(向きは uchigatana.frame)。カメラの位置では向きが変わらない
    q=P['q'];md='cut' if away(P) else q.get('mode','held');out=q.get('out',0);F=U.frame(P);o=U.hilt(F)
    if md=='cut' or out>.002:o+=U.blade(F)
    if md=='cut':
        if not SW:import anim8;I=pose0(anim8.S['idle'][0][0]);SW.append(I['Rh'].T@U.frame(I)[2])
        R=P['Rh'];G=U.worn(P['H']+R@SM,unit(R@SD),R@SW[0]);z=0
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
k.RIG['sk']=.6     # スカートの根元は、6割を骨盤・4割を太ももに付いていかせる
pose0=M.pose
def pose(q):     # 鞘を握っている間は、左の手のひらを反った鞘の上へ合わせ、親指が鯉口側に来る向きで握る。体の姿勢と足には触らない
    if q.get('rev'):return pose0(dict(q,rev0=1))     # 決め技の姿勢は、両手とも計算済み
    if away(pose0(q)):return pose0(q)
    o=q.get('out',0);l0=o+(.06 if q.get('mode')=='sheath' else .10);best=(9,None)
    for l,rev in((l0,1),(l0+.05,1),(l0,0)):     # 前腕と鞘が平行に近いと手の向きが定まらないので、合わない時は握る所や向きを変える
        p=dict(q,rev=rev,two=q.get('two') or .25);k_=1.
        for i in range(30):
            P=pose0(p);A,_o,h=P['T']['J_Bip_L_Hand'];c,t,_s=U.arc(U.frame(P),l);f=c-(h+A@V(-.075,-.026,0));e=float(np.linalg.norm(f))
            if e<best[0]:best=(e,P)
            if e<.002:return P
            if i>5:k_=.35
            p=dict(p,dL=tuple(t),handL=tuple(V(*p['handL'])+f*k_))
    return best[1]
M.pose=pose
if __name__=='__main__':k.main()
