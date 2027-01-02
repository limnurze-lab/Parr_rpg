// 声: 暗い画面に一行ずつ浮かべて消す。誰の声かは書かない。言葉は text.js の KOE。下の画面は先に出来ていて、幕が上がると見える。触れると飛ばせる
const KO=document.createElement('div');KO.id='koe';document.body.append(KO);let koT=[],koN=0;
function koe(k){const L=KOE[k];if(!L)return;koT.forEach(clearTimeout);KO.innerHTML=L.map((s,i)=>`<p style="animation-delay:${.7+i*1.5}s">${s}</p>`).join('');KO.className='on';KO.k=k;koN=performance.now();koT=[setTimeout(koEnd,(.7+(L.length-1)*1.5+3.1)*1000)]}
function koEnd(){koT.forEach(clearTimeout);KO.className='off';KO.k='';koT=[setTimeout(()=>KO.className='',900)]}
['touchstart','touchend','pointerdown','pointerup','mousedown','mouseup','click'].forEach(e=>KO.addEventListener(e,x=>{x.stopPropagation();if(e==='click'&&KO.className==='on'&&performance.now()-koN>600)koEnd()}));     // 戦いの連打がそのまま流れ込んで消えないよう、出てすぐは受けない
// 週の主の言葉: 戦いの画面の上に浮かべる。出た時は、消えてから大きな名前が出る。倒れた時は、読み終えるまで次へ進まない(NT秒)
const NU=document.createElement('div');NU.id='nu';document.body.append(NU);const NT=3;
function nuSay(i){const L=NUSHI_T[foe.k];NU.className='';NU.textContent='';if(!L)return false;NU.textContent=L[i];void NU.offsetWidth;NU.className=i?'on e':'on';return true}
