// ---- 曲: 普段の戦い=vigil、精鋭と主=anathema。倒しても止めずに続ける。JUSTと決め技の瞬間だけ引っ込める
let bgmMode=0,bgN=null,bgO=null,bgG=null,bgF=null,bgD=null,bgDuck=0;const bgB={},BGN=['自動','静','激','なし'];
function bgLoad(k){if(bgB[k])return;bgB[k]=1;const s=atob(BGM[k].d),u=new Uint8Array(s.length);for(let i=0;i<u.length;i++)u[i]=s.charCodeAt(i);const OC=window.OfflineAudioContext||window.webkitOfflineAudioContext;try{const p=new OC(2,1,32000).decodeAudioData(u.buffer,b=>{bgB[k]=b},()=>{});if(p&&p.catch)p.catch(()=>{})}catch(e){}}
const bgWant=()=>bgmMode===3||scene==='menu'||scene==='win'?null:bgmMode===1?'vigil':bgmMode===2?'anathema':foe&&(T().el||T().pat2)?'anathema':scene==='fight'||bgN?bgN==='anathema'&&scene!=='fight'?bgN:'vigil':null;
function bgDip(v,d){if(!ac||!bgD)return;const g=bgD.gain,n=ac.currentTime;g.cancelScheduledValues(n);g.setTargetAtTime(v,n,.012);g.setTargetAtTime(1,n+d,.16);bgDuck=v}
function bgmTick(){if(!ac||ac.state!=='running')return;const n=ac.currentTime;if(!bgG){bgG=ac.createGain();bgG.gain.value=1;bgF=ac.createBiquadFilter();bgF.type='lowpass';bgF.frequency.value=16000;bgF.Q.value=.3;bgD=ac.createGain();bgF.connect(bgD);bgD.connect(bgG);bgG.connect(ac.destination)}
bgF.frequency.setTargetAtTime(scene==='over'?260:scene==='god'?900:fin&&fin.s<2||knee?650:16000,n,fin&&fin.s===2?.03:.12);bgG.gain.setTargetAtTime((scene==='over'?.45:scene==='god'?.6:1)*1.15,n,.3);
const k=bgWant();if(k===bgN)return;if(k){bgLoad(k);if(!bgB[k].duration)return}
if(bgO){const o=bgO;o.g.gain.setTargetAtTime(0,n,.35);o.s.stop(n+2)}bgO=null;bgN=k;if(!k)return;const s=ac.createBufferSource(),g=ac.createGain(),m=BGM[k];s.buffer=bgB[k];s.loop=true;s.loopStart=m.s;s.loopEnd=m.s+m.n;g.gain.value=0;g.gain.setTargetAtTime(1,n,.5);s.connect(g);g.connect(bgF);s.start(n,m.s);bgO={s,g}}
document.addEventListener('visibilitychange',()=>{if(ac)document.hidden?ac.suspend():ac.resume()});     // 画面を離れたら黙る
$('mv').onclick=()=>{bgmMode=(bgmMode+1)%4;$('mv').textContent='曲 '+BGN[bgmMode]};
