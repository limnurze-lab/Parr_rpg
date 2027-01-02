// 動きが付いた素材をそのまま流す敵(堕ちた聖騎士と、騎士団の4種)。絵は enemy_clip.py。素材の時間を保ち、「当たる瞬間」だけをゲームの判定に合わせる
// MV: 技 → [素材の動き, 始まり, 当たる瞬間, 振り抜きの終わり, 赤の時に止めて見せる姿勢, そこへ着くまでの割合]。武器はどれも画面の右(kflip=1の時)に担いでから振る
const MV={a1:['a1',0,.72,1.04],a1r:['a1',.3,.72,1.04,.5],a2:['a2',.08,.475,.94],a3:['a3',.1,.42,.5],a3b:['a3',.5,1.02,1.4,.84,.32],s1:['s1',.08,.7,.85,.42,.26],s1b:['s1',.85,1.93,2.3],s2:['s2',.08,.665,.76],s2b:['s2',.76,.97,1.07],s2c:['s2',1.07,1.325,1.45],s2d:['s2',1.45,1.74,1.85],s2e:['s2',1.85,2.46,2.9,2.24,.92]};
// 戻りの終わりと、武器が体の正面を通る瞬間(ここでだけ左右の構えを入れ替える)
const MR={a1:[2.5,2.14],a2:[2.1,1.74],a3:[3.42,3.05],s1:[3.9,2.94],s2:[4.5,3.72]};
// 敵ごとの表: mv=技 rc=振り終えてからの戻り(技ごと。無ければ mr=素材の続きをそのまま流す) up=斬り返しの予備動作 pick=技の名前が決まっていない攻撃で何撃目に何を使うか z=[立ち位置, 遠すぎ, 近すぎ, 踏み込みの限度] adv=1撃で進む量
// mv の7番目があれば、その技だけそこまで踏み込む(体当たり)
// mv の8番目は、床に食い込んだ刃を引き抜くまで止まる長さ(前の技から続く時)。これがある技は、着地で画面が揺れ、いつも振りかぶったまま止めてから落とす
// 赤とフェイントは mv の5番目の姿勢で止めて見せ、振り下ろしは素材の速さのまま
const CA=['c',-.06,.735,.86,.5,.55],CB=['c',.86,1.185,1.3,1.06,.6],CC=['c',1.3,1.58,1.75,1.45,.6],CD=['d',-.04,.335,.5,.24,.6],KZ=[-2.9,-3.3,-2.35,-2.1];
const CF={ochi:{mv:MV,mr:MR,up:'a1',z:[-3.3,-3.7,-2.75,-2.2],adv:9},
omo:{mv:{A:['o1',.8,2.1,2.35,1.985,.6],B:['o2',1.68,2.635,2.75,2.47,.6]},rc:{A:['o1r',0,.62]},mr:{o1:[2.4,9],o2:[3.6,9]},up:'A',z:KZ,adv:.5,pick:i=>i?'B':'A'},
ren:{mv:{A:CA,B:CB,C:CC,D:CD},rc:{A:['ar',0,.92],B:['br',0,.92]},mr:{c:[2.57,9],d:[1.77,9]},up:'A',z:KZ,adv:.3,pick:i=>'ABCD'[i%4]},
gen:{mv:{A:CA,B:CB,C:CC,D:CD},rc:{A:['ar',0,.92],B:['br',0,.92]},mr:{c:[2.57,9],d:[1.77,9]},up:'A',z:KZ,adv:.3,pick:(i,h)=>i?'BC'[(i-1)%2]:h?'A':'D'},
nou:{mv:{A:['st',-.2,.42,.58,.33,.55],B:['ch',1.1,2.11,2.25,1.87,.6]},mr:{st:[1.67,9],ch:[3.1,9]},up:'B',z:KZ,adv:.45,pick:(i,h)=>h||i%2?'B':'A'},     // 農具: 三つ又の突き / 赤は頭上から叩きつけ
tai:{mv:{A:['k',0,.8,.92,.6,.55],B:['ov',-.1,.385,.5,.31,.6]},mr:{k:[1.67,9],ov:[1.52,9]},up:'B',z:KZ,adv:.45,pick:(i,h)=>h||i%2?'B':'A'},     // 松明: 叩きつけ / 赤とフェイントは高く掲げて止める
nit:{mv:{A:['du',-.15,.48,.58,.4,.55],B:['du',.58,.88,1],C:['sl',-.15,.62,.78,.48,.6]},mr:{du:[1.52,9],sl:[1.42,9]},up:'C',z:KZ,adv:.3,pick:(i,h)=>h?'C':'ABC'[i%3]},     // 二刀: 右、左、両手
kubi:{mv:{A:['sl',0,1.09,1.25,.93,.6],B:['sp',0,1.25,1.46,.6,.55],C:['tw',-.1,.43,.58]},mr:{sl:[2.69,9],sp:[2.49,9],tw:[1.42,9]},up:'A',z:KZ,adv:.5,sx:{sl:.2},pick:(i,h)=>h?'B':i%2?'C':'A'},     // 処刑人(sx=振りかぶった斧が画面に収まるよう、体を反対側へ寄せる量): 片手の叩き込み / 赤とフェイントは肩に担いで止め、体ごと一回転 / 続けて両手の薙ぎ
dan:{mv:{A:['a',-.5,.275,.42,.05,.6],B:['a',.42,.86,1.02],S1:['b',-.6,.585,.72,.33,.5],S2:['b',.72,1.16,1.27],K:['w',.1,1.18,1.26,.96,.45,,.01],N:['w',1.26,2.06,2.14,1.9,.55,,.42],M:['w',2.14,3.13,3.35,2.88,.5,,.55],D:['j',0,2.44,2.6,2.22,.8],D2:['j2',0,2.44,2.6,2.22,.8],E:['t',0,1.05,1.15,.6,.6,-1.55],E2:['t2',0,1.05,1.15,.6,.6,-1.55]},rc:{A:['aa',0,.84],B:['ab',0,.84],S1:['ba',0,.84],K:['wa',0,.84],N:['wb',0,.84],E:['tr',0,.84],E2:['tr',0,.84]},mr:{a:[1.77,9],b:[2,9],w:[4.28,9],j:[3.32,9],j2:[3.32,9],t:[1.15,9],t2:[1.15,9]},up:['K','S1','A'],z:KZ,adv:.6,pick:(i,h)=>chain&&chain.pt&&chain.pt[i]&&chain.pt[i][3]||(h?'D':'K')},     // 断頭台を背負う大男(3週目の精鋭): A,B 2回転の薙ぎ S1,S2 深くひねってからの回転斬り K,N,M 頭上からの叩き割り / 赤は D沈んで跳ね起き、刃を掲げて止めてから落とす、E断頭台ごと体当たり
sin:{mv:{A:['q',-.1,.505,.65],B:['q',.65,1.19,1.27],C:['q',1.27,1.675,1.8],D:['q',1.8,2.175,2.34],E:['v',-.16,1.34,1.41,.5,.5]},rc:{A:['qa',0,.6],B:['qb',0,.6],C:['qc',0,.6],D:['qd',0,.6],E:['va',0,1.1]},mr:{q:[3.61,9],v:[3.42,9]},up:'A',z:KZ,adv:.5,pick:(i,h)=>h?'E':'ABCD'[i%4]},     // 剣の審問官: 4つとも腰を落として振り抜く / 赤は身を沈めて溜め、ひねりながら飛び込む(止めてから当たるまで0.84秒なので、赤の間は1.45秒より短くしない)
syo:{mv:{A:['w',0,.75,.86],B:['w',.86,1.54,1.66],C:['w',1.66,2.245,2.34],D:['j',1,2.47,2.56,1.5,.55]},rc:{A:['wa',0,.72],B:['wb',0,.72],C:['wc',0,.72],D:['ja',0,1.12]},mr:{w:[4.3,9],j:[4.4,9]},up:'A',z:KZ,adv:.6,pick:(i,h)=>h?'D':'ABC'[i%3]},     // 書記: 大槌の薙ぎ、叩き込み、すくい上げ / 赤は跳び上がって叩きつける(溜めてから0.97秒)
tor:{mv:{A:['s',0,1.01,1.2,.5,.5],B:['s',1.2,2.05,2.2],C:['d',-.1,1.61,1.76,.35,.5]},rc:{A:['sa',0,.72]},mr:{s:[3.16,9],d:[2.72,9]},up:'A',z:KZ,adv:.6,pick:(i,h)=>h?chain.red?'C':'A':i%2?'B':'A'},     // 捕り手: 一回転の薙ぎ、跳んで振り下ろし / 赤は低い構えから回りながら跳び込む(1.26秒) / フェイントは背を向けて止まる
cho:{mv:{L:['z',.1,.95,1.01],A:['z',.1,1.27,1.42,.8,.5],R:['z',1.01,1.27,1.42],S:['m',-.1,.58,.74],H:['m',.74,1.29,1.47,1.14],P:['m',1.47,2.1,2.2,1.95],H1:['h',-.35,.27,.45],S2:['zs',0,.58,.74,.42],L2:['bz',0,.95,1.01],B:['b',0,1.47,1.57,1.02,.55],B2:['zb',0,1.25,1.35,.8,.6],J2:['hj',0,.97,1.08,.4,.5],PP:['pp',0,.81,.91,.62],T2:['zt',0,1.17,1.32,.7,.6],N1:['c',-.05,.67,.8],N2:['c',.8,1.27,1.4],N3:['c',1.4,2.23,2.4,2],N4:['c',2.4,2.87,3.05],E1:['e',.28,1.13,1.25],E2:['e',1.25,2,2.15,1.75],E3:['e',2.15,3.03,3.25,2.7],G1:['g',1.7,2.57,2.7],G2:['g',2.7,3.23,3.4,3],G3:['g',3.4,4.1,4.3,3.72],X1:['x',-.25,.53,.68]},
rc:{S:['ms',0,1.15],S2:['ms',0,1.15],H:['mh',0,.72],H1:['mh',0,.72],L2:['z',1.01,2.82],B2:['b',1.57,2.95],N2:['cr',0,.72],E2:['er',0,.72],G2:['gr',0,.72],J2:['jr',0,.85]},mr:{z:[2.82,9],m:[3.03,9],b:[2.95,9],h:[.45,9],zs:[.74,9],bz:[1.01,9],zb:[1.35,9],hj:[1.2,9],pp:[1.74,9],zt:[2.2,9],c:[3.88,9],e:[4.48,9],g:[5.48,9],x:[1.8,9]},up:['A','X1','N1','E1','G1','H1'],ns:1,z:KZ,adv:.5,pick:(i,h)=>chain&&chain.pt&&chain.pt[i]&&chain.pt[i][3]||(h?'B':'A')},     // 審問長(ns=横歩きをしない): L左の払い R/A右腕の振り回し S引っかき H鉤爪 P大振り / 赤は B両手を掲げて叩きつけ、J2沈んで跳びかかり T2腕を引いて突き / PP右の大振りから左へ N1-4 E1-3 G1-3 X1=体に付けてもらった剣の連撃。数字の2が付く物は、前の技の姿勢からつながる版
kisi:{mv:{A:['h',-.2,.505,.65,.34,.55],B:['h',.65,1.145,1.27,1,.6],C:['h',1.27,1.81,1.95,1.7,.6],D:['h',1.95,2.635,2.75,2.47,.6]},rc:{A:['h1r',0,.62],B:['h2r',0,.62],C:['h3r',0,.62]},mr:{h:[4.07,9]},up:'A',z:KZ,adv:.4,pick:(i,h)=>h&&i>1?'D':'ABCD'[i%4]}};
const O={};let Z_=CF.ochi;
TY.ochi={name:'堕ちた聖騎士',spr:'ochi',c:'#2c3350',s:1.3,n:[2,5],d:[1.4],f:[.7],dm:22,ma:[1.4,2.1],bk:.75,el:1,     // bk: 斬り終えた後、歩いて間合いを取り直す時間
pat:[[['w',1.5,1,'a1'],['w',.72,1,'a2'],['w',.8,1,'a3'],['w',.55,1,'a3b']],[['r',1.5,1,'a1r'],['w',.78,1,'a2']],[['w',1.4,1,'a1'],['w',.7,1,'a2'],['w',.75,1,'a3'],['r',.95,1,'a3b']]],
pat2:[[['w',1.3,1,'s2'],['w',.42,1,'s2b'],['w',.46,1,'s2c'],['w',.52,1,'s2d'],['r',1,1,'s2e']],[['w',1.3,1,'s1'],['w',1.35,1,'s1b']],[['r',1.4,1,'s1'],['w',1.25,1,'s1b']],[['w',1.3,1,'s2'],['w',.42,1,'s2b'],['w',.46,1,'s2c'],['w',.52,1,'s2d'],['w',.9,1,'s2e']]],
side(){if(O.foe!==foe||O.mode==='mv'){O.nf=Math.random()<.5?-1:1;if(O.foe!==foe)kflip=O.nf}else O.nf=kflip;return-O.nf}};
const ca=(n,u)=>{const L=FOE.sq[n];let i=0;while(i<L.length-1&&L[i+1][0]<=u+1e-3)i++;return L[i]},cz=(n,u)=>{const L=FOE.sq[n];let i=0;while(i<L.length-2&&L[i+1][0]<=u)i++;const a=L[i],b=L[i+1];return a[2]+(b[2]-a[2])*clamp((u-a[0])/(b[0]-a[0]),0,1)};
const HITS=['hit','hit2','hit3'];
function clipFoe(dt,lf){const Y=Z_=CF[T().spr],MV=Y.mv,MR=Y.mr,[z0,zf,zn,zc]=Y.z,adv=()=>Math.max(O.z0,Math.min(zc,O.z0+Y.adv)),set=s=>{if(kst!==s){kst=s;kt=0}},ph=foe.ph>0,idle=ph&&FOE.sq.low?'low':'idle';
if(O.foe!==foe){Object.assign(O,{foe,mode:'idle',ch:null,i:-1,mv:null,pv:null,hit:0,f:-1,rise:0,rg:0,tr:[]});kflip=O.nf||1;if(Y.pick)kflip=Math.random()<.5?-1:1;Object.assign(KP,{foe,x:0,z:z0,o:0,w:null,rest:.5})}
const hitV=()=>{if(FOE.sq.hit2)O.hv=bagOf(HITS)};if(op&&O.ops!==op){hitV();if(Y.up.map)O.up=bagOf(Y.up)}const UP=Y.up.map?O.up||Y.up[0]:Y.up;     // ジャストで全部さばくたびに同じよろけ・同じ構えにならないよう、どちらも入れ替える
if(O.ch!==chain||O.i!==(chain&&chain.i)){if(O.mode==='mv'&&O.mv)O.pv={m:O.mv,t:O.hit};O.ch=chain;O.i=chain?chain.i:-1;const q=chain&&chain.pt&&chain.pt[chain.i];O.mv=chain&&chain.free?UP:Y.pick?chain&&Y.pick(chain.i,chain.red||chain.feint):q?q[3]:null;O.z0=KP.z}
let n=null,u=0,idx=null;const swap=()=>{if(O.kb&&!O.kb[4]){O.kb[4]=1;if(Math.random()<.5)kflip=-kflip;O.nf=kflip}};const hitF=i=>{if(kst!=='hit')hitV();set('hit');O.mode='hit';O.pv=null;idx=(FOE.sq[O.hv]||FOE.sq.hit)[clamp(Math.floor(i),0,7)][1];if(Math.floor(i)<3&&O.f!==idx){KP.z=Math.max(Math.min(z0,KP.z),KP.z-.17);puff(4,.8)}};
if(dead||scene==='win'||fin&&fin.s===2&&ehp<=0){set('death');O.mode='down';idx=ca('death',1.2+kt*.95)[1]}
else if(knee||fin){set('kneel');O.mode='down';O.pv=null;O.rise=.55;idx=FOE.sq.kneel[Math.min(5,Math.floor(kt/.06))][1]}
else if(O.rise>0){set('rise');O.rise-=dt;idx=FOE.sq.kneel[clamp(Math.floor(O.rise/.55*6),0,5)][1];O.mode='down';if(O.rise<=0&&ph&&FOE.sq.s1)O.lo=1.02;if(O.rise<=0&&foe.ph===1&&FOE.sq.ra)O.rg=2.33}
else if(t<stun){swap();hitF(kt/.07)}
else if(op){const l=op.t0+op.D-t,a=t-op.t0;if(O.ops!==op){O.ops=op;const pm=!op.k&&O.pv&&MV[O.pv.m];O.dg=pm&&op.dg?{P:pm,m:O.pv.m,u:O.n===pm[0]?Math.min(O.u,pm[3]):pm[2]}:null;O.kb=pm&&!op.dg?[pm[0],pm[2],pm[4]!==undefined?pm[4]:Math.max(pm[1],pm[2]-.3)]:null;if(!O.kb&&!O.dg&&Math.random()<.5)kflip=-kflip;O.nf=kflip;O.cn=rn;O.ct=t}if(O.cn!==rn){O.cn=rn;O.ct=t}
if(op.sh||W==='ken'&&ch!==null&&rn)O.dg=null,hitF(t-O.ct<.07?1+rn%2:3);else if(O.dg&&l>=.62)[n,u]=missed(a,l-.62);
else if(O.kb&&a<.24){const k=clamp(a/.15);set('hit');O.mode='hit';n=O.kb[0];u=O.kb[1]+(O.kb[2]-O.kb[1])*(1-(1-k)*(1-k));if(!O.kb[3]){O.kb[3]=1;puff(8,1.2)}}     // 最後の一撃だけは、振った動きを逆へ流して武器ごと跳ね上げる
else if(l<.62){n=MV[UP][0];u=MV[UP][2]-l;set('raise')}else{const b=O.kb?a-.24:a;swap();     // 左右の構えは、よろける姿勢に変わる瞬間に入れ替える
hitF(b<.5?b/.07:Math.min(7,4+(b-.5)/.14))}if(n&&kst==='raise')O.mode='mv',O.mv=UP,O.hit=op.t0+op.D}
else{const M=O.mv&&MV[O.mv],on=lf<9&&M;let Ts=1e9;if(on){O.hit=chain.hit;const p=O.pv&&chain.i>0?O.pv:null,P=p&&MV[p.m],l0=p?P[3]-P[2]:0,st=p&&M[7]||0,red=(chain.red||chain.feint||M[7]||Y.pick&&p&&(l0+M[2]-M[1])/(chain.hit-p.t)<.8)&&M[4],H=red?M[4]:M[2],tail=M[2]-H,len=l0+H-M[1];     // 間が長い時は、間延びさせずに構えで止めてから素材の速さで振る

Ts=p?p.t:chain.hit-(red&&M[5]?chain.dur+.12:Math.min(chain.dur+.15,red?len+tail+.4:len/.85));
if(t>=Ts){let x;if(red){const w=t-Ts,B=Math.max(.1,chain.hit-Ts-tail-st);x=w<l0+st?Math.min(w,l0):Math.min(len,(w-st)*Math.max(1,len/(B*(M[5]||.62))));if(lf<tail)x=len+tail-lf}else x=(t-Ts)*len/Math.max(.1,chain.hit-Ts);x=Math.min(x,len+tail+(lf<0?Math.min(-lf,M[7]?M[3]-M[2]:9):0));
if(x<l0){n=P[0];u=P[2]+x}else{n=M[0];u=M[1]+x-l0;if(O.mv==='a1r'&&u<.35)u=.1}set(chain.red?'red':'up');if(!p){O.pv=null;if(!Y.pick&&kflip!==O.nf)kflip=O.nf}O.mode='mv';const a=cz(M[0],M[6]?M[4]:M[1]),b=cz(M[0],M[2]);if(n===M[0]&&u>=M[1]&&b-a>.05)KP.z=O.z0+((M[6]||adv())-O.z0)*clamp((cz(n,u)-a)/(b-a),0,1)}}
if(!n&&O.pv&&Y.rc&&Y.rc[O.pv.m]&&t-O.pv.t>=MV[O.pv.m][3]-MV[O.pv.m][2]){const P=MV[O.pv.m],C=Y.rc[O.pv.m],a=t-O.pv.t-P[3]+P[2];u=C[1]+a*clamp((C[2]-C[1])/Math.max(.2,Ts-t+a-.1),1,2.5);set('rec');if(u>=C[2]){O.pv=null;O.mode='idle'}else n=C[0]}
if(!n&&O.pv){const P=MV[O.pv.m],[E_,X]=MR[P[0]],a=t-O.pv.t,e=P[3]-P[2];if(a<e)u=P[2]+a;else{const r=clamp((E_-P[3])/Math.max(.2,Ts-O.pv.t-e-.68),1.35,4);u=P[3]+(a-e)*r}set('rec');if(!Y.pick&&u>=X&&kflip!==O.nf)kflip=O.nf;if(u>=E_){O.pv=null;O.mode='idle'}else n=P[0]}
if(!n&&O.rg>0){const u0=2.33-O.rg;O.rg-=dt;u=2.33-O.rg;n='ra';set('rec');O.mode='idle';if(u0<.72&&u>=.72){shake=.3;zoom=.8;puff(16,1.7)}}     // 本気になる瞬間: 爪で裂き上げ、両腕を開いて吠える
if(!n&&O.lo>0){O.lo-=dt;u=3.9-O.lo/1.02*1.5;n='s1';set('rec');O.mode='idle'}     // 本気になった直後、低い構えへ入る
if(!n){set('idle');O.mode='idle';const A_=ph&&FOE.sq.fwd2?{fwd:'fwd2',back:'back2',side:'side2'}:{fwd:'fwd',back:'back',side:FOE.a.side&&!Y.ns&&'side'},room=Ts-t;
if(!KP.w){KP.rest-=dt;if(room>.5){const w=KP.z<zf?'fwd':KP.z>zn?'back':KP.rest<=0&&room>1&&A_.side?'side':null;if(w){KP.w=w;KP.i=0;KP.c=0;KP.d=KP.x>.1?-1:KP.x<-.1?1:Math.random()<.5?-1:1}}}
if(KP.w){const k=A_[KP.w];if(!k)KP.w=null;else{const Q=FOE.a[k],L=Q.length,R=FOE.m[k],bk=KP.w==='side'&&KP.d!==kflip,s=bk?-1:1,f=i=>((s*i)%L+L)%L;KP.c+=dt*9.5;while(KP.c>=1&&KP.w){KP.c--;const q=R[bk?f(KP.i):f(KP.i+1)];KP.i++;KP.x+=q[0]*s*kflip;KP.z+=q[1]*s;if(Y.pick&&KP.z>zc+.08)KP.z=zc+.08;if(KP.i%4===0){puff(3,.5);if(KP.w==='side'||KP.w==='fwd'&&KP.z>zf||KP.w==='back'&&KP.z<zn){KP.w=null;KP.rest=.5+Math.random()*.7}}}if(KP.w)idx=Q[f(KP.i)]}}
if(idx===null)idx=FOE.a[idle][Math.floor(TT*1.9%6)]}}
if(n){KP.w=null;idx=ca(n,u)[1]}O.face=!n;O.n=n;O.u=u;
if(O.f!==idx){const pr=O.f;O.f=idx;if(n){KP.x+=((Y.sx&&Y.sx[n]||0)*kflip+.02-KP.x)*.4;const M=MV[O.mv],c=M&&n===M[0]&&u>M[2]-.13&&u<M[2]+.09;if(c){if(pr>=0)O.tr.push([pr,idx,0,kst==='red']);if(u>=M[2]-.02&&O.pf!==O.hit){O.pf=O.hit;puff(10,1.3)}}if(M&&M[7]&&n===M[0]&&u>=M[3]-.03&&u<M[3]+.1&&O.sf!==O.hit){O.sf=O.hit;shake=Math.max(shake,.22);puff(16,1.8)}}if(kst==='death'&&kt>.25&&kt<.4)puff(12,1.3)}
KP.o=(KP.z+1.4)*.17-.08;O.y=n==='s2'&&u>1.68&&u<2.42?-.5*Math.sin(Math.PI*clamp((u-1.68)/.74,0,1))**.6:0;kf=idx}     // 輪の真後ろに立たせる。跳んだ時は、剣が画面の上へ出ない高さに抑える
// 最後の一撃を避けられた時: 弾かれていないので跳ね返らない。最後まで振り切って、そのまま体勢を立て直し、次の構えへつなぐ
function missed(a,left){const{P,m,u}=O.dg,C=Z_.rc&&Z_.rc[m],s=Math.max(1,(P[3]-u)/.2),e=(P[3]-u)/s;if(kst!=='rec'){kst='rec';kt=0}O.mode='hit';if(a<e)return[P[0],u+a*s];
const k=clamp((a-e)/Math.max(.05,a-e+left));if(C)return[C[0],C[1]+(C[2]-C[1])*k**1.25];const d=MR_(P[0])-P[3],w=a-e+left;return[P[0],P[3]+Math.min(d,w*2.6)*k**1.25]}
const MR_=n=>Z_.mr[n][0];
// 剣の通り道: 前のコマの刃と今のコマの刃の間を、段のある光で埋める
function clipTrail(q0){if(!O.tr)return;for(let i=O.tr.length;i--;){const r=O.tr[i];r[2]+=KP.dt||.016;if(r[2]>.14){O.tr.splice(i,1);continue}const A=FOE.p[r[0]],B=FOE.p[r[1]],v=1-r[2]/.14;for(const c of A.length>6?[2,6]:[2]){const a0=q0(A[c],A[c+1]),a1=q0(A[c+2],A[c+3]),b0=q0(B[c],B[c+1]),b1=q0(B[c+2],B[c+3]);g.globalAlpha=v>.6?.7:v>.3?.42:.2;for(let k=0;k<=14;k++){const s=k/14,w=1+s*3*v,L=(p,c)=>[p[0]+(c[0]-p[0])*s,p[1]+(c[1]-p[1])*s],m=1-(1-v)*.5,x=(p,c)=>[p[0]+(c[0]-p[0])*m,p[1]+(c[1]-p[1])*m],P0=L(x(a0,a1),x(b0,b1)),P1=L(a1,b1);line(...P0,...P1,w,r[3]?k%3?'#c02018':'#ff6a4a':k%3?'#7f86b4':'#e8ebff')}}}g.globalAlpha=1}     // 二刀(nit)は左手の刃も
