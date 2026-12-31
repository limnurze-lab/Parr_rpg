// ---- 連打だけを見る(拳): 敵は打ってこない。速さを変える、1コマずつ送る、1発だけ繰り返す
let vw=null;const VN=['飛び込み突き','蹴り上げ','足払い','宙の蹴り','着地の突き'],VS=['溜め','決め','ゆるみ'];
const vIdx=()=>{const[p,i]=pose5();return p*3+i};
function vReset(){fx.length=0;stop=0;openUp();op.D=99;charge();ehp=foe.max;br=0;kc=0;dead=0;$('msg').textContent='';msgT=0}
function vSeek(n){if(n<=vIdx())vReset();vw.sk=1;const A=ac;ac=null;for(let i=0;i<400&&vIdx()<n;i++){const a=vIdx();vw.go=1/60;frame(lastN);if(vIdx()!==a&&vIdx()<n)fx.length=0}ac=A;vw.sk=0;vw.go=0}
function vDt(dt){if(vw.sk)return vw.go;if(vw.stop)return 0;dt*=vw.sp;if(vw.n<0||vw.n>3){if(t>ch+1.55)vSeek(vw.n<0?0:12);return dt}if(vIdx()<vw.n*3||t+dt>=ch+PT[vw.n+1]-.076){vw.w+=dt;if(vw.w<.3)return 0;vw.w=0;vSeek(vw.n*3)}     // 1発だけの時は、打ち終わりで少し間を置いて繰り返す
return dt}
function vBar(){const b=(a,s,on)=>`<button data-v="${a}" class="${on?'on':''}">${s}</button>`,q=$('vw');q.innerHTML='<b id="vl"></b><div>'+b('n-1','通し',vw.n<0)+VN.map((_,i)=>b('n'+i,i+1,vw.n===i)).join('')+'</div><div>'+[[1,'等速'],[.5,'1/2'],[.25,'1/4']].map(([s,l])=>b('s'+s,l,!vw.stop&&vw.sp===s)).join('')+b('b','◀コマ')+b('f','コマ▶')+'</div>';
q.querySelectorAll('button').forEach(x=>x.onclick=()=>{const a=x.dataset.v,v=+a.slice(1);if(a[0]==='n'){vw.n=v;vSeek(v<0?0:v*3)}if(a[0]==='s'){vw.sp=v;vw.stop=0}if(a==='f'||a==='b'){vw.stop=1;const s=vw.n<0?0:vw.n*3,l=vw.n<0?15:3;vSeek(s+(vIdx()-s+(a==='f'?1:l-1)+l)%l)}vBar()})}
function vLabel(){const[p,i]=pose5(),s=`${p+1} ${VN[p]}　${VS[i]}`,e=$('vl');if(e&&e.textContent!==s)e.textContent=s}
function vStart(){const m=mode;mode='rush';$('panel').style.display='none';begin('ken','none');mode=m;foe.max=foe.pz=1e6;vw={sp:1,n:-1,stop:0,sk:0,go:0,w:0};document.body.classList.add('vw');vReset();vBar()}
function vEnd(){vw=null;document.body.classList.remove('vw');$('vw').innerHTML=''}
