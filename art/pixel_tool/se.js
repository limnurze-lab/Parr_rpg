// ---- 効果音: 組んだ音(SED)を鳴らす。切ってある時と、まだ音が使えない時は false を返し、前の電子音に任せる
let seJ='',seOn=true,seOwn=true,seB=null,seM=null;const seL={};
function seLoad(){if(seB)return;seB={};seM=ac.createDynamicsCompressor();seM.threshold.value=-10;seM.ratio.value=6;seM.attack.value=.002;seM.release.value=.12;seM.connect(ac.destination);     // 重なっても割れないように抑える
for(const k in SED)seB[k]=SED[k].map(s=>{const b=atob(s),n=b.length>>1,B=ac.createBuffer(1,n,32000),d=B.getChannelData(0);for(let i=0;i<n;i++){const v=b.charCodeAt(i*2)|b.charCodeAt(i*2+1)<<8;d[i]=(v>32767?v-65536:v)/32768}return B})}
function se(k,v=1,r=1,at=0){if(!seOn||!ac)return false;seLoad();if(k==='just')k+=seJ;if(seOwn&&seB[k+'_o'])k+='_o';const L=seB[k];let i=Math.floor(Math.random()*L.length);if(L.length>1&&i===seL[k])i=(i+1)%L.length;seL[k]=i;     // 同じ音を続けて鳴らさない
const s=ac.createBufferSource(),g=ac.createGain();s.buffer=L[i];s.playbackRate.value=r*(k==='rise'?1:.97+Math.random()*.06);g.gain.value=v*.8;s.connect(g);g.connect(seM);s.start(ac.currentTime+at);return true}
addEventListener('click',e=>{if(e.target.closest&&e.target.closest('button')&&!e.target.closest('[data-j]'))se('ui')});
