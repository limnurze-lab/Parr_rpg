// 4週目の主(大きい。しゃがんだまま床を叩き、その動きに合わせて背後から巨大な黒い拳が落ちてくる)。絵は shu_clip.py。判定は他の敵と同じで、ここは見せ方だけ
// pat の4番目: F=奥へ消えて歩いて来て、しゃがむなり叩く  G=同じように来て、一拍待つ
TY.shu={name:'棘冠の人形',spr:'shu',c:'#1b1c29',s:1,n:[1,4],d:[1.2],f:[.5],dm:24,ma:[.6,1.9],el:1,bag:1,far:{F:3.2,G:4.1},
pat:[[['w',1.3]],[['w',1.2],['w',.5]],[['w',1.3],['w',.5],['w',.5]],[['w',1.1],['w',.46],['w',1.3]],[['w',1.1,0,'F'],['w',.5]],[['w',1.1,0,'G'],['w',.46],['w',.46]],[['r',1.7]],[['w',1.2],['w',.5],['r',1.9]]],
pat2:[[['w',1],['w',.42],['w',.42],['w',.42]],[['w',1],['w',.42],['w',1.2],['w',.42]],[['w',1.9],['w',.42]],[['w',1,0,'F'],['w',.42],['w',.42]],[['w',1,0,'G'],['w',.42],['r',1.8]],[['r',1.6],['w',1.3],['w',.42]],[['w',.9],['w',.42],['w',.42],['r',1.8]]]};
const SU={H:[2.76,3.04,3.32,3.64],P:[2.5,2.72,3.08,3.36],X:['e2_76','e3_04','e3_32','e3_64']},SB={},SF=[],SKT=new THREE.Texture(),SKI=new Image();SKI.onload=()=>{SKT.image=SKI;SKT.needsUpdate=true};SKI.src=SHUK.src;SKT.minFilter=SKT.magFilter=THREE.NearestFilter;SKT.generateMipmaps=false;
const s01=x=>{x=clamp(x);return x*x*(3-2*x)};
function shuFoe(dt,lf){const B=SB,set=s=>{if(kst!==s){kst=s;kt=0}},Z0=-3.1;
if(B.foe!==foe){Object.assign(B,{foe,ch:null,i:-1,n:0,pv:0,pn:-1,pr:0,x:null,z:Z0,gh:0,w0:0,ex:0,op:null});SF.length=0;Object.assign(KP,{foe,x:0,z:Z0,o:0,w:null});O.foe=foe;O.tr=[];O.y=0;O.mode='idle'}
O.face=false;kflip=1;const ring=live()&&lf<9;
// 何撃目か。続けて叩く時は左右の腕が入れ替わる。赤は両腕
if(B.ch!==chain||B.i!==chain.i){const same=B.ch===chain;if(same&&B.f){B.pv=B.f.hit;B.pn=B.n}if(!same){B.n=0;B.far=chain.pt&&chain.pt[0][3]}else B.n=B.red?0:(B.n+1)%4;if(!same||B.red)B.pn=-1;B.ch=chain;B.i=chain.i;B.red=chain.red;B.t0=t}
let c='idle',u=0,idx=null,z=Z0,gh=0;const H=SU.H[B.n],P=SU.P[B.n];
// 拳: 判定の瞬間ごとに1つ(赤は2つ)。結果が出たら、弾かれた/すり抜けた/当たった で行き先を変える
if(ring&&(!B.f||B.f.hit!==chain.hit||B.f.ch!==chain)){if(!B.f||B.f.done||B.f.ch!==chain||B.f.i!==chain.i){B.f={ch:chain,i:chain.i,hit:chain.hit,red:chain.red,n:B.n,s:B.n%2?-1:1,a:stat.just+stat.good,d:stat.dodge,h:stat.hurt};SF.push(B.f)}else B.f.hit=chain.hit}
for(const f of SF)if(!f.done){const par=stat.just+stat.good>f.a,dg=stat.dodge>f.d,hu=stat.hurt>f.h;if(par||dg||hu){f.done=par?'par':dg?'dg':'hu';f.t1=t}else if(f!==B.f||!live()&&t>f.hit+.3||dead||knee||fin){f.done='off';f.t1=t}}
for(let i=SF.length;i--;)if(SF[i].done&&t-SF[i].t1>.6)SF.splice(i,1);
if(dead||scene==='win'||fin&&fin.s===2&&ehp<=0){set('death');c='kneel';u=.5;gh=kt>1.1?2:kt>.7?1:0;O.y=-kt*.35;if(kt<.1)puff(6,1.6)}
else if(knee||fin){set('kneel');c='kneel';u=kt;z=Z0+.5*s01(kt/.4);if(kt<dt*1.5)shake=Math.max(shake,.25),puff(18,1.8);B.hb=t+.1}
else if(t<stun){set('hit');c='hit';u=Math.min(kt*1.2,.5);if(kt<dt*1.5)puff(6,1)}
else if(op){const l=op.t0+op.D-t,a=t-op.t0;if(l<.62&&l>-.3){set('raise');c='b';u=l>.26?2.06+(.62-l)/.36*.44:2.5+(.26-Math.max(0,l))}else{set('hit');c='hit';u=op.sh?.12+rn%2*.06:op.dg?.3+a:a}}
else if(ring){const far=B.i===0&&B.far&&T().far[B.far],L=chain.hit-B.t0;
if(far&&lf>1.1){const all=Math.min(far+1.1,L),e=all-lf,wk=1.75,hold=B.far==='G'?.95:0,w0=lf-1.1-hold;     // w0=しゃがみ終わるまでの残り
if(w0<=0){set('up');c='b';u=2.06+s01(-w0/.35+.0)*.44}
else if(w0<.55){set('walk');c='down';u=1.1*(1-w0/.55);if(u>.55&&!B.pd){B.pd=1;puff(16,1.6);shake=Math.max(shake,.14)}}
else if(w0<.55+wk){set('walk');const q=w0-.55,ph=(wk-q)/.1033,k=Math.floor(ph);let m=0;for(let j=k+1;j<Math.floor(wk/.1033)+1;j++)m+=FOE.st[(j%10+10)%10];c='walk';u=(ph%10)*.1033;z=Z0-m;gh=wk-q<.16?2:wk-q<.32?1:0;if(B.sf!==Math.floor(k/5)){B.sf=Math.floor(k/5);puff(3,.6)}B.pd=0}
else{set('idle');const q=w0-.55-wk;c='idle';u=t%2.4;gh=q<.2?3:q<.34?2:q<.48?1:0;if(B.ex>t)ext()}}
else{const g0=B.pn<0?Math.min(L,chain.dur+.2):chain.hit-B.pv;
if(chain.red){const e=g0-lf,pre=B.pn>=0||B.pw?.3:0;if(lf>g0){idle()}else if(e<pre){ext2(e/pre)}else{set('red');const up=Math.min(.6,(g0-pre)*.45),x=e-pre;c='r';u=lf<.36?1.92-lf:x<up?.9+x/up*.66:1.56}}
else if(B.pn<0){if(lf>g0)idle();else{set('up');const e=g0-lf,up=Math.min(.42,g0*.45);c='b';u=lf<.26?H-lf:e<up?2.06+e/up*.44:2.5+.03*Math.sin((e-up)*9)}if(far&&lf<=1.1){set('up');c='b';u=lf<.26?H-lf:B.far==='G'?2.5:Math.min(2.5,2.06+(1.1-lf)/.4*.44)}}
else{set('up');const s=Math.min(H-P,g0*.5),up=Math.min(g0-s,.36),e=g0-lf;c='b';u=lf<=0?H+Math.min(.04,-lf):lf<s?H-lf*(H-P)/s:e<up?SU.H[B.pn]+s01(e/up)*(P-SU.H[B.pn]):P}}}
else idle();
function ext2(q){set('rec');c=B.pr?'re':SU.X[B.xn||0];u=clamp(q)*.46}
function ext(){ext2(1-(B.ex-t)/.46)}
function idle(){if(B.ex>t)ext();else{set('idle');c='idle';u=TT%2.4}}
// 叩いた瞬間: 床が揺れる
if(B.f&&!B.f.hitd&&t>=B.f.hit-.01&&!B.f.off){B.f.hitd=1;B.xn=B.f.n;B.pr=B.f.red;B.pw=1;B.ex=t+.46;shake=Math.max(shake,B.f.red?.3:.12);puff(B.f.red?20:9,B.f.red?1.9:1.2)}
if(!dead&&scene!=='win')O.y=0;const S_=FOE.sq[c];let i=0;while(i<S_.length-1&&S_[i+1][0]<=u+1e-3)i++;kf=S_[i][1];B.c=c;B.u=u;B.gh=gh;
if(kst==='walk')KP.z=z;else KP.z+=(z-KP.z)*(z<KP.z-2?1:Math.min(1,dt*14));KP.x=0;KP.o=(KP.z+1.4)*.17-.08}
// 拳の置き場所。[x,y,z,間引き,赤み]  浮かぶ→少し引く→落ちてくる。弾くと主の体へ跳ね返る
const SG=[.12,2.2,-1.25];
const smx=z=>{const a=pr3(0,2,z)[0];return(.5-a)/(pr3(1,2,z)[0]-a)};     // 画面の真ん中に見える横位置
function shuPos(f,s,T_){const red=f.red,A=[smx(-5.4)+s*(red?1.12:1.05),red?4:3.75,-5.4],G=[SG[0]+s*(red?.55:.16),SG[1],SG[2]],mix=(a,b,q)=>a.map((v,i)=>v+(b[i]-v)*q);
if(f.done&&T_>=f.t1){const a=T_-f.t1,at=f.p||G;if(f.done==='par'){if(a>.42)return null;const q=1-(1-a/.42)**2,r=mix(at,[KP.x+KP.o+s*.25,1.9,KP.z-.1],q);r[1]+=Math.sin(Math.PI*q)*.9;return[...r,a>.34?2:0,0]}if(f.done==='dg'){if(a>.26)return null;return[at[0]-s*a*1.5,at[1]-a*5.5,at[2]+a*2.2,a>.14?2:0,0]}if(a>.3)return null;return[...at,a>.2?3:a>.1?2:0,0]}
const l=f.hit-T_,fl=red?.3:.24;if(l<-.25)return null;if(l<=0)return[...G,0,0];if(l<fl){const q=(1-l/fl)**1.9,r=mix([A[0],A[1]+.35,A[2]-.7],G,q);return[...r,0,red?.55:0]}
const ap=red?1.25:.62;if(l>ap)return null;const q=clamp((l-fl)/(ap-fl)),pull=s01(1-q);return[A[0],A[1]+.35*pull+Math.sin(T_*5+s)*.05,A[2]-.7*pull,q>.86?3:q>.7?2:q>.55?1:0,red?.35+.25*Math.sin(T_*22):0]}
function shuFists(front){if(!KR.on||FOE!==ORDER.shu)return;const U=hm.uniforms,K0=SHUK;for(const f of SF)for(const s of f.red?[1,-1]:[f.s]){const P0=shuPos(f,s,t);if(!P0)continue;if(!f.done&&f.hit-t<.02)f.p=null;const L=[[P0,P0[3]]];if(!f.done&&f.hit-t<(f.red?.3:.24)||f.done==='par'){const b=shuPos(f,s,t-.03),d=shuPos(f,s,t-.06);d&&L.unshift([d,3]);b&&L.splice(-1,0,[b,2])}
for(const[p,gh]of L){if(p[2]>KP.z-.05!==front)continue;const a=pr3(p[0],p[1],p[2]),b=pr3(p[0],p[1]+1,p[2]),px_=(b[1]-a[1])*rh/ZZ*1.72;let i=0;while(i<K0.px.length-1&&Math.abs(K0.px[i+1]-px_)<Math.abs(K0.px[i]-px_))i++;const n=K0.n,c=i%K0.cols,r=Math.floor(i/K0.cols),o=K0.of[i],A=K0.cw*K0.cols,B=K0.ch*K0.rows,X=c*K0.cw,Y=r*K0.ch,m=s<0;
U.t.value=SKT;U.r.value.set((X-o[0]+(m?n:0))/A,1-(Y-o[1]+n)/B,(m?-n:n)/A,n/B);U.cl.value.set(X/A,1-(Y+K0.ch)/B,(X+K0.cw)/A,1-Y/B);U.gh.value=gh;if(p[4]>0)U.k.value.set(.85,.05,.06,p[4]);else U.k.value.set(.2,.15,.42,.06);U.ol.value.set(1/n,p[4]>0?.9:.5);p[4]>0?U.oc.value.set(1,.17,.13):U.oc.value.set(.62,.68,.82);
hq.scale.set(n/cw,n/chh,1);hq.position.set((Math.round(a[0]*cw-n/2)+n/2)/cw,(Math.round(a[1]*chh-n/2)+n/2)/chh,0);R.render(hs,cam)}}U.gh.value=0;U.cl.value.set(-9,-9,9,9)}
