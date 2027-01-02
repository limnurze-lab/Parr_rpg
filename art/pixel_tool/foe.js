// 背景: 描き直した1枚絵を、床の1点(0,0,-2.2)に合わせて敷く。前の床・柱・輪は隠す
S.children.forEach(o=>{if(o.isMesh||o===grid)o.visible=false});S.background=null;R.setClearColor(0,0);
let BT,BI,bv=1;const BGS=BGI.map(s=>{const x=new THREE.Texture(),m=new Image();m.onload=()=>{x.image=m;x.needsUpdate=true};m.src=s;x.minFilter=x.magFilter=THREE.NearestFilter;x.generateMipmaps=false;return[x,m]}),setBg=n=>{bv=n;[BT,BI]=BGS[n];$('bv').textContent='場所 '+['聖堂','広間'][n]};setBg(1);     // 0=聖堂 1=館の広間
$('bv').onclick=()=>setBg(1-bv);
// 敵と背景は粗いドットの層(rtC)、主人公・火花・刃の光は細かい層(rt2)。最後に重ねる
let rtC,cw=0,chh=0,ZZ=1.5;const BACK=new Set([E]);
function fitC(){const pr=R.getPixelRatio();ZZ=Math.max(1,Math.round(dot*1.5*pr))/(dot*pr);const w=Math.ceil(rw/ZZ),h=Math.ceil(rh/ZZ);if(w===cw&&h===chh)return;cw=w;chh=h;rtC&&rtC.dispose();rtC=new THREE.WebGLRenderTarget(w,h,{minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter})}
function only(back){const v=[];S.children.forEach(o=>{if(!o.isLight&&o.visible&&BACK.has(o)!==back){o.visible=false;v.push(o)}});return()=>v.forEach(o=>o.visible=true)}
function drawBg(){if(!BI.width)return;qm.uniforms.bs.value.set(BI.width,BI.height);const a=pr3(0,0,-2.2),b=pr3(0,1,-2.2),H=rh/ZZ,k=(b[1]-a[1])*rh/64.7*1.5/ZZ;let K=Math.max(k,H/BI.height*1.005);if(Math.abs(K-1)<.03)K=1;qm.uniforms.bg.value=BT;const h=BI.height*K;qm.uniforms.bp.value.set(Math.round(a[0]*rw/ZZ-BI.width*K*.5),Math.round(Math.max(H-h,Math.min(0,a[1]*H-h*BF))),K)}
const BF=.335;     // 絵の下から何割の所に敵が立つか
// 重装の騎士: 3Dの騎士から描き出したコマを、敵の位置に立てた板へ貼る。判定やタイミングは変えない
for(const k in ORDER){const f=ORDER[k],t=f.tx=new THREE.Texture(),m=new Image();m.onload=()=>{t.image=m;t.needsUpdate=true};m.src=f.src;t.minFilter=t.magFilter=THREE.NearestFilter;t.generateMipmaps=false}
let FOE=ORDER.omo;     // いま戦っている敵の絵(騎士団: omo重装 ren連撃 gen幻惑 kisi精鋭)
const KC=()=>FOE.n||224,KG=()=>FOE.kg||.5+.343*224/KC(),KR={on:false,x:0,y:0,w:0,h:0,p:[0,0,0]};     // 1マスのドット数(粗いドットで)、足元の高さ、画面上の置き場所
const KS=new THREE.Mesh(new THREE.CircleGeometry(1,24),new THREE.MeshBasicMaterial({color:'#05030f',transparent:true,opacity:.6,depthWrite:false,fog:false}));KS.rotation.x=-Math.PI/2;KS.scale.set(1,.5,1);KS.visible=false;S.add(KS);BACK.add(KS);
let kst='',kt=0,kf=0,kflip=1,krec=9;
// 置き場所。絵のコマが変わる瞬間だけ動かし、足が着いている間は動かさない
const KP={x:0,z:-2.9,o:0,f:-1,foe:null,w:null,i:0,c:0,d:1,rest:0},DU=[];
const puff=(n,s=1,dx=0)=>{for(let i=0;i<n;i++)DU.push({x:KP.x+KP.o+dx+(Math.random()-.5)*.7,z:KP.z+.1,v:(Math.random()-.5)*1.4*s,h:Math.random()*.5*s,t:0,s})};
//CLIPFOE
//SHU
// いまの場面に合うコマ → [動き, 番号]
function kpose(lf,fake,act){const A=(n,i)=>[n,clamp(Math.floor(i),0,FOE.a[n].length-1)],set=s=>{if(kst!==s){kst=s;kt=0}};
if(dead||scene==='win'||fin&&fin.s===2){set('death');return A('death',kt/.13)}
if(knee||fin){set('kneel');return A('kneel',kt/.09)}
if(t<stun){set('hit');return A('hit',kt/.09)}
if(op){const u=(t-op.t0)/op.D,l=op.t0+op.D-t;if(op.sh){set('hit');return A('hit',t-rt<.07?1+rn%2:3)}if(W==='ken'&&ch!==null&&rn&&u<.62){set('hit');return A('hit',t-rt<.07?1+rn%2:3)}if(u<.4){set('hit');return A('hit',u/.4*5)}if(u<.62){set('idle');return A('idle',0)}set('raise');return l>.13?A('raise_',0):A('cut',(.13-l)/.13*3)}
if(lf<9&&lf<chain.dur){krec=0;const g=chain.dur-lf;if(act){set('red');return lf>.15?A('redup',fake?1:g/.12):A('redcut',(.15-lf)/.15*4+.5)}set('up');return lf>.13?A('up',fake?2:g/Math.min(.5,(chain.dur-.13)*.7)*5):A('cut',(.13-lf)/.13*2.6)}
if(krec<.36){set('rec');return A('rec',krec/.12)}set('idle');const r=lf<9?lf-chain.dur:9;     // にらみ合い: 間合いを足で取り直す
if(!KP.w){KP.rest-=KP.dt;if(r>.45){if(KP.z<-2.5)KP.w='fwd';else if(KP.z>-1.75)KP.w='back';else if(KP.rest<=0&&r>1.1){KP.w='side';KP.d=KP.x>.1?-1:1}}if(KP.w){KP.i=KP.w==='side'?3:0;KP.c=0}}
if(KP.w){KP.c+=KP.dt;const L=FOE.a[KP.w].length;if(KP.c>=1/9){KP.c%=1/9;KP.i++;const sd=KP.w==='side',go=r>.3&&(KP.w==='fwd'?KP.z<-2.5:KP.w==='back'&&KP.z>-1.75);if(sd?KP.i>=L+3||r<.12&&KP.i===8:KP.i%(L/2)===0&&!go){KP.w=null;KP.rest=.5+Math.random()*.8}}if(KP.w)return[KP.w,KP.w==='side'&&KP.d<0?(2*L+6-KP.i)%L:KP.i%L]}     // 逆向きの横歩きは、コマを逆にたどる
return A('idle',TT*1.1%6)}
function knight(dt,SP,lf,fake,act,ws){const on=!!SP&&(scene==='fight'||scene==='over'||scene==='rest'&&dead);if(SP&&FOE!==ORDER[SP]){FOE.tx.dispose();FOE=ORDER[SP]}eb.visible=ea.visible=!SP;E.visible=!SP;KR.on=KS.visible=on;if(!on)return;kt+=dt;krec+=dt;
if(FOE.st){KP.dt=dt;shuFoe(dt,lf)}else if(FOE.sq){KP.dt=dt;clipFoe(dt,lf)}else{if(KP.foe!==foe){KP.foe=foe;KP.x=0;KP.z=-2.9;KP.o=0;KP.w=null;KP.rest=.6}KP.dt=dt;const[n,i]=kpose(lf,fake,act),nf=FOE.a[n][i],M=FOE.m[n];if(!M)KP.w=null;kf=nf;kflip=n==='redup'||n==='redcut'?-ws:n==='side'?1:(SP==='ren'||SP==='mou')&&(n==='up'||n==='cut'&&!op)?(chain.i%2?-1:1):kst==='red'||n==='rec'?kflip:1;
const key=n+i;if(KP.f!==key){KP.f=key;const cut=n==='cut'||n==='redcut';
if(M){const bk=n==='side'&&KP.d<0,q=M[bk?(i+1)%M.length:i],p=M[(i+M.length-1)%M.length],s=bk?-1:1;KP.x+=q[0]*s;KP.z+=q[1]*s;if(q[2]!==p[2])puff(3,.5,q[2]?.2:-.2)}
if(cut||n==='up'||n==='redup'||n==='kneel'||n==='raise_')KP.x+=(.02-KP.x)*.6;     // 構える時に中央へ踏み直す(武器を画面に収める)
const w=n==='kneel'?.62:n==='death'?.35:cut||n==='rec'?.5*(.5-FOE.p[FOE.a[cut?n:'cut'].at(-2)][0])*5.1*KC()/224*kflip+.1:0;KP.o+=(w-KP.o)*(cut?.6:.5);if(Math.abs(w-KP.o)<.04)KP.o=w;
if(cut){const s=clamp(-1.5-KP.z,0,.3);KP.z+=s;if(i===(n==='cut'?1:3))puff(9,1.2)}else if(n==='hit'&&i<3){KP.z=Math.max(Math.min(-2.9,KP.z),KP.z-.17);puff(4,.8)}else if(n==='kneel'&&i===2||n==='death'&&i===5)puff(12,1.3)}
}KR.k=SP==='ochi'?1.06:SP==='kisi'?1.125:SP==='kubi'?.8:SP==='cho'?1.06:1;KR.p=[KP.x+KP.o,FOE.sq?O.y:0,KP.z];KS.position.set(KP.x+KP.o,.02,KP.z);
for(let i=DU.length;i--;){const d=DU[i];d.t+=dt;if(d.t>.5)DU.splice(i,1);else{d.x+=d.v*dt*(1-d.t*2);d.h+=dt*.35}}}
// ぼかさない粗いドットで置く。大きさは段階で変え、ドットの並びを崩さない
function drawFoe(){if(!KR.on)return;shuFists(false);const[x,y,z]=KR.p,a=pr3(x,y,z),b=pr3(x,y+1,z);let K=(b[1]-a[1])*rh/64.7*1.0*KR.k;K=Math.abs(K-1)<.09?1:Math.round(K*16)/16;const w=Math.round(KC()*K*1.5/ZZ),x0=Math.round(a[0]*rw/ZZ-w/2),y0=Math.round(a[1]*rh/ZZ-w*(1-KG()));KR.w=w*ZZ;KR.x=x0*ZZ;KR.y=rh-(y0+w)*ZZ;
const U=hm.uniforms,c=kf%FOE.cols,r=Math.floor(kf/FOE.cols);U.t.value=FOE.tx;if(FOE.at)boxUV(U,FOE,kf,kflip<0);else if(FOE.of){const f=FOE.of[kf],n=FOE.n,A=FOE.cw*FOE.cols,B=FOE.ch*FOE.rows,X=c*FOE.cw,Y=r*FOE.ch;U.r.value.set((X-f[0]+(kflip<0?n:0))/A,1-(Y-f[1]+n)/B,kflip*n/A,n/B);U.cl.value.set(X/A,1-(Y+FOE.ch)/B,(X+FOE.cw)/A,1-Y/B)}     // 余白を詰めて並べた絵: 元のマスと同じ場所に来るようにずらし、隣のコマは切る
else U.r.value.set((c+(kflip<0?1:0))/FOE.cols,1-(r+1)/FOE.rows,kflip/FOE.cols,1/FOE.rows);
if((cur==='strike'||cur==='jab'||cur.startsWith('hiji'))&&t<stun&&kt<.25&&Math.floor(TT*24)%2)U.k.value.set(1,.92,.85,.7);else if(fin&&fin.s<2)U.k.value.set(.03,.02,.08,.5);else U.k.value.set(.2,.15,.42,.10);if(am)amK(U.k.value);     // うっすら場の色を混ぜる
U.ol.value.set(1/w,opc);knee?U.oc.value.set(1,.84,.48):U.oc.value.set(.86,.94,1);if(FOE.st)U.gh.value=SB.gh;hq.scale.set(w/cw,w/chh,1);hq.position.set((x0+w/2)/cw,(y0+w/2)/chh,0);R.render(hs,cam);U.cl.value.set(-9,-9,9,9);U.gh.value=0;shuFists(true)}
// 目の光と、赤い攻撃・斬り返しの前の刃の光
function foeGlow(){if(!KR.on)return;for(const d of DU){const[x,y]=pr3(d.x,d.h,d.z),v=1-d.t*2,w=Math.ceil((2+4*d.t*2)*d.s);g.globalAlpha=v>.6?.75:v>.3?.5:.25;px(x*rw-w/2,(1-y)*rh-w/2,w,w,'#8f95b4')}g.globalAlpha=1;const p=FOE.p[kf],q=(u,v)=>[KR.x+(kflip<0?1-u:u)*KR.w,KR.y+v*KR.w];
const rg=foe.ph>0&&T().pat2,red=kst==='red'&&chain.hit-t<chain.dur-.12,sg=op&&!op.sh&&op.t0+op.D-t<.22;if(FOE.sq)clipTrail(q);if(kst!=='death'&&kst!=='kneel'&&(!FOE.sq||O.face)&&FOE!==ORDER.cho&&!FOE.st&&!(am&&amA()&&amT()<.65)){const[x,y]=q(p[0],p[1]),c=red?'#ff3020':rg?'#fff6dc':'#ffb060';if(rg&&!red){g.globalAlpha=.3+.15*Math.sin(TT*9);px(x-6,y-1,13,3,'#e8dcb8');g.globalAlpha=1}px(x-3,y,2,1,c);px(x+1,y,2,1,c);if(red)px(x-4,y-1,8,1,'#ff302066')}
if(FOE===ORDER.tai&&kst!=='death'){const[x,y]=q(p[4],p[5]),n=14,C=['#1c5a54','#3fa88e','#a6f0c8','#f2fff0'];g.globalAlpha=.16;px(x-13,y-18,26,26,'#58d8b0');g.globalAlpha=.1;px(x-22,y-28,44,44,'#58d8b0');g.globalAlpha=.95;     // 松明の火: 赤い攻撃と見間違えない、病んだ青緑
for(let i=0;i<n;i++){const u=i/n,s=Math.sin(TT*13+i*1.9)*.6+Math.sin(TT*21+i)*.4,w=Math.round((1-u)*11*(.8+.2*Math.sin(TT*17+i*3))+1);px(x-w/2+s*u*7,y+3-i*2.1,w,3,C[Math.min(3,Math.floor((1-u)*3.9))]);if(u<.55)px(x-w*.25+s*u*5,y+3-i*1.7,w*.5,2,C[3])}g.globalAlpha=1}
if(!FOE.st&&(red||sg))for(const c of p.length>6?[2,6]:[2]){const a=q(p[c],p[c+1]),b=q(p[c+2],p[c+3]),f=.75+.25*Math.sin(TT*30);g.globalAlpha=.45*f;line(...a,...b,11,red?'#ff2010':'#fff');g.globalAlpha=.95;line(...a,...b,4,red?'#ff6a4a':'#fff');g.globalAlpha=1}}
