// 武器ごとの操作の違いを試すページの中身(仕様は docs/spec.md)。場面・敵の体・音は本編から写し、判定と進行はここで持つ
const QS=new URLSearchParams(location.search);
P.visible=false;
let t=0,hp=100,ehp=1,br=0,stop=0,shake=0,zoom=0,msgT=0,lock=0,side=0,scene='menu',combo=0;
let chain=null,left=9,op=null,ch=null,knee=null,fin=null,wait=0,resist=0,breath=0,stun=0,held=false,down=null,soft=null,softT=0,seals=0,own=0,curse=0,echo=null,dead=0,safe=false;
let W=null,pk='',god={},no=0,foe=null,stat=null,armR=.3,twist=0,face=0;
let mh=100,list=null,buf={pow:1,own:1,hurt:1,gap:1};
const D0=[1.2,1,.85,.75],LIM=2,FULL=.6,pink2='#ff4d8d',rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const WP={
taiken:{name:'大剣',who:'聖騎士',word:'粘る',c:'#ffd23f',tech:'聖絶一閃',how:'長押しで溜め、斬られる直前に離すと「粉砕」。パリィと粉砕で闘気が溜まり、満タンの溜め攻撃は強くなる',tip:'敵の刃が動いた瞬間に離すと粉砕',
 pk:{funsai:['粉砕','粉砕が決まるたび、すぐ次の反撃に入れる。続けるほど敵の立て直しが早くなる'],chikusei:['蓄勢','闘気が満タンなら、浅い溜めでも解放できる'],zankyo:['残響','斬った後、光の斬撃が遅れてもう一度走る']}},
katana:{name:'刀',who:'異端の巫女',word:'見切る',c:'#ff9fc4',tech:'時空断ち',how:'長押しで構える。花びらが刃の前を横切ったら、0.3秒後に刃が光る。その瞬間に離すと花が咲き、3枚咲くと次の一閃が強くなる',tip:'花びら → 0.3秒 → 光ったら離す',
 pk:{miokuri:['見送り','光が2度来る。2度目は強いが、斬られる直前'],shingan:['心眼','JUSTパリィのたび、次の光が長くなる'],hana:['花散らし','3枚目が咲いた瞬間、花が一斉に散って大ダメージ']}},
kama:{name:'大鎌',who:'死を司る聖女',word:'避けて刈る',c:'#b79bff',tech:'魂刈り',how:'回避すると敵に刻印が付く(最大5)。長押しで刻印を集め、離すと集めた分だけ重く刈る',tip:'白もスワイプで避けて刻む。長押しで集めて刈る',
 pk:{shukaku:['大収穫','刻印の上限が8になり、5つ以上刈ると威力が跳ねる'],kyumei:['吸命','刈った数だけ体力が戻る'],mai:['死の舞','JUSTパリィでも刻印が付く']}}};
