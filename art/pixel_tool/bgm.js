// ---- 曲: 普段の戦い=vigil、主=anathema。戦い以外は環境音(聖堂=風と水滴 広間=窓の雨)。戦いに戻ると曲は続きから。anathemaは声だけ別に持ち、主が本気になったら声の濃い所へ飛んで重ねる。JUSTと決め技の瞬間だけ引っ込める
let bgmMode=0,bgN=null,bgO=null,bgG=null,bgF=null,bgD=null,bgDuck=0;const bgB={},BGN=['自動','静','激','なし'];
function bgLoad(k){if(bgB[k])return;bgB[k]=1;const OC=window.OfflineAudioContext||window.webkitOfflineAudioContext;fetch(BGM[k].d).then(r=>r.ok?r.arrayBuffer():Promise.reject()).then(u=>{const p=new OC(2,1,32000).decodeAudioData(u,b=>{bgB[k]=b},()=>{});if(p&&p.catch)p.catch(()=>{})}).catch(()=>setTimeout(()=>{bgB[k]=0},5000))}     // 読めなければ5秒おいてもう一度
const bgWant=()=>scene!=='fight'?bv?'hiroma':'seido':bgmMode===3?null:bgmMode===1?'vigil':bgmMode===2?'anathema':foe&&T().pat2?'anathema':'vigil',bgPos={};
function bgDip(v,d){if(!ac||!bgD)return;const g=bgD.gain,n=ac.currentTime;g.cancelScheduledValues(n);g.setTargetAtTime(v,n,.012);g.setTargetAtTime(1,n+d,.16);bgDuck=v}
// 遠雷: 広間にいる時だけ、20〜50秒に1度、向きと高さを変えて
let thN=0;function thunder(n){if(bgN!=='hiroma'){thN=0;return}bgLoad('kaminari');const b=bgB.kaminari;if(!thN){thN=n+6+Math.random()*10;return}if(n<thN||!b.duration)return;thN=n+20+Math.random()*30;const s=ac.createBufferSource(),g=ac.createGain(),m=BGM.kaminari,r=.8+Math.random()*.25;s.buffer=b;s.playbackRate.value=r;g.gain.value=.35+Math.random()*.35;let z=g;if(ac.createStereoPanner){z=ac.createStereoPanner();z.pan.value=Math.random()*1.4-.7;g.connect(z)}s.connect(g);z.connect(bgF);s.start(n,m.s+.15,m.n);bgTh=(bgTh||0)+1}let bgTh=0;
const bgVox=()=>bgmMode===2||bgmMode===0&&foe&&foe.ph>0;
function bgmTick(){if(!ac||ac.state!=='running')return;const n=ac.currentTime;if(!bgG){bgG=ac.createGain();bgG.gain.value=1.15;bgF=ac.createBiquadFilter();bgF.type='lowpass';bgF.frequency.value=16000;bgF.Q.value=.3;bgD=ac.createGain();bgF.connect(bgD);bgD.connect(bgG);bgG.connect(ac.destination)}
bgF.frequency.setTargetAtTime(scene==='fight'&&(fin&&fin.s<2||knee)?650:16000,n,fin&&fin.s===2?.03:.12);
thunder(n);const k=bgWant(),kv_=k&&BGM[k+'V']?k+'V':null;if(k===bgN){if(bgO&&bgO.v){const w=bgVox();if(w&&!bgO.on&&!bgmMode){bgPos[k]=54-BGM[k].o;bgN='';bgPlay(k,kv_,n,1);return}bgO.on=w;bgO.v.gain.setTargetAtTime(w?1:0,n,.15)}return}
if(k){bgLoad(k);if(!bgB[k].duration)return;if(kv_){bgLoad(kv_);if(!bgB[kv_].duration)return}}bgPlay(k,kv_,n,0)}
function bgPlay(k,kv_,n,jump){
if(bgO){const o=bgO;if(!jump)bgPos[bgN]=(o.p+n-o.t)%BGM[bgN].n;o.g.gain.setTargetAtTime(0,n,jump?.03:.35);o.s.stop(n+2);if(o.s2)o.s2.stop(n+2)}bgO=null;bgN=k;if(!k)return;const s=ac.createBufferSource(),g=ac.createGain(),m=BGM[k];s.buffer=bgB[k];s.loop=true;s.loopStart=m.s;s.loopEnd=m.s+m.n;g.gain.value=0;g.gain.setTargetAtTime(1,n,jump?.03:.5);s.connect(g);g.connect(bgF);const p=bgPos[k]||0;s.start(n,m.s+p);bgO={s,g,p,t:n};if(kv_){const z=ac.createBufferSource(),v=ac.createGain(),on=bgVox();z.buffer=bgB[kv_];z.loop=true;z.loopStart=m.s;z.loopEnd=m.s+m.n;v.gain.value=on?1:0;z.connect(v);v.connect(g);z.start(n,m.s+p);Object.assign(bgO,{s2:z,v,on})}}
document.addEventListener('visibilitychange',()=>{if(ac)document.hidden?ac.suspend():ac.resume()});     // 画面を離れたら黙る
$('mv').onclick=()=>{bgmMode=(bgmMode+1)%4;$('mv').textContent='曲 '+BGN[bgmMode]};
