// ---- 効果音: 組んだ音(SED)を鳴らす。切ってある時と、まだ音が使えない時は false を返し、前の電子音に任せる
let seOn=true,seOwn=true,seM=null,seS=null,seC=null;const seL={},seB={};
{const OC=window.OfflineAudioContext||window.webkitOfflineAudioContext;if(OC)try{const o=new OC(1,1,44100);for(const k in SED)SED[k].forEach((s,i)=>{const b=atob(s),u=new Uint8Array(b.length);for(let j=0;j<u.length;j++)u[j]=b.charCodeAt(j);     // 始まる前に、裏で読み込んでおく
const p=o.decodeAudioData(u.buffer,B=>{const d=B.getChannelData(0);let h=0;while(h<d.length&&Math.abs(d[h])<.004)h++;(seB[k]=seB[k]||[])[i]={B,h:Math.max(0,h/B.sampleRate-.001)}},()=>{});if(p&&p.catch)p.catch(()=>{})})}catch(e){}}
function se(k,v=1,r=1,at=0){if(!seOn||!ac)return false;if(!seM){seM=ac.createDynamicsCompressor();seM.threshold.value=-10;seM.ratio.value=6;seM.attack.value=.002;seM.release.value=.12;seM.connect(ac.destination)}     // 重なっても割れないように抑える
if(seOwn&&seB[k+'_o'])k+='_o';const L=seB[k]&&seB[k].filter(Boolean);if(!L||!L.length)return false;let i=Math.floor(Math.random()*L.length);if(L.length>1&&i===seL[k])i=(i+1)%L.length;seL[k]=i;     // 同じ音を続けて鳴らさない
const s=ac.createBufferSource(),g=ac.createGain();s.buffer=L[i].B;s.playbackRate.value=r*(k==='rise'||k==='jiku'?1:.97+Math.random()*.06);g.gain.value=v*.8;s.connect(g);g.connect(seM);s.start(ac.currentTime+at,L[i].h);seS={s,g};return true}
// 溜めの音: 溜めが終わったら、すっと止める
function seCut(){if(!seC||ch!==null&&scene==='fight')return;const n=ac.currentTime,{s,g}=seC;seC=null;g.gain.setValueAtTime(g.gain.value,n);g.gain.linearRampToValueAtTime(0,n+.07);s.stop(n+.08)}
addEventListener('click',e=>{if(e.target.closest&&e.target.closest('button'))se('ui')});
