// 雨と雷の戦場: 堕ちた聖騎士だけ。暗闇の雨 → 目が灯る → 落雷で影と名が浮かぶ → 灯りが戻って戦いへ。待ちきれない人は、画面に触れるとすぐ雷が落ちる
const AM1=1.5,AMW=2;let am=null,amB=null,amR=null;     // AM1=雷が落ちる秒 AMW=雷から最初の構えまで
const amA=()=>!!am&&am.f===foe&&(scene==='fight'||scene==='over'||scene==='win'),amT=()=>t-am.t0,amDark=()=>amA()?1-clamp((amT()-AM1)/.95):0;
function amIn(){if(amB===null)amB=bv;setBg(0);am={f:foe,t0:t,z:0,l:null,nx:TT+16,q:1};$('ttl').className=''}
function amOut(){am=null;if(amB!==null){setBg(amB);amB=null}}
// 光り方: 一度またたいてから、尾を引いて消える。間に近い雷が続いても、強い点滅にはしない
function amFl(){const l=amA()&&am.l;if(!l)return 0;const u=TT-l.t;return l.a*(u<.06?1:u<.12?.35:u<.19?.8:.8*Math.exp(-(u-.19)*6))}
function amBolt(a){if(am.l&&TT-am.l.t<1)return;am.l={t:TT,a};amSnd(a)}
function amSnd(a){if(!ac||ac.state!=='running'||!bgF)return;const b=bgB.kaminari,n=ac.currentTime+(a<.7?.7:.07);if(b&&b.duration)for(const[r,v]of a<.7?[[.85,.5]]:[[1.15,1],[.7,1]]){const s=ac.createBufferSource(),g=ac.createGain();s.buffer=b;s.playbackRate.value=r;g.gain.value=v;s.connect(g);g.connect(bgD);s.start(n,BGM.kaminari.s,BGM.kaminari.n)}if(a>=.7)se('kneel',.8,.8)}
function amStep(){if(!am||am.f!==foe)return;if(!am.z&&amT()>=AM1){am.z=1;amBolt(1);shake=Math.max(shake,.12);title(T().name,'gold')}
if(am.z&&TT>am.nx&&live()&&!op&&!knee&&isFinite(chain.hit)&&chain.i===0&&chain.hit-t>chain.dur+.35){am.nx=TT+12+Math.random()*10;amBolt(.4)}}     // 遠い雷は、敵が構えていない間だけ
function amSkip(){if(!amA()||am.z||op||knee)return false;const d=AM1-amT();if(d>0){am.t0-=d;chain.hit-=d}return true}
// 人の暗さ: 暗闇では影、落雷の瞬間は光を背にした影
const amK=(k,h)=>{const d=Math.max(amDark()*(h?.88:.97),amFl()*(h?.55:.95)*(am&&am.l&&am.l.a>.7?1:.5));if(d>k.w)k.set(.02,.022,.05,d)};
function amDraw(){const on=amA();document.body.classList.toggle('ame',on&&!am.z);if(!on)return;am.q+=((dead||scene==='win'?.25:1)-am.q)*.02;const f=amFl(),n=Math.round(190*am.q),C=f>.3?'#e6eeff':'#b4c4e6';
for(let i=0;i<n;i++){const v=1.5+(i*.731%1)*1.1,p=i*.377+t*v,c=Math.floor(p),y=(p-c)*1.16-.1,x=(i*.618+c*.447)%1*1.25-.05,L=Math.round(7+(i*.731%1)*15),X=(x-y*.16)*rw,Y=y*rh;g.globalAlpha=(.2+(i*.731%1)*.3)*(1+f);for(let j=0;j<3;j++)px(X-j*L*.06,Y+j*L/3,1,L/3,C)}
for(let i=0;i<44*am.q;i++){const p=i*.271+t*2.6,c=Math.floor(p),u=p-c,z=-4.5+((i*.618+c*.381)%1)*5.6,q=pr3(((i*.437+c*.733)%1-.5)*(6-z*.5),0,z);if(q[1]<0)continue;const X=q[0]*rw,Y=(1-q[1])*rh,w=1+Math.round(u*3);g.globalAlpha=(1-u)*.6*(1+f);px(X-w,Y,1,1,C);px(X+w,Y,1,1,C);if(u<.4)px(X,Y-2-u*5,1,2,C)}g.globalAlpha=1}     // 床で跳ねる粒
// 雨の音: 始まりは前に出し、戦いでは曲の下へ
function amSndTick(n){if(!am)return;if(amA())['ame','kaminari','anathema','anathemaV'].forEach(bgLoad);const b=bgB.ame;if(amA()&&!amR&&b&&b.duration){const s=ac.createBufferSource(),v=ac.createGain(),m=BGM.ame;s.buffer=b;s.loop=true;s.loopStart=m.s;s.loopEnd=m.s+m.n;v.gain.value=0;s.connect(v);v.connect(bgF);s.start(n,m.s);amR={s,v}}if(amR)amR.v.gain.setTargetAtTime(amA()?(am.z?.5:1.1)*am.q:0,n,am.z?.5:.15)}
function amSndOff(n){if(amR&&!am){amR.v.gain.setTargetAtTime(0,n,.3);amR.s.stop(n+2);amR=null}}
