// 論理テスト: node weapons_test.js 作業フォルダ/ (中に mo/buki.html と three/package/build/three.min.js)
const {chromium}=require('playwright'),D=process.argv[2];
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:390,height:844}});p.setDefaultTimeout(8000);const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route('**/three.min.js',r=>r.fulfill({path:D+'three/package/build/three.min.js',contentType:'text/javascript'}));
await p.goto(process.argv[3]||'file://'+D+'mo/buki.html');await p.waitForTimeout(800);await p.screenshot({path:D+'b_menu.png'});
await p.click('[data-m=rush]');await p.click('[data-id=katana]');await p.click('#ok');await p.waitForTimeout(200);await p.screenshot({path:D+'b_perk.png'});await p.click('#ok');await p.waitForTimeout(1500);
console.log('UI出撃',await p.evaluate(()=>[scene,W,pk,no]));
const out=await p.evaluate(()=>{window.__stopLoop=1;const o=[],ok=(n,c,x)=>o.push((c?'ok  ':'FAIL')+' '+n+(x!==undefined?' '+JSON.stringify(x):''));
const ev=(ty,x)=>dispatchEvent(new PointerEvent(ty,{clientX:x,cancelable:true}));
const adv=s=>{stop=0;for(let i=0;i<Math.round(s*200);i++){stop=0;step(.005)}};
const set=(w,q,g={},left=0,red=false,dir=1,n=1)=>{begin(w,q);god=g;foe.max=foe.pz=1000;ehp=1000;br=0;lock=0;held=false;down=null;chain={n,i:0,clean:true,just:0,par:0,red,dir,dur:1,hit:t+left};fx.length=0};
const opn=(w,q,g)=>{set(w,q,g);openUp()};
for(const w of['taiken','katana','kama','ken','tate']){set(w,'none',{},.05);ev('pointerdown',200);if(w==='kama')adv(.1);ok(w+' JUST→隙',br===14&&!!op&&op.D===1.2);ev('pointerup',200);ok(w+' すぐ離しても空振りしない',!!op&&ehp===1000);
set(w,'none',{},.13);ev('pointerdown',200);if(w==='kama')adv(.1);ok(w+' GOOD +8',br===8);ev('pointerup',200);
set(w,'none',{},.2);ev('pointerdown',200);ev('pointermove',160);ok(w+' 白スワイプ回避 ゲージなし',br===0&&!!op);ev('pointerup',160);ok(w+' 刻印',seals===(w==='kama'?1:0));
set(w,'none',{},.03,true,1);ev('pointerdown',200);ev('pointermove',240);ok(w+' 赤JUST +15',br===15);ev('pointerup',240);
set(w,'none',{},.03,true,1);dodge(-1);ok(w+' 赤は左右どちらでも避けられる',!!op&&stat.dodge===1);set(w,'none',{},.2,true,1);dodge(1);adv(.5);ok(w+' 赤は早すぎると当たる',stat.hurt===1&&!stat.dodge,[stat.hurt,stat.dodge]);set(w,'none',{},.2,false,1);dodge(1);ok(w+' 白の回避は今まで通り長い',stat.dodge===1);
set(w,'none',{},.2);ev('pointerdown',200);ev('pointerup',200);ok(w+' 早押し硬直',lock>t&&!op);
set(w,'none',{},0);adv(.3);ok(w+' 被弾',hp===72,hp);
opn(w,'none');adv(1.15);ok(w+' 斬り返しは普通の攻撃になる',!op&&chain.free&&Math.abs(chain.hit-t-.05)<.02);ev('pointerdown',200);if(w==='kama')adv(.1);ok(w+' それをパリィ→隙1.2',!!op&&op.D===1.2);ev('pointerup',200);
opn(w,'none');adv(.1);press(200);adv(1.25);ok(w+' 離し遅れは斬られる',hp===72&&ch===null&&!op,hp);lift();
set(w,'none');gauge(1000);ok(w+' ひざまずき',!!knee);press(200);adv(.7);lift();ok(w+' 決め技開始',!!fin);adv(2.6);ok(w+' 決め技で撃破→神選択',scene==='god',[scene,ehp]);
set(w,'none');gauge(1000);adv(2.05);ok(w+' 決め技の時間切れ',!knee&&br===500&&hp===100);
set(w,'none');gauge(1000);press(200);adv(2.05);ok(w+' 溜めすぎ',!knee&&hp===72);lift()}
opn('taiken','none');adv(.05);press();adv(.3);lift();ok('大剣 浅い7',ehp===993,ehp);
opn('taiken','none');adv(.05);press();adv(.7);lift();ok('大剣 溜め18・無傷',ehp===982&&hp===100&&own===0);ok('ゲージ=18*1.5',Math.abs(br-27)<.01,br);
opn('taiken','none');adv(.05);press();adv(1.05);lift();ok('大剣 粉砕26・闘気+2',ehp===974&&!op&&own===2,[ehp,own]);
set('taiken','none',{},.03);press(200);ok('大剣 パリィで闘気+1',own===1);lift();
opn('taiken','none');own=3;adv(.05);press();adv(1.05);lift();ok('闘気粉砕40・使い切る',ehp===960&&own===0,[ehp,own]);
opn('taiken','none');own=3;adv(.05);press();adv(.2);lift();ok('浅い溜めでは闘気を使わない',ehp===993&&own===3);
opn('taiken','chikusei');own=3;adv(.05);press();adv(.2);lift();ok('蓄勢 浅くても解放',ehp===968&&own===0,ehp);
opn('taiken','funsai');let ds=[];for(let i=0;i<5;i++){ds.push(op.D);const e=op.t0+op.D;press();adv(e-t-.08);lift()}ok('粉砕の連続 1.2→.75',ds.join()==='1.2,1,0.85,0.75,0.75',ds);ok('  2回溜めて1回解放',ehp===1000-26*5-14&&own===3,[ehp,own]);
opn('taiken','zankyo');adv(.05);press();adv(.7);lift();const e1=ehp;adv(.5);ok('残響 追撃',e1===982&&ehp===970,[e1,ehp]);
opn('katana','none');adv(.05);press();let f=fl[0];adv(f[0]-t+.05);lift();ok('刀 光26・花+1',ehp===974&&own===1);
opn('katana','none');adv(.05);press();f=fl[0];own=2;adv(f[0]-t-.1);lift();ok('刀 早い7・花-1',ehp===993&&own===1);
opn('katana','none');adv(.05);press();f=fl[0];adv(f[0]+f[1]-t+.08);lift();ok('刀 遅い14',ehp===986);
let bad=0,mis=0;for(let i=0;i<300;i++){opn('katana',i%2?'none':'miokuri');adv(rnd(.03,.3));press();if(!fl.length)mis++;for(const q of fl)if(q[0]-t<.3||q[0]+q[1]>op.t0+op.D+.001)bad++;ch=null}ok('刀 光は花びらの0.3秒後・斬られる前',bad===0&&mis===0,[bad,mis]);
opn('katana','miokuri');adv(.05);press();f=fl[1];adv(f[0]-t+.05);lift();ok('見送り 2度目38',ehp===962,ehp);
opn('katana','shingan');chain.just=2;press();ok('心眼 光が延びる',Math.abs(fl[0][1]-.21)<.001);ch=null;
opn('katana','none');for(let i=0;i<4;i++){openUp();press();adv(fl[0][0]-t+.05);lift()}ok('刀 3枚咲くと次が+16',ehp===1000-26*4-16&&own===0,[ehp,own]);
opn('katana','hana');for(let i=0;i<3;i++){openUp();press();adv(fl[0][0]-t+.05);lift()}adv(.5);ok('花散らし 3枚目で+40',ehp===1000-78-40&&own===0,ehp);
for(const l of[.15,.05,0,-.05,-.15])for(const d of[-1,1]){set('kama','none',{},l);ev('pointerdown',200);adv(.06);ev('pointermove',200+d*12);ok('大鎌 直前に触れて振ると回避 '+l,seals===1&&br===0&&stat.dodge===1&&hp===100&&!!op,[seals,br,hp]);ev('pointerup',200)}
set('kama','none',{},.05);ev('pointerdown',200);adv(.03);ev('pointerup',203);ok('大鎌 タップは離した瞬間にパリィ',br===14&&seals===0,br);
set('kama','none',{},-.15);ev('pointerdown',200);adv(.1);ok('大鎌 遅めの押しっぱなしもパリィ',br===8&&hp===100,[br,hp]);ev('pointerup',200);
set('kama','none',{},.05);ev('pointerdown',200);adv(.5);ok('大鎌 パリィから押し続けて溜め',ch!==null&&stat.just===1);ev('pointerup',200);
opn('kama','none');seals=5;press();adv(.4);lift();ok('大鎌 途中で2つ・残り3',ehp===970&&seals===3,[ehp,seals]);
opn('kama','none');seals=5;press();adv(.85);lift();ok('大鎌 5つ60',ehp===940&&seals===0);
opn('kama','none');seals=3;press();adv(1.25);ok('大鎌 遅れは刻印-1',seals===2&&hp===72);lift();
set('kama','none');for(let i=0;i<9;i++)mark(1);ok('上限5',seals===5);set('kama','shukaku');for(let i=0;i<9;i++)mark(1);ok('大収穫 上限8',seals===8);
openUp();press();adv(.85);lift();ok('大収穫 5つで跳ねる',ehp===924,ehp);
opn('kama','kyumei');hp=50;seals=3;press();adv(.6);lift();ok('吸命 +9',hp===59,hp);
set('kama','mai',{},.03);press(200);lift();ok('死の舞 JUSTで刻印',seals===1);lift();
set('taiken','none',{rai:1},.03);press(200);ok('雷神 JUSTで落雷',ehp===993,ehp);lift();
opn('taiken','none',{fudo:1});press();adv(1.25);ok('不動 斬られても溜めが続く・半減',ch!==null&&!!op&&hp===86,hp);adv(.8);lift();ok('不動 そのまま粉砕',ehp===974&&hp===86,[ehp,hp]);
opn('katana','none',{fudo:1});press();adv(1.25);ok('不動+刀 光が引き直される',fl&&fl.length===1&&fl[0][0]>t);ch=null;
opn('ken','none');press(200);adv(.71);ok('拳 3発で6',ehp===994&&rn===3,[ehp,rn]);lift();ok('拳 早く離すと肘だけ9',ehp===985&&rn===0&&!echo&&cur==='hijiS',[ehp,cur]);adv(.5);ok('  鉄山靠は出ない',ehp===985);
opn('ken','none');press(200);adv(1.17);const g3=br;ok('拳 最大8発',rn===8&&ehp===984,[rn,ehp]);kc=0;lift();ok('拳 肘で弾く14・ゲージ+10',ehp===970&&Math.abs(br-g3-31)<.01&&cur==='hiji',[ehp,br-g3]);adv(.4);ok('拳 続けて鉄山靠20',ehp===949&&hp===100,ehp);
opn('ken','none');press(200);adv(1.25);ok('拳 少し遅れても間に合う',!!op&&hp===100);kc=0;lift();adv(.4);ok('  鉄山靠まで出る',ehp===949&&hp===100,ehp);
opn('ken','none');ev('pointerdown',200);adv(.5);ev('pointermove',230);ok('拳 少しの指ずれでは逃げない',ch!==null&&!!op);ev('pointermove',250);ok('拳 殴りながら逃げる',ch===null&&!op&&hp===100&&rn===0&&cur==='dodgeR');ev('pointerup',250);
for(const[k,w]of[[0,0],[200,12],[20000,24]]){opn('ken','shin');press(200);adv(1.17);kc=k;kmul();lift();adv(.36);const e4=ehp;adv(.8);const r=(e4-ehp)/Math.round(20*kmul());ok('震脚 コンボ'+k+'で追加の衝撃',Math.abs(r-w/20)<.08,[e4-ehp])}
opn('ken','nai');press(200);adv(.71);lift();ok('内勁 肘だけなら貯まったまま',nk===3);openUp();press(200);adv(1.17);lift();const e5=ehp;adv(.4);ok('内勁 鉄山靠で弾け、コンボは残る',nk===0&&e5-ehp===Math.round((4+16+22)*kmul())&&kc>0,[e5-ehp,kc]);
opn('ken','nai');kc=5000;press(200);adv(.3);ok('内勁 ランクが高いと多く貯まる',nk===2,nk);for(let i=0;i<99;i++)nk=Math.min(nkMax(),nk+rate());hud();ok('内勁 満タンでゲージ8',gval()===8&&full3());ch=null;
opn('ken','ren');hud();ok('連環 下のゲージなし',$('own').innerHTML===''&&!full3());
set('ken','none',{},.03);kc=100;press(200);lift();ok('コンボは全ルート JUSTで2倍',kc===200,kc);set('ken','none',{},.2);kc=50;ev('pointerdown',200);ev('pointermove',160);ev('pointerup',160);ok('回避ではコンボが途切れない',kc===50&&!!op);
set('taiken','none',{},.03);press(200);lift();ok('大剣にコンボはない',kc===0);
set('ken','ren',{},.03);kc=100;press(200);lift();ok('連環 JUSTで3倍',kc===300,kc);hurt('x');ok('被弾でコンボ0',kc===0);
set('ken','ren');kc=1e9;kup(1);ok('連環 上限',kc===9999999&&kmul()===2,[kc,kmul()]);
const an=[];for(let i=0;i<4;i++){set('ken','none',{},.03,false,1,4);chain.i=i;press(200);lift();an.push(cur)}ok('拳 パリィは左右交互の手',an[0]!==an[1]&&an[0]===an[2]&&an[1]===an[3]&&an.every(x=>x.startsWith('parry')),an);
opn('ken','none');press(200);const po=[];for(let i=0;i<118;i++){adv(.01);po.push(pose5().join(''))}ok('拳 5つの姿勢が溜め→決めの順に出る',[...new Set(po)].join()==='00,01,02,10,11,12,20,21,22,30,31,32,40,41,42',[...new Set(po)].join());ch=null;held=false;
set('ken','none');br=995;openUp();press(200);adv(.6);ok('拳 殴っている途中でひざまずく',!!knee&&ch===null&&hp===100);
set('ken','none');ehp=5;openUp();press(200);adv(1);ok('拳 殴り切って撃破',dead>0&&ehp===0);lift();
opn('ken','none',{fudo:1});press(200);adv(1.4);ok('不動+拳 斬られても殴り続ける',ch!==null&&rn===8&&hp===86,[rn,hp]);lift();
opn('taiken','none',{hou:1});hp=50;press();adv(.7);lift();ok('豊穣',ehp===978&&hp===55,[ehp,hp]);
opn('kama','none',{hou:1});seals=5;press();adv(.85);lift();ok('豊穣+大鎌 最後の1つが2倍',ehp===930,ehp);
opn('katana','none',{rai:1});adv(.05);press();f=fl[0];adv(f[0]-t+.05);lift();ok('雷神 反撃では落ちない',ehp===974,ehp);
opn('taiken','none',{shi:1});curse=6;press();adv(.7);lift();ok('死神 8つで弾ける',curse===0&&ehp===1000-18-18,[curse,ehp]);
set('taiken','none');ehp=foe.max=20;foe.pz=1000;openUp();press();adv(1.1);lift();ok('削り切りで撃破',dead>0&&ehp===0);
set('taiken','none');hp=30;hurt('x');ok('体力3割以上は一撃で倒れない',hp===2||hp===1,hp);hp=20;chain.hit=t-.3;adv(.02);ok('敗北',scene==='over',hp);
safe=true;set('taiken','none');hp=5;hurt('x');ok('練習',hp===1);safe=false;// 予知の図
let er1=0,er2=0,er3=0,er4=0,kq=0;for(let i=0;i<2000;i++){const m=makeMap();m.e.forEach((s,d)=>{for(const[a,b]of s){if(!(a in m.ty[d])||!(b in m.ty[d+1])||Math.abs(a-b)>1)er1++;for(const[c,x]of s)if((a-c)*(b-x)<0)er2++;if(m.ty[d][a]==='shizu'&&m.ty[d+1][b]==='shizu')er3++}for(const c of Object.keys(m.ty[d]))if(!s.some(q=>q[0]==c))er1++;for(const c of Object.keys(m.ty[d+1]))if(!s.some(q=>q[1]==c))er1++});
if(m.ty.some(x=>Object.keys(x).length<2))er1++;if(Object.values(m.ty[0]).some(x=>x!=='osou')||Object.values(m.ty[1]).includes('kyou')||Object.values(m.ty[5]).filter(x=>x==='shizu').length!==1)er4++}ok('図2000枚: 行き止まりなし・交差なし・静かな夜は続かない・日ごとの決まり',!(er1+er2+er3+er4),[er1,er2,er3,er4]);
mode='week';begin('taiken','none');ok('1週間 図から始まる',scene==='map'&&run.day===0);enter(opts()[0]);ok('襲撃が始まる',scene==='fight'&&list.length===1);
harm(999);adv(1.6);ok('勝つと権能',scene==='rest'&&$('panel').className==='p god');document.querySelector('#panel .card').click();ok('次の日へ',run.day===1&&scene==='map'&&Object.values(god)[0]===1);
run.day=4;run.pos=Object.keys(run.map.ty[3])[0]|0;run.map.ty[4]={0:'osou',1:'osou',2:'osou'};enter(1);ok('5日目の襲撃は3体',list.length===3);for(let i=0;i<3;i++){harm(999);adv(1.6)}ok('3体で1回だけ権能',scene==='rest');
run.day=2;run.map.ty[2]={0:'osou',1:'kyou',2:'osou'};enter(1);ok('強襲は型どおり',chain.pt&&chain.n===chain.pt.length);harm(999);adv(1.6);document.querySelector('[data-id=pow]').click();ok('鍛える',buf.pow===1.15);
run.day=3;run.map.ty[3]={0:'osou',1:'shizu',2:'osou'};hp=40;enter(1);document.querySelector('[data-id=heal]').click();ok('休む +45',hp===85,hp);
run.day=1;run.map.ty[1]={0:'osou',1:'kin',2:'osou'};enter(1);const g0=JSON.stringify(god);document.querySelector('[data-id=no]').click();ok('禁忌は断れる',JSON.stringify(god)===g0&&run.day===2);
run.day=6;ok('7日目は主',opts().join()==='1');enter(1);ok('主が来る',foe.k==='nushi');gauge(9999);press(200);adv(.7);lift();adv(2);ok('主は決め技1回では倒れず本気に',ehp===215&&foe.ph===1&&scene==='fight',[ehp,foe.ph]);newChain(.1);ok('本気の型',TY.nushi.pat2.includes(chain.pt));
ok('赤の三連は速い・遅い・速い',TY.nushi.pat2[1].map(q=>q[0]+q[1]).join()==='r1,r1.35,r0.7');
gauge(9999);press(200);adv(.7);lift();adv(2.8);ok('主を倒して1週間',scene==='win',[scene,ehp]);panel('menu');ok('連打だけのモードは無い',!$('vgo')&&!$('vw'));mode='rush';begin('ken','none');ok('そのあと普通に戦える',foe.max<1e4&&live());{const jn=()=>{fx.length=0;set('katana','none');parry(1);return fx.filter(f=>f.k==='vfx'||f.k==='spk').map(f=>f.n||'p').join('')},r=[jn()];for(let i=0;i<4;i++){$('jv').click();r.push(jn())}ok('JUSTの火花を切り替えられる',r.join()==='SSSH,DSH,pSH,,SSSH',r);begin('ken','none');const kl=[$('jv').textContent];for(let i=0;i<3;i++){$('jv').click();kl.push($('jv').textContent)}ok('拳は蓮を切り替えられる',kl.join()==='蓮 青磁,蓮 青,蓮 前の,蓮 青磁'&&kv===1,kl);{begin('kama','none');const a=$('tv').textContent,h=$('tv').style.display;$('tv').click();const b=$('tv').textContent;$('tv').click();begin('ken','none');ok('軌跡を切り替えられる',a+b==='軌跡 新しい軌跡 前の'&&tv===1&&h===''&&$('tv').style.display==='none',[a,b]);ok('軌跡の模様が読めた',trTex()&&TR.length===5&&TR[0].some(x=>x>200))}{const a=$('bv').textContent;$('bv').click();const b=$('bv').textContent;$('bv').click();ok('場所を切り替えられる',a==='場所 広間'&&b==='場所 聖堂'&&bv===1&&BGS.every(x=>x[1].width===200&&x[1].height===300),[a,b])}{const w=(m,sc,k,b)=>{bgmMode=m;scene=sc;const f=foe,v=bv;foe=Object.assign({},f,{k});bv=b;const r=bgWant();foe=f;bv=v;return r},sc=scene;const v=[w(0,'fight','omo',1),w(0,'fight','sei',1),w(0,'fight','nushi',1),w(1,'fight','sei',1),w(3,'fight','omo',1),w(0,'menu','sei',1),w(0,'god','omo',0),w(3,'over','omo',1),w(2,'win','omo',0)];bgmMode=0;scene=sc;ok('曲は戦いだけ、ほかは場所の環境音',v.join()==='vigil,vigil,anathema,vigil,,hiroma,seido,hiroma,seido',v)}{for(const w of['taiken','katana','kama','ken'])for(const red of[true,false]){set(w,'none',{},.17,red,1,3);ev('pointerdown',200);adv(.13);ev('pointermove',240);ev('pointerup',240);const b0=br,h=chain.hit-t,i=chain.i;ev('pointerdown',200);ev('pointerup',200);ok(w+(red?' 赤':' 白')+' ジャスト回避から一発',ehp===991&&(red?br>b0:br===b0)&&i===1&&chain.i===1&&h>.9&&live()&&hp===100,[ehp,b0,br,+h.toFixed(2)]);const e1=ehp;ev('pointerdown',200);ev('pointerup',200);ok(w+' 2発目は無い',ehp===e1);lock=0;soft=null;adv(chain.hit-t-.02);chain.red=false;ev('pointerdown',200);if(w==='kama')adv(.1);ev('pointerup',200);ok(w+' 続きの攻撃を弾ける',chain.i===2&&hp===100,[chain.i,hp])}
set('ken','none',{},.15,true,1,3);ev('pointerdown',200);ev('pointermove',240);ev('pointerup',240);ev('pointerdown',200);ok('ふつうの回避では殴れない',ehp===1000);ev('pointerup',200);set('ken','none',{},.03,true,1,3);ev('pointerdown',200);ev('pointermove',240);ev('pointerup',240);adv(.52);ev('pointerdown',200);ok('時間を過ぎると殴れない',ehp===1000);ev('pointerup',200);set('ken','none',{},.03,true,1,1);ev('pointerdown',200);ev('pointermove',240);ok('最後の一撃なら、いつもの反撃の隙',!!op&&t>=poke)}{const ks=w=>{set(w,'none',{},.03);fx.length=0;parry(true);return[...new Set(fx.map(f=>f.k+(f.n||'')))].sort().join()};ok('拳のパリィの火花は他と同じ',ks('ken')===ks('taiken')&&ks('ken').includes('vfx'),[ks('ken'),ks('taiken')])}ok('火花の絵が読めた',vI.complete&&vI.width>0);fx.length=0;parry(0);ok('GOODは前のまま',!fx.some(f=>f.k==='vfx'));begin('ken','none')}ok('音が全部読めた',Object.keys(SED).every(k=>seB[k]&&seB[k].filter(Boolean).length===SED[k].length));ok('頭の無音を切った',seB.just.concat(seB.punch).every(x=>x.h<.08),seB.just.map(x=>x.h));ok('読み込み中が消えた',!$('ld'));const PL=[];ac=ac||new AudioContext();const sb=se;se=(k,...q)=>{const z=sb(k,...q);if(z)PL.push(k);return z};let e0='';const did=(n,f,w)=>{PL.length=0;try{f()}catch(e){e0+=e}ok('音 '+n,w.every(x=>PL.includes(x)),PL.join())};
did('全部鳴る',()=>Object.keys(SED).forEach(k=>se(k)),Object.keys(SED));begin('taiken','none');did('JUST',()=>parry(true),['just']);seOwn=false;const n0=seL.fin_o;delete seL.fin;se('fin');ok('音 自作を外せる',seL.fin_o===n0&&seL.fin===0);seOwn=true;begin('katana','none');gauge(9999);let bt=0;did('時空断ち',()=>{press(200);adv(.7);lift();if(!PL.includes('jiku')||PL.includes('finK'))throw 1;const t1=t;for(let n=0;n<300&&!PL.includes('finK');n++)adv(1/60);bt=t-t1;adv(2)},['jiku','finK']);ok('音の山が斬る瞬間に合う',Math.abs(bt-.82)<.05,bt);
begin('taiken','none');openUp();did('大剣の溜め',()=>{press(200);adv(.3);if(!seC)throw 2;seCut();if(!seC)throw 3},['tame']);lift();seCut();ok('離すと溜めの音が止まる',!seC);openUp();press(200);adv(.2);adv(3);seCut();ok('斬られても止まる',!seC);lift();
{begin('katana','none');chain.hit=Infinity;stop=0;PL.length=0;go('strike');let at=[];for(let i=0;i<70;i++){const n=PL.length;frame(lastN+16);if(PL.length>n)at.push(+el.toFixed(2))}ok('納刀の音が1回、納まるコマで鳴る',PL.filter(x=>x==='noto').length===1&&at[0]>.53&&at[0]<.58,[PL,at]);PL.length=0;go('strike');for(let i=0;i<20;i++)frame(lastN+16);go('parry');for(let i=0;i<40;i++)frame(lastN+16);ok('途中で次の動きに移ると鳴らない',!PL.includes('noto'),PL)}
panel('menu');ok('聞き比べボタンは無い',!document.querySelector('[data-j]'));begin('taiken','none');did('GOOD',()=>parry(false),['good']);begin('ken','none');did('拳の払い',()=>parry(true),['just']);
did('ひざ',()=>gauge(9999),['kneel']);did('決め技',()=>{press(200);adv(.7);lift();adv(2)},['rise','fin','kill']);begin('ken','none');did('被弾',()=>hurt('x'),['hurt']);openUp();did('連打',()=>{press(200);adv(.7)},['punch','kick']);seOn=false;begin('taiken','none');did('切ると前の音',()=>{parry(true);if(PL.length)throw 1},[]);ok('切ると鳴らない',!PL.length&&!e0,e0);seOn=true;
mode='kari';begin('taiken','none');ok('狩人だけ 1体',list.length===1&&foe.k==='kari'&&T().name==='狩人');
{const seen=new Set();let bad=0;for(let i=0;i<120;i++){newChain(1);seen.add(chain.pt.map(q=>q.join()).join('/'));if(chain.pt.some(q=>q[0]==='r'&&q[1]<.85)||chain.n!==chain.pt.length)bad++}ok('狩人 5つの攻め方が出る',seen.size===5&&!bad,[seen.size,bad])}
{let n=0,g=0;for(let k=0;k<40;k++){T().pat=[[['w',1.6],['w',.42],['w',1.15]]];newChain(.5);const at=[];for(let i=0;i<900&&!op;i++){stop=0;step(.005);if(!op&&!chain.red&&chain.hit-t<=.02&&chain.hit-t>0&&at.length<3&&(!at.length||t-at.at(-1)>.2)){at.push(t);parry(true)}}if(op){g++;n=at.length>2?[at[1]-at[0],at[2]-at[1]]:0}ehp=foe.max;br=0;knee=null}ok('狩人 ずらした3発目まで弾くと隙ができる',g===40&&n[0]<.75&&n[1]>1,[g,n])}
harm(9999);adv(2.5);ok('狩人 倒すと終わる',scene==='win',scene);
{mode='ochi';begin('taiken','none');ok('堕ちた聖騎士 1体',list.length===1&&foe.k==='ochi'&&!!FOE);const mv=(s,f)=>{for(let i=0;i<Math.round(s*100);i++){stop=0;step(.01);enemy(.01);if(f&&f())return}},e=T(),all=[[0,e.pat],[1,e.pat2]],P0=e.pat,P2=e.pat2,bad=[],side=[],fl=new Set();let nh=0,zs=[9,-9],over=0;
for(const[ph,L]of all)for(const q of L)for(let k=0;k<4;k++){e.pat=e.pat2=[q];foe.ph=ph;ehp=foe.max;br=0;hp=100;op=null;knee=null;stun=0;newChain(.6);let li=-1;mv(9,()=>{if(op||chain.pt!==q||chain.i<li)return true;li=chain.i;const lf=chain.hit-t,M=MV[q[chain.i][3]];zs=[Math.min(zs[0],KP.z),Math.max(zs[1],KP.z)];if(!(kf>=0&&kf<FOE.p.length))over++;
if(chain.red&&lf<.62&&lf>M[2]-M[4]+.03){const x=FOE.p[kf][4];side.push((kflip<0?1-x:x)<.5===chain.dir>0);fl.add(chain.dir)}
if(lf<=.005){nh++;if(O.n!==M[0]||Math.abs(O.u-M[2])>.03)bad.push([q[chain.i][3],O.n,+O.u.toFixed(2)]);if(chain.red){chain.red=false}parry(true);return chain.i===0&&li===q.length-1}})}
ok('堕ちた聖騎士 素材の当たる瞬間と判定が合う',nh>=70&&!bad.length,[nh,bad.slice(0,4)]);ok('堕ちた聖騎士 赤は担いだ側だけが見える',side.length>100&&side.every(x=>x)&&fl.size===2,[side.length,side.filter(x=>!x).length,[...fl]]);ok('堕ちた聖騎士 間合いとコマが範囲内',!over&&zs[0]>-4.6&&zs[1]<-2.1,[over,zs]);
e.pat=P0;e.pat2=P2;begin('taiken','none');mv(.5);gauge(9999);press(200);mv(.7);lift();mv(2.2);ok('堕ちた聖騎士 1度目の決め技で本気に',foe.ph===1&&ehp>0&&scene==='fight',[foe.ph,ehp]);newChain(.1);ok('堕ちた聖騎士 本気の型',P2.includes(chain.pt));let w=0,nw=0;begin('taiken','none');safe=true;for(const[ph,L]of[[0,P0],[1,P2]])for(const q of L)for(let k=0;k<5;k++){e.pat=e.pat2=[q];foe.ph=ph;foe.max=ehp=9e5;newChain(.6);let c0=chain,z=0;nw++;mv(14,()=>{if(chain!==c0&&KP.w==='back'){z=1;return true}});w+=z}safe=false;e.pat=P0;e.pat2=P2;ok('堕ちた聖騎士 どの型の後も歩いて間合いを取り直す',w===nw,[w,nw]);begin('taiken','none');harm(9999);mv(2.5);ok('堕ちた聖騎士 倒すと終わる',scene==='win',scene)}mode='rush';begin('taiken','none');ok('連戦は8体',list.length===8);
{const G=(q,g={},m)=>{set('juu',q,g,9);if(m)mag=m;openUp();adv(.12)},tap=()=>{press(200);lift()};
set('juu','none',{},.05);ok('銃 満タン6発で始まる',mag.length===6);mag=[1];ev('pointerdown',200);ok('銃 JUSTで2発戻る',mag.length===3&&!!op,mag);ev('pointerup',200);set('juu','none',{},.12);mag=[1];ev('pointerdown',200);ok('銃 GOODで1発戻る',mag.length===2,mag);ev('pointerup',200);
G('none');tap();ok('銃 タップで1発6',ehp===994&&mag.length===5&&!!op,[ehp,mag.length]);tap();ok('銃 速すぎる連打は撃てない',mag.length===5);adv(1.3);ok('銃 当てると斬られない',!op&&!chain.free&&hp===100&&chain.clean);
G('none');for(let i=0;i<6;i++){tap();adv(.16)}ok('銃 1回の隙で6発撃ち切れる',ehp===964&&!mag.length,[ehp,mag]);tap();ok('銃 弾切れでは撃てない',ehp===964);adv(.6);ok('銃 撃ち切ると隙が早く終わる',!op);
G('none');press(200);adv(1.05);ok('銃 押しっぱなしで連射',mag.length===0&&ehp===964,[ehp,mag]);lift();
G('none',{},[]);tap();adv(1.1);ok('銃 弾なしの隙は、斬りが普通に来る',!op&&chain.free&&chain.dur===.4);adv(.06);chain.hit=t+.03;ev('pointerdown',200);ev('pointerup',200);ok('銃 その斬りを弾くと弾が戻る',mag.length===2,mag);
G('none',{},[1,1,1]);tap();adv(1.3);foe.max=60;ehp=1;harm(9);ok('銃 弾は次の敵へ残る',mag.length===2);nextFoe();ok('銃 次の敵でも2発',mag.length===2);
G('fb');tap();ok('まとめ撃ち タップでは撃てない',ehp===1000&&mag.length===6);G('fb');press(200);adv(.35);lift();ok('まとめ撃ち 3発込めて21',ehp===979&&mag.length===3,[ehp,mag]);G('fb');press(200);adv(.65);lift();ok('まとめ撃ち 6発で42',ehp===958&&!mag.length&&!op,[ehp,mag]);G('fb');press(200);adv(1.4);ok('まとめ撃ち 離し遅れは被弾',hp<100);lift();G('fb',{fudo:1});press(200);adv(1.4);ok('まとめ撃ち 不動で耐える',!!op&&ch!==null&&hp<100);lift();
set('juu','kyo',{},.03);mag=[1,1];ev('pointerdown',200);ev('pointerup',200);ok('強化弾 JUSTで1つ強化',mag.join()==='2,1,1,1',mag);set('juu','kyo',{},.03);ev('pointerdown',200);ev('pointerup',200);ok('強化弾 満タンなら1つ変わる',mag.join()==='2,1,1,1,1,1',mag);adv(.12);tap();ok('強化弾は12',ehp===988,ehp);set('juu','kyo',{},.12);mag=[1];ev('pointerdown',200);ev('pointerup',200);ok('強化弾 GOODは通常弾',mag.join()==='1,1',mag);
set('juu','san');ok('散弾 2発',mag.length===2);G('san');const b0=br;tap();ok('散弾 1発15と体勢',ehp===985&&br>=b0+29,[ehp,br]);set('juu','san',{},.03);mag=[];ev('pointerdown',200);ev('pointerup',200);ok('散弾 JUSTでも1発',mag.length===1);
G('none',{hou:1},[1,1,1,1,1,1]);hp=50;for(let i=0;i<6;i++){tap();adv(.16)}ok('豊穣 撃ち切りの最後が2倍と回復',ehp===958&&hp===55,[ehp,hp]);
begin('juu','none');ok('銃に不動は出ない',!GK().includes('fudo')&&GK().length===3);begin('juu','fb');ok('まとめ撃ちには出る',GK().includes('fudo'));
set('juu','none',{},.02,false,1,3);ev('pointerdown',200);ev('pointermove',240);ev('pointerup',240);const m0=mag.length;set('juu','none',{},.03,true,1,3);ev('pointerdown',200);ev('pointermove',240);ev('pointerup',240);ev('pointerdown',200);ok('銃 ジャスト回避の一発は弾を使わない',ehp===991&&mag.length===6,[ehp,mag.length]);ev('pointerup',200);
set('juu','none',{},9);foe.max=foe.pz=ehp=200;gauge(9999);press(200);adv(.7);lift();ok('銃 決め技に入る',!!fin&&cur==='leap');adv(2.5);ok('銃 決め技で倒す',dead||ehp<=0);
begin('juu','none');did('銃 音',()=>{openUp();adv(.1);tap()},['shot']);did('銃 弾切れの音',()=>{mag=[];adv(.3);press(200);lift()},['empty']);ok('銃 赤は使わない',!/#ff2|#f00|#ff3/.test(juuFx+''));hud();ok('銃 弾の表示6つ',$('own').children.length===6)}
{const hit_=(q,left,red,g)=>{set('tate',q,g||{},left,red);ev('pointerdown',200);ev('pointerup',200)},rel=(q,n,h,g)=>{opn('tate',q,g);sg=n;adv(.05);press(200);adv(h);lift()};
hit_('none',.03);ok('盾 JUST+20',sg===20&&!!op,sg);hit_('none',.13);ok('盾 GOOD+6',sg===6,sg);set('tate','none',{},.2);dodge(1);ok('盾 回避では溜まらない',sg===0&&!!op);
set('tate','none',{},0);sg=50;adv(.3);ok('盾 被弾で-30',sg===20&&hp===72,[sg,hp]);set('tate','none',{},.03);sg=95;press(200);lift();ok('盾 上限100',sg===100);
rel('none',50,.2);ok('盾 浅い7・光は残る',ehp===993&&sg===50,[ehp,sg]);rel('none',0,.7);ok('盾 光なしの最大22',ehp===978,ehp);rel('none',50,.7);ok('盾 光50で32・使い切る',ehp===968&&sg===0,[ehp,sg]);rel('none',99,.7);ok('盾 光99は42',ehp===958&&sg===0,ehp);
const tapB=(q,n,g)=>{opn('tate',q,g);sg=n;adv(.05);press(200);lift()};tapB('none',100);ok('盾 満タンはタップで即解放',cur==='burst'&&!op&&sg===0&&ch===null);adv(.15);ok('盾 解放は溜めてから斬る',ehp===1000&&tq.length===3,ehp);adv(.1);ok('盾 解放の1発目',ehp===984,ehp);adv(.9);ok('盾 解放は3連撃で合計63',ehp===937&&!tq.length,ehp);ok('盾 解放のあとも戦いが続く',isFinite(chain.hit)&&chain.hit-t>.5);
tapB('none',99);ok('盾 満タン前のタップは浅い斬り',ehp===993&&sg===99&&cur==='strikeS',[ehp,sg,cur]);tapB('heki',100);ok('聖壁 タップで解放しない',cur!=='burst'&&sg===100);{let SJ=[],LG=[];const go=(o,q='jsla')=>{SJ=[];LG=[];tapB(q,100);const T0=[TBH[1],TBH[2]],t0=t;let n=0,c=0;for(let k=0;k<400;k++){const dt=.01;TT+=dt;if(stop>0)stop-=dt;else step(dt);for(const x of [0,1])if(!(n&1<<x)&&o[x]!==null&&t-t0>=T0[x]+o[x]){n|=1<<x;press(200);lift()}for(const f of fx)if(f.k==='star'){f.t+=dt;if(f.t>=0&&!f.sn){f.sn=1;const q=tq.find(e=>e.i===jx.i+1);if(q)LG.push(q.t-t)}}const m=$('msg').textContent;if(m&&SJ[SJ.length-1]!==m)SJ.push(m);if(t-t0>1.35)break}return ehp};
go([-.05,-.05]);ok('グレイスブレード 両方合うと110',ehp===890&&sg===0,[ehp,sg]);go([0,0]);ok('  当たった直後でもよい',ehp===890&&sg===0,[ehp,sg]);go([-.05,null]);ok('  2撃目だけなら79',ehp===921&&sg===0,[ehp,sg]);go([null,-.05]);ok('  3撃目だけなら94',ehp===906&&sg===0,[ehp,sg]);
go([-.2,-.3]);ok('  早すぎは普通の63',ehp===937&&sg===0,[ehp,sg]);go([null,null]);ok('  押さなくても普通の63',ehp===937&&!jx,ehp);go([-.05,-.05],'none');ok('  権能なしでは出ない',ehp===937&&sg===0,[ehp,sg]);
{go([-.2,null]);ok('  早すぎたら「早い!」と返す',SJ.includes('早い!')&&!SJ.includes('威力2倍!!'),SJ.join());go([.16,-.05]);ok('  遅れたら「遅い!」、次の段はまだ合わせられる',SJ.includes('遅い!')&&SJ.includes('威力2倍!!')&&ehp===906,SJ.join()+ehp);go([-.05,-.05]);ok('  成功は「威力2倍!!」→「グレイスブレード!!」',SJ.includes('威力2倍!!')&&SJ.includes('グレイスブレード!!'),SJ.join());go([null,null]);ok('  星が光り始めてから押せば必ず間に合う',LG.length===2&&LG.every(x=>x<=JB+.001&&x>.08),LG.map(x=>x.toFixed(3)).join())}
tapB('jsla',100);for(let k=0;k<160;k++){TT+=.01;if(stop>0)stop-=.01;else step(.01);if(k%8===0){press(200);lift()}}ok('  連打では最大にならない',ehp>890,ehp);tapB('jsla',100);foe.max=60;ehp=10;adv(1.3);nextFoe();ok('  途中で倒しても次へ持ち越さない',!jx&&!tq.length)}
set('tate','none',{},.03);sg=95;press(200);adv(.3);ok('盾 弾いて満ちたら、押しっぱなしでも出る',cur==='burst'&&sg===0,cur);lift();tapB('none',100);foe.max=60;ehp=10;adv(1.2);ok('盾 解放の途中で倒しても壊れない',!!dead&&ehp===0);nextFoe();ok('盾 残りの連撃は次の敵へ持ち越さない',!tq.length);tapB('none',100,{hou:1});adv(1.2);ok('盾 解放にも豊穣',ehp===1000-Math.round(63*1.2),ehp);
wob(5);ok('盾 衝撃の揺れが始まり、消える',wobA()>4);TT+=1;ok('  1秒後には止まる',wobA()===0);
for(const w of ['taiken','katana','kama','ken','juu','tate']){set(w,'none',{},.03);TT+=2;wobA();press(200);lift();const a=wobA();ok('全身の揺れ 弾いた時 '+w,a>1.5&&a<=5,a);TT+=2;wobA();hurt('x');ok('  斬られた時 '+w,wobA()>3.5,wobA())}
TT+=2;wobA();wob(4);wob(1);ok('  弱い揺れは強い揺れを打ち消さない',wobA()>3);
hit_('futai',.03,true);ok('不退 赤JUSTを弾いて+40',sg===40&&!!op&&hp===100,[sg,hp]);set('tate','futai',{},.13,true);sg=50;press(200);lift();ok('不退 赤のカスは-20',sg===30&&!!op,sg);hit_('futai',.03);ok('不退 白は+20',sg===20);set('tate','futai',{},.4,true,1);ev('pointerdown',200);ok('不退 赤を早く触っても硬直しない',lock<=t&&soft==='red');adv(.25);ev('pointermove',240);ev('pointerup',240);ok('不退 赤のスワイプ回避も残る',!!op&&hp===100);
hit_('none',.03,true);ok('権能なしでは赤は弾けない',sg===0&&!op);
hit_('heki',.03);ok('聖壁 JUSTで40%返す',ehp===989&&sg===20,ehp);hit_('heki',.13);ok('聖壁 GOODで15%返す',ehp===996,ehp);rel('heki',100,.7);ok('聖壁 光は放てない',ehp===978&&sg===100,[ehp,sg]);
set('tate','heki',{},0);sg=100;adv(.3);ok('聖壁 満タンの被弾は無傷で250%',hp===100&&ehp===930&&sg===0,[hp,ehp,sg]);ok('聖壁 反射のあとも戦いが続く',!!op||isFinite(chain.hit));
opn('tate','heki');sg=100;adv(.1);press(200);adv(1.3);lift();ok('聖壁 離し遅れも返す',hp===100&&ehp===930&&!op&&isFinite(chain.hit),[hp,ehp]);set('tate','heki',{},0);sg=99;adv(.3);ok('聖壁 満タンでなければ被弾',hp===72);
set('tate','heki',{},.03);foe.max=60;ehp=5;press(200);lift();ok('聖壁 返す力で倒せる',ehp===0&&!!dead&&!op);set('tate','heki',{},0);foe.max=60;ehp=5;sg=100;adv(.3);ok('聖壁 反射で倒せる',!!dead&&hp===100);
rel('none',60,.7,{hou:1});ok('盾 豊穣',ehp===1000-Math.round(34*1.2),ehp);set('tate','none',{},.03);sg=60;foe.max=60;ehp=1;harm(9);nextFoe();ok('盾 光は次の敵へ残る',sg===60);begin('tate','none');ok('盾 出撃で光は0',sg===0);
did('盾 専用の音',()=>{set('tate','none',{},.03);press(200);lift()},['tateJ']);did('盾 GOODの音',()=>{set('tate','none',{},.13);press(200);lift()},['tateG']);did('盾 反射の音',()=>{set('tate','heki',{},0);sg=100;adv(.3)},['wall']);
ok('盾 赤は使わない',!/#ff2|#f00|#ff3/.test(tateFx+''+tateGlow));begin('tate','none');sg=100;ok('盾 光の位置は全コマ分',HP.length===NF&&HP.every(q=>q.length===3&&q[0][0]>0&&q[1][0]>5));ok('盾 剣を握る手の位置も全コマ分',HP.every(q=>q[2].length===2&&q[2][0]>0&&q[2][0]<320&&q[2][1]>0&&q[2][1]<384));hud();ok('盾 ゲージのバーは出さない',$('own').children.length===0)}
return o});console.log(out.join('\n'));
console.log('errors',errs);await b.close()})()