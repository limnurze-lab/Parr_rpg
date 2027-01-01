// 予知の図: 1週間分の道を見て、その日にすることを選ぶ(仕様は docs/spec.md 2章)。数字と、強襲・禁忌の中身は仮
let run=null,mode='week';
const ND={osou:['襲','襲撃','#d9cdb4'],kyou:['強','強襲','#e0b060'],shizu:['静','静かな夜','#a9c7a0'],kin:['禁','禁忌','#b08ad0'],kasu:['霞','霞','#9fb8d0'],nushi:['主','週の主','#ecd59c']};
const NOTE={kyou:'精鋭が1体。技を混ぜてくる。<br>勝つと武器を鍛えられる',shizu:'戦わない。<br>体力を戻すか、権能を1つ強める',kin:'戦わない。<br>強い権能と引き換えに、呪いを負う',kasu:'何が起きるか分からない',nushi:'週の終わりに来る主。<br>倒せば、1週間を守り切る'};
TY.kisi={name:'精鋭 重装の騎士',spr:'kisi',c:'#b08a2a',s:1.2,n:[2,4],d:[1.3],f:[.5],dm:24,ma:[.8,1.8],el:0,pat:[[['w',1.4],['w',.5],['w',.42]],[['w',1.1],['w',.45],['r',1]],[['r',1.2],['w',.5]]]};
TY.nushi={name:'第一夜の主',c:'#7a1212',s:1.42,n:[3,8],d:[1.3],f:[.5],dm:22,ma:[.9,1.6],el:1,pat:[[['w',1.3],['w',.6],['w',.6]],[['r',1.3],['w',.55],['w',.5]],[['w',1.2],['w',.45],['w',.45],['r',1]]],
pat2:[[['w',1.2],['w',.42],['w',.42],['w',.75],['w',.42],['w',.42]],[['r',1],['r',1.35],['r',.7]],[['w',1.1],['w',.4],['w',.4],['w',.4],['r',1],['w',.5],['w',.7]]]};
// 図を作る: 横3列×6日。隣り合う線は交差させない
function makeMap(){for(;;){const e=Array.from({length:5},()=>new Set()),use=Array.from({length:6},()=>new Set());
for(let k=0;k<4;k++){let c=k<3?k:Math.random()*3|0;use[0].add(c);for(let d=0;d<5;d++){const o=[c-1,c,c+1].filter(x=>x>=0&&x<3&&![...e[d]].some(s=>{const[a,b]=s.split('>').map(Number);return(a-c)*(b-x)<0}));const x=pick(o);e[d].add(c+'>'+x);c=x;use[d+1].add(c)}}
if(use.some(u=>u.size<2)||e.reduce((a,x)=>a+x.size,0)<14)continue;const ty=use.map((u,d)=>{const m={};u.forEach(c=>m[c]=d===0?'osou':pick(d<2?['osou','osou','kin','kasu','shizu']:['osou','osou','kyou','kyou','shizu','kin','kasu']));if(d===5){const q=pick([...u]);u.forEach(c=>{if(m[c]==='shizu')m[c]='osou'});m[q]='shizu'}return m});
let ok=ty.flatMap(m=>Object.values(m)).filter(x=>x==='kyou').length>=2;e.forEach((s,d)=>s.forEach(q=>{const[a,b]=q.split('>');if(ty[d][a]==='shizu'&&ty[d+1][b]==='shizu')ok=false;if(ty[d][a]===ty[d+1][b]&&ty[d][a]!=='osou')ok=false}));
if(ok)return{ty,e:e.map(s=>[...s].map(q=>q.split('>').map(Number)))}}}
const HPD=[50,65,85,105,130,150];
// その夜の敵。1週目は町民(農具→3日目から松明→5日目から二刀)。襲撃は日が進むと続けて来る。同じ敵は続かず、最後の1体だけ少し硬い
function foesOf(k,d){const f=(ty,h,z)=>[ty,Math.round(h),Math.round(z)];if(k==='nushi')return[f('nushi',430,190)];if(k==='kyou')return[f('kisi',HPD[d]*1.9,HPD[d]*1.45)];if(k==='mayoi')return[f(pick(['ren','gen','kari']),HPD[d]*1.1,HPD[d]*.95)];
const n=d<2?1:d<4?2:3;const L=[['nou'],['nou','tai'],['tai','nit','nou']][n-1],k0=Math.random()*L.length|0;return Array.from({length:n},(_,i)=>{const e=n>1&&i===n-1?1.15:n>1?.9:1;return f(L[(k0+i)%L.length],HPD[d]*(n>1?.72:1)*e,HPD[d]*(n>1?.62:.85)*e)})}
const opts=()=>run.day===6?[1]:run.day===0?Object.keys(run.map.ty[0]).map(Number):run.map.e[run.day-1].filter(q=>q[0]===run.pos).map(q=>q[1]);
function startWeek(){run={map:makeMap(),day:0,pos:null,path:[],kind:null,cure:[]};toMap()}
function toMap(){scene='map';$('msg').textContent='';msgT=0;run.sel=opts().length===1?opts()[0]:null;panel('map')}
function enter(c){const d=run.day;let k=d===6?'nushi':run.map.ty[d][c];run.pos=c;run.path.push(c);run.kind=k;if(k==='kasu'){k=pick(['mayoi','mayoi','izumi','kin']);run.kind=k}
if(k==='osou'||k==='kyou'||k==='nushi'||k==='mayoi'){$('panel').style.display='none';list=foesOf(k,d);no=-1;scene='fight';nextFoe();return}
scene='rest';if(k==='izumi'){heal2(35);panel('note',['霞の中に泉があった','体力が35戻った'])}else panel(k==='shizu'?'rest':'taboo')}
const heal2=n=>{hp=Math.min(mh,hp+n)},dayDone=()=>{run.day++;toMap()};
function nightDone(){if(run.kind==='nushi'){scene='win';panel('win');return}heal2(8);scene='rest';if(run.kind==='kyou')panel('forge');else panel('god',GK().sort(()=>Math.random()-.5).slice(0,3))}
const CURSE=[['もろい体','受けるダメージ +30%',()=>{buf.hurt*=1.3}],['短い息','最大体力 -20',()=>{mh-=20;hp=Math.min(hp,mh)}],['急く敵','敵の立て直しが1割早い',()=>{buf.gap*=.9}]];
const FORGE={pow:['刃','反撃の威力 +15%',()=>{buf.pow*=1.15}],own:['固有の力','闘気解放・満開・刻印・弾・盾の光の威力 +30%',()=>{buf.own*=1.3}],body:['体','最大体力 +15、体力も25戻る',()=>{mh+=15;heal2(25)}]};
function weekPanel(k,o,p,on){const next=t=>`<div class="row"><button class="go" id="ok">${t}</button></div>`;
if(k==='map'){const X=c=>20+c*30,Y=d=>93.5-d*14.3,m=run.map,op=opts(),n=[];let l='';
m.e.forEach((s,d)=>s.forEach(([a,b])=>{const on=run.path[d]===a&&run.path[d+1]===b,can=d===run.day-1&&a===run.pos;l+=`<line x1="${X(a)}" y1="${Y(d)}" x2="${X(b)}" y2="${Y(d+1)}" class="${on?'did':can?'can':''}"/>`}));Object.keys(m.ty[5]).forEach(a=>l+=`<line x1="${X(+a)}" y1="${Y(5)}" x2="50" y2="${Y(6)}" class="${run.day===6&&run.pos==a?'can':''}"/>`);
const node=(d,c,ty)=>{const q=ND[ty],can=d===run.day&&op.includes(c);n.push(`<button class="nd${can?' can':''}${run.path[d]===c?' did':''}${can&&run.sel===c?' sel':''}${ty==='nushi'?' big':''}" ${can?'':'disabled'} data-c="${c}" aria-label="${d+1}日目 ${q[1]}" style="left:${X(c)}%;top:${Y(d)}%;--c:${q[2]}"><span><img src="${EMB[ty]}" alt=""></span></button>`)};m.ty.forEach((t2,d)=>Object.entries(t2).forEach(([c,ty])=>node(d,+c,ty)));node(6,1,'nushi');
for(let d=0;d<7;d++)n.push(`<em style="top:${Y(d)}%" class="${d===run.day?'now':''}">${'一二三四五六七'[d]}日</em>`);
let info='<b>　</b>光っている未来から、今日を選ぶ';if(run.sel!==null){const ty=run.day===6?'nushi':m.ty[run.day][run.sel],c=run.day<2?1:run.day<4?2:3;info=`<b>${ND[ty][1]}</b>${ty==='osou'?(c>1?`町民が${c}人、続けて来る`:'農具の町民が1人')+'。<br>勝つと異界の神の権能':NOTE[ty]}`}
p.innerHTML=`<h1>巫女の予知</h1><div class="vit"><span>体力</span><div class="ln${hp/mh<.3?' low':''}"><i style="width:${hp/mh*100}%;background:linear-gradient(#b7c9ac,#6f8a69)"></i></div><span>${Math.ceil(hp)} ／ ${mh}</span></div><div class="map"><svg viewBox="0 0 100 100" preserveAspectRatio="none">${l}</svg>${n.join('')}</div><p class="info">${info}</p><div class="hv">${haveE()}</div>${gearE()}<div class="row"><button id="bk">やめる</button><button class="go" id="ok" ${run.sel===null?'disabled':''}>この未来へ</button></div>`;
p.querySelectorAll('.nd.can').forEach(x=>x.onclick=()=>{run.sel=+x.dataset.c;const y=p.scrollTop;panel('map');p.scrollTop=y});$('ok').onclick=()=>enter(run.sel);$('bk').onclick=()=>{run=null;panel('menu')}}
if(k==='note'){p.innerHTML=`<h1>${o[0]}</h1><p>${o[1]}</p>`+next('次の日へ');$('ok').onclick=dayDone}
if(k==='rest'){const g=Object.keys(GOD).filter(lv);p.innerHTML='<h1>静かな夜</h1><p>どちらか1つ</p>'+fus([fuda('heal','休む',`体力が45戻る（今 ${Math.ceil(hp)}）`,'#b7cfa8'),...g.map(i=>gfu(i))]);on(i=>{if(i==='heal')heal2(45);else god[i]++;dayDone()})}
if(k==='taboo'){const c=pick(CURSE),g=GK().sort(()=>Math.random()-.5).slice(0,2);p.innerHTML=`<h1>禁忌</h1><p>権能が2段階上がる代わりに<br>呪い「<b>${c[0]}</b>」を負う。<br>${c[1]}（この週のあいだ）</p>`+fus(g.map(i=>gfu(i,2)))+'<button class="card tx1" data-id="no">触れずに去る</button>';on(i=>{if(i!=='no'){god[i]=lv(i)+2;c[2]();run.cure.push(c[0])}dayDone()})}
if(k==='forge'){p.innerHTML='<h1>武器を鍛える</h1><p>強襲を退けた。1つ選ぶ</p>'+fus(Object.entries(FORGE).map(([i,q])=>fuda(i,q[0],q[1],'#ecd59c')));on(i=>{FORGE[i][2]();run.cure.push(FORGE[i][0]);dayDone()})}}
const have=()=>[(pk==='none'?'':WP[W].pk[pk][0]),...Object.keys(GOD).filter(lv).map(k=>GOD[k][0]+lv(k)),...run.cure].filter(Boolean).join('・')||'権能はまだない';
// 予知の下: 持っている権能の紋章と、装備の枠(中身はこれから。今は空の枠だけ)
const haveE=()=>{const e=(k,s='')=>`<span><img src="${EMB[k]}" alt="">${s}</span>`;return[pk==='none'?'':e(pk,WP[W].pk[pk][0]),...Object.keys(GOD).filter(lv).map(k=>e(k,GOD[k][0]+' '+lv(k))),...run.cure.map(c=>`<span>${c}</span>`)].join('')||'権能はまだない'};
const gearE=()=>`<div class="gear"><div>${[['kote','篭手'],['gaito','外套'],['kaza','飾り']].map(([k,n])=>`<div class="sl"><i><img src="${EMB[k]}" alt=""></i>${n}</div>`).join('')}</div><div class="bag"><div>${'<i></i>'.repeat(6)}</div><span>袋 0／6</span></div></div>`;
// 自動操作のテスト用
function autoPick(P){const k=P[0];if(k==='map'){enter(pick(opts()));return}if(k==='note'){dayDone();return}if(k==='god'){const i=pick(P[1]);god[i]=lv(i)+1;dayDone();return}if(k==='rest'){if(hp<65||!Object.keys(GOD).some(lv))heal2(45);else god[pick(Object.keys(GOD).filter(lv))]++;dayDone();return}if(k==='taboo'){if(Math.random()<.6){const i=pick(GK());god[i]=lv(i)+2;pick(CURSE)[2]()}dayDone();return}if(k==='forge'){FORGE[pick(Object.keys(FORGE))][2]();dayDone()}}
