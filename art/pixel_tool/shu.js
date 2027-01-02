// 4週目の主(大きい)。普段は静か: しゃがんで胸に手を当て、片手をそっと動かすと、背後の魔法陣から巨大な黒い拳が落ちてくる。自分の腕で薙ぎ払いもする。本気になると、だだをこねて床を叩き続ける
// 絵は shu_clip.py。判定は他の敵と同じで、ここは見せ方だけ
// pat の4番目: F=奥へ消えて歩いて来て、しゃがむなり攻撃  G=同じように来て、一拍待つ  N=腕で薙ぎ払う M=払い返す
{const r=(n,d)=>Array.from({length:n},()=>['w',d]);
TY.shu={name:'棘冠の人形',spr:'shu',c:'#1b1c29',s:1,n:[1,4],d:[1.2],f:[.5],dm:24,ma:[.6,1.9],el:1,bag:1,far:{F:3.3,G:4.2},rg:3.4,
pat:[[['w',1.4]],[['w',1.3],['w',.62]],[['w',1.3],['w',.6],['w',.6]],[['w',1.3,0,'N']],[['w',1.2,0,'N'],['w',.75,0,'M']],[['w',1.2,0,'N'],['w',.75,0,'M'],['w',1.2]],[['w',1.1,0,'F'],['w',.6]],[['w',1.1,0,'G'],['w',.55],['w',.55]],[['r',1.9]],[['w',1.3],['w',.6],['r',2]]],
pat2:[[['w',.9],...r(5,.28)],[['w',.9],...r(7,.26)],[['w',.8],...r(4,.26)],[['w',.8],...r(2,.26),['w',.95],...r(4,.26)],[['w',1,0,'F'],...r(5,.28)],[['w',.9,0,'N'],['w',.55,0,'M'],['w',.9],...r(4,.27)],[['r',1.6]],[['w',.8],...r(3,.26),['r',1.7]],[['r',1.5],['w',1],...r(5,.26)]]}}
const SU={b:{E:1.95,P:[2.42,3.1,3.86,4.6],H:[2.86,3.76,4.21,5.11],x:'e'},t:{E:2.06,P:[2.5,2.74,3.06,3.34,3.66,3.98,4.34,4.66],H:[2.76,3.04,3.32,3.64,3.96,4.28,4.74,4.92],x:'x'}};
// 1撃の中身: c=動き E=始まり P=振りかぶって止める所 H=当たる所 Z=振り抜き終わり s=止めてから当たるまでの秒 x=戻り[動き,から,まで]
const shuHit=(k,i)=>{const S_=SU[k];return S_?{k,i,c:k,E:S_.E,P:S_.P[i],H:S_.H[i],Z:S_.H[i]+.03,s:S_.H[i]-S_.P[i],x:[S_.x+i,0,.46]}:{k,i,...{N:{c:'n',E:0,P:.42,H:.6,Z:.76,s:.2,x:['n',.76,1]},M:{c:'m',E:0,P:.12,H:.47,Z:.9,s:.3,x:['m',.9,1.5]},r:{c:'r',E:0,P:1.42,H:2.16,Z:2.22,s:.6,x:['re',0,.6]},q:{c:'q',E:.9,P:1.56,H:1.92,Z:2.1,s:.36,x:['qe',0,.6]}}[k]}};
const SB={},SF=[],SC={1:{o:0,r:0},'-1':{o:0,r:0}},SKT=new THREE.Texture(),SKI=new Image();SKI.onload=()=>{SKT.image=SKI;SKT.needsUpdate=true};SKI.src=SHUK.src;SKT.minFilter=SKT.magFilter=THREE.NearestFilter;SKT.generateMipmaps=false;
const s01=x=>{x=clamp(x);return x*x*(3-2*x)};
function boxUV(U,F,i,m){const[X,Y]=F.at[i],[w,h]=F.wh[i],o=F.of[i],n=F.n,A=F.W,B=F.H;U.r.value.set((X-o[0]+(m?n:0))/A,1-(Y-o[1]+n)/B,(m?-n:n)/A,n/B);U.cl.value.set(X/A,1-(Y+h)/B,(X+w)/A,1-Y/B)}
function shuFoe(dt,lf){const B=SB,ph=foe.ph>0,set=s=>{if(kst!==s){kst=s;kt=0}},Z0=-3.1;
if(B.foe!==foe){Object.assign(B,{foe,ch:null,i:-1,f:null,cu:null,pv:null,tp:0,gh:0,ex:0,xs:null,ph:0,rg:0,xt:0});SF.length=0;SC[1].o=SC[-1].o=0;Object.assign(KP,{foe,x:0,z:Z0,o:0,w:null});O.foe=foe;O.tr=[];O.y=0;O.mode='idle'}
O.face=false;kflip=1;const ring=live()&&lf<9;
// 何撃目か。続けて叩く時は左右の手が入れ替わる
if(B.ch!==chain||B.i!==chain.i||!B.cu){const same=B.ch===chain,q=chain.pt&&!chain.free?chain.pt[chain.i]:null,k=chain.red?ph?'q':'r':q&&(q[3]==='N'||q[3]==='M')?q[3]:ph?'t':'b';if(same&&B.f){B.pv=B.cu;B.tp=B.f.hit}else if(!same){B.pv=null;B.far=chain.pt&&!chain.free&&T().far[chain.pt[0][3]]?chain.pt[0][3]:null}B.cu=shuHit(k,same&&B.pv&&B.pv.k===k&&SU[k]?(B.pv.i+1)%SU[k].H.length:0);B.ch=chain;B.i=chain.i;B.t0=t}
const D=B.cu,own_=D.k==='N'||D.k==='M';let c='idle',u=0,z=Z0,gh=0;
// 拳: 判定の瞬間ごとに1つ(赤は2つ、薙ぎ払いは無し)。結果が出たら、弾かれた/すり抜けた/当たった で行き先を変える
if(ring&&(!B.f||B.f.hit!==chain.hit||B.f.ch!==chain)){if(!B.f||B.f.done||B.f.ch!==chain||B.f.i!==chain.i){B.f={ch:chain,i:chain.i,hit:chain.hit,red:chain.red,D,own:own_,ap:chain.red?.95:Math.min(.48,(chain.hit-t)*(ph?1:.62)),s:(D.k==='t'?D.i:chain.i)%2?-1:1,j:D.k==='t'?D.i:0,a:stat.just+stat.good,d:stat.dodge,h:stat.hurt};SF.push(B.f)}else B.f.hit=chain.hit}
for(const f of SF)if(!f.done){const par=stat.just+stat.good>f.a,dg=stat.dodge>f.d,hu=stat.hurt>f.h;if(par||dg||hu){f.done=par?'par':dg?'dg':'hu';f.t1=t}else if(f!==B.f||!live()&&t>f.hit+.3||dead||knee||fin){f.done='off';f.t1=t}}
for(let i=SF.length;i--;)if(SF[i].done&&t-SF[i].t1>.6&&SF[i].hitd)SF.splice(i,1);else if(SF[i].done&&t-SF[i].t1>1.5)SF.splice(i,1);
const back=q=>{const x=B.xs;set('rec');c=x[0];u=x[1]+(x[2]-x[1])*clamp(q)},idle=()=>{if(B.ex>t&&B.xs)back(1-(B.ex-t)/.46);else{set('idle');c='idle';u=TT%2.4}};
// 構え(up) → 止める → 当てる。g0=前の一撃からの間、e=そこから経った時間
const swing=(g0,l,D,pv)=>{let e=g0-l;if(l<=0){c=D.c;u=Math.min(D.Z,D.H-l);return}if(pv&&!(SU[D.k]&&pv.k===D.k)){const x=Math.min(.42,g0*.32);if(e<x){B.xs=pv.x;back(e/x);return}e-=x;g0-=x;pv=null}const s=Math.min(D.s,g0*.5),a=pv?pv.H:D.E,up=Math.min(g0-s,pv?.36:Math.max(.3,Math.min(D.P-D.E,g0*.5)));c=D.c;if(l<s)u=D.H-(D.H-D.P)*l/s;else u=e<up?a+s01(e/up)*(D.P-a):D.P+(SU[D.k]&&D.k==='b'?.03*Math.sin((e-up)*5):0)};
if(ph&&!B.ph&&!knee&&!fin){B.ph=1;B.rg=2.5;B.ri=0}
if(dead||scene==='win'||fin&&fin.s===2&&ehp<=0){set('death');c='kneel';u=.5;gh=kt>1.1?2:kt>.7?1:0;O.y=-kt*.35;if(kt<.1)puff(6,1.6)}
else if(knee||fin){set('kneel');c='kneel';u=kt;z=Z0+.5*s01(kt/.4);if(kt<dt*1.5)shake=Math.max(shake,.25),puff(18,1.8)}
else if(t<stun){set('hit');c='hit';u=Math.min(kt*1.2,.5);if(kt<dt*1.5)puff(6,1)}
else if(op){const l=op.t0+op.D-t,a=t-op.t0;if(l<.62&&l>-.3){set('raise');swing(.62,l,shuHit(ph?'t':'b',0),null)}else{set('hit');c='hit';u=op.sh?.12+rn%2*.06:op.dg?.3+a:a}}
else if(B.rg>0&&(!ring||lf>.75)){     // 本気になる瞬間: 突然だだをこねて、床を叩きまくる
B.rg-=dt;set('rec');c='t';u=2.5+(2.5-B.rg);const h=SU.t.H[B.ri];if(h&&u>=h){B.ri++;shake=Math.max(shake,.16);zoom=Math.max(zoom,.35);puff(11,1.5)}if(B.rg<=0){B.ex=t+.46;B.xs=['x7',0,.46]}}
else if(ring){B.rg=0;const far=B.i===0&&B.far&&T().far[B.far],L=chain.hit-B.t0;
if(far&&lf>1.1){const all=Math.min(far+1.1,L),e=all-lf,wk=1.75,hold=B.far==='G'?.95:0,w0=lf-1.1-hold;     // w0=しゃがみ終わるまでの残り
if(w0<=0)idle();
else if(w0<.65){set('walk');c='down';u=1.28*(1-w0/.65);if(u>.7&&!B.pd){B.pd=1;puff(10,1.2)}}
else if(w0<.65+wk){set('walk');const q=w0-.65,p=(wk-q)/.1033,k=Math.floor(p);let m=0;for(let j=k+1;j<Math.floor(wk/.1033)+1;j++)m+=FOE.st[(j%10+10)%10];c='walk';u=(p%10)*.1033;z=Z0-m;gh=wk-q<.16?2:wk-q<.32?1:0;if(B.sf!==Math.floor(k/5)){B.sf=Math.floor(k/5);puff(3,.6)}B.pd=0}
else{const q=w0-.65-wk;idle();gh=q<.34?2:q<.48?1:0}}
else{const g0=B.pv?chain.hit-B.tp:far?1.1:Math.min(L,chain.dur+.2);if(lf>g0)idle();else{set(chain.red?'red':'up');if(own_)z=-2.8;swing(g0,lf,D,B.pv)}}}
else idle();
if(B.xt&&t<B.xt)z=-2.8;
// 当たった瞬間: 床が揺れる。腕の薙ぎ払いは、手の通り道を光らせる
for(const f of SF)if(!f.hitd&&t>=f.hit-.01){f.hitd=1;B.ex=t+.46;B.xs=f.D.x;if(f.own)B.xt=t+.3;shake=Math.max(shake,f.red?.3:f.own?.06:.12);puff(f.red?20:9,f.red?1.9:1.2)}
if(!dead&&scene!=='win')O.y=0;const S_=FOE.sq[c];let i=0;while(i<S_.length-1&&S_[i+1][0]<=u+1e-3)i++;const k0=kf;kf=S_[i][1];if(own_&&(c==='n'||c==='m')&&k0!==kf&&B.c===c&&u>D.P&&u<D.Z)O.tr.push([k0,kf,0,false]);B.c=c;B.u=u;B.gh=gh;
if(kst==='walk')KP.z=z;else KP.z+=(z-KP.z)*(z<KP.z-2?1:Math.min(1,dt*10));KP.x=0;KP.o=(KP.z+1.4)*.17-.08;
// 魔法陣: 先に開ききって、少し置いてから拳が出てくる。続く攻撃の分は、前の拳が落ちる間に開いておく。だだをこねる間は左右とも開きっぱなし
const nx=ring&&chain.pt&&!chain.free&&chain.pt[chain.i+1],ns=nx&&nx[0]==='w'&&!nx[3]&&lf<.3?(chain.i+1)%2?-1:1:0,tan=ph&&ring&&D.k==='t'&&lf<(B.pv?9:.9);for(const s of[1,-1]){const q=SC[s],f=B.f,on=ring&&f&&!f.done&&!f.own&&f.hit-t<f.ap+(f.red?.65:.6)&&(f.red||f.s===s)||tan||ns===s;q.o=clamp(q.o+dt*(on?5:-3.2));if(on)q.r=f&&!f.done&&f.red?1:0}}
// 拳の置き場所。[x,y,z,間引き,赤み,大きさ]  魔法陣から出てくる→少し引く→落ちてくる。弾くと主の体へ跳ね返る
const SG=[.12,2.2,-1.25],smx=z=>{const a=pr3(0,2,z)[0];return(.5-a)/(pr3(1,2,z)[0]-a)};     // smx: 画面の真ん中に見える横位置
const shuA=(s,red)=>[smx(-5.4)+s*(red?1.15:1.12),red?3.75:3.5,-5.4];
function shuPos(f,s,T_){const red=f.red,A=shuA(s,red),G=[SG[0]+s*(red?.55:.16+(f.j%4>1?.22:0)),SG[1]-(f.j%3)*.12,SG[2]],mix=(a,b,q)=>a.map((v,i)=>v+(b[i]-v)*q);
if(f.own)return null;if(f.done&&T_>=f.t1){const a=T_-f.t1,at=G;if(f.done==='par'){if(a>.42)return null;const q=1-(1-a/.42)**2,r=mix(at,[KP.x+KP.o+s*.25,1.9,KP.z-.1],q);r[1]+=Math.sin(Math.PI*q)*.9;return[...r,a>.34?2:0,0,1]}if(f.done==='dg'){if(a>.26)return null;return[at[0]-s*a*1.5,at[1]-a*5.5,at[2]+a*2.2,a>.14?2:0,0,1]}if(a>.3)return null;return[...at,a>.1?2:0,0,1]}
const l=f.hit-T_,fl=red?.3:.24;if(l<-.25)return null;if(l<=0)return[...G,0,0,1];if(l<fl){const q=(1-l/fl)**1.9,r=mix([A[0],A[1]+.2,A[2]-.4],G,q);return[...r,0,red?.55:0,1]}
const ap=Math.max(f.ap,fl+.04);if(l>ap)return null;const q=clamp((l-fl)/(ap-fl)),pull=s01(1-q);return[A[0],A[1]+.2*pull,A[2]-.4*pull,q>.8?2:q>.62?1:0,red?.35+.25*Math.sin(T_*22):0,.3+.7*s01((1-q)*1.5)]}
// 魔法陣の絵: 棘の光輪と同じ、二重の輪と放射の棘と星。粗いドットのまま毎コマ回す
const SMC=document.createElement('canvas'),SMT=new THREE.CanvasTexture(SMC),SMN=96;SMC.width=SMN*2;SMC.height=SMN;SMT.minFilter=SMT.magFilter=THREE.NearestFilter;SMT.generateMipmaps=false;
function shuCircle(s,o,red){const c=SMC.getContext('2d'),N=SMN,x0=s>0?0:N,R_=N/2-3,im=c.createImageData(N,N),C=red?[[255,70,56],[255,176,160]]:[[150,146,196],[236,236,244]],dot=(x,y,b)=>{x=Math.round(x);y=Math.round(y);if(x<0||y<0||x>=N||y>=N)return;const k=(y*N+x)*4;im.data.set([...C[b],255],k)},r=R_*s01(o),a0=TT*.7*s;if(r>2){const ring=(q,b,gap)=>{const n=Math.ceil(q*7);for(let i=0;i<n;i++){const a=i/n*6.2832;if(gap&&Math.floor((a-a0*1.6+20)*gap/6.2832)%2)continue;dot(N/2+Math.cos(a)*q,N/2+Math.sin(a)*q,b)}},ln=(a,p,b,q,w)=>{const x1=Math.cos(a)*p,y1=Math.sin(a)*p,x2=Math.cos(b)*q,y2=Math.sin(b)*q,n=Math.ceil(Math.hypot(x2-x1,y2-y1)*1.3);for(let i=0;i<=n;i++)dot(N/2+x1+(x2-x1)*i/n,N/2+y1+(y2-y1)*i/n,w)};
ring(r*.8,1);ring(r*.74,0);ring(r*.42,1);ring(r*.58,0,24);for(let i=0;i<24;i++){const a=a0+i/24*6.2832;ln(a,r*.8,a,r*(i%2?.88:1),i%2?0:1)}for(let i=0;i<7;i++){const a=-a0*.8+i/7*6.2832;ln(a,r*.74,a+3/7*6.2832,r*.74,0);dot(N/2+Math.cos(a)*r*.74,N/2+Math.sin(a)*r*.74,1)}}c.putImageData(im,x0,0);SMT.needsUpdate=true}
function shuFists(front){if(!KR.on||FOE!==ORDER.shu)return;const U=hm.uniforms,K0=SHUK;
if(!front)for(const s of[1,-1]){const q=SC[s];if(q.o<=.02||KP.z<-5)continue;shuCircle(s,q.o,q.r);const A=shuA(s,q.r),a=pr3(...A),n=SMN;U.t.value=SMT;U.r.value.set(s>0?0:.5,0,.5,1);U.cl.value.set(-9,-9,9,9);U.k.value.set(0,0,0,0);U.gh.value=q.o<.5?1:0;U.ol.value.set(0,0);hq.scale.set(n/cw,n/chh,1);hq.position.set((Math.round(a[0]*cw-n/2)+n/2)/cw,(Math.round(a[1]*chh-n/2)+n/2)/chh,0);R.render(hs,cam)}
for(const f of SF)for(const s of f.red?[1,-1]:[f.s]){const P0=shuPos(f,s,t);if(!P0)continue;const L=[[P0,P0[3]]];if(!f.done&&f.hit-t<(f.red?.3:.24)||f.done==='par'){const b=shuPos(f,s,t-.03),d=shuPos(f,s,t-.06);d&&L.unshift([d,2]);b&&L.splice(-1,0,[b,1])}
for(const[p,gh]of L){if(p[2]>KP.z-.05!==front)continue;const a=pr3(p[0],p[1],p[2]),b=pr3(p[0],p[1]+1,p[2]),px_=(b[1]-a[1])*rh/ZZ*1.72*p[5];let i=0;while(i<K0.px.length-1&&Math.abs(K0.px[i+1]-px_)<Math.abs(K0.px[i]-px_))i++;const n=K0.n;
U.t.value=SKT;boxUV(U,K0,i,s<0);U.gh.value=gh;if(p[4]>0)U.k.value.set(.85,.05,.06,p[4]);else U.k.value.set(.2,.15,.42,.06);U.ol.value.set(1/n,p[4]>0?.9:.5);p[4]>0?U.oc.value.set(1,.17,.13):U.oc.value.set(.62,.68,.82);
hq.scale.set(n/cw,n/chh,1);hq.position.set((Math.round(a[0]*cw-n/2)+n/2)/cw,(Math.round(a[1]*chh-n/2)+n/2)/chh,0);R.render(hs,cam)}}U.gh.value=0;U.cl.value.set(-9,-9,9,9)}
