// 武器ごとの操作の違いを試すページの中身(仕様は docs/spec.md)。場面・敵の体・音は本編から写し、判定と進行はここで持つ
const QS=new URLSearchParams(location.search);
P.visible=false;
let t=0,hp=100,ehp=1,br=0,stop=0,shake=0,zoom=0,msgT=0,lock=0,side=0,scene='menu',combo=0;
let chain=null,left=9,op=null,ch=null,knee=null,fin=null,wait=0,resist=0,breath=0,stun=0,held=false,down=null,soft=null,softT=0,seals=0,own=0,curse=0,echo=null,dead=0,safe=false;
let W=null,pk='',god={},no=0,foe=null,stat=null,armR=.3,twist=0,face=0;
let mh=100,list=null,buf={pow:1,own:1,hurt:1,gap:1};
const D0=[1.2,1,.85,.75],LIM=2,FULL=.6,pink2='#f0d9a4',rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],bagOf=L=>{let b=L.bag;if(!b||!b.length){b=L.bag=L.slice().sort(()=>Math.random()-.5);if(b.length>1&&b[b.length-1]===L.was)b.unshift(b.pop())}return L.was=b.pop()},clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
//JUU
//TATE
// 拳: 殴る時刻(構えてからの秒)。rn=殴った数 rt=最後に当てた時刻 kc=連環の数
const RT=[.24,.46,.68,.73,.88,.93,1.06,1.11];let nk=0,cue=0,rn=0,rt=-9,kc=0,kcT=9,lx=0;
const rank=()=>kc?Math.min(6,String(kc).length-1):0,SQ=[0,1,2,2,3,3,4,4],PT=[.24,.46,.68,.88,1.06],KH=[1,5,5,5,1];     // 8発を5つの姿勢で打つ(後ろの3つは1姿勢で2発)。PT=姿勢が決まる時刻
const pose5=()=>{const c=t-ch;let p=-1;while(p<4&&c>=PT[p+1])p++;return p<4&&(p<0||PT[p+1]-c<.075)?[p+1,0]:[p,c-PT[p]<.05?1:2]};
let kcU=0;
const kup=j=>{if(W!=='ken')return;const a=kc,r=rank(),m=pk==='ren'?3:2;kc=Math.min(9999999,j?Math.max(m,kc*m):kc+1);if(j)kcT=0;if(rank()>r){kcT=0;kcU=.7;beep(880+rank()*160,.18,'triangle',.14)}},kmul=()=>kc>1?1+Math.min(pk==='ren'?1:.5,(pk==='ren'?.05:.025)*Math.log2(kc)):1;
// 内勁: 殴るほど勁が貯まる。ランクが高いほど1発で多く。満タンは反撃2回分
const rate=()=>rank()<2?1:rank()<4?2:3,nkMax=()=>16*rate(),shocks=()=>pk!=='shin'?1:rank()>=4?3:rank()>=2?2:1;
function rushHit(){wob(1.6);rn++;rt=t;kup(0);if(pk==='nai')nk=Math.min(nkMax(),nk+rate());const a=SQ[rn-1],nw=rn<2||SQ[rn-2]!==a,k=KH[a]===5?2:0;if(nw)stop=Math.max(stop,.035);if(!se(k===2?'kick':'punch',nw?1:.75,1+rn*.012)){beep(150+rn*24,.08,'square',.14);if(k===2)beep(80,.14,'sawtooth',.14)}shake=Math.max(shake,k===2?.07:.035);fx.push({k:'hitk',t:0,d:.16,h:KH[a],s:rn,nw});harm(2*buf.pow*kmul(),{cu:rn%3===0?1:0})}
function flee(dir){ch=null;op=null;rn=0;side=dir*(dir>0?.35:.12);go(dir>0?'dodgeR':'dodgeL');say('離脱',.5);se('dodge')||beep(700,.25,'triangle',.2);newChain(rnd(.5,.9))}
const TY={omo:{name:'重装の戦士',spr:'omo',c:'#4a1f4f',s:1.18,n:[1,2],d:[1.4,1.2],f:[.85,1],dm:28,ma:[1,2.2]},ren:{name:'連撃の剣士',spr:'ren',c:'#0f6b6b',s:.92,n:[3,4],d:[.85,.75],f:[.42,.52],dm:14,ma:[.4,.9]},mou:{name:'亡者の兵',spr:'mou',c:'#0f6b6b',s:.92,n:[3,4],d:[.85,.75],f:[.42,.52],dm:14,ma:[.4,.9]},gen:{name:'幻惑の騎士',spr:'gen',c:'#8a1c3c',s:1,n:[1,3],d:[1.3,1.1],f:[.8,.95],dm:20,ma:[.3,2.4],fe:1},nou:{name:'農具の町民',spr:'nou',c:'#5a4630',s:1,n:[1,2],d:[1.4,1.2],f:[.9,1.05],dm:18,ma:[1,2.2]},tai:{name:'松明の町民',spr:'tai',c:'#303a52',s:1,n:[1,3],d:[1.3,1.1],f:[.8,.95],dm:16,ma:[.5,2],fe:1},nit:{name:'二刀の町民',spr:'nit',c:'#50383c',s:.92,n:[2,4],d:[.95,.85],f:[.45,.55],dm:12,ma:[.5,1.1]},sei:{name:'精鋭 三相の騎士',spr:'kisi',c:'#b08a2a',s:1.22,n:[2,4],d:[1.2,.85],f:[.45,.95],dm:24,ma:[.5,1.8],fe:1,el:1}};
const FOES=[['omo',50,30],['ren',90,75],['gen',110,90],['omo',140,110],['mou',170,140],['gen',200,165],['kubi',220,175],['sei',340,280]];
// ---- 判定と進行
const T=()=>TY[foe?foe.k:'omo'],lv=k=>god[k]||0,capS=()=>pk==='shukaku'?8:5;
const GK=()=>Object.keys(GOD).filter(k=>k!=='fudo'||W!=='juu'||pk==='fb');     // 溜めない銃には、溜め中を守る「不動」を出さない
const live=()=>scene==='fight'&&!fin&&!dead;
// 固有ゲージ: 大剣=闘気(パリィ1・粉砕2、満タンの次の溜め攻撃で解放)、刀=花(光で1枚咲き、外すと1枚散る)、大鎌=刻印
const gval=()=>W==='tate'?0:W==='kama'?seals:W==='ken'?(pk==='nai'?Math.min(8,Math.floor(nk/nkMax()*8)):0):own,gmax=()=>W==='kama'?capS():W==='ken'?8:3,full3=()=>W!=='juu'&&W!=='tate'&&gval()>=gmax()&&gmax()>0;
function gain1(n){const a=own;own=clamp(own+n,0,3);if(own===3&&a<3)ready1()}
function ready1(){fx.push({k:'ready',t:0,d:.5});if(se('ready'))return;beep(1040,.12,'triangle',.16);setTimeout(()=>beep(1560,.3,'triangle',.16),90)}
function begin(w,p){for(const k in FI)if(FI[k]!==1)delete FI[k];W=w;pk=p;fx.length=0;god={};no=-1;stat={just:0,good:0,dodge:0,hurt:0,loops:0,ctr:0,hit:0,t0:t,best:0,kills:0};hp=mh=100;buf={pow:1,own:1,hurt:1,gap:1};run=null;list=mode==='kari'?[NUSHI]:mode==='ochi'?[['ochi',460,210]]:mode==='cho'?[['cho',480,210]]:mode==='shu'?[['shu',480,210]]:mode==='kubi'?[['kubi',170,130]]:mode==='dan'?[['dan',240,170]]:mode==='sin'?[['syo',150,120],['tor',150,110],['sin',160,110]]:mode==='machi'?[['nou',55,35],['tai',70,45],['nit',80,60]]:FOES;seals=own=rn=kc=nk=sg=0;mag=Array(mcap()).fill(1);shT=0;loadHero(w);jt();if(mode.startsWith('week')){startWeek((mode[4]||1)-1);return}scene='fight';nextFoe()}
function nextFoe(){no++;held=false;tq=[];jx=null;const[k,h,z]=list[no];foe={k,max:h,pz:z,ph:0,sc:run?run.day:no};ehp=h;br=0;curse=0;combo=0;seals=0;poke=0;dead=0;fin=knee=op=echo=null;ch=null;resist=0;stun=0;side=0;eb.children[0].material.color.set(T().c);ea.children[0].material.color.set(T().c);E.scale.setScalar(T().s);E.position.set(0,0,-2.2);$('en').innerHTML=T().name+(list.length>1?`<i>${no+1} ／ ${list.length}</i>`:'');if(k==='ochi')amIn();else{if(am)amOut();$('ttl').className='';if(NUSHI_T[k])foe.nt=t+AM1;}newChain(nuSay(0)?AM1+(am?AMW:1.4):1.4)}
function newChain(w){op=null;ch=null;resist=0;const e=T(),pt=e.pat&&(e.bag?bagOf:pick)(foe.ph&&e.pat2||e.pat),n=pt?pt.length:Math.round(rnd(...e.n)),sg=e.side?e.side():Math.random()<.5?-1:1;wait=w===undefined?rnd(...e.ma)*(no===0?.7:1):w;if(e.far&&pt[0][3])wait=Math.max(wait,e.far[pt[0][3]]||0);chain={n,i:0,clean:true,just:0,par:0,pt,sg};atk(pt?pt[0][1]:pick(e.d),wait)}
function atk(d,w,free){const e=T(),q=!free&&chain.pt&&chain.pt[chain.i],red=q?q[0]==='r':!free&&Math.random()<.3;if(red&&!q)d=Math.max(d,.85);chain.red=red;chain.dir=q&&q[2]?q[2]*chain.sg:Math.random()<.5?-1:1;chain.dur=d;chain.hit=t+w+d;chain.cued=false;chain.free=!!free;chain.feint=!free&&!!e.fe&&d>.7&&Math.random()<.6;soft=null;$('ring').style.borderColor=red?'#ff2b2b':'#fff'}
function done(){const c=chain;c.i++;if(c.i<c.n)atk(c.pt?c.pt[c.i][1]:pick(T().f),c.pt?.08:.15);else{stat.loops++;if(c.clean)openUp();else newChain(rnd(.5,1.1)+(T().bk||0))}}
// 反撃の隙の合図: 開いた瞬間だけ短いスロー、隙の間は背景を青く沈めて敵を白く縁取る。斬り返しが近づくと色が戻る(文字では教えない)
let slo=0,opc=0;
const opT=()=>{if(knee&&live())return clamp((knee.t0+LIM-t-.05)/.4);if(!op||!live())return 0;return clamp((op.t0+op.D-t-.2)/(Math.min(.62,op.D*.6)-.2))};
function opTick(dt){const q=opT();opc+=(q-opc)*Math.min(1,dt*(q>opc?30:14));if(opc<.01&&!q)opc=0}
function openUp(k=0){if(!k){slo=.25;se('heavy',.5,.72)||beep(70,.35,'sine',.2)}resist=k;op={t0:t,D:D0[Math.min(k,3)]*buf.gap,k};chain.hit=Infinity;ch=null;fl=null;rn=0;rt=-9;cue=0;if(W==='ken')$('ring').style.borderColor='#ffd23f'}
// 花びら→0.3秒→光。間に合わない構えでは光らない
let fl=null;
function charge(){if(ch!==null)return;if(op&&tfull()){ch=t-FULL-.01;release();return}ch=t;go('charge');if(W==='taiken'&&se('tame'))seC=seS;if(W==='katana'&&op){const end=op.t0+op.D,len=Math.min(.25,.15+(pk==='shingan'?.03*chain.just:0)),two=pk==='miokuri',lim=end-.05-len-(two?.36:0),a=t+.34,b=Math.min(t+.75,lim);fl=[];if(b>=a)fl.push([rnd(a,b),len,0]);if(two&&end-.19>t+.3)fl.push([end-.19,.15,1])}}
const inFlash=()=>fl&&fl.find(([a,l])=>t>=a-.035&&t<=a+l+.045);
const near=()=>op&&op.t0+op.D-t<=.2;
function gauge(p){br=Math.min(foe.pz,br+p);if(br>=foe.pz&&ehp>0&&!knee){knee={t0:t};op=null;ch=null;chain.hit=Infinity;thud();return true}return !!knee}
// 体勢崩し: ゲージが溜まり切った瞬間に「ドォン」。同時に崩れ落ちて膝をつく
function thud(){stop=.1;slo=0;bgDip(.12,.6);shake=.34;zoom=1.1;wob(5);$('fl').style.opacity=.35;fx.push({k:'thud',t:0,d:.6});puff(22,1.9);const a=se('kneel'),b=se('fin',.85,.72);a||b||beep(55,.7,'sawtooth',.3)}
function harm(d,o={}){d=Math.round(d);if(d<=0||ehp<=0)return;ehp=Math.max(0,ehp-d);stat.best=Math.max(stat.best,d);num(d,o.c||'#fff',o.fin?2:o.big);if(!knee&&!o.fin)gauge(d/foe.max*foe.pz*1.5);if(o.cu&&lv('shi'))cursed(o.cu);if(ehp<=0)kill()}
function cursed(n){curse+=n;if(curse>=8){curse-=8;burst(40,'#c04dff');beep(180,.4,'sawtooth',.2);fx.push({k:'curse',t:0,d:.5});const d=12+6*lv('shi')+foe.sc*3;harm(d,{c:'#d98aff',big:1})}}
const bolt=()=>{if(!lv('rai')||ehp<=0)return;fx.push({k:'bolt',t:0,d:.28,s:Math.random()*99});beep(2600,.12,'square',.08);beep(90,.35,'sawtooth',.16);harm(4+3*lv('rai')+foe.sc,{c:'#9fe4ff'})};
function kill(){if(dead)return;stat.kills++;dead=t+1.5;fin=knee=op=null;ch=null;chain.hit=Infinity;stop=.3;shake=.22;zoom=1.4;burst(90,pink2);if(!se('kill')){beep(2200,.6);beep(90,.8,'sawtooth',.25)}if(nuSay(1))dead=t+NT;else say('撃破！',1.5)}
function hurt(why,mul=1){wob(5);const e=T();kc=nk=0;shurt();stat.hurt++;combo=0;const d=e.dm*mul*buf.hurt;hp=hp>=30&&d>=hp?1:Math.max(0,hp-d);if(safe)hp=Math.max(hp,1);br=Math.max(0,br-foe.pz*.1);shake=.18;se('hurt')||beep(120,.3,'sawtooth',.2);say(why,.8)}
function struck(why){if(wall())return;hurt(why);go('hit');if(!hp){scene='over';say('敗北',1e9);setTimeout(()=>panel('over'),900);return}chain.clean=false;if(chain.free){newChain(rnd(.5,1)+(T().bk||0))}else done()}
function parry(just){const red=chain.red;combo++;stat[just?'just':'good']++;chain.par++;if(just)chain.just++;stop=just?.16:.07;shake=just?.12:.05;zoom=just?1:.4;punch=just?1:0;flip^=1;if(W==='ken'){kup(just);if(!flip)zoom*=.45}go(flip?'parry':'parryB');if(just&&jv!=='0')jfx();else burst(just?34:14,just?'#ffd23f':'#fff');$('fl').style.opacity=just?.5:.18;say((just?'JUST!':'GOOD')+(combo>1?' ×'+combo:''));bgDip(just?.3:.7,just?.28:.06);if(!se(W==='tate'?just?'tateJ':'tateG':just?'just':'good')){beep(just?1800:900,.18);beep(just?2600:500,.3,'triangle')}
wob(just?4.5:2.6);if(W==='juu')reload(just);if(W==='tate'){guard(just,red);if(ehp<=0)return}if(W==='taiken')gain1(1);if(just&&pk==='mai')mark(1);if(lv('shi'))cursed(1);if(just)bolt();if(ehp>0&&!gauge(just?14:8))done()}
// 締めの後半: 肘で刃を弾いたら、流れるように鉄山靠へ
function kou(e){const n=e.kou;kst='';stun=t+.55;stop=.2;shake=.24;zoom=1.4;$('fl').style.opacity=.45;fx.push({k:'lotus',t:0,d:.65,r:46+n*4,g:1});if(!kv)burst(50,'#ffd23f');if(!se('kou')){beep(52,.5,'sawtooth',.26);beep(400,.4,'sawtooth',.18)}say('鉄山靠!!',.8);const q=shocks();if(q>1)echo={t:t+.28,d:e.d*.6,quake:q-1}}
function mark(n){const a=seals;seals=Math.min(capS(),seals+n);if(seals>a){fx.push({k:'mark',t:0,d:.35,i:seals-1});se('mark')||beep(520,.16,'triangle',.14);if(seals===capS())ready1()}}
// ジャスト回避のごほうび: 敵が空振りした0.5秒の間に、タップで一発。白をかわした時は体勢を削らない(早く倒せるのはパリィの役)
const POKE=.5;let poke=0,pokeR=false;
// 殴れる間の合図: 敵と背景の色が抜けてスロー(主人公と赤い攻撃の色は残す)。白黒=タップで一発、青い暗転=長押しで反撃。同じ連撃の2回目からは短く。受付そのもの(ゲーム内0.5秒)は変えない
// かわした瞬間がいちばん遅く、0.25秒かけて少し戻る。敵・雨・灯り・粒・曲まで、世界ごと遅くする
let jdS=1,jdC=0,jdA=0;const jdQ=()=>t<poke&&live()&&!op&&!knee?clamp((poke-t)/.06):0,jdRate=()=>{const u=clamp(jdA/.25);return 1-(1-jdS*(.3+.7*u*u))*jdQ()};
function jdTick(dt){const q=jdQ();jdA+=dt;jdC+=(q-jdC)*Math.min(1,dt*(q>jdC?45:stun>t?40:14));if(jdC<.01&&!q)jdC=0}
function jab(){poke=0;down=null;W==='juu'?go('parryB',.1):go(W==='ken'?'jab':W==='tate'?'strikeS':'strike');wob(2);stun=t+.25;stop=.08;shake=.08;zoom=.6;if(W==='ken'){kup(false);fx.push({k:'hitk',t:0,d:.16,h:KH[SQ[0]],s:1,nw:1})}else burst(16,'#fff');se(W==='ken'||W==='juu'?'punch':'slash')||beep(520,.14,'sawtooth',.18);say('一発!',.4);harm(9*buf.pow,{cu:1,fin:!pokeR})}
const RW=.16;     // 赤の受付(前後の秒)。左右はどちらへ振ってもよい代わりに、白の回避(.24)より短い: 色を見ずに全部スワイプすると当たる
function dodge(dir){if(!live()||op||knee||t<lock&&!soft)return;const soft0=soft;soft=null;lock=0;const d=soft0==='hold'?hold0:Math.abs(t-chain.hit);
if(d<(chain.red?RW:.24)){const p=d<.09;side=dir*(W==='ken'?dir>0?.35:.12:1.1);go(dir>0?'dodgeR':'dodgeL');stat.dodge++;say(p?'JUST回避!':'回避');se(p?'dodgeJ':'dodge')||beep(700,.25,'triangle',.2);zoom=(p?1:.4)*(W==='ken'?.5:1);stop=p?.1:.05;if(W==='kama')mark(1);const red=chain.red;if(red&&p){bolt();if(ehp<=0||gauge(15))return}done();if(op)op.dg=1;if(p&&!op&&!knee&&isFinite(chain.hit)){chain.hit+=POKE;poke=t+POKE;pokeR=red;jdS=chain.jd?.8:.4;chain.jd=1;jdA=0;stop=0;slo=0;say('JUST回避! 今だ',.5)}}else{lock=t+.35;if(chain.red&&chain.hit-t>0&&chain.hit-t<.5)say('早い!',.4);beep(250,.1,'sine')}}
// 反撃: 勝ち負けは離した瞬間に決まる
function release(){if(ch===null)return;const h=t-ch;let bst=false;if(knee){finish(h>=FULL);return}if(!op){ch=null;return}
if(W==='juu'){volley();return}
const clash=near(),full=W==='ken'?rn>=6:h>=FULL,late=clash;let d=full?22:7,name=full?'渾身の一撃!':'反撃',big=full,again=false,hit=false,gath=0;ch=null;stat.ctr++;
if(W==='taiken'){const go3=own>=3&&(full||pk==='chikusei');d=full||go3?18:7;if(full&&clash){d=26;name='粉砕!!';hit=true;again=pk==='funsai'}if(go3){d+=14*buf.own;own=0;name=hit?'闘気粉砕!!':'闘気解放!!';big=true;fx.push({k:'toki',t:0,d:.45})}else if(hit)gain1(2);if(pk==='zankyo')echo={t:t+.38,d:full||go3?(hit?6:12):4}}
else if(W==='katana'){const f=inFlash(),was=fl&&fl.some(q=>t>q[0]+q[1]);d=f?(f[2]?38:26):was?14:7;if(f){name=f[2]?'見送り一閃!!':'一閃!!';hit=big=true;if(pk==='hana'){gain1(1);if(own>=3){own=0;fx.push({k:'hana',t:0,d:.7});echo={t:t+.3,d:40*buf.own,hana:1};name='花散らし!!'}}else if(own>=3){own=0;d+=16*buf.own;name=f[2]?'見送り満開!!':'満開一閃!!';fx.push({k:'hana',t:.2,d:.7})}else gain1(1)}else{name=was?'遅い!':'早い!';own=Math.max(0,own-1);big=false}}
else if(W==='tate'){const f=pk!=='heki'&&full,g_=sg;bst=f&&g_>=100;if(f&&g_){d=(22+g_*SGK*buf.own)*(g_>=100?1.5:1);hit=g_>=100;name=hit?'聖光一閃!!':'一閃!';sg=0}if(!bst){fx.push({k:'issen',t:0,d:full?.4:.24,g:f?Math.min(1.5,g_/100):0});wob(full?3.5:2)}}
else if(W==='ken'){const n=rn;d=(6+n*buf.own)*kmul();hit=big=clash;name=clash?'弾いた!':'肘打ち';kup(clash);if(clash){echo={t:t+.33,d:(4+2*n*buf.own+2*nk)*kmul()*buf.pow,kou:n||.1};nk=0}rn=0}
else{gath=gatherN(h);d=10+buf.own*(10*gath+(pk==='shukaku'&&gath>=5?16:0));seals-=gath;name=gath?gath+'つ刈り!':'反撃';big=gath>=3;hit=gath>=capS();if(gath)fx.push({k:'reap',t:0,d:.4,n:gath});if(pk==='kyumei'&&gath)heal(Math.min(12,gath*3))}
if(hit)stat.hit++;
if(lv('hou')&&(W==='kama'?gath>=5:W==='katana'?hit:full)){d=W==='kama'?d+10*lv('hou'):d*(1.2+.1*(lv('hou')-1));heal(3+2*lv('hou'))}
d*=buf.pow;if(bst){tburst(d,name);return}go(W==='ken'?clash?'hiji':'hijiS':W==='tate'&&!full?'strikeS':'strike');burst(big?50:12,W==='tate'&&big?'#ffe08a':W==='ken'&&big?'#ffd23f':big?pink2:'#fff');stop=hit?(W==='ken'?.13:.24):big?.18:.06;shake=big?.18:.05;zoom=big?1.3:.3;$('fl').style.opacity=big?.45:.1;const sn=se(W==='ken'?clash?'elbow':'punch':W==='katana'?hit?'iai':'slash':big?W==='kama'?'reap':'heavy':'slash');if(!sn)beep(big?400:700,big?.45:.15,'sawtooth',.2);if(clash){if(!sn)beep(1500,.2,'square',.1);fx.push({k:'clash',t:0,d:.3})}if(hit&&W==='katana')fx.push({k:'iai',t:0,d:.32});say(name,.8);
stun=t+(W==='ken'&&clash?.95:hit||clash?.55:.35);const k=op.k;op=null;fl=null;chain.hit=Infinity;if(W!=='tate')wob(big?4:2.4);harm(d,{big,cu:2});if(W==='ken'&&clash&&ehp>0&&!knee)gauge(10);
if(ehp<=0||knee)return;if(again)openUp(k+1),op.t0=t+.12;else newChain(rnd(.45,.6)+rnd(...T().ma)*.7+(W==='ken'&&clash?.35:0))}
const gatherN=h=>Math.min(seals,Math.max(0,Math.floor((h-.05)/.15)));
function heal(n){if(hp>=mh)return;hp=Math.min(mh,hp+n);num('+'+Math.round(n),'#7dffb0',0,1)}
function slashed(){const k=op.k;if(ch!==null){if(W==='kama')seals=Math.max(0,seals-1);if(lv('fudo')){hurt('耐えた!',.5/(1+.35*(lv('fudo')-1)));if(!hp){ch=null;struckEnd();return}stop=.1;const h=ch;op={t0:t-.12,D:D0[Math.min(k+1,3)]*buf.gap+.12,k:k+1};if(W==='katana'){ch=null;charge();ch=h}return}ch=null;op=null;fl=null;chain={n:1,i:0,clean:false,just:0,par:0,hit:t,dur:1,red:false,free:true};struck('離し遅れ！')}}
function struckEnd(){scene='over';say('敗北',1e9);setTimeout(()=>panel('over'),900)}
// 決め技(短縮版): 名前と目元が横切り、いつもの溜め攻撃に武器ごとの効果を重ねる
function finish(full){ch=null;if(!full){knee=null;br=0;go('strike');say('反撃',.6);burst(12,'#fff');stop=.06;stun=t+.35;chain.hit=Infinity;harm(7);if(ehp>0&&!knee)newChain(rnd(.6,1));return}
knee=null;fin={t:0,s:0};if(W==='juu'||W==='tate')go('leap');$('cut').style.setProperty('--w',WP[W].c);$('cutn').textContent=WP[W].tech;$('cuti').src=CUTS[W];cut();se(...W==='katana'?['jiku']:['rise',.9,1,.06])||beep(2600,.2,'sine',.08);$('msg').textContent='';msgT=0}
function stepFin(dt){fin.t+=dt;if(!fin.s&&fin.t>.42){fin.s=1;go(W==='juu'||W==='tate'?'land':'strike');if(!seOn)beep(1500,.2,'sawtooth',.1);fx.push({k:'fin_'+W,t:0,d:W==='katana'?.75:.6});if(W!=='katana'){boom()}}if(fin&&fin.s===1&&W==='katana'&&fin.t>.80)boom();if(fin&&fin.s===2&&fin.t>1.15){fin=null;if(ehp>0){br=0;foe.ph++;if(T().pat2&&foe.ph===1){say('主が本気になった',1.3);if(amA())amBolt(1);shake=.2;eb.children[0].material.color.set('#c01818');se('boss')||beep(70,.9,'sawtooth',.2)}newChain(foe.ph===1&&T().rg||1.5)}}}
function boom(){fin.s=2;wob(5);bgDip(.12,.55);if(W==='ken'){KP.z=-4.4;kup(1)}$('fl').style.opacity=.7;shake=.26;zoom=1.5;if(W!=='ken'||!kv)burst(80,WP[W].c);if(!se(W==='juu'?'juuF':W==='ken'?'fin':'finK',W==='katana'?.8:1)){beep(90,.7,'sawtooth',.25);beep(2200,.4)}const d=T().el?foe.max*.5:foe.max;const f=fin;harm(d,{big:1,fin:1,c:'#ffd23f'});if(ehp>0)fin=f}
function step(dt){t+=dt;amStep();if(foe&&foe.nt&&t>=foe.nt&&!dead){foe.nt=0;title(T().name,'gold')}if(!live()&&!fin){if(dead&&t>dead&&scene==='fight'){dead=0;foeDone()}return}
if(tq.length||jx)stepTate();if(fin){stepFin(dt);return}
if(echo&&t>=echo.t){const e=echo;echo=null;if(e.kou)kou(e);else if(e.quake){fx.push({k:'lotus',t:0,d:.5,r:70,g:1});se('quake')||beep(48,.5,'sawtooth',.25);shake=.2;burst(24,'#8fd0ff');if(e.quake>1)echo={t:t+.24,d:e.d,quake:e.quake-1}}else if(e.hana){burst(50,'#ff9fc4');beep(1300,.3,'triangle',.14);shake=.12}else{fx.push({k:'echo',t:0,d:.3});beep(1100,.2,'sawtooth',.1)}harm(e.d,{big:!!(e.hana||e.kou),c:e.hana?'#ffb3d2':'#fff2b0',cu:1});if(ehp<=0||knee)return}
if(knee){if(ch===null&&held&&t>knee.t0+.35)charge();if(t>knee.t0+LIM){const c=ch!==null;knee=null;ch=null;br=foe.pz*.5;if(c)hurt('離し遅れ！'),go('hit'),hp||struckEnd();else say('立て直された！');if(hp)newChain(.8)}return}
if(op){if(W==='juu'&&stepJuu())return;if((W!=='juu'||pk==='fb'&&mag.length)&&ch===null&&held&&t>op.t0+.25&&t<op.t0+op.D-.35){charge();if(!op)return;if(W==='ken')down={x:lx}}
if(W==='ken'&&ch!==null){while(rn<8&&op&&ch!==null&&t>=ch+RT[rn])rushHit();if(!op||knee||ehp<=0)return}   // 最後のパリィを押し続けていたら、そのまま溜めに入る
if(W==='ken'&&ch!==null&&!cue&&near()){cue=1;beep(1700,.16,'triangle',.2)}
if(t>=op.t0+op.D+(W==='ken'&&ch!==null?.08:0)){if(ch!==null){slashed();return}   // 溜めていなければ、その斬りはいつものパリィと回避で受けられる
}
if(ch===null&&t>op.t0+op.D-.2){const e=op.t0+op.D;op=null;chain={n:1,i:0,clean:true,just:0,par:0};atk(.4,0,true);chain.hit=e;chain.dur=.4}return}
if(soft==='hold'&&t>=softT){tapped();return}
if(soft==='white'&&t>softT){soft=null;flip^=1;go('parry',.17);beep(300,.08,'sine')}
if(t>chain.hit+.24)struck(chain.red?'赤はスワイプ！':'被弾')}
// ---- 入力
const btn=e=>e.target&&e.target.closest&&e.target.closest('.p,button');
let hold0=0;
function tapped(){soft=null;down=null;if(live()&&!op&&!knee)parry(hold0<.075)}
function press(x){held=true;if(!live()||amSkip())return;if(W==='tate'&&jtap())return;down=x===undefined?null:{x};if(knee){if(ch===null)charge();return}if(op){if(W==='juu'&&(pk!=='fb'||!mag.length))shoot();else charge();return}
if(t<poke){jab();return}if(t<lock)return;if(chain.red&&!(pk==='futai'&&Math.abs(t-chain.hit)<.16)){if(chain.hit-t<chain.dur)soft='red';return}const d=Math.abs(t-chain.hit);if(d<.16&&W==='kama'&&down){soft='hold';softT=t+.09;hold0=d;return}   // 大鎌は回避が主役: 触れてから0.09秒だけ、振るかどうかを待つ。判定は触れた時刻のまま
if(d<.16){down=null;parry(d<.075)}else{lock=t+.3;soft='white';softT=t+.15}}
function lift(){held=false;if(soft==='hold')tapped();down=null;if(soft==='red')say('スワイプ!',.4),beep(300,.1,'sine');else if(soft&&live()){go('parry',.17);beep(300,.08,'sine')}soft=null;if(scene==='fight')release()}
addEventListener('pointerdown',e=>{ac=ac||new(window.AudioContext||window.webkitAudioContext)();ac.resume();if(btn(e))return;lx=e.clientX;e.preventDefault();press(e.clientX)});
addEventListener('pointermove',e=>{lx=e.clientX;const rush=W==='ken'&&op&&ch!==null;if(down&&Math.abs(e.clientX-down.x)>(rush?44:W==='kama'?10:18)){const d=Math.sign(e.clientX-down.x);down=null;if(rush&&live())flee(d);else if(!op&&!knee)dodge(d)}});
['pointerup','pointercancel'].forEach(k=>addEventListener(k,e=>{if(!btn(e)||held)lift()}));
addEventListener('keydown',e=>{if(e.repeat)return;if(e.code==='Space'){if(scene==='fight')press();e.preventDefault()}if(e.code==='ArrowLeft')dodge(-1);if(e.code==='ArrowRight')dodge(1)});addEventListener('keyup',e=>{if(e.code==='Space')lift()});
addEventListener('blur',()=>{held=false;down=null});
// ---- 画面の文字
// 画面の文字はできるだけ出さない。弾き・回避・反撃は、火花と音と止めで伝わるので文字にしない
// 中央の帯(TT_): 撃破・敗北・主の名乗り。小さな一行(NT_): しくじった理由と、成否が見えにくい技だけ
const TT_=/^(撃破|敗北|主が本気)/,NT_=/早い|遅い|威力2倍|グレイス|聖壁|弾切れ|撃ち切った|赤は|離し遅れ|立て直|耐えた/;
function title(s,c=''){NU.className='';const e=$('ttl');e.textContent=s;e.className=c+(s.length>5?' long':'');void e.offsetWidth;e.classList.add('on')}
function say(s,d=.7){s=s.replace(/[!！]+$/,'');if(TT_.test(s)){title(s,d>9?'pale stay':s[0]==='撃'?'':'gold');s=''}else if(!NT_.test(s))return;$('msg').textContent=s;msgT=d}
let numI=1;const NCL={'#fff':'#ece3cf','#ffd23f':'#ecd08a','#7dffb0':'#b7cfa8','#9fe4ff':'#bfdcea','#d98aff':'#c9addb'};
function num(n,c,big,me){const e=document.createElement('div');e.className='num'+(big>1?' big fin':big?' big':'');e.textContent=n;e.style.color=NCL[c]||c;e.style.left=(me?30:50+(numI=-numI)*rnd(5,17))+'%';e.style.top=(me?62:40+rnd(-3,5))+'%';document.body.appendChild(e);setTimeout(()=>e.remove(),900)}
const card=(id,a,b,c,on)=>`<button class="card${on?' on':''}" data-id="${id}" style="--c:${c}"><b>${a}</b><span>${b}</span></button>`;
// 選ぶ画面の札: 上に紋章(棘の光輪の中)、下に名前と効果
{let q='';for(let i=0;i<36;i++){const a=i*Math.PI/18,l=i%9===0?13:i%3===0?8:4.5,s=i%3===0?.034:.022,r=34.5,P=(r,a)=>(48+Math.cos(a)*r).toFixed(1)+' '+(48+Math.sin(a)*r).toFixed(1);q+=`M${P(r,a-s)}L${P(r+l,a+(i%2?.05:-.05))}L${P(r,a+s)}Z`}document.documentElement.style.setProperty('--halo',`url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96"><g fill="#cdb074"><path d="${q}"/></g><circle cx="48" cy="48" r="34.5" fill="#07060c" stroke="#cdb074"/><circle cx="48" cy="48" r="32" fill="none" stroke="#cdb074" stroke-opacity=".35" stroke-width=".7"/></svg>`)}")`)}
const fuda=(id,a,b,c,on,lv_='')=>`<button class="card fu${on?' on':''}" data-id="${id}" style="--c:${c}"><span class="em"><img src="${EMB[id]}" alt=""></span><b${a.length>5?' class="l"':''}>${a.replace('グレイス','グレイス<wbr>')}</b>${lv_?`<i>${lv_}</i>`:''}<span class="tx">${b}</span></button>`,gfu=(i,n=1)=>fuda(i,GOD[i][0],GOD[i][1],GOD[i][2],0,n>1||lv(i)?`${lv(i)} → ${lv(i)+n}`:''),fus=L=>`<div class="fus">${L.join('')}</div>`;
//WEEK
//SE
//BGM
//AME
//KOE
//CREDITS
let sel='taiken',sel2='';
function panel(k,o){NU.className='';if(am&&k!=='win'&&k!=='over')amOut();if(run&&k==='over')koe('make');if(run&&k==='win')koe('w'+run.wk);if(k==='yoake')koe('w'+run.wk);const p=$('panel');p.style.display='flex';p.className='p '+k;p.scrollTop=0;const on=(f)=>p.querySelectorAll('.card').forEach(x=>x.onclick=()=>f(x.dataset.id));
weekPanel(k,o,p,on);
if(k==='menu'){scene='menu';const md=Object.entries(UI.mode).map(([i,n])=>`<button data-m="${i}" class="${mode===i?'on':''}">${n}</button>`).join(''),ck=(i,v,n)=>`<label class="chk"><input type="checkbox" id="${i}" ${v?'checked':''}> ${n}</label>`,L=Object.keys(WP);
p.innerHTML=`<h1>${UI.menu}</h1><div class="st">${[...L.slice(-2),...L,...L.slice(0,2)].map((i,n)=>{const r=n>1&&n<L.length+2;return`<button class="${r?'card sb'+(i===sel?' on':''):'sb cl'}" ${r?`data-id="${i}" aria-label="${WP[i].who}"`:`data-to="${i}" tabindex="-1" aria-hidden="true"`} style="--a:${FC[i][0]};--b:${FC[i][1]}"><canvas data-w="${i}"></canvas></button>`}).join('')}</div><div id="wn"></div><div class="dots">${L.map(i=>`<i data-w="${i}"></i>`).join('')}</div><div class="seg">${md}</div><div class="row"><button class="go" id="ok">${UI.go}</button></div><details id="more" ${o?'open':''}><summary>${UI.more}</summary><p id="how"></p><p>${UI.rule}</p>${ck('safe',safe,UI.safe)+ck('seon',seOn,UI.se1)+ck('seown',seOwn,UI.se2)}</details>${creditH()}`;
const ST=p.querySelector('.st'),show=()=>{const w=WP[sel];$('wn').innerHTML=`<div class="wn"><b>${w.who}</b><i>${w.name}</i></div><p class="ld">${w.lead}</p>`;$('how').textContent=w.how;p.querySelectorAll('.sb').forEach(x=>x.classList.toggle('on',(x.dataset.id||x.dataset.to)===sel));p.querySelectorAll('.dots i').forEach(x=>x.className=x.dataset.w===sel?'on':'')},mid=(b='smooth')=>{const x=p.querySelector('.card.sb.on');ST.scrollTo({left:x.offsetLeft+x.offsetWidth/2-ST.clientWidth/2,behavior:b})};
L.forEach(i=>{FRONT[i].g1=FC[i][1];mLoad(i)});show();mid('instant');on(i=>{sel=i;show();mid()});ST.onscroll=()=>{clearTimeout(ST.tm);ST.tm=setTimeout(()=>{const c=ST.scrollLeft+ST.clientWidth/2;let b=null,d=1e9;p.querySelectorAll('.sb').forEach(x=>{const e=Math.abs(x.offsetLeft+x.offsetWidth/2-c);if(e<d){d=e;b=x}});if(!b)return;const k=b.dataset.id||b.dataset.to;if(k!==sel){sel=k;show()}if(b.dataset.to)mid('instant')},110)};p.querySelectorAll('.cl').forEach(x=>x.onclick=()=>ST.scrollTo({left:x.offsetLeft+x.offsetWidth/2-ST.clientWidth/2,behavior:'smooth'}));const re=()=>{safe=$('safe').checked;p.querySelectorAll('[data-m]').forEach(x=>x.classList.toggle('on',x.dataset.m===mode))};
p.querySelectorAll('[data-m]').forEach(x=>x.onclick=()=>{mode=x.dataset.m;re()});$('safe').onchange=()=>safe=$('safe').checked;$('seon').onchange=()=>seOn=$('seon').checked;$('seown').onchange=()=>seOwn=$('seown').checked;$('ok').onclick=()=>{safe=$('safe').checked;sel2=Object.keys(WP[sel].pk)[0];panel('perk')}}
if(k==='perk'){p.innerHTML=`<h1>${UI.perk}</h1><p>${WP[sel].who}</p>`+fus(Object.entries(WP[sel].pk).map(([i,q])=>fuda(i,q[0],q[1],WP[sel].c,i===sel2)))+`<button class="card tx1${sel2==='none'?' on':''}" data-id="none">${UI.none}</button>`+`<div class="row"><button id="bk">${UI.back}</button><button class="go" id="ok">${UI.start}</button></div>`;on(i=>{sel2=i;p.querySelectorAll('.card').forEach(x=>x.classList.toggle('on',x.dataset.id===i))});$('bk').onclick=()=>panel('menu');$('ok').onclick=()=>{p.style.display='none';begin(sel,sel2)}}
if(k==='god'){p.innerHTML=`<h1>${UI.god}</h1><p>${run?run.day===6?'夜明けに、ひとつ':'今夜を守り切った':FOES.length-no-1===1?'次は精鋭':'あと'+(FOES.length-no-1)+'体'}</p>`+fus(o.map(i=>gfu(i)));on(i=>{god[i]=lv(i)+1;if(run){dayDone();return}p.style.display='none';scene='fight';hp=Math.min(mh,hp+20);nextFoe()})}
if(k==='over'||k==='win'){const s=stat,D=[['JUST',s.just],['GOOD',s.good],['回避',s.dodge],['被弾',s.hurt],[UI.hit[W==='tate'&&pk==='heki'?'heki':W],`${s.hit} ／ ${s.ctr}`],['最大ダメージ',s.best],['撃破',s.kills],['時間',Math.round(t-s.t0)+'秒']];p.innerHTML=`<div class="em"><img src="${EMB[pk==='none'?W:pk]}" alt=""></div><h1>${k==='win'?(run?UI.winW:UI.win):UI.lose}</h1><p>${run&&k!=='win'?UI.wk(run.wk)+' '+'一二三四五六七'[run.day]+'日目　':''}${WP[W].who}${pk==='none'?'':'・'+WP[W].pk[pk][0]}</p><dl>${D.map(q=>`<div><dt>${q[0]}</dt><dd>${q[1]}</dd></div>`).join('')}</dl>${run?`<div class="hv">${haveE()}</div>`:''}<div class="row"><button id="bk">${UI.change}</button><button class="go" id="ok">${UI.again}</button></div>`;$('bk').onclick=()=>panel('menu');$('ok').onclick=()=>{p.style.display='none';$('msg').textContent='';begin(W,pk)}}}
function foeDone(){if(run){if(no<list.length-1)nextFoe();else nightDone();return}if(no>=list.length-1){scene='win';panel('win');return}scene='god';panel('god',GK().sort(()=>Math.random()-.5).slice(0,3))}
// キャラ選びの帯: 奥に大きなドットの姿、手前に黒い影と床の映り込み。絵は front_pack.py で作る。大きさが変わった時だけ描き直す
const FI={},SH=document.createElement('canvas');SH.width=300;SH.height=280;
function mLoad(w){if(FI[w])return;FI[w]=1;blob(FRONT[w].src).then(q=>new Promise((ok,ng)=>{const i=new Image(),u=URL.createObjectURL(q);i.onload=()=>{URL.revokeObjectURL(u);ok(i)};i.onerror=ng;i.src=u})).then(i=>FI[w]=i,()=>delete FI[w])}
function mDraw(){const q=document.querySelectorAll('#panel .st canvas');q.forEach((c,n)=>{const w=c.dataset.w,i=FI[w];if(!i||i===1)return;const f=0,D=Math.min(3,devicePixelRatio||1),W=c.clientWidth,H=c.clientHeight,k=[f,W,H].join();if(!W||c.k===k)return;c.k=k;if(c.width!==Math.round(W*D)){c.width=Math.round(W*D)}if(c.height!==Math.round(H*D))c.height=Math.round(H*D);
const x=c.getContext('2d'),sx=f%4*300,sy=(f>>2)*280,[hx,hy]=FRONT[w].h;x.setTransform(D,0,0,D,0,0);x.clearRect(0,0,W,H);const fl=H-Math.round(H*.1),z=H/430,a=7/3*z;x.imageSmoothingEnabled=false;x.drawImage(i,sx,sy,300,280,Math.round(W/2-hx*a),Math.round(H*.25-hy*a),300*a,280*a);
// 下は帯の色へ溶かし、その手前に影を立たせる
x.globalCompositeOperation='destination-out';const g1=x.createLinearGradient(0,H*.42,0,H*.74);g1.addColorStop(0,'#0000');g1.addColorStop(1,'#000');x.fillStyle=g1;x.fillRect(0,H*.42,W,H);x.globalCompositeOperation='source-over';
const s=SH.getContext('2d');s.globalCompositeOperation='source-over';s.clearRect(0,0,300,280);s.drawImage(i,sx,sy,300,280,0,0,300,280);s.globalCompositeOperation='source-in';s.fillStyle='#050409';s.fillRect(0,0,300,280);x.imageSmoothingEnabled=true;const b=.64*z;
x.fillStyle='#050409';x.fillRect(0,fl,W,H-fl);x.drawImage(SH,W/2-150*b,fl-274*b,300*b,280*b);x.fillStyle=FRONT[w].g1;x.globalAlpha=.16;x.fillRect(0,fl,W,H-fl);x.globalAlpha=.75;x.save();x.translate(0,fl*2);x.scale(1,-1);x.drawImage(SH,W/2-150*b,fl-274*b+2,300*b,280*b);x.restore();x.globalAlpha=1;const g2=x.createLinearGradient(0,fl,0,H);g2.addColorStop(0,'#05040900');g2.addColorStop(1,'#050409');x.fillStyle=g2;x.fillRect(0,fl,W,H-fl)})}
// 右上の3本線: 開いている間は戦いを止める
// 帯の色(上, 下)
const FC={taiken:['#1a140c','#c9ac66'],katana:['#0d1022','#7c86c4'],kama:['#171022','#b09ad8'],ken:['#08161c','#7fb9bd'],juu:['#1a0f1a','#b58aa6'],tate:['#0e131b','#a9bccf']};
const CF_=()=>document.body.classList.contains('cfg');$('cfg').onclick=()=>document.body.classList.toggle('cfg');
// 決め技の帯の、筆のかすれ。横に走る細い筋の端をばらつかせて描く
{const c=document.createElement('canvas'),w=c.width=780,h=c.height=150,x=c.getContext('2d');let s=7;const r=()=>(s=s*16807%2147483647)/2147483647;for(let y=0;y<h;y++){const e=Math.abs(y/h-.5)*2,k=1-e**6,a=w*(.02+.10*e*e+.05*r()),b=w*(.97-.16*e*e-.10*r()*r());if(e>.82&&r()<(e-.82)*4.5)continue;x.globalAlpha=Math.min(1,k*1.25);x.fillRect(a,y,b-a,1);x.globalAlpha=.55*k;x.fillRect(a-26*r(),y,30,1);if(r()<.5)x.fillRect(b,y,70*r(),1)}x.globalAlpha=1;x.globalCompositeOperation='destination-out';for(let i=0;i<90;i++){const y=r()*h,l=40+r()*190,e=Math.abs(y/h-.5)*2;if(e<.5&&l<150||r()>e*.9+.12)continue;x.globalAlpha=.3+.5*r();x.fillRect(e<.5||r()<.72?w-l*(.5+.6*r()):r()*w,y,l,1+r()*1.5)}document.documentElement.style.setProperty('--brush',`url(${c.toDataURL()})`)}
$('quit').onclick=()=>{document.body.classList.remove('cfg');$('ttl').className='';fin=knee=op=null;ch=null;dead=0;$('msg').textContent='';msgT=0;panel('menu')};
// ---- 主人公(ドット絵のコマ)と、画面全体のドット化
const SZ=[320,384,4],NC=8;let noto=0,tex=null,HP=null,curF=0,HA=null,DUR=null,NF=1,cur='idle',el=0,flip=0,TT=0,punch=0,rt1,rt2,rw,rh,dot;const texs={};
const go=(n,e=0)=>{cur=n;el=e};
function loadHero(w){const h=HERO[w];HA=h.a;DUR=h.d;if(w==='ken'){const i=SQ[0]*3;HA.jab=HA.rush.slice(i,i+3);DUR.jab=[.04,.06,.2]}HP=h.p;NF=Math.max(...Object.values(HA).flat())+1;if(!texs[w]){for(const k in texs){texs[k].dispose();delete texs[k]}     // 絵は使う子の分だけ持つ(1人で約70MBのメモリを使うため)
const x=texs[w]=new THREE.Texture();x.minFilter=x.magFilter=THREE.NearestFilter;x.generateMipmaps=false;hWait(1);
blob(h.src).then(q=>new Promise((ok,ng)=>{const i=new Image(),u=URL.createObjectURL(q);i.onload=()=>{URL.revokeObjectURL(u);ok(i)};i.onerror=ng;i.src=u})).then(i=>{if(texs[w]===x){x.image=i;x.needsUpdate=true;hWait(0)}},()=>{if(texs[w]===x){delete texs[w];hWait(2)}})}tex=texs[w]||tex;go('idle')}
// 別のファイルに分けた絵を読む。届くまでは戦いを止めて待つ
const AS={},blob=s=>AS[s]||(AS[s]=fetch(s).then(r=>r.ok?r.blob():Promise.reject(Error(s))).catch(e=>{delete AS[s];throw e}));let hw=0;
const LW=document.createElement('div');LW.id='lw';document.body.append(LW);LW.onclick=()=>{if(hw===2)loadHero(W)};['touchstart','touchend','pointerdown','pointerup','mousedown','mouseup'].forEach(e=>LW.addEventListener(e,x=>x.stopPropagation()));
function hWait(n){hw=n;LW.style.display=n?'grid':'none';LW.textContent=n===2?'絵を読み込めませんでした。タップでもう一度':'読み込み中…'}
const cam=new THREE.OrthographicCamera(0,1,1,0,-1,1),quad=m=>{const s=new THREE.Scene(),q=new THREE.Mesh(new THREE.PlaneGeometry(1,1),m);q.position.set(.5,.5,0);q.frustumCulled=false;s.add(q);return s};
const vs='varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
const qm=new THREE.ShaderMaterial({depthTest:false,uniforms:{t:{value:null},s:{value:new THREE.Vector2()},dk:{value:0},bg:{value:null},bs:{value:new THREE.Vector2(1,1)},bp:{value:new THREE.Vector3(0,0,1)},fg:{value:0},ot:{value:0},am:{value:new THREE.Vector3()}},vertexShader:vs,fragmentShader:`uniform sampler2D t;uniform vec2 s;uniform float dk;uniform sampler2D bg;uniform vec2 bs;uniform vec3 bp;uniform float fg,ot;uniform vec3 am;varying vec2 u;
float b2(vec2 a){a=floor(a);return fract(a.x/2.+a.y*a.y*.75);}void main(){vec2 p=floor(u*s);vec4 e=texture2D(t,(p+.5)/s);vec3 c=e.rgb;float d=b2(p*.5)*.25+b2(p)-.47;
float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,1.06)*.92;c=pow(c,vec3(1.12));vec2 v=u-.5;c*=1.-dot(v,v)*.7;c*=1.-dk;c=floor(c*11.+d*.75+.5)/11.;vec2 q=(p+.5-bp.xy)/bp.z/bs;q.x=1.-abs(mod(q.x,2.)-1.);vec3 g=texture2D(bg,q).rgb*(1.-dk);if(am.x>0.){g=g*mix(1.,.05,am.y)*vec3(.7,.78,.94)+am.z*(.55+.6*u.y)*(vec3(.26,.32,.46)+g*1.5);g=floor(g*13.+d*.75+.5)/13.;}     // 横に足りない分は折り返す。am=雨の戦場か・暗闇・雷の光
if(fg>.5){if(e.a<.3+d*.5)discard;gl_FragColor=vec4(c/min(1.,e.a)+vec3(.012,.008,.03),1.);return;}
float a=floor(clamp(e.a,0.,1.)*4.+d*.8+.5)/4.;vec3 o=e.a<.02?g:g*(1.-a)+c+vec3(.012,.008,.03)*a;o=mix(o,dot(o,vec3(.3,.6,.1))*vec3(.22,.42,.78)+vec3(.0,.006,.03),ot);gl_FragColor=vec4(o,1.);}`});
const hm=new THREE.ShaderMaterial({depthTest:false,transparent:true,uniforms:{t:{value:null},gh:{value:0},wv:{value:new THREE.Vector2()},r:{value:new THREE.Vector4()},k:{value:new THREE.Vector4(1,1,1,0)},cl:{value:new THREE.Vector4(-9,-9,9,9)},ol:{value:new THREE.Vector2()},oc:{value:new THREE.Vector3(.86,.94,1)}},vertexShader:vs,fragmentShader:'uniform sampler2D t;uniform vec2 ol;uniform vec3 oc;uniform vec4 r,k,cl;bool no(vec2 p){return p.x<cl.x||p.y<cl.y||p.x>cl.z||p.y>cl.w;}bool sd(vec2 w){if(w.x<0.||w.x>1.||w.y<0.||w.y>1.||no(r.xy+w*r.zw))return false;vec4 c=texture2D(t,r.xy+w*r.zw);return c.a>=.5&&distance(c.rgb,vec3(14.,9.,30.)/255.)>=.004;}uniform float gh;uniform vec2 wv;varying vec2 u;void main(){vec2 z=floor(gl_FragCoord.xy),w=u;w.x+=floor(wv.x*(1.-smoothstep(.13,.30,abs(u.x-.51)))*(1.-smoothstep(.70,.82,u.y))*sin(u.y*24.-wv.y)+.5)/320.;if(w.x<0.||w.x>1.)discard;if(gh>.5&&mod(z.x+z.y,2.)>.5||gh>1.5&&mod(z.y,2.)>.5)discard;if(ol.y>.05&&!sd(w)){if(sd(w+vec2(ol.x,0.))||sd(w-vec2(ol.x,0.))||sd(w+vec2(0.,ol.x))||sd(w-vec2(0.,ol.x))){gl_FragColor=vec4(mix(vec3(.10,.10,.22),oc,ol.y),1.);return;}discard;}if(no(r.xy+w*r.zw))discard;vec4 c=texture2D(t,r.xy+w*r.zw);if(c.a<.5||distance(c.rgb,vec3(14.,9.,30.)/255.)<.004)discard;gl_FragColor=vec4(mix(c.rgb,k.rgb,k.a),1.);}'});
const fm=new THREE.ShaderMaterial({depthTest:false,uniforms:{t:{value:null},z:{value:new THREE.Vector2(1,1)},mo:{value:0}},vertexShader:vs,fragmentShader:'uniform sampler2D t;uniform vec2 z;uniform float mo;varying vec2 u;void main(){vec4 c=texture2D(t,u*z);if(c.a<.5)discard;float l=dot(c.rgb,vec3(.3,.59,.11));gl_FragColor=vec4(mix(c.rgb,l*1.2*vec3(.92,.97,1.06)+.01,mo*(1.-smoothstep(.3,.5,c.r-max(c.g,c.b)))),1.);}'});
const qs=quad(qm),hs=quad(hm),fs=quad(fm),hq=hs.children[0],FX=$('fx'),g=FX.getContext('2d');
function fit(){const pr=R.getPixelRatio();dot=Math.max(1,Math.round(SZ[2]/2*innerHeight/844*pr))/pr;const w=Math.ceil(innerWidth/dot),h=Math.ceil(innerHeight/dot);if(w===rw&&h===rh)return;rw=w;rh=h;[rt1,rt2].forEach(r=>r&&r.dispose());const o={minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter};rt1=new THREE.WebGLRenderTarget(w,h,o);rt2=new THREE.WebGLRenderTarget(w,h,o);FX.width=w;FX.height=h;FX.style.width=w*dot+'px';FX.style.height=h*dot+'px'}
function frameOf(){const id=HA.idle[Math.floor(TT*4.8)%HA.idle.length];if(cur==='idle')return id;const D=DUR[cur],A=HA[cur];let e=el,i=0;while(i<D.length&&e>=D[i])e-=D[i++];
if(cur==='charge'&&W==='ken'&&op&&ch!==null){const[p,i]=pose5();return HA.rush[p*3+i]}
if(W==='ken'&&fin&&!fin.s)return fin.t>.16?HA.hiji[7]:HA.charge[6];     // 短い決め技: 深く沈んで一瞬止まる
if(cur==='charge'){if(ch===null){go('idle');return id}if(i>=D.length)return A[D.length+Math.floor(e/(t-ch>=FULL?.035:.075))%4];return A[i]}if(i>=D.length){go('idle');return id}return A[i]}
const v3=new THREE.Vector3(),pr3=(x,y,z)=>{v3.set(x,y,z).project(C);return[(v3.x+1)/2,(v3.y+1)/2]};
const bc=new THREE.PerspectiveCamera(50,390/844,.1,60);bc.position.set(1.05,2.05,4.7);bc.lookAt(.15,1.25,-.6);bc.updateMatrixWorld();const bh=new THREE.Vector3(0,1,1).project(bc).y-new THREE.Vector3(0,0,1).project(bc).y;
let hx=0,hy=0,hs2=1;
function draw(){C.updateMatrixWorld();fit();
fitC();const Q=qm.uniforms;R.autoClear=true;Q.t.value=rt1.texture;Q.dk.value=fin&&fin.s<2?.6:0;Q.ot.value=opc*.85;Q.am.value.set(amA()?1:0,amDark(),amFl());drawBg();
let un=only(true);R.setRenderTarget(rt1);R.render(S,C);un();Q.s.value.set(cw,chh);Q.fg.value=0;R.setRenderTarget(rtC);R.render(qs,cam);if(scene!=='menu'){R.autoClear=false;drawFoe();R.autoClear=true}
un=only(false);R.setRenderTarget(rt1);R.render(S,C);un();Q.s.value.set(rw,rh);Q.fg.value=1;R.setRenderTarget(rt2);R.render(qs,cam);R.autoClear=false;
if(tex&&scene!=='menu'){const f=curF=frameOf(),[w,h]=SZ,row=Math.ceil(NF/NC),q=side*(side>0?.4:.55),a=pr3(q,0,1),b=pr3(q,1,1);let K=(b[1]-a[1])*2/bh;if(Math.abs(K-1)<.04)K=1;
const U=hm.uniforms;U.ol.value.set(0,0);U.t.value=tex;U.r.value.set((f%NC)/NC,1-(Math.floor(f/NC)+1)/row,1/NC,1/row);const c=ch!==null?t-ch:0,k=U.k.value;
if(cur==='hit'&&el<.12)k.set(1,.2,.3,.6);else if(ch!==null&&W!=='katana'&&!(W==='ken'&&op)&&(W==='kama'?!knee&&gatherN(c)>=Math.min(seals,capS())&&seals>0||knee&&c>=FULL:c>=FULL)&&Math.floor(TT*16)%2)k.set(1,.85,.5,.3);else if(knee&&c>=FULL&&Math.floor(TT*16)%2)k.set(1,.85,.5,.3);else if(W==='tate'&&jglow())k.set(1,.86,.45,jglow());else k.set(1,1,1,0);if(am)amK(k,1);
const jx=ch!==null?Math.round((Math.random()-.5)*2*Math.min(1,c/FULL)):0,wa=wobA(),wq=wa?wa*.011*Math.cos((TT-wb.t)*38):0,sw=Math.round(w*K*(1+wq)),sh=Math.round(h*K*(1-wq)),x=Math.round(a[0]*rw-sw*656/1280)+jx,y=Math.round(a[1]*rh-sh*(1-1330/1536));hx=x+sw*656/1280;hy=rh-y;hs2=K;
U.wv.value.set(wa,wa?(TT-wb.t)*46:0);hq.scale.set(sw/rw,sh/rh,1);hq.position.set((x+sw/2)/rw,(y+sh/2)/rh,0);
if(W==='ken'){     // 残像: 直前の大きな姿勢を、ドットを間引いて後ろに重ねる
const rush=cur==='charge'&&op&&ch!==null,L=[];if(rush){const[p,i]=pose5();if(p>0)L.push([HA.rush[p*3-2],2]);if(i===1)L.push([HA.rush[p*3],1])}else if(cur==='hiji'){const i=HA.hiji.indexOf(f);if(i>5&&i<13)L.push([HA.hiji[4],2],[HA.hiji[6],1])}
const kk=k.clone();for(const[n,i]of L){if(n===f)continue;U.gh.value=i;U.r.value.set((n%NC)/NC,1-(Math.floor(n/NC)+1)/row,1/NC,1/row);k.set(.45,.72,1,i>1?.8:.6);R.render(hs,cam)}U.gh.value=0;k.copy(kk);U.r.value.set((f%NC)/NC,1-(Math.floor(f/NC)+1)/row,1/NC,1/row)}
if(W==='tate'&&cur==='burst'){const A=HA.burst,i=A.indexOf(f),kk=k.clone();if(i>3&&i<29&&i!==20&&i!==21){for(const[n,q]of[[i-3,2],[i-1,1]]){if(n<0)continue;const m=A[n];U.gh.value=q;U.r.value.set((m%NC)/NC,1-(Math.floor(m/NC)+1)/row,1/NC,1/row);k.set(1,.9,.6,q>1?.85:.6);R.render(hs,cam)}U.gh.value=0;k.copy(kk);U.r.value.set((f%NC)/NC,1-(Math.floor(f/NC)+1)/row,1/NC,1/row)}}
R.render(hs,cam)}
R.setRenderTarget(null);R.clear();const F=fm.uniforms;F.mo.value=jdC;F.t.value=rtC.texture;F.z.value.set(rw/ZZ/cw,rh/ZZ/chh);R.render(fs,cam);F.mo.value=0;F.t.value=rt2.texture;F.z.value.set(1,1);R.render(fs,cam);R.autoClear=true;drawFx()}
// ---- 効果(同じドットの大きさで重ねる)
// JUSTの火花: 絵は Super Pixel Effects Gigapack - Will Tice / unTied Games。その場で切り替えて見比べる
let jv='1';const vI=new Image();vI.src=VFX.src;const JV=['1','2','3','0'],jfx=()=>{const f=flip,a=(n,d,t=0,r=0,m=f)=>fx.push({k:'vfx',n,t:-t,d,f:m,r});
if(jv==='1'){a('S',.42);a('S',.5,.02,1,!f);a('S',.58,.05,2)}if(jv==='2'){a('D',.34);a('S',.46,.02,1)}if(jv==='3'){fx.push({k:'spk',t:0,d:.62,f:f?-1:1});a('S',.42)}a('H',.08)};
let kv=1;const jt=()=>{$('tv').classList.toggle('no',W==='ken'||W==='juu'||W==='tate');$('tv').textContent='軌跡 '+(tv?'新しい':'前の');jv_()},jv_=()=>$('jv').textContent=W==='ken'?'蓮 '+['前の','青磁','青'][kv]:'火花 '+(jv==='0'?'前の':jv);
$('jv').onclick=()=>{if(W==='ken')kv=(kv+1)%3;else jv=JV[(JV.indexOf(jv)+1)%JV.length];jt()};
$('tv').onclick=()=>{tv^=1;jt()};
const vd=(n,i,x,y,m)=>{const[o,w,h,c]=VFX.m[n];g.save();g.translate(Math.round(x),Math.round(y));if(m)g.scale(-1,1);g.imageSmoothingEnabled=false;g.drawImage(vI,o+Math.max(0,Math.min(c-1,Math.floor(i)))*w,0,w,h,-w/2,-h/2,w,h);g.restore()};
const fx=[];const px=(x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(Math.round(x),Math.round(y),Math.max(1,Math.round(w)),Math.max(1,Math.round(h)))};
function line(x0,y0,x1,y1,w,c){const n=Math.ceil(Math.max(Math.abs(x1-x0),Math.abs(y1-y0)));for(let i=0;i<=n;i++){const q=i/n,s=w*(1-Math.abs(q-.5)*2*.8);px(x0+(x1-x0)*q-s/2,y0+(y1-y0)*q-s/2,s,s,c)}}
const cross=(x,y,r,c)=>{px(x-r,y,r*2+1,1,c);px(x,y-r,1,r*2+1,c);px(x-1,y-1,3,3,c)};
function arc(cx,cy,r,a0,a1,w,c){const n=Math.ceil(Math.abs(a1-a0)*r);for(let i=0;i<=n;i++){const q=i/n,a=a0+(a1-a0)*q,s=w*Math.sin(Math.PI*q);px(cx+Math.cos(a)*r-s/2,cy+Math.sin(a)*r*.62-s/2,s,s,c)}}
// 拳の子の手(0左 1右)・肩(2 3)・足(4 5)の画面位置
const hpos=(i,f=curF)=>{const q=HP[f][i];return[hx+(q[0]-164)*hs2,hy-(384-q[1])*hs2]};
//LOTUS3
//TRAIL3
// 散る花びらと水のしずく、足元の波紋
function hasuFx(f,q){const[x,y]=f.p,T=f.t;
for(let i=0;i<f.n;i++){const w=i*2.4+.5,l=.55+(i*37%45)/100,k=T/(f.d*l);if(k>=1)continue;const p=f.r*(.35+1.5*(1-Math.exp(-3.2*T))*(.55+(i*53%50)/90)),X=x+Math.cos(w)*p+Math.sin(T*7+i)*3,Y=y+Math.sin(w)*p*.85+T*T*52-T*12;
if(i%4===3){px(X,Y,2,2,'#dff4ff');continue}const L=(i%3?10:14)*(1-k*.4),t=w+T*(i%2?5:-4)+i,W=(3.6+2.4*Math.abs(Math.sin(T*6+i)))*(1-k*.35),C=i%5===0?['#e2bc6e','#fff4d0']:kv===1?i%2?['#84c4cc','#f0fbf6']:['#d4efe8','#fff']:i%2?['#5c8cf0','#d8f0ff']:['#96d6ff','#fff'];for(let e=-1;e<=1;e+=1/L){const g_=W*Math.sqrt(Math.max(0,1-e*e))*(1-e*.35),cx=X+Math.cos(t)*e*L*.55,cy=Y+Math.sin(t)*e*L*.55;px(cx-g_/2,cy-g_/2,g_,g_,C[0]);if(e>-.2)px(cx,cy,1,1,C[1])}}}
function lotusFx(cx,cy,r,rot,sq,v,gold){[[1,0,'#5c8cf0'],[.72,Math.PI/8,'#96d6ff'],[.46,0,'#ffe296']].forEach(([m,ph,c],j)=>{if(j===2&&!gold)return;const R0=r*m,n=Math.ceil(R0*7);for(let i=0;i<n;i++){const a=i/n*6.2832,u=Math.abs(((a+rot+ph+9)*8/6.2832)%1-.5)*2,e=R0*(.5+.5*Math.pow(1-u,.55)),X=cx+Math.cos(a)*e,Y=cy+Math.sin(a)*e*sq;if(v>.35||i%2)px(X,Y,v>.6?2:1,v>.6?2:1,v>.75?'#fff':c);if(v>.45){const z=e*(.72+.24*((i*7)%5)/5);if(i%3===0)px(cx+Math.cos(a)*z,cy+Math.sin(a)*z*sq,1,1,c)}}})}
// 空気のゆがみ: 描き終えた画面を、輪の形に少しだけ拡大して重ねる
function warp(cx,cy,r,w,m){const o=r+w,s=R.domElement.width/rw;g.save();g.beginPath();g.arc(cx,cy,o,0,7);g.arc(cx,cy,Math.max(.1,r-w),0,7,true);g.clip();g.imageSmoothingEnabled=false;g.drawImage(R.domElement,(cx-o/m)*s,(cy-o/m)*s,2*o/m*s,2*o/m*s,cx-o,cy-o,2*o,2*o);g.restore()}
// 誘い: まだ一度も反撃していない間だけ、隙で武器を脈打たせる。溜める武器は光がゆっくり集まって膨らみ、押すだけの武器は短く明滅する
const WL={taiken:[205,275,318,382],katana:[85,265,148,220],kama:[190,120,255,165],juu:[200,190,210,95],tate:[222,212,260,157]};
function invite(bx,by){const tap=!knee&&(W==='juu'&&pk!=='fb'||tfull()),go_=scene==='fight'&&knee&&ch===null&&opT()>0||scene==='fight'&&op&&!op.sh&&!stat.ctr&&ch===null&&opT()>0&&!(W==='juu'&&!mag.length),c=t-ch;
if(ch!==null&&op&&W!=='taiken'&&W!=='ken')for(let i=0;i<(c>=FULL?8:5);i++){const q=(TT*2.2+i*.37)%1,a=i*2.4;px(bx+Math.cos(a)*56*(1-q),by-34+Math.sin(a)*44*(1-q),2,2,i%2?'#fff':WP[W].c)}
if(!go_)return;const u=tap?(TT*5%1<.5?1:.15):(TT*1.7)%1,P=(x,y)=>[hx+(x-164)*hs2,hy-(384-y)*hs2],L=W==='ken'?[...hpos(0),...hpos(1)]:cur==='idle'?[...P(WL[W][0],WL[W][1]),...P(WL[W][2],WL[W][3])]:null,X=L&&W!=='ken'?(L[0]+L[2])/2:bx,Y=L&&W!=='ken'?(L[1]+L[3])/2:by-34;
if(L){g.globalAlpha=.25+.55*u;if(W==='ken')for(const i of[0,2])cross(L[i],L[i+1],3+u*6,'#dff0ff');else{line(...L,3+u*8,'#8fc4ff');line(...L,1+u*3,'#fff')}g.globalAlpha=1}
if(!tap)for(let i=0;i<9;i++){const a=i*2.4,r=62*(1-u)+4;px(X+Math.cos(a)*r,Y+Math.sin(a)*r*.8,2,2,i%2?'#dff0ff':'#8fc4ff')}}
let rd=0,bl=1;
function drawFx(){bgmTick();g.clearRect(0,0,rw,rh);if(scene==='menu'){mDraw();return}if(KR.on)v3.set(KR.p[0],1.55+E.position.y,KR.p[2]).project(C);else v3.set(E.position.x,1.55+E.position.y,E.position.z).project(C);const ex=(v3.x+1)/2*rw,ey=(1-v3.y)/2*rh,bx=hx,by=hy-92*hs2;
foeGlow();amDraw();tateGlow();invite(bx,by);
// 拳のパリィ: 手が描いた輪の跡
if(W==='ken'&&(cur==='parry'||cur==='parryB')&&!dead){const A=HA[cur],n=A.indexOf(curF),h=cur==='parry'?1:0;for(let i=Math.max(1,n-3);i<=n;i++){const a=hpos(h,A[i-1]),b=hpos(h,A[i]),c=[hx,hy-128*hs2],ra=Math.hypot(a[0]-c[0],a[1]-c[1]),rb=Math.hypot(b[0]-c[0],b[1]-c[1]),ta=Math.atan2(a[1]-c[1],a[0]-c[0]);let d=Math.atan2(b[1]-c[1],b[0]-c[0])-ta;if(d>Math.PI)d-=6.2832;if(d<-Math.PI)d+=6.2832;for(let j=0;j<26;j++){const u=j/26,T_=ta+d*u,r=ra+(rb-ra)*u,w=(1-(n-i+1-u)/4)*5;if(w>0&&(w>2||j%2))px(c[0]+Math.cos(T_)*r-w/2,c[1]+Math.sin(T_)*r-w/2,w,w,w>3.4?'#fff':'#c3d6f5')}}}
// 刻印
if(W==='kama'&&!dead){const n=ch!==null&&op?gatherN(t-ch):0;for(let i=0;i<seals;i++){const a=-Math.PI/2+i/capS()*Math.PI*2+TT*.5,on=i<n;let x=ex+Math.cos(a)*30,y=ey+Math.sin(a)*24;if(on){const q=clamp((t-ch-.05-.15*(i+1))/.1);x+=(bx+26-x)*q;y+=(by-30-y)*q}cross(x,y,on||full3()?4:3,on||full3()&&Math.floor(TT*8)%2?'#fff':'#c9a8ff');cross(x,y,1,'#6b35d6')}}
// 呪い: 敵の体に広がる紋
if(lv('shi')&&!dead)for(let i=0;i<curse;i++){const a=i*2.4,r=5+i*1.6;px(ex+Math.cos(a)*r-1,ey+8+Math.sin(a)*r*1.3-1,3,3,i%2?'#1a0422':'#c04dff')}
// 花びら: 光る0.3秒前に刃の前を横切る
if(fl&&ch!==null)fl.forEach(([a,l,k])=>{const cx=bx-20,cy=by-58,q=(t-(a-.3))/.3;if(q>=-.3&&q<=1){const c=k?'#fff':'#ff9fc4';for(let j=0;j<3;j++){const e=q-j*.13;if(e<-.3)continue;const x=cx-52+e*90,y=cy-34+e*38+Math.sin(e*8+j)*5,z=j?.6:1;px(x-5*z,y-2*z,11*z,5*z,c);px(x-3*z,y-4*z,6*z,9*z,c);px(x-1,y,3*z,2*z,'#ff5c96')}}
if(t>=a&&t<=a+l){const r=34;line(cx-r,cy-r*.9,cx+r,cy+r*.9,9,'#ff9fc4');line(cx-r,cy-r*.9,cx+r,cy+r*.9,5,'#fff');px(cx-r,cy-1,r*2,2,'#fff');px(cx-1,cy-r,2,r*2,'#fff');px(cx-6,cy-6,12,12,'#fff')}});
if(W==='katana')for(let i=0;i<own;i++){const a=TT*1.5+i*2.1,x=bx+Math.cos(a)*42,y=by-62+Math.sin(a)*14,c=own>2&&Math.floor(TT*8)%2?'#fff':'#ff9fc4';px(x-4,y-1,9,3,c);px(x-1,y-4,3,9,c);px(x-3,y-3,7,7,c);px(x-1,y-1,3,3,'#ffd23f')}
if(W==='taiken'){bl+=((cur==='idle'?1:0)-bl)*Math.min(1,rd*10);for(let i=0;i<own;i++){const a=TT*2+i*2.1,x=(bx+Math.cos(a)*34)*(1-bl)+(bx+(47+i*28)*hs2)*bl,y=(by-62+Math.sin(a)*12)*(1-bl)+(by+(i*18.5-3)*hs2)*bl;for(let k=0;k<5;k++){const h=(TT*3+k*.2+i*.3)%1,w=(own>2?7:5)*(1-h);px(x-w/2+Math.sin(TT*9+k)*1.5,y-h*(own>2?20:12)-w/2,w,w,h<.3?'#fffbe6':h<.6?'#ffd23f':'#ff7a2b')}}}
floorLotus();
// 拳: 決め技の溜めで気が集まる。連環の数は右端に
if(W==='ken'&&ch!==null&&knee){const c=clamp((t-ch)/FULL),a=hpos(0),b=hpos(1),x=(a[0]+b[0])/2,y=(a[1]+b[1])/2;if(!kv)lotusFx(x,y,8+c*22,TT*2,.95,.5,1);for(let i=0;i<7;i++){const q=(TT*2+i*.37)%1,z=i*2.4;px(x+Math.cos(z)*52*(1-q),y+Math.sin(z)*44*(1-q),2,2,i%2?'#ffe296':'#96d6ff')}}
kcT+=rd;const KE=$('kc');kcU-=rd;if(KE)KE.style.display=W==='ken'&&kc>0&&(scene==='fight')?'block':'none';if(W==='ken'&&kc>0&&KE){KE.className=kcU>0?'up':'';const G=['D','C','B','A','S','SS','SSS'][rank()],s=G+kc;if(KE.dataset.s!==s){KE.dataset.s=s;KE.innerHTML='<b>'+G+'</b><i>'+kc.toLocaleString()+'</i>'}const u=clamp(kcT/.4);KE.lastChild.style.transform=`scale(${1+1.1*Math.sin(Math.PI*u)*(1-u*.3)},1)`}
// 大剣の溜め: 刃の光が段階で増す
if(W==='taiken'&&ch!==null){const c=t-ch;for(let i=0;i<(c>=FULL?9:4);i++){const q=(TT*2.2+i*.37)%1,a=i*2.4;px(bx+Math.cos(a)*(60*(1-q)),by-30+Math.sin(a)*(46*(1-q)),c>=FULL?3:2,c>=FULL?3:2,c>=FULL?'#ffd23f':'#fff2b0')}}
for(let i=fx.length;i--;){const f=fx[i];f.t+=rd;const q=f.t/f.d;if(q>=1){fx.splice(i,1);continue}const v=1-q;
if(f.k==='vfx'&&f.t>=0){const[o,w,h,n]=VFX.m[f.n],[u,z]=pr3(.15,1.6,.45);g.save();g.translate(Math.round(u*rw),Math.round((1-z)*rh));g.rotate(f.r*Math.PI/2);if(f.f)g.scale(-1,1);g.imageSmoothingEnabled=false;g.drawImage(vI,o+Math.min(n-1,Math.floor(q*n))*w,0,w,h,-w/2,-h/2,w,h);g.restore()}
// 飛び散って落ちる火の粉: 白→黄→橙(赤は攻撃の合図なので使わない)
if(f.k==='spk'){const[u,z]=pr3(.15,1.6,.45),X=u*rw,Y=(1-z)*rh,at=(j,t)=>{const a=j*2.4+.3,p=150+(j*67%130),e=(1-Math.exp(-5*t))/5;return[X+(Math.cos(a)*p+f.f*45)*e,Y+(Math.sin(a)*p*.8-50)*e+150*t*t]};for(let j=0;j<30;j++){const l=.28+(j*37%30)/88,k=f.t/l;if(k>=1)continue;const[x,y]=at(j,f.t),[a,b]=at(j,Math.max(0,f.t-.035*(1-k*.6)));line(a,b,x,y,k<.3&&j%3===0?2:1,k<.35?'#fffbe6':k<.7?'#ffd23f':'#ff9a3a')}}
if(f.k==='star'){if(f.t<0)continue;const[ex,ey]=hpos(2);const R=(24+10*v)*f.n,w=3+3*v;for(const[a,b]of[[1,0],[0,1]]){line(ex-a*R,ey-b*R,ex+a*R,ey+b*R,w,'#ffe08a');line(ex-a*R*.8,ey-b*R*.8,ex+a*R*.8,ey+b*R*.8,w*.45,'#fff')}const r=R*.45;line(ex-r,ey-r,ex+r,ey+r,2,'#fff');line(ex-r,ey+r,ex+r,ey-r,2,'#fff');continue}
if(f.k==='thud'){const[u,z]=pr3(KP.x+KP.o,0,KP.z),X=u*rw,Y=(1-z)*rh,e=1-v*v*v;for(const[m,c,w]of[[1,'#ffd98a',5],[.72,'#fff',3]])arc(X,Y,(14+e*120)*m,0,6.283,w*v+1,c);for(let j=0;j<22;j++){const a=j*.571/2*2,r=18+e*(60+j*37%50);px(X+Math.cos(a)*r,Y+Math.sin(a)*r*.4-Math.sin(Math.PI*q)*(8+j*13%22),3*v+1,3*v+1,j%3?'#8f95b4':'#ffe9b8')}}
if(f.k==='ready'){const[kx,ky]=f.hand?hpos(2):W==='kama'?[ex,ey]:[bx,by-72];arc(kx,ky,44*v+10,0,6.28,3,WP[W].c);arc(kx,ky,64*v+6,0,6.28,2,'#fff')}
if(f.k==='toki'){if(tv){slash3('toki',q,f.t,f.n||1);continue}arc(ex-4,ey+6,58+q*10,-2.4+q*1.6,-.2+q*2.6,v*16+2,'#ff7a2b');arc(ex-4,ey+6,57+q*10,-2.3+q*1.6,-.3+q*2.6,v*8+1,'#ffd23f');arc(ex-4,ey+6,56+q*10,-2.2+q*1.6,-.4+q*2.6,v*3+1,'#fff')}
if(f.k==='bolt'){let x=ex+Math.sin(f.s)*10,y=0;for(let j=0;j<9;j++){const nx=ex+Math.sin(f.s+j*7+Math.floor(f.t*30))*16*(1-j/9),ny=(j+1)/9*(ey+10);line(x,y,nx,ny,v*5+1,'#7fd8ff');line(x,y,nx,ny,v*2+1,'#fff');x=nx;y=ny}}
if(f.k==='mark'){const r=30*v+4;arc(ex,ey,r,0,6.28,2,'#c9a8ff')}
if(f.k==='reap'){if(tv){slash3('reap',q,f.t,f.n||1);continue}arc(ex-6,ey+4,52+q*14,2.9+q*2.6,4.4+q*2.6,(4+f.n*1.6)*v+1,'#b79bff');arc(ex-6,ey+4,50+q*14,3+q*2.6,4.3+q*2.6,(2+f.n*.7)*v+1,'#fff')}
if(f.k==='clash'){for(let j=0;j<10;j++){const a=j*.63,r=12+q*44;line(ex+Math.cos(a)*r*.5,ey+16+Math.sin(a)*r*.4,ex+Math.cos(a)*r,ey+16+Math.sin(a)*r*.8,v*4,'#fff2b0')}}
if(f.k==='iai'){if(tv){slash3('iai',q,f.t,f.n||1);continue}line(ex-90,ey+34,ex+90,ey-14,v*7,'#ff9fc4');line(ex-90,ey+34,ex+90,ey-14,v*3,'#fff')}
if(f.k==='echo'){line(ex+44,ey-54,ex-38,ey+60,v*12,'#ffd23f');line(ex+44,ey-54,ex-38,ey+60,v*5,'#fff')}
if(f.k==='curse'){for(let j=0;j<14;j++){const a=j*.9,r=6+q*50;px(ex+Math.cos(a)*r,ey+Math.sin(a)*r,5*v+1,5*v+1,j%2?'#c04dff':'#3a0750')}}
if(f.k==='hana'&&f.t>.25){for(let j=0;j<26;j++){const a=j*2.4,r=(q-.3)*(30+j*3);px(ex+Math.cos(a)*r,ey+Math.sin(a)*r+q*20,5,3,j%3?'#ff9fc4':'#fff')}}
if(f.k==='hasu')hasuFx(f,q);
if(f.k==='lotus'){if(!f.p){const F=HA.hiji[8],[a,b]=hpos(f.s?3:2,F);f.p=[a+(ex-a)*.5,b+(ey+18-b)*.5];f.f=hpos(f.s?5:4,F)}const e=1-v*v*v;if(kv){if(!f.h){f.h=1;fx.push({k:'hasu',t:0,d:.9,r:f.r*.8,n:f.g?20:10,p:f.p})}warp(...f.p,12+e*f.r*.9,9*v+2,1+.45*v);continue}lotusFx(f.p[0],f.p[1],f.r*(.35+.65*e),q*.5,.95,v,1);if(f.g){lotusFx(f.f[0],f.f[1],f.r*.7*(.3+.7*e),-q*.4,.3,v,0)}}
if(f.k==='hitk'){if(!f.p){const h=hpos(f.h,HA.rush[SQ[f.s-1]*3+1]);if(f.nw)f.w=hpos(f.h,HA.rush[SQ[f.s-1]*3]);f.p=[h[0]+(ex-h[0])*.6+Math.sin(f.s*5)*5,h[1]+(ey+(SQ[f.s-1]===2?95:SQ[f.s-1]===1?-25:f.h===5?20:4)-h[1])*.6+Math.cos(f.s*3)*5];f.o=h}const[x,y]=f.p,b=f.h===5?1.6:1.1;if(f.w){const[a,c]=f.w,[d,e]=f.o,mx=(a+d)/2+(e-c)*.35+(f.h===5?26:14),my=(c+e)/2+(f.h===5?20:10);for(let i=0;i<=40;i++){const u=i/40;if(u<q*.9)continue;const z=1-u,X=a*z*z+2*mx*z*u+d*u*u,Y=c*z*z+2*my*z*u+e*u*u,w=u*v*(f.h===5?11:8)+1;px(X-w/2,Y-w/2,w,w,u>.72?'#fff':u>.4?'#bfe6ff':'#5c8cf0')}}if(f.nw&&q<.6){const T_=(1-q)*(f.h===5?1.25:1);for(let i=0;i<9;i++){const a=i*.698+f.s*.7,r=(i%2?17:27)*T_;for(let k=0;k<r;k+=1.5){const w=(1-k/r)*9*T_;px(x+Math.cos(a)*k-w/2,y+Math.sin(a)*k-w/2,w,w,k<r*.45?'#fff':'#ffd84a')}}}line(...f.o,x,y,v*5*b,'#96d6ff');line(...f.o,x,y,v*2*b,'#fff');for(let i=0;i<8;i++){const a=i*.785+f.s,r=(5+q*15)*b;line(x+Math.cos(a)*r*.5,y+Math.sin(a)*r*.5,x+Math.cos(a)*r,y+Math.sin(a)*r,v*3,i%2?'#ffe296':'#fff')}}
if(f.k==='fin_ken'){for(let j=0;j<3;j++){const q2=clamp(q*1.5-j*.16);if(q2>0&&q2<1)warp(f.p?f.p[0]:ex,(f.p?f.p[1]:ey)-22-q2*26,14+q2*(78+j*16),(1-q2)*10+2,1+.45*(1-q2))}for(let j=0;j<16;j++){const a=-3.05+j*.198,r=30+q*110,X=f.p?f.p[0]:ex,Y=(f.p?f.p[1]:ey)-16;line(X+Math.cos(a)*r*.6,Y+Math.sin(a)*r*.6,X+Math.cos(a)*r,Y+Math.sin(a)*r,v*6,j%3?'#cfe9ff':'#fff')}if(!f.p)f.f=hpos(4,HA.strike[3]),f.p=[ex,ey+16];const e=1-v*v*v;warp(...f.p,20+e*90,14*v+2,1+.5*v);if(kv){if(!f.h){f.h=1;fx.push({k:'hasu',t:0,d:1.25,r:88,n:40,p:f.p})}}else{lotusFx(...f.p,40+e*70,q*.6,.95,v,1);lotusFx(...f.p,20+e*42,-q*.8,.95,v,1);lotusFx(...f.f,30+e*80,q*.4,.3,v,1)}if(q<.3)px(0,f.p[1]-7*(1-q/.3),rw,14*(1-q/.3),'#fff')}
if(f.k==='fin_taiken'){const w=(q<.15?q/.15:v*1.15)*34;px(ex-w/2,0,w,ey+58,'#ffd23f');px(ex-w/4,0,w/2,ey+58,'#fffbe6');for(let j=0;j<7;j++){const s=(j-3)*1;line(ex,ey+58,ex+s*32*Math.min(1,q*4),ey+58+16*Math.min(1,q*4)+Math.abs(s)*-3,v*4+1,'#fff2b0')}}
if(f.k==='fin_katana'){const a=f.t>.38;if(a){const o=1-(f.t-.38)/.37;for(let j=0;j<6;j++){const y=rh*.18+j*rh*.085,s=j%2?1:-1;line(-8,y+s*46,rw+8,y-s*40,o*(j===2?7:4)+1,j===2?'#ff9fc4':'#c9b0ff');line(-8,y+s*46,rw+8,y-s*40,o*2+1,'#fff')}}else line(-4,ey+30,rw*Math.min(1,f.t/.06),ey-6,f.t<.12?3:0,'#fff')}
if(['guard','back','wall','issen','fin_tate'].includes(f.k)){tateFx(f,q,v,ex,ey);continue}
if(f.k==='shot'||f.k==='fin_juu'){juuFx(f,q,v,ex,ey);continue}
if(f.k==='fin_kama'){if(tv){slash3('fin',q,f.t,1);continue}const a=3.0+q*4.2;arc(ex-4,ey+6,74,a-2.2,a,v*16+2,'#6b35d6');arc(ex-4,ey+6,72,a-2,a,v*8+1,'#c9a8ff');arc(ex-4,ey+6,71,a-1.8,a,v*3+1,'#fff')}}}
// ---- 敵の動きと、1コマの進行
function enemy(dt){const SP=T()&&foe&&T().spr;const e=scene==='fight'||scene==='over';let arm=.3,lean=0,z=-2.2,yy=0,xs=0;const lf=chain&&live()&&!op&&!knee&&isFinite(chain.hit)?chain.hit-t:9;left=lf;const act=lf<9&&chain.red&&lf<chain.dur,fake=lf<9&&chain.feint&&lf<.65&&lf>.28;
if(lf<9&&lf<chain.dur){if(lf>.14){arm=lf>chain.dur*.55?1.8:2.9;lean=-.15}else{arm=1;lean=.35;z=-1}if(chain.free&&lf>.14){arm=3;z=-1.8}if(fake){arm=1.5;lean=.1}}
else if(lf<9){xs=Math.sin(t*1.7)*.2;arm=.35+.18*Math.sin(t*2.3);lean=.05*Math.sin(t*1.9);z=-2.2+.12*Math.sin(t*1.1);if(T().fe&&Math.sin(t*2.9)>.93)arm=1.4}   // にらみ合い: 横へにじり寄り、構え直す
if(t<stun){arm=-.2;lean=-.75;z=-2.9}
if(op){const u=(t-op.t0)/op.D;if(u<.33){arm=-.3;lean=-.55+.3*u;z=-2.7}else if(u<.66){arm=.5;lean=.25;z=-2.4}else{const l=op.t0+op.D-t;arm=l>.1?3.05:1.2;lean=l>.1?-.2:.3;z=l>.1?-1.8:-1.1}}
if(knee||fin&&fin.s<2){arm=.05;lean=.65;z=-1.8;yy=-.75;zoom=Math.max(zoom,.6)}
if(dead||fin&&fin.s===2){arm=-.8;lean=-.9;z=-3.2}
if(act)yy=-.25;E.position.y+=(yy-E.position.y)*Math.min(1,dt*10);const ws=act?-chain.dir:1,sw=act&&lf<.14,e1=1-Math.exp(-dt*(sw?35:13));if(act&&!sw){arm=fake?3.2:3.9;lean=-.1}
armR=armR+(arm-armR)*Math.min(1,dt*(op||t<stun||lf>=(chain?chain.dur:0)?14:40));twist+=((act?(sw?-.35:.25)*ws:0)-twist)*e1;ea.position.x+=(ws*.75-ea.position.x)*e1;E.position.x+=((act?(sw?.15:-.25)*ws:xs)-E.position.x)*e1;ea.rotation.z+=((act?(sw?-.2:.32)*ws:0)-ea.rotation.z)*e1;
const hot=act&&lf<chain.dur-.25,sg=op&&op.t0+op.D-t<.2;blade.material.color.set(hot?'#ff2b2b':sg?'#fff':'#8f86b8');blade.material.emissive.set(hot?'#a00000':sg?'#888':'#000');eb.rotation.y=twist;ea.rotation.x=-armR;eb.rotation.x+=(lean-eb.rotation.x)*Math.min(1,dt*30);E.position.z+=(z-E.position.z)*Math.min(1,dt*20);
knight(dt,SP,lf,fake,act,ws);
const ring=$('ring'),aim=$('aim');v3.set(0,1.9,-1.4).project(C);const x=(v3.x+1)/2*innerWidth,y=(1-v3.y)/2*innerHeight,kl=W==='ken'&&op&&live()?op.t0+op.D-.05-t:9,show=kl<9||lf<9&&lf<chain.dur&&lf>-.2;ring.style.borderWidth=kl<.15?'7px':'';[[ring,70+(kl<9?Math.max(0,kl):fake?.55:Math.max(0,lf))/(kl<9?op.D:chain?chain.dur:1)*200],[aim,70]].forEach(([q,d])=>{q.style.display=show?'block':'none';if(show){q.style.width=q.style.height=d+'px';q.style.left=x-d/2+'px';q.style.top=y-d/2+'px'}});if(show&&kl>8&&chain.red&&!chain.cued){chain.cued=true;beep(1200,.22,'triangle',.18)}}
let ownS='';
//FOE
function hud(){const on=scene==='fight'||scene==='over';['top','bot','cfg','own'].forEach(k=>$(k).style.visibility=on?'visible':'hidden');if(scene!=='fight'&&CF_())document.body.classList.remove('cfg');if(!on||!foe)return;$('hp').style.width=$('hpu').style.width=hp/mh*100+'%';$('hp').parentNode.classList.toggle('low',hp/mh<.3);const po=knee?clamp((knee.t0+LIM-t)/LIM):br/foe.pz;$('br').style.width=po*100+'%';$('br').parentNode.classList.toggle('hot',!!knee||po>.8);$('eh').style.width=$('ehu').style.width=ehp/foe.max*100+'%';     // 体勢は中央から左右へ満ちる。膝をついている間は、残り時間として縮む
const G=W==='tate'?W:W==='juu'?W+pk+mag.join('')+':'+fbN():W+gval()+'/'+gmax();if(ownS!==G){ownS=G;$('own').className=W+(full3()?' full':'');$('own').innerHTML=W==='juu'?Array.from({length:mcap()},(_,i)=>`<i class="${i<mag.length?'on':''}${mag[i]>1?' p':''}${i<fbN()?' l':''}${pk==='san'?' s':''}"></i>`).join(''):W==='tate'||W==='ken'&&pk!=='nai'?'':'<b>'+(full3()?{taiken:'闘気解放',katana:pk==='hana'?'花':'満開',kama:'刈り時',ken:'勁 満ちる'}[W]:{taiken:'闘気',katana:'花',kama:'刻印',ken:'勁'}[W])+'</b>'+Array.from({length:gmax()},(_,i)=>`<i class="${i<gval()?'on':''}"></i>`).join('')}
const q=[...Object.keys(GOD).filter(lv).map(k=>GOD[k][0]+lv(k))].join('　');if($('stock').textContent!==q)$('stock').textContent=q;
if(knee){$('msg').textContent='';msgT=0}}
let lastN=performance.now();
for(const k in FOE_N)TY[k].name=FOE_N[k];
function frame(now){if(!window.__stopLoop)requestAnimationFrame(frame);let dt=Math.min(.05,(now-lastN)/1000);lastN=now;if(hw&&!window.__stopLoop)return;seCut();const wr=stop>0?1:jdRate();rd=dt*wr;TT+=dt*wr;if(msgT>0){msgT-=dt;if(msgT<=0)$('msg').textContent=''}$('fl').style.opacity=Math.max(0,$('fl').style.opacity-dt*4);
const real=dt;if(stop>0){stop-=dt;dt=0}else if(slo>0){slo-=real;dt*=.3}else if(t<poke)dt*=jdRate();if(CF_())dt=0;if(dt)step(dt);opTick(real);jdTick(real);
el+=(cur.startsWith('strike')||cur==='land'||cur.startsWith('hiji')||W==='ken'&&(cur.startsWith('dodge')||cur.startsWith('parry')))&&el<.10?real:dt;if(W==='katana'&&cur==='strike'&&el>=.545&&!noto){noto=1;se('noto')}else if(cur!=='strike'||el<.5)noto=0;motes.forEach((m,i)=>{m.position.y=(m.position.y+dt*(.15+i%5*.04))%5});side*=Math.exp(-dt*5);enemy(dt);if(ch!==null)shake=Math.max(shake,Math.min(1,(t-ch)/FULL)*.03);
sparks.forEach(s=>{s.m.position.addScaledVector(s.v,dt);s.life-=dt;if(s.life<=0)S.remove(s.m)});for(let i=sparks.length;i--;)if(sparks[i].life<=0){sparks[i].m.geometry.dispose();sparks[i].m.material.dispose();sparks.splice(i,1)}
zoom*=Math.exp(-dt*3);shake*=Math.exp(-dt*9);const far=C.aspect<.7?.6:0,j=()=>(Math.random()-.5)*shake;if(punch>0)punch-=real/(punch>.55?.22:.13);const u=clamp(punch*1.8);C.fov=50-9*u*u*(3-2*u);C.updateProjectionMatrix();C.position.set(1.05-zoom*.3+j(),2.05-zoom*.25+j(),4.1-zoom*.7+far);C.lookAt(.15,1.25,-.6);hud();draw()}
window.onerror=(m,u,l)=>{$('msg').style.fontSize='14px';$('msg').textContent='エラー: '+m+' ('+l+')';msgT=1e9};
panel('menu');requestAnimationFrame(frame);(async()=>{for(const k in HERO)await blob(HERO[k].src).catch(()=>{})})();     // 選んでいる間に、残りの子の絵も裏で順に読む