const GOD={fudo:['不動','溜めている間に斬られても止まらない。受けるダメージは半分','#ff8a3d'],rai:['雷神','JUSTパリィと赤のJUST回避で雷が落ちる','#7fd8ff'],hou:['豊穣','最大まで溜めて放つと重くなり、体力も少し戻る','#8fe08a'],shi:['死神','攻撃を当てると呪いが貯まり、8つで弾ける','#c04dff']};
const TY={omo:{name:'重装の戦士',spr:'omo',c:'#4a1f4f',s:1.18,n:[1,2],d:[1.4,1.2],f:[.85,1],dm:28,ma:[1,2.2]},ren:{name:'連撃の剣士',spr:'ren',c:'#0f6b6b',s:.92,n:[3,4],d:[.85,.75],f:[.42,.52],dm:14,ma:[.4,.9]},mou:{name:'亡者の兵',spr:'mou',c:'#0f6b6b',s:.92,n:[3,4],d:[.85,.75],f:[.42,.52],dm:14,ma:[.4,.9]},gen:{name:'幻惑の騎士',spr:'gen',c:'#8a1c3c',s:1,n:[1,3],d:[1.3,1.1],f:[.8,.95],dm:20,ma:[.3,2.4],fe:1},sei:{name:'精鋭 三相の騎士',spr:'kisi',c:'#b08a2a',s:1.22,n:[2,4],d:[1.2,.85],f:[.45,.95],dm:24,ma:[.5,1.8],fe:1,el:1}};
const FOES=[['omo',50,30],['ren',90,75],['gen',110,90],['omo',140,110],['mou',170,140],['gen',200,165],['sei',340,280]];
// ---- 判定と進行
const T=()=>TY[foe?foe.k:'omo'],lv=k=>god[k]||0,capS=()=>pk==='shukaku'?8:5;
const live=()=>scene==='fight'&&!fin&&!dead;
// 固有ゲージ: 大剣=闘気(パリィ1・粉砕2、満タンの次の溜め攻撃で解放)、刀=花(光で1枚咲き、外すと1枚散る)、大鎌=刻印
const gval=()=>W==='kama'?seals:own,gmax=()=>W==='kama'?capS():3,full3=()=>gval()>=gmax();
function gain1(n){const a=own;own=clamp(own+n,0,3);if(own===3&&a<3)ready1()}
function ready1(){fx.push({k:'ready',t:0,d:.5});beep(1040,.12,'triangle',.16);setTimeout(()=>beep(1560,.3,'triangle',.16),90)}
function begin(w,p){W=w;pk=p;god={};no=-1;stat={just:0,good:0,dodge:0,hurt:0,loops:0,ctr:0,hit:0,t0:t,best:0,kills:0};hp=mh=100;buf={pow:1,own:1,hurt:1,gap:1};run=null;list=FOES;seals=own=0;loadHero(w);if(mode==='week'){startWeek();return}scene='fight';nextFoe()}
function nextFoe(){no++;held=false;const[k,h,z]=list[no];foe={k,max:h,pz:z,ph:0,sc:run?run.day:no};ehp=h;br=0;curse=0;combo=0;seals=0;dead=0;fin=knee=op=echo=null;ch=null;resist=0;stun=0;side=0;eb.children[0].material.color.set(T().c);ea.children[0].material.color.set(T().c);E.scale.setScalar(T().s);E.position.set(0,0,-2.2);say((list.length>1?(no+1)+'/'+list.length+'　':'')+T().name,1.5);newChain(1.4)}
function newChain(w){op=null;ch=null;resist=0;const e=T(),pt=e.pat&&pick(foe.ph&&e.pat2||e.pat),n=pt?pt.length:Math.round(rnd(...e.n)),sg=Math.random()<.5?-1:1;wait=w===undefined?rnd(...e.ma)*(no===0?.7:1):w;chain={n,i:0,clean:true,just:0,par:0,pt,sg};atk(pt?pt[0][1]:pick(e.d),wait)}
function atk(d,w,free){const e=T(),q=!free&&chain.pt&&chain.pt[chain.i],red=q?q[0]==='r':!free&&Math.random()<.3;if(red)d=Math.max(d,.85);chain.red=red;chain.dir=q&&q[2]?q[2]*chain.sg:Math.random()<.5?-1:1;chain.dur=d;chain.hit=t+w+d;chain.cued=false;chain.free=!!free;chain.feint=!free&&!!e.fe&&d>.7&&Math.random()<.6;soft=null;$('ring').style.borderColor=red?'#ff2b2b':'#fff'}
function done(){const c=chain;c.i++;if(c.i<c.n)atk(c.pt?c.pt[c.i][1]:pick(T().f),c.pt?.08:.15);else{stat.loops++;if(c.clean)openUp();else newChain(rnd(.5,1.1))}}
function openUp(k=0){resist=k;op={t0:t,D:D0[Math.min(k,3)]*buf.gap,k};chain.hit=Infinity;ch=null;fl=null}
// 花びら→0.3秒→光。間に合わない構えでは光らない
let fl=null;
function charge(){if(ch!==null)return;ch=t;go('charge');if(W==='katana'&&op){const end=op.t0+op.D,len=Math.min(.25,.15+(pk==='shingan'?.03*chain.just:0)),two=pk==='miokuri',lim=end-.05-len-(two?.36:0),a=t+.34,b=Math.min(t+.75,lim);fl=[];if(b>=a)fl.push([rnd(a,b),len,0]);if(two&&end-.19>t+.3)fl.push([end-.19,.15,1])}}
const inFlash=()=>fl&&fl.find(([a,l])=>t>=a-.035&&t<=a+l+.045);
const near=()=>op&&op.t0+op.D-t<=.2;
function gauge(p){br=Math.min(foe.pz,br+p);if(br>=foe.pz&&ehp>0&&!knee){knee={t0:t};op=null;ch=null;chain.hit=Infinity;stop=.3;shake=.2;beep(150,.6,'sawtooth',.2);return true}return !!knee}
function harm(d,o={}){d=Math.round(d);if(d<=0||ehp<=0)return;ehp=Math.max(0,ehp-d);stat.best=Math.max(stat.best,d);num(d,o.c||'#fff',o.big);if(!knee&&!o.fin)gauge(d/foe.max*foe.pz*1.5);if(o.cu&&lv('shi'))cursed(o.cu);if(ehp<=0)kill()}
function cursed(n){curse+=n;if(curse>=8){curse-=8;burst(40,'#c04dff');beep(180,.4,'sawtooth',.2);fx.push({k:'curse',t:0,d:.5});const d=12+6*lv('shi')+foe.sc*3;harm(d,{c:'#d98aff',big:1})}}
const bolt=()=>{if(!lv('rai')||ehp<=0)return;fx.push({k:'bolt',t:0,d:.28,s:Math.random()*99});beep(2600,.12,'square',.08);beep(90,.35,'sawtooth',.16);harm(4+3*lv('rai')+foe.sc,{c:'#9fe4ff'})};
function kill(){if(dead)return;stat.kills++;dead=t+1.5;fin=knee=op=null;ch=null;chain.hit=Infinity;stop=.3;shake=.22;zoom=1.4;burst(90,pink2);beep(2200,.6);beep(90,.8,'sawtooth',.25);say('撃破！',1.5)}
function hurt(why,mul=1){const e=T();stat.hurt++;combo=0;const d=e.dm*mul*buf.hurt;hp=hp>=30&&d>=hp?1:Math.max(0,hp-d);if(safe)hp=Math.max(hp,1);br=Math.max(0,br-foe.pz*.1);shake=.18;beep(120,.3,'sawtooth',.2);say(why,.8)}
function struck(why){hurt(why);go('hit');if(!hp){scene='over';say('敗北',1e9);setTimeout(()=>panel('over'),900);return}chain.clean=false;if(chain.free){newChain(rnd(.5,1))}else done()}
function parry(just){combo++;stat[just?'just':'good']++;chain.par++;if(just)chain.just++;stop=just?.16:.07;shake=just?.12:.05;zoom=just?1:.4;punch=just?1:0;flip^=1;go(flip?'parry':'parryB');burst(just?34:14,just?'#ffd23f':'#fff');$('fl').style.opacity=just?.5:.18;say((just?'JUST!':'GOOD')+(combo>1?' ×'+combo:''));beep(just?1800:900,.18);beep(just?2600:500,.3,'triangle');
if(W==='taiken')gain1(1);if(just&&pk==='mai')mark(1);if(lv('shi'))cursed(1);if(just)bolt();if(ehp>0&&!gauge(just?14:8))done()}
function mark(n){const a=seals;seals=Math.min(capS(),seals+n);if(seals>a){fx.push({k:'mark',t:0,d:.35,i:seals-1});beep(520,.16,'triangle',.14);if(seals===capS())ready1()}}
function dodge(dir){if(!live()||op||knee||t<lock&&!soft)return;const soft0=soft;soft=null;lock=0;const d=soft0==='hold'?hold0:Math.abs(t-chain.hit);if(chain.red&&dir!==chain.dir){lock=t+.35;say('逆!',.4);beep(250,.1,'sine');return}
if(d<.24){const p=d<.09;side=dir*1.1;go(dir>0?'dodgeR':'dodgeL');stat.dodge++;say(p?'JUST回避!':'回避');beep(700,.25,'triangle',.2);zoom=p?1:.4;stop=p?.14:.05;if(W==='kama')mark(1);if(chain.red&&p){bolt();if(ehp<=0||gauge(15))return}done()}else{lock=t+.35;beep(250,.1,'sine')}}
// 反撃: 勝ち負けは離した瞬間に決まる
function release(){if(ch===null)return;const h=t-ch;if(knee){finish(h>=FULL);return}if(!op){ch=null;return}
const clash=near(),full=h>=FULL,late=clash;let d=full?22:7,name=full?'渾身の一撃!':'反撃',big=full,again=false,hit=false,gath=0;ch=null;stat.ctr++;
if(W==='taiken'){const go3=own>=3&&(full||pk==='chikusei');d=full||go3?18:7;if(full&&clash){d=26;name='粉砕!!';hit=true;again=pk==='funsai'}if(go3){d+=14*buf.own;own=0;name=hit?'闘気粉砕!!':'闘気解放!!';big=true;fx.push({k:'toki',t:0,d:.45})}else if(hit)gain1(2);if(pk==='zankyo')echo={t:t+.38,d:full||go3?(hit?6:12):4}}
else if(W==='katana'){const f=inFlash(),was=fl&&fl.some(q=>t>q[0]+q[1]);d=f?(f[2]?38:26):was?14:7;if(f){name=f[2]?'見送り一閃!!':'一閃!!';hit=big=true;if(pk==='hana'){gain1(1);if(own>=3){own=0;fx.push({k:'hana',t:0,d:.7});echo={t:t+.3,d:40*buf.own,hana:1};name='花散らし!!'}}else if(own>=3){own=0;d+=16*buf.own;name=f[2]?'見送り満開!!':'満開一閃!!';fx.push({k:'hana',t:.2,d:.7})}else gain1(1)}else{name=was?'遅い!':'早い!';own=Math.max(0,own-1);big=false}}
else{gath=gatherN(h);d=10+buf.own*(10*gath+(pk==='shukaku'&&gath>=5?16:0));seals-=gath;name=gath?gath+'つ刈り!':'反撃';big=gath>=3;hit=gath>=capS();if(gath)fx.push({k:'reap',t:0,d:.4,n:gath});if(pk==='kyumei'&&gath)heal(Math.min(12,gath*3))}
if(hit)stat.hit++;
if(lv('hou')&&(W==='kama'?gath>=5:W==='katana'?hit:full)){d=W==='kama'?d+10*lv('hou'):d*(1.2+.1*(lv('hou')-1));heal(3+2*lv('hou'))}
d*=buf.pow;go('strike');burst(big?50:12,big?pink2:'#fff');stop=hit?.24:big?.18:.06;shake=big?.18:.05;zoom=big?1.3:.3;$('fl').style.opacity=big?.45:.1;beep(big?400:700,big?.45:.15,'sawtooth',.2);if(clash){beep(1500,.2,'square',.1);fx.push({k:'clash',t:0,d:.3})}if(hit&&W==='katana')fx.push({k:'iai',t:0,d:.32});say(name,.8);
stun=t+(hit||clash?.55:.35);const k=op.k;op=null;fl=null;chain.hit=Infinity;harm(d,{big,cu:2});
if(ehp<=0||knee)return;if(again)openUp(k+1),op.t0=t+.12;else newChain(rnd(.45,.6)+rnd(...T().ma)*.7)}
const gatherN=h=>Math.min(seals,Math.max(0,Math.floor((h-.05)/.15)));
function heal(n){if(hp>=mh)return;hp=Math.min(mh,hp+n);num('+'+Math.round(n),'#7dffb0',0,1)}
function slashed(){const k=op.k;if(ch!==null){if(W==='kama')seals=Math.max(0,seals-1);if(lv('fudo')){hurt('耐えた!',.5/(1+.35*(lv('fudo')-1)));if(!hp){ch=null;struckEnd();return}stop=.1;const h=ch;op={t0:t-.12,D:D0[Math.min(k+1,3)]*buf.gap+.12,k:k+1};if(W==='katana'){ch=null;charge();ch=h}return}ch=null;op=null;fl=null;chain={n:1,i:0,clean:false,just:0,par:0,hit:t,dur:1,red:false,free:true};struck('離し遅れ！')}}
function struckEnd(){scene='over';say('敗北',1e9);setTimeout(()=>panel('over'),900)}
// 決め技(短縮版): 名前と目元が横切り、いつもの溜め攻撃に武器ごとの効果を重ねる
function finish(full){ch=null;if(!full){knee=null;br=0;go('strike');say('反撃',.6);burst(12,'#fff');stop=.06;stun=t+.35;chain.hit=Infinity;harm(7);if(ehp>0&&!knee)newChain(rnd(.6,1));return}
knee=null;fin={t:0,s:0};$('cut').style.setProperty('--w',WP[W].c);$('cutn').textContent=WP[W].tech;$('cuti').src=CUTS[W];cut();beep(2600,.2,'sine',.08);$('msg').textContent='';msgT=0}
function stepFin(dt){fin.t+=dt;if(!fin.s&&fin.t>.42){fin.s=1;go('strike');beep(1500,.2,'sawtooth',.1);fx.push({k:'fin_'+W,t:0,d:W==='katana'?.75:.6});if(W!=='katana'){boom()}}if(fin&&fin.s===1&&W==='katana'&&fin.t>.80)boom();if(fin&&fin.s===2&&fin.t>1.15){fin=null;if(ehp>0){br=0;foe.ph++;if(T().pat2&&foe.ph===1){say('主が本気になった',1.3);shake=.2;eb.children[0].material.color.set('#c01818');beep(70,.9,'sawtooth',.2)}newChain(1.5)}}}
function boom(){fin.s=2;$('fl').style.opacity=.7;shake=.26;zoom=1.5;burst(80,WP[W].c);beep(90,.7,'sawtooth',.25);beep(2200,.4);const d=T().el?foe.max*.5:foe.max;const f=fin;harm(d,{big:1,fin:1,c:'#ffd23f'});if(ehp>0)fin=f}
function step(dt){t+=dt;if(!live()&&!fin){if(dead&&t>dead&&scene==='fight'){dead=0;foeDone()}return}
if(fin){stepFin(dt);return}
if(echo&&t>=echo.t){const e=echo;echo=null;if(e.hana){burst(50,'#ff9fc4');beep(1300,.3,'triangle',.14);shake=.12}else{fx.push({k:'echo',t:0,d:.3});beep(1100,.2,'sawtooth',.1)}harm(e.d,{big:!!e.hana,c:e.hana?'#ffb3d2':'#fff2b0',cu:1});if(ehp<=0||knee)return}
if(knee){if(ch===null&&held&&t>knee.t0+.35)charge();if(t>knee.t0+LIM){const c=ch!==null;knee=null;ch=null;br=foe.pz*.5;if(c)hurt('離し遅れ！'),go('hit'),hp||struckEnd();else say('立て直された！');if(hp)newChain(.8)}return}
if(op){if(ch===null&&held&&t>op.t0+.25&&t<op.t0+op.D-.35)charge();   // 最後のパリィを押し続けていたら、そのまま溜めに入る
if(t>=op.t0+op.D){if(ch!==null){slashed();return}   // 溜めていなければ、その斬りはいつものパリィと回避で受けられる
}
if(ch===null&&t>op.t0+op.D-.2){const e=op.t0+op.D;op=null;chain={n:1,i:0,clean:true,just:0,par:0};atk(.4,0,true);chain.hit=e;chain.dur=.4}return}
if(soft==='hold'&&t>=softT){tapped();return}
if(soft==='white'&&t>softT){soft=null;flip^=1;go('parry',.17);beep(300,.08,'sine')}
if(t>chain.hit+.24)struck(chain.red?'武器と反対へ！':'被弾')}
// ---- 入力
const btn=e=>e.target&&e.target.closest&&e.target.closest('.p,button');
let hold0=0;
function tapped(){soft=null;down=null;if(live()&&!op&&!knee)parry(hold0<.075)}
function press(x){held=true;if(!live())return;down=x===undefined?null:{x};if(knee){if(ch===null)charge();return}if(op){charge();return}
if(t<lock)return;if(chain.red){if(chain.hit-t<chain.dur)soft='red';return}const d=Math.abs(t-chain.hit);if(d<.16&&W==='kama'&&down){soft='hold';softT=t+.09;hold0=d;return}   // 大鎌は回避が主役: 触れてから0.09秒だけ、振るかどうかを待つ。判定は触れた時刻のまま
if(d<.16){down=null;parry(d<.075)}else{lock=t+.3;soft='white';softT=t+.15}}
function lift(){held=false;if(soft==='hold')tapped();down=null;if(soft==='red')say('スワイプ!',.4),beep(300,.1,'sine');else if(soft&&live()){go('parry',.17);beep(300,.08,'sine')}soft=null;if(scene==='fight')release()}
addEventListener('pointerdown',e=>{ac=ac||new(window.AudioContext||window.webkitAudioContext)();ac.resume();if(btn(e))return;e.preventDefault();press(e.clientX)});
addEventListener('pointermove',e=>{if(down&&Math.abs(e.clientX-down.x)>(W==='kama'?10:18)){const d=Math.sign(e.clientX-down.x);down=null;if(!op&&!knee)dodge(d)}});
['pointerup','pointercancel'].forEach(k=>addEventListener(k,e=>{if(!btn(e)||held)lift()}));
addEventListener('keydown',e=>{if(e.repeat)return;if(e.code==='Space'){if(scene==='fight')press();e.preventDefault()}if(e.code==='ArrowLeft')dodge(-1);if(e.code==='ArrowRight')dodge(1)});addEventListener('keyup',e=>{if(e.code==='Space')lift()});
addEventListener('blur',()=>{held=false;down=null});
// ---- 画面の文字
function say(s,d=.7){$('msg').textContent=s;msgT=d}
let numI=1;
function num(n,c,big,me){const e=document.createElement('div');e.className='num'+(big?' big':'');e.textContent=n;e.style.color=c;e.style.left=(me?30:50+(numI=-numI)*rnd(5,17))+'%';e.style.top=(me?62:40+rnd(-3,5))+'%';document.body.appendChild(e);setTimeout(()=>e.remove(),900)}
const card=(id,a,b,c,on)=>`<button class="card${on?' on':''}" data-id="${id}" style="--c:${c}"><b>${a}</b><span>${b}</span></button>`;
//WEEK
let sel='taiken',sel2='';
function panel(k,o){const p=$('panel');p.style.display='flex';p.className='p '+k;p.scrollTop=0;const on=(f)=>p.querySelectorAll('.card').forEach(x=>x.onclick=()=>f(x.dataset.id));
weekPanel(k,o,p,on);
if(k==='menu'){scene='menu';p.innerHTML='<h1>武器を選ぶ</h1><p>白い輪はタップで弾く。赤い輪は武器と反対へスワイプ。全部さばくと反撃の隙。体勢を満タンにすると決め技</p>'+Object.entries(WP).map(([i,w])=>card(i,`${w.name}<i>${w.word}</i>`,w.how,w.c,i===sel)).join('')+`<div class="row seg"><button data-m="week" class="${mode==='week'?'on':''}">1週間を守る</button><button data-m="rush" class="${mode==='rush'?'on':''}">7体と連戦</button></div><label class="chk"><input type="checkbox" id="safe" ${safe?'checked':''}> 練習（体力がなくならない）</label><div class="row"><button class="go" id="ok">決定</button></div>`;on(i=>{sel=i;safe=$('safe').checked;panel('menu')});p.querySelectorAll('[data-m]').forEach(x=>x.onclick=()=>{mode=x.dataset.m;safe=$('safe').checked;const y=p.scrollTop;panel('menu');p.scrollTop=y});$('ok').onclick=()=>{safe=$('safe').checked;sel2=Object.keys(WP[sel].pk)[0];panel('perk')}}
if(k==='perk'){p.innerHTML=`<h1>${WP[sel].name}の始めの権能</h1>`+Object.entries({...WP[sel].pk,none:['なし','素の武器だけで試す']}).map(([i,q])=>card(i,q[0],q[1],WP[sel].c,i===sel2)).join('')+'<div class="row"><button id="bk">戻る</button><button class="go" id="ok">出撃</button></div>';on(i=>{sel2=i;panel('perk')});$('bk').onclick=()=>panel('menu');$('ok').onclick=()=>{p.style.display='none';begin(sel,sel2)}}
if(k==='god'){const L=o.map(i=>card(i,`${GOD[i][0]}${lv(i)?`<i>${lv(i)}→${lv(i)+1}</i>`:''}`,GOD[i][1],GOD[i][2]));p.innerHTML=`<h1>異界の神の権能</h1><p>${run?'今夜を守り切った':FOES.length-no-1===1?'次は精鋭':'あと'+(FOES.length-no-1)+'体'}</p>`+L.join('');on(i=>{god[i]=lv(i)+1;if(run){dayDone();return}p.style.display='none';scene='fight';hp=Math.min(mh,hp+20);nextFoe()})}
if(k==='over'||k==='win'){const s=stat;p.innerHTML=`<h1>${k==='win'?(run?'1週間を守り切った':'守り切った'):run?(run.day+1)+'日目に敗北':'敗北'}</h1><p>${WP[W].name}・${pk==='none'?'権能なし':WP[W].pk[pk][0]}　${s.kills}体撃破　${Math.round(t-s.t0)}秒</p><dl><dt>JUST</dt><dd>${s.just}</dd><dt>GOOD</dt><dd>${s.good}</dd><dt>回避</dt><dd>${s.dodge}</dd><dt>被弾</dt><dd>${s.hurt}</dd><dt>${{taiken:'粉砕',katana:'光で一閃',kama:'満タン刈り'}[W]}</dt><dd>${s.hit} / ${s.ctr}</dd><dt>最大ダメージ</dt><dd>${s.best}</dd></dl>${run?`<p class="have">${have()}</p>`:''}<div class="row"><button id="bk">武器を替える</button><button class="go" id="ok">もう一度</button></div>`;$('bk').onclick=()=>panel('menu');$('ok').onclick=()=>{p.style.display='none';$('msg').textContent='';begin(W,pk)}}}
function foeDone(){if(run){if(no<list.length-1)nextFoe();else nightDone();return}if(no>=FOES.length-1){scene='win';panel('win');return}scene='god';panel('god',Object.keys(GOD).sort(()=>Math.random()-.5).slice(0,3))}
$('quit').onclick=()=>{fin=knee=op=null;ch=null;dead=0;$('msg').textContent='';msgT=0;panel('menu')};
// ---- 主人公(ドット絵のコマ)と、画面全体のドット化
const SZ=[320,384,4],NC=8;let tex=null,HA=null,DUR=null,NF=1,cur='idle',el=0,flip=0,TT=0,punch=0,rt1,rt2,rw,rh,dot;const texs={};
const go=(n,e=0)=>{cur=n;el=e};
function loadHero(w){const h=HERO[w];HA=h.a;DUR=h.d;NF=Math.max(...Object.values(HA).flat())+1;if(!texs[w]){const i=new Image(),x=texs[w]=new THREE.Texture();i.onload=()=>{x.image=i;x.needsUpdate=true};i.src=h.src;x.minFilter=x.magFilter=THREE.NearestFilter;x.generateMipmaps=false}tex=texs[w];go('idle')}
const cam=new THREE.OrthographicCamera(0,1,1,0,-1,1),quad=m=>{const s=new THREE.Scene(),q=new THREE.Mesh(new THREE.PlaneGeometry(1,1),m);q.position.set(.5,.5,0);q.frustumCulled=false;s.add(q);return s};
const vs='varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
const qm=new THREE.ShaderMaterial({depthTest:false,uniforms:{t:{value:null},s:{value:new THREE.Vector2()},dk:{value:0},bg:{value:null},bs:{value:new THREE.Vector2(1,1)},bp:{value:new THREE.Vector3(0,0,1)},fg:{value:0}},vertexShader:vs,fragmentShader:`uniform sampler2D t;uniform vec2 s;uniform float dk;uniform sampler2D bg;uniform vec2 bs;uniform vec3 bp;uniform float fg;varying vec2 u;
float b2(vec2 a){a=floor(a);return fract(a.x/2.+a.y*a.y*.75);}void main(){vec2 p=floor(u*s);vec4 e=texture2D(t,(p+.5)/s);vec3 c=e.rgb;float d=b2(p*.5)*.25+b2(p)-.47;
float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,1.06)*.92;c=pow(c,vec3(1.12));vec2 v=u-.5;c*=1.-dot(v,v)*.7;c*=1.-dk;c=floor(c*11.+d*.75+.5)/11.;vec2 q=(p+.5-bp.xy)/bp.z/bs;q.x=1.-abs(mod(q.x,2.)-1.);vec3 g=texture2D(bg,q).rgb*(1.-dk);     // 横に足りない分は折り返す
if(fg>.5){if(e.a<.3+d*.5)discard;gl_FragColor=vec4(c/min(1.,e.a)+vec3(.012,.008,.03),1.);return;}
float a=floor(clamp(e.a,0.,1.)*4.+d*.8+.5)/4.;gl_FragColor=vec4(e.a<.02?g:g*(1.-a)+c+vec3(.012,.008,.03)*a,1.);}`});
const hm=new THREE.ShaderMaterial({depthTest:false,transparent:true,uniforms:{t:{value:null},r:{value:new THREE.Vector4()},k:{value:new THREE.Vector4(1,1,1,0)}},vertexShader:vs,fragmentShader:'uniform sampler2D t;uniform vec4 r,k;varying vec2 u;void main(){vec4 c=texture2D(t,r.xy+u*r.zw);if(c.a<.5||distance(c.rgb,vec3(14.,9.,30.)/255.)<.004)discard;gl_FragColor=vec4(mix(c.rgb,k.rgb,k.a),1.);}'});
const fm=new THREE.ShaderMaterial({depthTest:false,uniforms:{t:{value:null},z:{value:new THREE.Vector2(1,1)}},vertexShader:vs,fragmentShader:'uniform sampler2D t;uniform vec2 z;varying vec2 u;void main(){vec4 c=texture2D(t,u*z);if(c.a<.5)discard;gl_FragColor=vec4(c.rgb,1.);}'});
const qs=quad(qm),hs=quad(hm),fs=quad(fm),hq=hs.children[0],FX=$('fx'),g=FX.getContext('2d');
function fit(){const pr=R.getPixelRatio();dot=Math.max(1,Math.round(SZ[2]/2*innerHeight/844*pr))/pr;const w=Math.ceil(innerWidth/dot),h=Math.ceil(innerHeight/dot);if(w===rw&&h===rh)return;rw=w;rh=h;[rt1,rt2].forEach(r=>r&&r.dispose());const o={minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter};rt1=new THREE.WebGLRenderTarget(w,h,o);rt2=new THREE.WebGLRenderTarget(w,h,o);FX.width=w;FX.height=h;FX.style.width=w*dot+'px';FX.style.height=h*dot+'px'}
function frameOf(){const id=HA.idle[Math.floor(TT*4.8)%HA.idle.length];if(cur==='idle')return id;const D=DUR[cur],A=HA[cur];let e=el,i=0;while(i<D.length&&e>=D[i])e-=D[i++];
if(cur==='charge'){if(ch===null){go('idle');return id}if(i>=D.length)return A[D.length+Math.floor(e/(t-ch>=FULL?.035:.075))%4];return A[i]}if(i>=D.length){go('idle');return id}return A[i]}
const v3=new THREE.Vector3(),pr3=(x,y,z)=>{v3.set(x,y,z).project(C);return[(v3.x+1)/2,(v3.y+1)/2]};
const bc=new THREE.PerspectiveCamera(50,390/844,.1,60);bc.position.set(1.05,2.05,4.7);bc.lookAt(.15,1.25,-.6);bc.updateMatrixWorld();const bh=new THREE.Vector3(0,1,1).project(bc).y-new THREE.Vector3(0,0,1).project(bc).y;
let hx=0,hy=0,hs2=1;
function draw(){C.updateMatrixWorld();fit();
fitC();const Q=qm.uniforms;R.autoClear=true;Q.t.value=rt1.texture;Q.dk.value=fin&&fin.s<2?.6:0;drawBg();
let un=only(true);R.setRenderTarget(rt1);R.render(S,C);un();Q.s.value.set(cw,chh);Q.fg.value=0;R.setRenderTarget(rtC);R.render(qs,cam);if(scene!=='menu'){R.autoClear=false;drawFoe();R.autoClear=true}
un=only(false);R.setRenderTarget(rt1);R.render(S,C);un();Q.s.value.set(rw,rh);Q.fg.value=1;R.setRenderTarget(rt2);R.render(qs,cam);R.autoClear=false;
if(tex&&scene!=='menu'){const f=frameOf(),[w,h]=SZ,row=Math.ceil(NF/NC),q=side*(side>0?.4:.55),a=pr3(q,0,1),b=pr3(q,1,1);let K=(b[1]-a[1])*2/bh;if(Math.abs(K-1)<.04)K=1;
const U=hm.uniforms;U.t.value=tex;U.r.value.set((f%NC)/NC,1-(Math.floor(f/NC)+1)/row,1/NC,1/row);const c=ch!==null?t-ch:0,k=U.k.value;
if(cur==='hit'&&el<.12)k.set(1,.2,.3,.6);else if(ch!==null&&W!=='katana'&&(W==='kama'?!knee&&gatherN(c)>=Math.min(seals,capS())&&seals>0||knee&&c>=FULL:c>=FULL)&&Math.floor(TT*16)%2)k.set(1,.85,.5,.3);else if(knee&&c>=FULL&&Math.floor(TT*16)%2)k.set(1,.85,.5,.3);else k.set(1,1,1,0);
const jx=ch!==null?Math.round((Math.random()-.5)*2*Math.min(1,c/FULL)):0,sw=Math.round(w*K),sh=Math.round(h*K),x=Math.round(a[0]*rw-sw*656/1280)+jx,y=Math.round(a[1]*rh-sh*(1-1330/1536));hx=x+sw*656/1280;hy=rh-y;hs2=K;
hq.scale.set(sw/rw,sh/rh,1);hq.position.set((x+sw/2)/rw,(y+sh/2)/rh,0);R.render(hs,cam)}
R.setRenderTarget(null);R.clear();const F=fm.uniforms;F.t.value=rtC.texture;F.z.value.set(rw/ZZ/cw,rh/ZZ/chh);R.render(fs,cam);F.t.value=rt2.texture;F.z.value.set(1,1);R.render(fs,cam);R.autoClear=true;drawFx()}
// ---- 効果(同じドットの大きさで重ねる)
const fx=[];const px=(x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(Math.round(x),Math.round(y),Math.max(1,Math.round(w)),Math.max(1,Math.round(h)))};
function line(x0,y0,x1,y1,w,c){const n=Math.ceil(Math.max(Math.abs(x1-x0),Math.abs(y1-y0)));for(let i=0;i<=n;i++){const q=i/n,s=w*(1-Math.abs(q-.5)*2*.8);px(x0+(x1-x0)*q-s/2,y0+(y1-y0)*q-s/2,s,s,c)}}
const cross=(x,y,r,c)=>{px(x-r,y,r*2+1,1,c);px(x,y-r,1,r*2+1,c);px(x-1,y-1,3,3,c)};
function arc(cx,cy,r,a0,a1,w,c){const n=Math.ceil(Math.abs(a1-a0)*r);for(let i=0;i<=n;i++){const q=i/n,a=a0+(a1-a0)*q,s=w*Math.sin(Math.PI*q);px(cx+Math.cos(a)*r-s/2,cy+Math.sin(a)*r*.62-s/2,s,s,c)}}
let rd=0,bl=1;
function drawFx(){g.clearRect(0,0,rw,rh);if(scene==='menu')return;if(KR.on)v3.set(KR.p[0],1.55+E.position.y,KR.p[2]).project(C);else v3.set(E.position.x,1.55+E.position.y,E.position.z).project(C);const ex=(v3.x+1)/2*rw,ey=(1-v3.y)/2*rh,bx=hx,by=hy-92*hs2;
foeGlow();
// 刻印
if(W==='kama'&&!dead){const n=ch!==null&&op?gatherN(t-ch):0;for(let i=0;i<seals;i++){const a=-Math.PI/2+i/capS()*Math.PI*2+TT*.5,on=i<n;let x=ex+Math.cos(a)*30,y=ey+Math.sin(a)*24;if(on){const q=clamp((t-ch-.05-.15*(i+1))/.1);x+=(bx+26-x)*q;y+=(by-30-y)*q}cross(x,y,on||full3()?4:3,on||full3()&&Math.floor(TT*8)%2?'#fff':'#c9a8ff');cross(x,y,1,'#6b35d6')}}
// 呪い: 敵の体に広がる紋
if(lv('shi')&&!dead)for(let i=0;i<curse;i++){const a=i*2.4,r=5+i*1.6;px(ex+Math.cos(a)*r-1,ey+8+Math.sin(a)*r*1.3-1,3,3,i%2?'#1a0422':'#c04dff')}
// 花びら: 光る0.3秒前に刃の前を横切る
if(fl&&ch!==null)fl.forEach(([a,l,k])=>{const cx=bx-20,cy=by-58,q=(t-(a-.3))/.3;if(q>=-.3&&q<=1){const c=k?'#fff':'#ff9fc4';for(let j=0;j<3;j++){const e=q-j*.13;if(e<-.3)continue;const x=cx-52+e*90,y=cy-34+e*38+Math.sin(e*8+j)*5,z=j?.6:1;px(x-5*z,y-2*z,11*z,5*z,c);px(x-3*z,y-4*z,6*z,9*z,c);px(x-1,y,3*z,2*z,'#ff5c96')}}
if(t>=a&&t<=a+l){const r=34;line(cx-r,cy-r*.9,cx+r,cy+r*.9,9,'#ff9fc4');line(cx-r,cy-r*.9,cx+r,cy+r*.9,5,'#fff');px(cx-r,cy-1,r*2,2,'#fff');px(cx-1,cy-r,2,r*2,'#fff');px(cx-6,cy-6,12,12,'#fff')}});
if(W==='katana')for(let i=0;i<own;i++){const a=TT*1.5+i*2.1,x=bx+Math.cos(a)*42,y=by-62+Math.sin(a)*14,c=own>2&&Math.floor(TT*8)%2?'#fff':'#ff9fc4';px(x-4,y-1,9,3,c);px(x-1,y-4,3,9,c);px(x-3,y-3,7,7,c);px(x-1,y-1,3,3,'#ffd23f')}
if(W==='taiken'){bl+=((cur==='idle'?1:0)-bl)*Math.min(1,rd*10);for(let i=0;i<own;i++){const a=TT*2+i*2.1,x=(bx+Math.cos(a)*34)*(1-bl)+(bx+(47+i*28)*hs2)*bl,y=(by-62+Math.sin(a)*12)*(1-bl)+(by+(i*18.5-3)*hs2)*bl;for(let k=0;k<5;k++){const h=(TT*3+k*.2+i*.3)%1,w=(own>2?7:5)*(1-h);px(x-w/2+Math.sin(TT*9+k)*1.5,y-h*(own>2?20:12)-w/2,w,w,h<.3?'#fffbe6':h<.6?'#ffd23f':'#ff7a2b')}}}
// 大剣の溜め: 刃の光が段階で増す
if(W==='taiken'&&ch!==null){const c=t-ch;for(let i=0;i<(c>=FULL?9:4);i++){const q=(TT*2.2+i*.37)%1,a=i*2.4;px(bx+Math.cos(a)*(60*(1-q)),by-30+Math.sin(a)*(46*(1-q)),c>=FULL?3:2,c>=FULL?3:2,c>=FULL?'#ffd23f':'#fff2b0')}}
for(let i=fx.length;i--;){const f=fx[i];f.t+=rd;const q=f.t/f.d;if(q>=1){fx.splice(i,1);continue}const v=1-q;
if(f.k==='ready'){const kx=W==='kama'?ex:bx,ky=W==='kama'?ey:by-72;arc(kx,ky,44*v+10,0,6.28,3,WP[W].c);arc(kx,ky,64*v+6,0,6.28,2,'#fff')}
if(f.k==='toki'){arc(ex-4,ey+6,58+q*10,-2.4+q*1.6,-.2+q*2.6,v*16+2,'#ff7a2b');arc(ex-4,ey+6,57+q*10,-2.3+q*1.6,-.3+q*2.6,v*8+1,'#ffd23f');arc(ex-4,ey+6,56+q*10,-2.2+q*1.6,-.4+q*2.6,v*3+1,'#fff')}
if(f.k==='bolt'){let x=ex+Math.sin(f.s)*10,y=0;for(let j=0;j<9;j++){const nx=ex+Math.sin(f.s+j*7+Math.floor(f.t*30))*16*(1-j/9),ny=(j+1)/9*(ey+10);line(x,y,nx,ny,v*5+1,'#7fd8ff');line(x,y,nx,ny,v*2+1,'#fff');x=nx;y=ny}}
if(f.k==='mark'){const r=30*v+4;arc(ex,ey,r,0,6.28,2,'#c9a8ff')}
if(f.k==='reap'){arc(ex-6,ey+4,52+q*14,2.9+q*2.6,4.4+q*2.6,(4+f.n*1.6)*v+1,'#b79bff');arc(ex-6,ey+4,50+q*14,3+q*2.6,4.3+q*2.6,(2+f.n*.7)*v+1,'#fff')}
if(f.k==='clash'){for(let j=0;j<10;j++){const a=j*.63,r=12+q*44;line(ex+Math.cos(a)*r*.5,ey+16+Math.sin(a)*r*.4,ex+Math.cos(a)*r,ey+16+Math.sin(a)*r*.8,v*4,'#fff2b0')}}
if(f.k==='iai'){line(ex-90,ey+34,ex+90,ey-14,v*7,'#ff9fc4');line(ex-90,ey+34,ex+90,ey-14,v*3,'#fff')}
if(f.k==='echo'){line(ex+44,ey-54,ex-38,ey+60,v*12,'#ffd23f');line(ex+44,ey-54,ex-38,ey+60,v*5,'#fff')}
if(f.k==='curse'){for(let j=0;j<14;j++){const a=j*.9,r=6+q*50;px(ex+Math.cos(a)*r,ey+Math.sin(a)*r,5*v+1,5*v+1,j%2?'#c04dff':'#3a0750')}}
if(f.k==='hana'&&f.t>.25){for(let j=0;j<26;j++){const a=j*2.4,r=(q-.3)*(30+j*3);px(ex+Math.cos(a)*r,ey+Math.sin(a)*r+q*20,5,3,j%3?'#ff9fc4':'#fff')}}
if(f.k==='fin_taiken'){const w=(q<.15?q/.15:v*1.15)*34;px(ex-w/2,0,w,ey+58,'#ffd23f');px(ex-w/4,0,w/2,ey+58,'#fffbe6');for(let j=0;j<7;j++){const s=(j-3)*1;line(ex,ey+58,ex+s*32*Math.min(1,q*4),ey+58+16*Math.min(1,q*4)+Math.abs(s)*-3,v*4+1,'#fff2b0')}}
if(f.k==='fin_katana'){const a=f.t>.38;if(a){const o=1-(f.t-.38)/.37;for(let j=0;j<6;j++){const y=rh*.18+j*rh*.085,s=j%2?1:-1;line(-8,y+s*46,rw+8,y-s*40,o*(j===2?7:4)+1,j===2?'#ff9fc4':'#c9b0ff');line(-8,y+s*46,rw+8,y-s*40,o*2+1,'#fff')}}else line(-4,ey+30,rw*Math.min(1,f.t/.06),ey-6,f.t<.12?3:0,'#fff')}
if(f.k==='fin_kama'){const a=3.0+q*4.2;arc(ex-4,ey+6,74,a-2.2,a,v*16+2,'#6b35d6');arc(ex-4,ey+6,72,a-2,a,v*8+1,'#c9a8ff');arc(ex-4,ey+6,71,a-1.8,a,v*3+1,'#fff')}}}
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
const ring=$('ring'),aim=$('aim');v3.set(0,1.9,-1.4).project(C);const x=(v3.x+1)/2*innerWidth,y=(1-v3.y)/2*innerHeight,show=lf<9&&lf<chain.dur&&lf>-.2;[[ring,70+(fake?.55:Math.max(0,lf))/(chain?chain.dur:1)*200],[aim,70]].forEach(([q,d])=>{q.style.display=show?'block':'none';if(show){q.style.width=q.style.height=d+'px';q.style.left=x-d/2+'px';q.style.top=y-d/2+'px'}});if(show&&chain.red&&!chain.cued){chain.cued=true;beep(1200,.22,'triangle',.18)}}
let ownS='';
//FOE
function hud(){const on=scene==='fight'||scene==='over';['top','bot','quit','own'].forEach(k=>$(k).style.visibility=on?'visible':'hidden');if(!on||!foe)return;$('hp').style.width=hp/mh*100+'%';$('br').style.width=br/foe.pz*100+'%';$('eh').style.width=ehp/foe.max*100+'%';
let s=WP[W].tip;const G=W+gval()+'/'+gmax();if(ownS!==G){ownS=G;$('own').className=W+(full3()?' full':'');$('own').innerHTML='<b>'+(full3()?{taiken:'闘気解放',katana:pk==='hana'?'花':'満開',kama:'刈り時'}[W]:{taiken:'闘気',katana:'花',kama:'刻印'}[W])+'</b>'+Array.from({length:gmax()},(_,i)=>`<i class="${i<gval()?'on':''}"></i>`).join('')}
if($('tip').textContent!==s)$('tip').textContent=s;const q=[...Object.keys(GOD).filter(lv).map(k=>GOD[k][0]+lv(k))].join('　');if($('stock').textContent!==q)$('stock').textContent=q;
if(knee){$('msg').textContent=ch===null?'長押しで決め技！':t-ch<FULL?'溜めろ!':'離せ!';msgT=.1}$('cue').style.display=op&&ch===null&&no<2&&t<op.t0+op.D*.6?'block':'none';$('win').style.width=knee?Math.max(0,(knee.t0+LIM-t)/LIM*100)+'%':'0'}
let lastN=performance.now();
function frame(now){if(!window.__stopLoop)requestAnimationFrame(frame);let dt=Math.min(.05,(now-lastN)/1000);lastN=now;rd=dt;TT+=dt;if(msgT>0){msgT-=dt;if(msgT<=0)$('msg').textContent=''}$('fl').style.opacity=Math.max(0,$('fl').style.opacity-dt*4);
const real=dt;if(stop>0){stop-=dt;dt=0}if(dt)step(dt);
el+=cur==='strike'&&el<.103?real:dt;motes.forEach((m,i)=>{m.position.y=(m.position.y+dt*(.15+i%5*.04))%5});side*=Math.exp(-dt*5);enemy(dt);if(ch!==null)shake=Math.max(shake,Math.min(1,(t-ch)/FULL)*.03);
sparks.forEach(s=>{s.m.position.addScaledVector(s.v,dt);s.life-=dt;if(s.life<=0)S.remove(s.m)});for(let i=sparks.length;i--;)if(sparks[i].life<=0){sparks[i].m.geometry.dispose();sparks[i].m.material.dispose();sparks.splice(i,1)}
zoom*=Math.exp(-dt*3);shake*=Math.exp(-dt*9);const far=C.aspect<.7?.6:0,j=()=>(Math.random()-.5)*shake;if(punch>0)punch-=real/(punch>.55?.22:.13);const u=clamp(punch*1.8);C.fov=50-9*u*u*(3-2*u);C.updateProjectionMatrix();C.position.set(1.05-zoom*.3+j(),2.05-zoom*.25+j(),4.1-zoom*.7+far);C.lookAt(.15,1.25,-.6);hud();draw()}
window.onerror=(m,u,l)=>{$('msg').style.fontSize='14px';$('msg').textContent='エラー: '+m+' ('+l+')';msgT=1e9};
panel('menu');requestAnimationFrame(frame);
