// 予知の図: 1週間分の道を見て、その日にすることを選ぶ(仕様は docs/spec.md 2章)。数字と、強襲・禁忌の中身は仮
let run=null,mode='week';
const ND={osou:'#d9cdb4',kyou:'#e0b060',shizu:'#a9c7a0',kin:'#b08ad0',kasu:'#9fb8d0',nushi:'#ecd59c'};     // 色。名前と説明は text.js
TY.kisi={name:'精鋭 重装の騎士',spr:'kisi',c:'#b08a2a',s:1.2,n:[2,4],d:[1.3],f:[.5],dm:24,ma:[.8,1.8],el:0,pat:[[['w',1.4],['w',.5],['w',.42]],[['w',1.1],['w',.45],['r',1]],[['r',1.2],['w',.5]]]};
TY.sin={name:'剣の審問官',spr:'sin',c:'#415049',s:.92,n:[1,4],d:[.9],f:[.5],dm:14,ma:[.4,.9],pat:[[['w',.95],['w',.6],['w',.5],['w',.55]],[['w',.95],['w',.6],['w',.5]],[['w',.95],['w',.6],['r',1.5]],[['r',1.75]],[['w',1],['w',.6],['w',.5],['r',1.5]]]};     // 3週目の雑魚。速い連撃
TY.syo={name:'書記の審問官',spr:'syo',c:'#5e5850',s:1.05,n:[1,3],d:[1.5],f:[.85],dm:26,ma:[.9,1.8],pat:[[['w',1.5]],[['w',1.5],['w',.85]],[['w',1.5],['w',.85],['w',.8]],[['r',2]],[['w',1.5],['r',1.8]]]};     // 大槌。遅くて重い
TY.tor={name:'捕り手の審問官',spr:'tor',c:'#54492b',s:.96,n:[1,2],d:[1.4],f:[1],dm:18,ma:[.5,2],fe:1,pat:[[['w',1.5]],[['w',1.4],['w',1]],[['w',1.9],['w',1]],[['r',2.1]],[['w',1.4],['r',2]]]};     // 長柄の鉤。間合いと間をずらす
TY.cho={name:'審問長',spr:'cho',c:'#3a3634',s:1,n:[1,4],d:[1.4],f:[.7],dm:22,ma:[.3,2.2],el:1,     // 3週目の主。素手で掴みかかる。本気になると手数が増え、間もずらす
rg:3.2,bag:1,     // rg: 本気になる動きを見せる時間
pat:[[['w',.85,1,'X1']],[['w',1.5,1,'L'],['w',.42,1,'R']],[['w',1.2,1,'S'],['w',1.25,1,'H']],[['w',1,1,'N1'],['w',.45,1,'N2']],[['w',1,1,'E1'],['w',.46,1,'E2']],[['w',1.1,1,'G1'],['w',1.3,1,'G2']],[['w',1.3,1,'N1'],['w',.42,1,'N2'],['w',1.3,1,'N3'],['w',.42,1,'N4']],[['w',1.05,1,'E1'],['w',.5,1,'E2'],['w',.62,1,'E3']],[['w',1.1,1,'G1'],['w',.45,1,'G2'],['w',1.5,1,'G3']],[['w',.8,1,'H1'],['w',.5,1,'P'],['w',.55,1,'PP']],[['w',1.4,1,'S'],['w',.45,1,'H'],['w',1.3,1,'P']],[['r',1.8,1,'B']],[['w',1.2,1,'S'],['w',.45,1,'H'],['r',1.5,1,'J2']],[['w',1.4,1,'L'],['w',.42,1,'R'],['r',1.6,1,'T2']]],     // 白の連撃が中心で、赤は白の締め。間は揃えない: .42〜.55=畳みかける 1.2〜1.5=振りかぶったまま溜めてから落とす 1振り目も.75〜1.9でばらす
pat2:[[['w',.9,1,'N1'],['w',.42,1,'N2'],['w',1.35,1,'N3'],['w',.42,1,'N4']],[['w',.95,1,'E1'],['w',.46,1,'E2'],['w',.52,1,'E3']],[['w',.85,1,'G1'],['w',.42,1,'G2'],['w',1.5,1,'G3']],[['w',.75,1,'N1'],['w',.42,1,'N2']],[['w',1.9,1,'G1'],['w',.42,1,'G2']],[['w',1,1,'L'],['w',.42,1,'R'],['w',1.2,1,'S2'],['w',.42,1,'H']],[['w',1,1,'S'],['w',.42,1,'H'],['w',.5,1,'P'],['w',1.35,1,'PP']],[['w',1.9,1,'A'],['w',.5,1,'S2'],['w',.42,1,'H']],[['w',1,1,'L'],['w',.42,1,'R'],['r',1.5,1,'B2'],['w',.75,1,'L2']],[['r',1.6,1,'B'],['w',.8,1,'L2'],['w',.42,1,'R'],['w',1.25,1,'S2']],[['w',.9,1,'S'],['w',.42,1,'H'],['r',1.5,1,'J2']],[['w',1,1,'L'],['w',.42,1,'R'],['r',1.6,1,'T2']]]};
TY.kubi={name:'処刑人',spr:'kubi',c:'#4c4a56',s:.9,n:[1,2],d:[1.7],f:[1],dm:30,ma:[1,2.2],el:0,pat:[[['w',1.8]],[['w',1.7],['w',.95]],[['r',1.9]],[['w',1.7],['r',1.6]],[['r',1.8],['w',1.05]]]};     // 1週目の精鋭。遅くて重い
// 3週目の精鋭: 断頭台を背負う大男。1〜3連で、間は0.58秒の2発目と1.4秒以上の溜めを混ぜる。赤は2種類とも溜めが長い
TY.dan={name:'断頭の執行官',spr:'dan',c:'#4a4438',s:.9,n:[1,3],d:[1.7],f:[1],dm:30,ma:[.8,2.2],el:0,bag:1,     // 叩き割り(K,N,M)は審問長の E1〜E3 と同じ素材。こちらは止めて、落として、食い込む。審問長は止めずに流して続ける(間は.46〜.62だけ。溜めない)
pat:[[['w',1.6,1,'K']],[['w',1.4,1,'A'],['w',.58,1,'B']],[['w',1.7,1,'S1'],['w',.58,1,'S2']],[['w',2.3,1,'K']],[['w',1.5,1,'K'],['w',1.6,1,'N']],[['w',1.6,1,'K'],['w',1.5,1,'N'],['w',2.2,1,'M']],[['r',2.4,1,'D']],[['w',1.4,1,'A'],['w',.58,1,'B'],['r',1.7,1,'E2']],[['w',1.7,1,'K'],['r',2.3,1,'D2']],[['r',1.7,1,'E']],[['w',2.1,1,'S1'],['w',.58,1,'S2']]]};
// 1週目の主: 狩人。絵と動きは前のまま。1度目の決め技で本気になり、手数・時間差・続く赤が増える(pat2)
TY.nushi={name:'狩人',spr:'kari',c:'#2c3a55',s:1,n:[2,6],d:[1.7],f:[.45],dm:22,ma:[.9,2],el:1,pat:[[['w',1.9],['w',.42],['w',.42]],[['w',1.6],['w',.42],['w',1.15]],[['w',1.9],['r',.95]],[['r',1.5],['w',.45],['w',.45]],[['w',1.2],['w',1.2]]],
pat2:[[['w',1.5],['w',.42],['w',.42],['w',1],['w',.42],['w',.42]],[['w',1.3],['w',.42],['w',1.2],['r',.9]],[['r',1.2],['r',1.05],['w',.55]],[['w',2],['w',.42],['w',.42],['r',.95]],[['w',1],['w',.8],['w',.42],['w',.42]]]};
const NUSHI=['nushi',430,190];
// 図を作る: 横3列×6日。隣り合う線は交差させない
function makeMap(){for(;;){const e=Array.from({length:5},()=>new Set()),use=Array.from({length:6},()=>new Set());
for(let k=0;k<4;k++){let c=k<3?k:Math.random()*3|0;use[0].add(c);for(let d=0;d<5;d++){const o=[c-1,c,c+1].filter(x=>x>=0&&x<3&&![...e[d]].some(s=>{const[a,b]=s.split('>').map(Number);return(a-c)*(b-x)<0}));const x=pick(o);e[d].add(c+'>'+x);c=x;use[d+1].add(c)}}
if(use.some(u=>u.size<2)||e.reduce((a,x)=>a+x.size,0)<14)continue;const ty=use.map((u,d)=>{const m={};u.forEach(c=>m[c]=d===0?'osou':pick(d<2?['osou','osou','kin','kasu','shizu']:['osou','osou','kyou','kyou','shizu','kin','kasu']));if(d===5){const q=pick([...u]);u.forEach(c=>{if(m[c]==='shizu')m[c]='osou'});m[q]='shizu'}return m});
let ok=ty.flatMap(m=>Object.values(m)).filter(x=>x==='kyou').length>=2;e.forEach((s,d)=>s.forEach(q=>{const[a,b]=q.split('>');if(ty[d][a]==='shizu'&&ty[d+1][b]==='shizu')ok=false;if(ty[d][a]===ty[d+1][b]&&ty[d][a]!=='osou')ok=false}));
if(ok)return{ty,e:e.map(s=>[...s].map(q=>q.split('>').map(Number)))}}}
const HPD=[50,65,85,105,130,150];
// 週ごとの敵。t=日が進むと増える種類(1〜2日目、3〜4日目、5〜6日目) n=襲撃の数 e=強襲 b=7日目の主 g=強襲の前に出る雑魚の数 m=霞で迷い込む、次の週の敵 h,z=体力と体勢の倍率
const WK=[{t:[['nou'],['nou','tai'],['tai','nit','nou']],n:[1,2,3],e:'kubi',b:NUSHI,m:['ren','gen'],h:1,z:1},
{t:[['omo'],['omo','ren'],['gen','omo','ren']],n:[2,3,4],e:'kisi',b:['ochi',1000,420],m:['sin','syo','tor'],h:1.45,z:1.3},
{t:[['sin'],['sin','syo'],['tor','sin','syo']],n:[3,4,5],e:'dan',g:1,b:['cho',1700,620],m:['mou'],h:2.3,z:1.8}],tier=d=>d<2?0:d<4?1:2;
// その夜の敵。襲撃は続けて来る。種類が2つ以上ある日は同じ敵が続かず、最後の1体だけ少し硬い
function foesOf(k,d){const Q=WK[run?run.wk:0],f=(ty,h,z)=>[ty,Math.round(h*Q.h),Math.round(z*Q.z)];if(k==='nushi')return[Q.b];if(k==='kyou')return[...Array.from({length:Q.g||0},()=>f(pick(Q.t[tier(d)]),HPD[d]*.65,HPD[d]*.55)),f(Q.e,HPD[d]*1.9,HPD[d]*1.45)];if(k==='mayoi')return[f(pick(Q.m),HPD[d]*1.1,HPD[d]*.95)];
const n=Q.n[tier(d)],L=Q.t[tier(d)],k0=Math.random()*L.length|0;return Array.from({length:n},(_,i)=>{const e=n>1&&i===n-1?1.15:n>1?.9:1;return f(L[(k0+i)%L.length],HPD[d]*(n>1?.72:1)*e,HPD[d]*(n>1?.62:.85)*e)})}
const opts=()=>run.day===6?[1]:run.day===0?Object.keys(run.map.ty[0]).map(Number):run.map.e[run.day-1].filter(q=>q[0]===run.pos).map(q=>q[1]);
function startWeek(k=0){run={wk:k,map:makeMap(),day:0,pos:null,path:[],kind:null,cure:[]};for(let i=0;i<k*6-1;i++){const g=pick(GK());god[g]=lv(g)+1}for(let i=0;i<k;i++){FORGE.pow[2]();run.cure.push(FORGE.pow[0])}toMap();if(!k)koe('hajime')}     // k=1,2は試す用。それまでの週で得るくらいの権能を持って、2週目・3週目から
// 週が明ける: 傷が癒え、呪いが解け、権能を1つ得て次の図へ
function weekEnd(){for(const c of CURSE)while(run.cure.includes(c[0])){run.cure.splice(run.cure.indexOf(c[0]),1);c[3]()}hp=mh;scene='rest';panel('yoake')}
const nextWeek=()=>{Object.assign(run,{wk:run.wk+1,map:makeMap(),day:0,pos:null,path:[],kind:null});toMap()};
function toMap(){scene='map';$('msg').textContent='';msgT=0;run.sel=opts().length===1?opts()[0]:null;panel('map')}
function enter(c){const d=run.day;let k=d===6?'nushi':run.map.ty[d][c];run.pos=c;run.path.push(c);run.kind=k;if(k==='kasu'){k=pick(['mayoi','mayoi','izumi','kin']);run.kind=k}
if(k==='osou'||k==='kyou'||k==='nushi'||k==='mayoi'){$('panel').style.display='none';list=foesOf(k,d);no=-1;scene='fight';nextFoe();return}
scene='rest';if(k==='izumi'){heal2(35);panel('note',['霞の中に泉があった','体力が35戻った'])}else panel(k==='shizu'?'rest':'taboo')}
const heal2=n=>{hp=Math.min(mh,hp+n)},dayDone=()=>{if(run.day===6)return nextWeek();run.day++;toMap()};
function nightDone(){if(run.kind==='nushi'){if(run.wk<WK.length-1)return weekEnd();scene='win';panel('win');return}heal2(8);scene='rest';if(run.kind==='kyou')panel('forge');else panel('god',GK().sort(()=>Math.random()-.5).slice(0,3))}
const CURSE=[[...CURSE_T.moroi,()=>{buf.hurt*=1.3},()=>{buf.hurt/=1.3}],[...CURSE_T.iki,()=>{mh-=20;hp=Math.min(hp,mh)},()=>{mh+=20}],[...CURSE_T.seku,()=>{buf.gap*=.9},()=>{buf.gap/=.9}]];
const FORGE={pow:[...FORGE_T.pow,()=>{buf.pow*=1.15}],own:[...FORGE_T.own,()=>{buf.own*=1.3}],body:[...FORGE_T.body,()=>{mh+=15;heal2(25)}]};
function weekPanel(k,o,p,on){const next=t=>`<div class="row"><button class="go" id="ok">${t}</button></div>`;
if(k==='map'){const X=c=>20+c*30,Y=d=>93.5-d*14.3,m=run.map,op=opts(),n=[];let l='';
m.e.forEach((s,d)=>s.forEach(([a,b])=>{const on=run.path[d]===a&&run.path[d+1]===b,can=d===run.day-1&&a===run.pos;l+=`<line x1="${X(a)}" y1="${Y(d)}" x2="${X(b)}" y2="${Y(d+1)}" class="${on?'did':can?'can':''}"/>`}));Object.keys(m.ty[5]).forEach(a=>l+=`<line x1="${X(+a)}" y1="${Y(5)}" x2="50" y2="${Y(6)}" class="${run.day===6&&run.pos==a?'can':''}"/>`);
const node=(d,c,ty)=>{const can=d===run.day&&op.includes(c);n.push(`<button class="nd${can?' can':''}${run.path[d]===c?' did':''}${can&&run.sel===c?' sel':''}${ty==='nushi'?' big':''}" ${can?'':'disabled'} data-c="${c}" aria-label="${d+1}日目 ${DAY_T[ty][0]}" style="left:${X(c)}%;top:${Y(d)}%;--c:${ND[ty]}"><span><img src="${EMB[ty]}" alt=""></span></button>`)};m.ty.forEach((t2,d)=>Object.entries(t2).forEach(([c,ty])=>node(d,+c,ty)));node(6,1,'nushi');
for(let d=0;d<7;d++)n.push(`<em style="top:${Y(d)}%" class="${d===run.day?'now':''}">${'一二三四五六七'[d]}日</em>`);
let info='<b>　</b>'+UI.mapTip;if(run.sel!==null){const ty=run.day===6?'nushi':m.ty[run.day][run.sel],c=WK[run.wk].n[tier(run.day)];const x=DAY_T[ty][1];info=`<b>${DAY_T[ty][0]}</b>${typeof x==='function'?x(c,run.wk):x}`}
p.innerHTML=`<h1>${UI.map}<small class="wkn">${UI.wk(run.wk)}</small></h1><div class="vit"><span>体力</span><div class="ln${hp/mh<.3?' low':''}"><i style="width:${hp/mh*100}%;background:linear-gradient(#b7c9ac,#6f8a69)"></i></div><span>${Math.ceil(hp)} ／ ${mh}</span></div><div class="map"><svg viewBox="0 0 100 100" preserveAspectRatio="none">${l}</svg>${n.join('')}</div><p class="info">${info}</p><div class="hv">${haveE()}</div>${gearE()}<div class="row"><button id="bk">${UI.quit}</button><button class="go" id="ok" ${run.sel===null?'disabled':''}>${UI.enter}</button></div>`;
p.querySelectorAll('.nd.can').forEach(x=>x.onclick=()=>{run.sel=+x.dataset.c;const y=p.scrollTop;panel('map');p.scrollTop=y});$('ok').onclick=()=>enter(run.sel);$('bk').onclick=()=>{run=null;panel('menu')}}
if(k==='yoake'){p.innerHTML=`<h1>${YOAKE_T[run.wk][0]}</h1><p>${YOAKE_T[run.wk][1]}</p>`+next('夜明けを待つ');$('ok').onclick=()=>panel('god',GK().sort(()=>Math.random()-.5).slice(0,3))}
if(k==='note'){p.innerHTML=`<h1>${o[0]}</h1><p>${o[1]}</p>`+next('次の日へ');$('ok').onclick=dayDone}
if(k==='rest'){const g=Object.keys(GOD).filter(lv);p.innerHTML=`<h1>${DAY_T.shizu[0]}</h1>`+'<p>どちらか1つ</p>'+fus([fuda('heal','休む',`体力が45戻る（今 ${Math.ceil(hp)}）`,'#b7cfa8'),...g.map(i=>gfu(i))]);on(i=>{if(i==='heal')heal2(45);else god[i]++;dayDone()})}
if(k==='taboo'){const c=pick(CURSE),g=GK().sort(()=>Math.random()-.5).slice(0,2);p.innerHTML=`<h1>${DAY_T.kin[0]}</h1><p>権能が2段階上がる代わりに<br>呪い「<b>${c[0]}</b>」を負う。<br>${c[1]}（この週のあいだ）</p>`+fus(g.map(i=>gfu(i,2)))+'<button class="card tx1" data-id="no">触れずに去る</button>';on(i=>{if(i!=='no'){god[i]=lv(i)+2;c[2]();run.cure.push(c[0])}dayDone()})}
if(k==='forge'){p.innerHTML='<h1>武器を鍛える</h1><p>強襲を退けた。1つ選ぶ</p>'+fus(Object.entries(FORGE).map(([i,q])=>fuda(i,q[0],q[1],'#ecd59c')));on(i=>{FORGE[i][2]();run.cure.push(FORGE[i][0]);dayDone()})}}
const have=()=>[(pk==='none'?'':WP[W].pk[pk][0]),...Object.keys(GOD).filter(lv).map(k=>GOD[k][0]+lv(k)),...run.cure].filter(Boolean).join('・')||'権能はまだない';
// 予知の下: 持っている権能の紋章と、装備の枠(中身はこれから。今は空の枠だけ)
const haveE=()=>{const e=(k,s='')=>`<span><img src="${EMB[k]}" alt="">${s}</span>`;return[pk==='none'?'':e(pk,WP[W].pk[pk][0]),...Object.keys(GOD).filter(lv).map(k=>e(k,GOD[k][0]+' '+lv(k))),...run.cure.map(c=>`<span>${c}</span>`)].join('')||'権能はまだない'};
const gearE=()=>`<div class="gear"><div>${[['kote','篭手'],['gaito','外套'],['kaza','飾り']].map(([k,n])=>`<div class="sl"><i><img src="${EMB[k]}" alt=""></i>${n}</div>`).join('')}</div><div class="bag"><div>${'<i></i>'.repeat(6)}</div><span>袋 0／6</span></div></div>`;
// 自動操作のテスト用
function autoPick(P){const k=P[0];if(k==='yoake'){panel('god',GK().sort(()=>Math.random()-.5).slice(0,3));return}if(k==='map'){enter(pick(opts()));return}if(k==='note'){dayDone();return}if(k==='god'){const i=pick(P[1]);god[i]=lv(i)+1;dayDone();return}if(k==='rest'){if(hp<65||!Object.keys(GOD).some(lv))heal2(45);else god[pick(Object.keys(GOD).filter(lv))]++;dayDone();return}if(k==='taboo'){if(Math.random()<.6){const i=pick(GK());god[i]=lv(i)+2;const c=pick(CURSE);c[2]();run.cure.push(c[0])}dayDone();return}if(k==='forge'){FORGE[pick(Object.keys(FORGE))][2]();dayDone()}}
