// 銃: 回収して撃つ。弾倉 mag=[1か2,...](2は強化弾、前から撃つ)。隙の間はタップで撃ち放題、押しっぱなしで連射。まとめ撃ち(fb)だけは長押しで込めて離す
let mag=[],shT=0;const mcap=()=>pk==='san'?2:6,fbN=()=>ch!==null&&op?Math.min(mag.length,Math.floor((t-ch+.001)/.1)):0;
// パリィで1発、JUSTで2発戻る(散弾は1発ずつ)。強化弾の権能は、JUSTの1発が強化弾。満タンの時は、弾倉の弾が1つ強化弾に変わる
function reload(just){const a=mag.length,c=mcap(),n=just&&pk!=='san'?2:1;let p=just&&pk==='kyo'?1:0;if(p&&a>=c){const i=mag.indexOf(1);if(i>=0){mag.splice(i,1);mag.unshift(2)}}for(let i=0;i<n&&mag.length<c;i++){if(p){p=0;mag.unshift(2)}else mag.push(1)}if(mag.length>a||pk==='kyo'&&just)se('load')||beep(1300,.05,'square',.06)}
function empty(){if(t<shT)return;shT=t+.24;se('empty')||beep(1900,.03,'square',.08);say(op&&op.sh?'撃ち切った':'弾切れ',.4)}
const lastBonus=on=>{if(!on||!lv('hou'))return 1;heal(3+2*lv('hou'));return 2+.2*(lv('hou')-1)};
function shoot(){if(!op||t<shT||t<op.t0+.08)return;if(!mag.length){empty();return}
const p=mag.shift(),sg=pk==='san';op.sh=(op.sh||0)+1;rn=op.sh;rt=t;shT=t+(sg?.36:.15);if(op.sh===1)stat.ctr++;if(!mag.length)stat.hit++;
const m=lastBonus(op.sh===mcap());go('strike');stop=sg?.07:.025;shake=Math.max(shake,sg?.13:.06);zoom=Math.max(zoom,sg?.7:.25);$('fl').style.opacity=sg?.2:.08;fx.push({k:'shot',t:0,d:.2,p,n:sg?7:1,s:op.sh});se(sg?'fb':'shot')||beep(sg?90:150,.2,'sawtooth',.2);
wob(sg||p>1||m>1?3.4:2.4);harm((sg?15:6)*p*m*buf.pow*buf.own,{cu:1,big:sg||p>1||m>1,c:p>1?'#9ff0ff':'#fff'});if(sg&&ehp>0&&!knee)gauge(7);if(op&&!mag.length)op.D=Math.min(op.D,t-op.t0+.45)}
// まとめ撃ち: 1発0.1秒で込める
function volley(){const n=fbN(),k=op.k;if(!n){ch=null;go('idle');mag.length?say('長押しで込めろ',.5):empty();return}
const all=n>=mcap(),big=n>=4,m=lastBonus(all);mag.splice(0,n);ch=null;stat.ctr++;if(all)stat.hit++;go(big?'land':'strike');stop=big?.2:.08;shake=big?.2:.09;zoom=big?1.3:.5;$('fl').style.opacity=big?.45:.15;fx.push({k:'shot',t:0,d:.3,p:1,n,s:3});if(big)burst(30,'#ffe0a8');se('fb')||beep(70,.4,'sawtooth',.25);say(all?'全弾発射!!':n+'発!',.8);
stun=t+(all?.6:.4);op=null;chain.hit=Infinity;wob(4.5);harm((7*n+(m>1?7*(m-1):0))*buf.pow*buf.own,{big,cu:n});if(ehp>0&&!knee)newChain(rnd(.45,.6)+rnd(...T().ma)*.7)}
// 隙の間の進行。true を返したら、いつもの斬り返しへは進まない: 1発でも当てていれば、敵は斬ってこない
function stepJuu(){if(ch!==null){const n=fbN();if(n>rn){rn=n;se('load',.8,1+n*.05)||beep(700+n*90,.04,'square',.06)}return false}
if(held&&pk!=='fb'&&t>op.t0+.25)shoot();if(!op||knee||ehp<=0)return true;if(!op.sh)return false;if(t>=op.t0+op.D){op=null;chain.hit=Infinity;stun=t+.2;newChain(rnd(.35,.55)+rnd(...T().ma)*.7)}return true}
// 弾道と着弾、決め技の光
const muz=()=>[hx+(215-164)*hs2,hy-(384-163)*hs2];
function juuFx(f,q,v,ex,ey){if(!f.a){f.a=muz();f.b=[ex+Math.sin(f.s*5)*7,ey+8+Math.cos(f.s*3)*9]}const[a,b]=f.a,c=f.p>1?['#5fd0ff','#eaffff']:['#ffb35a','#fff6d8'];
if(f.k==='shot'){for(let j=0;j<f.n;j++){const o=j-(f.n-1)/2,X=f.b[0]+o*9+Math.sin(j*4)*3,Y=f.b[1]+Math.cos(j*5)*(f.n>1?16:0),w=v*(f.p>1?6:4)*(f.n>1?.8:1)+1;if(q<.55){line(a,b,X,Y,w+2,c[0]);line(a,b,X,Y,w*.5,c[1])}for(let i=0;i<7;i++){const z=i*.9+f.s+j,r=(4+q*(f.p>1?26:17));line(X+Math.cos(z)*r*.4,Y+Math.sin(z)*r*.4,X+Math.cos(z)*r,Y+Math.sin(z)*r,v*3,i%2?c[0]:c[1])}}return}
const w=(q<.12?q/.12:v*1.1)*26,y=ey+6;line(a,b,ex,y,w,'#ffb35a');line(a,b,ex,y,w*.55,'#fff6d8');px(ex-w*.22,y-150*Math.min(1,q*6),w*.44,250*Math.min(1,q*6),'#ffe0a8');px(ex-80*Math.min(1,q*6),y-52-w*.22,160*Math.min(1,q*6),w*.44,'#ffe0a8');px(ex-w*.1,y-150*Math.min(1,q*6),w*.2,250*Math.min(1,q*6),'#fff');px(ex-80*Math.min(1,q*6),y-52-w*.1,160*Math.min(1,q*6),w*.2,'#fff')}
