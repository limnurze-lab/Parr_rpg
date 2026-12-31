// 重装の騎士: 3Dの騎士から描き出したコマを、敵の位置に立てた板へ貼る。判定やタイミングは変えない
const KT=new THREE.Texture(),KI=new Image();KI.onload=()=>{KT.image=KI;KT.needsUpdate=true};KI.src=FOE.src;KT.minFilter=THREE.LinearMipmapLinearFilter;KT.magFilter=THREE.LinearFilter;
const KM=new THREE.Mesh(new THREE.PlaneGeometry(3.4,3.4),new THREE.MeshBasicMaterial({map:KT,transparent:true,alphaTest:.5,side:2,fog:false}));KM.visible=false;KM.frustumCulled=false;KM.renderOrder=2;KM.lookAt(new THREE.Vector3(1.05,1.05,6.9));S.add(KM);
const KS=new THREE.Mesh(new THREE.CircleGeometry(1,24),new THREE.MeshBasicMaterial({color:'#05030f',transparent:true,opacity:.55,depthWrite:false}));KS.rotation.x=-Math.PI/2;KS.scale.set(1.15,.62,1);KS.visible=false;S.add(KS);
let kst='',kt=0,kf=0,kflip=1,krec=9,ksx=0;
// いまの場面に合うコマ → [動き, 番号]
function kpose(lf,fake,act){const A=(n,i)=>[n,clamp(Math.floor(i),0,FOE.a[n].length-1)],set=s=>{if(kst!==s){kst=s;kt=0}};
if(dead||scene==='win'||fin&&fin.s===2){set('death');return A('death',kt/.13)}
if(knee||fin){set('kneel');return A('kneel',kt/.09)}
if(t<stun){set('hit');return A('hit',kt/.09)}
if(op){const u=(t-op.t0)/op.D,l=op.t0+op.D-t;if(u<.4){set('hit');return A('hit',u/.4*5)}if(u<.62){set('idle');return A('idle',0)}set('raise');return l>.13?A('raise_',0):A('cut',(.13-l)/.13*3)}
if(lf<9&&lf<chain.dur){krec=0;const g=chain.dur-lf;if(act){set('red');return lf>.15?A('redup',fake?1:g/.12):A('redcut',(.15-lf)/.15*4+.5)}set('up');return lf>.13?A('up',fake?2:g/Math.min(.5,(chain.dur-.13)*.7)*5):A('cut',(.13-lf)/.13*2.6)}
if(krec<.36){set('rec');return A('rec',krec/.12)}set('idle');return A('idle',TT*1.1%6)}
function knight(dt,SP,lf,fake,act,ws){const on=!!SP&&(scene==='fight'||scene==='over'||scene==='rest'&&dead);eb.visible=ea.visible=!SP;E.visible=!SP;KM.visible=KS.visible=on;if(!on)return;kt+=dt;krec+=dt;
const[n,i]=kpose(lf,fake,act);kf=FOE.a[n][i];kflip=n==='redup'||n==='redcut'?-ws:kst==='red'||n==='rec'?kflip:1;
const c=kf%FOE.cols,r=Math.floor(kf/FOE.cols);KT.repeat.set(kflip/FOE.cols,1/FOE.rows);KT.offset.set((c+(kflip<0?1:0))/FOE.cols,1-(r+1)/FOE.rows);
const mv={cut:.95,redcut:.95,rec:.6}[n]||0,want=n==='kneel'?.62:n==='death'?.35:mv*(.5-FOE.p[kf][0])*3.4*1.5*kflip+(mv?.12:0);ksx+=(want-ksx)*Math.min(1,dt*(mv?60:14));
const k=1.5*(T().s/1.18)*(T().spr>1?1.06:1);KM.scale.setScalar(k);KM.position.set(E.position.x*1.1+ksx,1.2*k,E.position.z);KS.position.set(E.position.x*1.1+ksx*(mv?.45:1),.02,E.position.z);
KM.material.color.set(cur==='strike'&&t<stun&&Math.floor(TT*20)%2?'#ffb0a0':T().spr>1?'#ffe2a0':'#fff')}
// 目の光と、赤い攻撃・斬り返しの前の刃の光
function foeGlow(){if(!KM.visible)return;const p=FOE.p[kf],k=KM.scale.x*3.4,q=(u,v)=>{v3.set((kflip<0?1-u:u)*3.4-1.7,1.7-v*3.4,.02).applyMatrix4(KM.matrixWorld).project(C);return[(v3.x+1)/2*rw,(1-v3.y)/2*rh]};
const red=kst==='red'&&chain.hit-t<chain.dur-.12,sg=op&&op.t0+op.D-t<.22;if(kst!=='death'&&kst!=='kneel'){const[x,y]=q(p[0],p[1]),c=red?'#ff3020':'#ffb060';px(x-3,y,2,1,c);px(x+1,y,2,1,c);if(red)px(x-4,y-1,8,1,'#ff302066')}
if(red||sg){const a=q(p[2],p[3]),b=q(p[4],p[5]),f=.75+.25*Math.sin(TT*30);g.globalAlpha=.45*f;line(...a,...b,11,red?'#ff2010':'#fff');g.globalAlpha=.95;line(...a,...b,4,red?'#ff6a4a':'#fff');g.globalAlpha=1}}
