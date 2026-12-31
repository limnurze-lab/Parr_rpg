// 背景: 描き直した1枚絵を、床の1点(0,0,-2.2)に合わせて敷く。前の床・柱・輪は隠す
S.children.forEach(o=>{if(o.isMesh||o===grid)o.visible=false});S.background=null;R.setClearColor(0,0);
const BT=new THREE.Texture(),BI=new Image();BI.onload=()=>{BT.image=BI;BT.needsUpdate=true;qm.uniforms.bs.value.set(BI.width,BI.height)};BI.src=BGI;BT.minFilter=BT.magFilter=THREE.NearestFilter;BT.generateMipmaps=false;
function drawBg(){const a=pr3(0,0,-2.2),b=pr3(0,1,-2.2),k=(b[1]-a[1])*rh/64.7;let K=Math.max(k,rh/BI.height*1.005);if(Math.abs(K-1)<.03)K=1;qm.uniforms.bg.value=BT;const h=BI.height*K;qm.uniforms.bp.value.set(Math.round(a[0]*rw-BI.width*K*.5),Math.round(Math.max(rh-h,Math.min(0,a[1]*rh-h*BF))),K)}
const BF=.335;     // 絵の下から何割の所に敵が立つか
// 重装の騎士: 3Dの騎士から描き出したコマを、敵の位置に立てた板へ貼る。判定やタイミングは変えない
const KT=new THREE.Texture(),KI=new Image();KI.onload=()=>{KT.image=KI;KT.needsUpdate=true};KI.src=FOE.src;KT.minFilter=KT.magFilter=THREE.NearestFilter;KT.generateMipmaps=false;
const KC=336,KG=.843,KR={on:false,x:0,y:0,w:0,h:0,p:[0,0,0]};     // 1マスのドット数、足元の高さ、画面上の置き場所
const KS=new THREE.Mesh(new THREE.CircleGeometry(1,24),new THREE.MeshBasicMaterial({color:'#05030f',transparent:true,opacity:.6,depthWrite:false,fog:false}));KS.rotation.x=-Math.PI/2;KS.scale.set(1.15,.62,1);KS.visible=false;S.add(KS);
let kst='',kt=0,kf=0,kflip=1,krec=9,ksx=0;
// いまの場面に合うコマ → [動き, 番号]
function kpose(lf,fake,act){const A=(n,i)=>[n,clamp(Math.floor(i),0,FOE.a[n].length-1)],set=s=>{if(kst!==s){kst=s;kt=0}};
if(dead||scene==='win'||fin&&fin.s===2){set('death');return A('death',kt/.13)}
if(knee||fin){set('kneel');return A('kneel',kt/.09)}
if(t<stun){set('hit');return A('hit',kt/.09)}
if(op){const u=(t-op.t0)/op.D,l=op.t0+op.D-t;if(u<.4){set('hit');return A('hit',u/.4*5)}if(u<.62){set('idle');return A('idle',0)}set('raise');return l>.13?A('raise_',0):A('cut',(.13-l)/.13*3)}
if(lf<9&&lf<chain.dur){krec=0;const g=chain.dur-lf;if(act){set('red');return lf>.15?A('redup',fake?1:g/.12):A('redcut',(.15-lf)/.15*4+.5)}set('up');return lf>.13?A('up',fake?2:g/Math.min(.5,(chain.dur-.13)*.7)*5):A('cut',(.13-lf)/.13*2.6)}
if(krec<.36){set('rec');return A('rec',krec/.12)}set('idle');return A('idle',TT*1.1%6)}
function knight(dt,SP,lf,fake,act,ws){const on=!!SP&&(scene==='fight'||scene==='over'||scene==='rest'&&dead);eb.visible=ea.visible=!SP;E.visible=!SP;KR.on=KS.visible=on;if(!on)return;kt+=dt;krec+=dt;
const[n,i]=kpose(lf,fake,act);kf=FOE.a[n][i];kflip=n==='redup'||n==='redcut'?-ws:kst==='red'||n==='rec'?kflip:1;
const mv={cut:.95,redcut:.95,rec:.6}[n]||0,want=n==='kneel'?.62:n==='death'?.35:mv*(.5-FOE.p[kf][0])*3.4*1.5*kflip+(mv?.12:0);ksx+=(want-ksx)*Math.min(1,dt*(mv?60:14));
KR.k=T().s/1.18*(T().spr>1?1.06:1);KR.p=[E.position.x*1.1+ksx,0,E.position.z];KS.position.set(E.position.x*1.1+ksx*(mv?.45:1),.02,E.position.z)}
// 主人公と同じ、ぼかさないドットで置く。大きさは段階で変え、ドットの並びを崩さない
function drawFoe(){if(!KR.on)return;const[x,y,z]=KR.p,a=pr3(x,0,z),b=pr3(x,1,z);let K=(b[1]-a[1])*rh/64.7*1.0*KR.k;K=Math.abs(K-1)<.09?1:Math.round(K*8)/8;const w=Math.round(KC*K);KR.w=w;KR.x=Math.round(a[0]*rw-w/2);KR.y=Math.round((1-a[1])*rh-w*KG);
const U=hm.uniforms,c=kf%FOE.cols,r=Math.floor(kf/FOE.cols),gd=T().spr>1;U.t.value=KT;U.r.value.set((c+(kflip<0?1:0))/FOE.cols,1-(r+1)/FOE.rows,kflip/FOE.cols,1/FOE.rows);
if(cur==='strike'&&t<stun&&el<.25&&Math.floor(TT*24)%2)U.k.value.set(1,.92,.85,.7);else if(fin&&fin.s<2)U.k.value.set(.03,.02,.08,.5);else if(gd)U.k.value.set(.85,.55,.16,.26);else U.k.value.set(.2,.15,.42,.10);     // うっすら場の色を混ぜる
hq.scale.set(w/rw,w/rh,1);hq.position.set((KR.x+w/2)/rw,1-(KR.y+w/2)/rh,0);R.render(hs,cam)}
// 目の光と、赤い攻撃・斬り返しの前の刃の光
function foeGlow(){if(!KR.on)return;const p=FOE.p[kf],q=(u,v)=>[KR.x+(kflip<0?1-u:u)*KR.w,KR.y+v*KR.w];
const red=kst==='red'&&chain.hit-t<chain.dur-.12,sg=op&&op.t0+op.D-t<.22;if(kst!=='death'&&kst!=='kneel'){const[x,y]=q(p[0],p[1]),c=red?'#ff3020':'#ffb060';px(x-3,y,2,1,c);px(x+1,y,2,1,c);if(red)px(x-4,y-1,8,1,'#ff302066')}
if(red||sg){const a=q(p[2],p[3]),b=q(p[4],p[5]),f=.75+.25*Math.sin(TT*30);g.globalAlpha=.45*f;line(...a,...b,11,red?'#ff2010':'#fff');g.globalAlpha=.95;line(...a,...b,4,red?'#ff6a4a':'#fff');g.globalAlpha=1}}
