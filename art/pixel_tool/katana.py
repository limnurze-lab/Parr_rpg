"""刀の子: VRoidで服まで着せたキャラを、居合の動き(anim8)で動かす。刀・柄・鞘は miko.py のものを使う
MOTION=anim8 WHOLE=全身のVRM PAINT=0 python3 katana.py three.min.js 出力先 [コマ名_番号 ...] [--cine]   出力は kama.py と同じ"""
import kama as k,miko
from kama import np,M
from vita import V,unit
from reaper import HX
from miko import SM,SD,SHU,GLD,INK
k.low=lambda f:f     # 大鎌用の手の下げは使わない
M.RIM=np.array([.20,.16,.26]);M.TRAIL=(1.02,.42,1.10,'ff7a5a')
for t in {q['t'] for q in k.MS if q['id']==2}:     # 黒い布: 暗い背景に沈まないよう、紫がかった明るさを足してひだの濃淡を強める
    c=k.TX[t][...,:3];l=c.mean(-1,keepdims=True);w=np.clip((.42-l)/.2,0,1);k.TX[t]=np.dstack([np.clip(c*(1+.75*w)+np.array([.055,.045,.095])*w,0,1),k.TX[t][...,3]])
def hilt(g,d):     # 柄巻き(白地に黒の細い巻き)、薄い鍔、柄頭
    o=[(*M.tube([g-d*.15,g-d*.03,g+d*.092],lambda u:.0150,lambda u:miko.WHT*.88),3)]
    for i in range(8):a=-.135+i*.030;o.append((*M.tube([g+d*a,g+d*(a+.015)],lambda u:.0168,lambda u:HX('2a2136')),3))
    for a,b,r,c in((.091,.099,.036,HX('6a4a20')),(.093,.097,.039,GLD),(-.160,-.146,.0185,GLD)):o.append((*M.tube([g+d*a,g+d*(a+b)/2,g+d*b],lambda u,r=r:r*(1 if .02<u<.98 else .85),lambda u,c=c:c),3))
    return o
def sword(P,ph):
    q=P['q'];d=P['d'];g=P['grip']+d*q.get('hold',0);fl=P['flat'];s=-unit(fl-d*(fl@d));vw=unit(V(*q.get('eye',(1.05,2.05,5.7)))-g-d*.5);s1=unit(np.cross(d,vw));s=unit(s*.35+s1*(1 if s1@s>0 else -1));s=unit(s-d*(s@d));o=hilt(g,d);md=q.get('mode','held');out=q.get('out',0)
    if md!='cut' and .004<out<.2:o.append((*M.tube([g+d*.095,g+d*(.10+out/2),g+d*(.13+out)],lambda u:.0165,lambda u:HX('f4f6ff')),3))     # 納まり際の短い刃
    elif md=='cut' or out>.03:o+=miko.katana(g,d,s,M) if md=='cut' else miko.katana(g,d,s,M,min(.86,out+.06),0)
    R=P['Rh'];sm,sd=(P['H']+R@SM,R@SD) if md=='cut' else (g+d*(.10+out),d);up=R@V(0,1,0);L=[sm+sd*a+up*.05*a*a for a in(0,.25,.5,.75,.88)]
    o.append((*M.tube(L,lambda u:.0235,lambda u:GLD if u<.05 or u>.95 else SHU if .15<u<.22 else INK*1.35),3))
    for j in(0,1):o.append((*M.tube([sm+sd*.16,sm+sd*(.20+.05*j)+V(0,-.10,0),sm+sd*(.24+.09*j)+V(.02*np.sin(ph+j),-.26-.05*j,.02)],lambda u:.0085,lambda u:SHU),3))
    return o
def extras(P,ph):return k.CUR.pop()+sword(P,ph)
M.extras=extras
if __name__=='__main__':k.main()
