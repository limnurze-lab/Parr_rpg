// 片手剣+盾: 弾いて返す。盾のゲージ sg(最大100)は数字やバーで出さず、盾の光で見せる。jsla=解放の連撃に合わせてタップで追い斬り futai=赤もタップで弾ける heki=弾くたびに敵の力を返す
const SGK=.2,SGG=6;let sg=0;     // SGK=光1あたりの威力 SGG=カスで溜まる量
function sadd(n){const a=sg;sg=clamp(sg+n,0,100);if(a<100&&sg>=100)ready1()}
// 弾いた時。赤を弾けるのは不退だけ: JUSTで+40、カスは-20
// 満タンなら、隙にタップした瞬間に解放する
const tfull=()=>W==='tate'&&pk!=='heki'&&sg>=100;let tq=[];
// グレイスブレード: 解放の2撃目・3撃目が当たる瞬間に合わせてタップすると、その一撃の威力が2倍になる
// 早い側はJB秒、遅い側はJA秒(止めの間も数える)まで(遅い側は、残りの威力をその場で足す)。輪が縮み、押せる間は剣を握る手で星が光る。試せるのは各段1回で、外しても普通の連撃で終わる
const JB=.14,JA=.12;let jx=null;
// 成功: JUSTの音・金の数字・敵に十字の光・主人公が金色に輝く。失敗: 「早い!」「遅い!」と鈍い音。どちらでも必ず返事をする
const jgo=(i,d)=>{jx.n++;jx.g=TT;se('tateJ',1,1+i*.06)||beep(1400,.3,'triangle',.25);burst(40,'#ffe08a');say(jx.n>1?'グレイスブレード!!':'威力2倍!!',jx.n>1?1:.55);fx.push({k:'guard',t:0,d:.45,j:1,e:1});$('fl').style.opacity=.5;stop=[0,.15,.3][i];if(d)harm(d,{big:1,c:'#ffd23f'})};
const jng=s=>{say(s,.4);beep(150,.12,'square',.14)},JL=.3;     // JL=この秒数までの遅れは「遅い」と返し、次の段の1回は減らさない
function jtap(){if(!jx)return false;const l=jx.i,k=l+1;if(l>=0&&TT-jx.h<=JA){if(l&&!jx.u[l]){jx.u[l]=1;jgo(l,jx.d[l])}return true}if(l>0&&!jx.u[l]&&TT-jx.h<=JL){jx.u[l]=1;jng('遅い!');return true}if(k<1)return true;if(k>2)return false;if(!jx.u[k]){jx.u[k]=1;const q=tq.find(e=>e.i===k);if(q&&q.t-t<=JB)jx.ok[k]=1;else jng('早い!')}return true}
const jglow=()=>jx&&jx.g?Math.max(.2+.08*Math.sin(TT*30),.6-(TT-jx.g)*3):0;     // 成功したら締めが終わるまで金色に輝く
function jstep(){if(!jx)return;if(jx.i===2&&!tq.length&&TT-jx.h>JL+.1||ehp<=0){jx=null;return}const k=jx.i+1,q=stop<=0&&k>0&&k<3&&!jx.c[k]&&tq.find(e=>e.i===k);if(q&&q.t-t<=.28){jx.c[k]=1;fx.push({k:'ready',t:0,d:q.t-t,hand:1},{k:'star',t:JB-.02-(q.t-t),d:JB+.03,n:.8})}}
const TBH=[.21,.495,1.1];     // 解放の当たり(anim_tate.py の burst と同じ): 溜め→斬り上げ→すぐ1回転の薙ぎ→長めの溜め→跳び斬り(ザンザン・ザン)
function tburst(d,name){go('burst');say(name,1);op=null;ch=null;fl=null;stun=t+TBH[2]+.55;zoom=Math.max(zoom,.5);fx.push({k:'ready',t:0,d:.2});newChain(rnd(.45,.6)+rnd(...T().ma)*.7+1.15);const a=Math.round(d*.25);tq=[[TBH[0],a,0],[TBH[1],a,1],[TBH[2],Math.round(d)-2*a,2]].map(([x,q,i])=>({t:t+x,d:q,i}));jx=pk==='jsla'?{i:-1,h:-9,n:0,u:[],ok:[],c:[],d:[0,a,Math.round(d)-2*a]}:null}
function stepTate(){while(tq.length&&t>=tq[0].t){let{d,i}=tq.shift(),L=i===2;if(jx){jx.i=i;jx.h=TT}const J=jx&&jx.ok[i];if(J)d*=2;fx.push({k:'issen',t:0,d:L?.42:.26,g:J?1.9:jx?.7:L?1.5:.8,i});wob(L?5:3);stop=[.07,.1,.24][i];shake=Math.max(shake,L?.24:.09);zoom=Math.max(zoom,L?.9:.35);$('fl').style.opacity=L?.5:.16;if(L&&!jx)burst(60,'#ffe08a');se(L?'heavy':'slash',1,1+i*.08)||beep(L?300:700,.25,'sawtooth',.2);harm(d,{big:J||L&&!jx,cu:L?2:0,c:J||L&&!jx?'#ffd23f':'#fff'});if(J)jgo(i)}jstep()}
// 衝撃が全身を波のように抜ける: 絵の横ずれを上下に走らせ、同時に少しだけ潰れて戻る。止めの間も進む
let wb=null;const WB={taiken:1.1,katana:.8,kama:1,ken:.9,juu:.9,tate:1},wob=a=>{a*=WB[W];if(a>=wobA())wb={t:TT,a}},wobA=()=>{if(!wb)return 0;const a=wb.a*Math.exp(-(TT-wb.t)*7);if(a<.35){wb=null;return 0}return a};
function guard(just,red){zoom*=.4;punch*=.4;sadd(red?just?40:-20:just?20:SGG);fx.push({k:'guard',t:0,d:just?.34:.22,j:just});if(pk==='heki'&&ehp>0){fx.push({k:'back',t:0,d:.26,j:just});harm(T().dm*(just?.4:.15)*buf.pow*buf.own,{c:'#fff2b0'})}}
const shurt=()=>{if(W==='tate')sg=Math.max(0,sg-30)};
// 聖壁: 満タンで斬られると、無傷のまま2.5倍で返す。動きは増やさず、長い止めと光の壁で見せる
function wall(){if(W!=='tate'||pk!=='heki'||sg<100)return false;sg=0;ch=null;op=null;soft=null;stat.hit++;go('parry');stop=.36;shake=.22;zoom=1.3;$('fl').style.opacity=.6;fx.push({k:'wall',t:0,d:.6});burst(60,'#fff2b0');se('wall')||beep(120,.7,'sawtooth',.25);say('聖壁反射!!',.9);stun=t+.55;harm(T().dm*2.5*buf.pow*buf.own,{big:1,c:'#ffd23f'});if(ehp>0&&!knee){if(chain.free)newChain(rnd(.6,1));else done()}return true}
// 盾の光: 溜まるほど縁が埋まって明るくなり、満タンで脈打つ
const SHC=()=>{const q=HP[curF];return[...hpos(0),q[1][0]*hs2,q[1][1]]};
function tateGlow(){if(W!=='tate'||dead||!sg)return;const[x,y,r,z]=SHC(),q=Math.min(1,sg/100),F=sg>=100,pu=F?.5+.5*Math.sin(TT*11):0,w=r*(.45+.55*Math.abs(z));
const n=Math.ceil(r*6);for(let i=0;i<n*q;i++){const a=-Math.PI/2+i/n*6.2832,s=1+q*1.4+pu;px(x+Math.cos(a)*w-s/2,y+Math.sin(a)*r-s/2,s,s,F&&pu>.5||i%3===0?'#fff':'#ffe08a')}
if(q>.5){const c=q>=1?r*(.62+pu*.12):r*.4,k=q>=1?3:1;px(x-k/2,y-c,k,c*2,'#fff6d0');px(x-c*.7,y-c*.3-k/2,c*1.4,k,'#fff6d0')}     // 半分で十字の紋が浮かぶ
if(F)for(let i=0;i<6;i++){const u=(TT*.9+i/6)%1,a=i*2.4;px(x+Math.cos(a)*w*.9,y+r*.6-u*r*2.1,1+(1-u)*1.5,1+(1-u)*1.5,i%2?'#fff':'#ffe08a')}}
const tcross=(x,y,h,w,c)=>{px(x-w/2,y-h,w,h*2,c);px(x-h*.62,y-h*.3-w/2,h*1.24,w,c)};
function tateFx(f,q,v,ex,ey){
if(f.k==='guard'){if(!f.p)f.p=f.e?[ex,ey,38]:SHC();const[x,y,r]=f.p,R1=r*(1+q*(f.j?1.5:.7));arc2(x,y,R1,v*(f.j?5:3)+1,f.j?'#ffe08a':'#dfe6ff');if(f.j){arc2(x,y,R1*.7,v*3+1,'#fff');tcross(x,y,r*(.8+q*.5),v*5,'#fff')}return}
if(f.k==='back'){if(!f.p)f.p=SHC();const[x,y]=f.p,u=Math.min(1,q*2.2);line(x,y,x+(ex-x)*u,y+(ey+8-y)*u,v*(f.j?7:4)+1,'#ffe08a');line(x,y,x+(ex-x)*u,y+(ey+8-y)*u,v*(f.j?3:2)+1,'#fff');return}
if(f.k==='wall'){if(!f.p)f.p=SHC();const[x,y]=f.p,cx=(x+ex)/2,cy=(y+ey)/2+6,e=1-(1-q)**3,H=70+e*26,B=46+e*18;for(let i=0;i<=B*2;i++){const u=i/B-1,h=H*(1-.35*Math.abs(u)**2.2);if(i%2||v>.6)px(cx-B+i,cy-h,1,h*1.9,(i+Math.floor(TT*30))%5?'#ffe08a55':'#ffffff88');px(cx-B+i,cy-h,2,3,'#fff');px(cx-B+i,cy+h*.9,2,2,'#ffe08a')}tcross(cx,cy-8,H*.62,v*9+1,'#fff');for(let j=0;j<12;j++){const a=j*.5236+.2;line(cx+Math.cos(a)*B*(.8+e*.6),cy+Math.sin(a)*H*(.7+e*.5),cx+Math.cos(a)*B*(1.1+e*1.3),cy+Math.sin(a)*H*(.9+e*.9),v*4,j%2?'#ffe08a':'#fff')}return}
const F=f.k==='fin_tate',G=F?1:f.g,r=44+G*26,m=Math.min(1,q*2.4),a=F?-2.9+q*1.1:f.i===1?2.9-m*2.6:f.i===2?-.2-m*2.9:.6-m*2.3;     // 一閃: 白い三日月。溜めたゲージで大きくなる
if(F){for(let j=0;j<2;j++){const h=Math.min(1,q*5)*(120-j*30);tcross(ex,ey-6,h,(j?.5:1)*(v*18+1),j?'#fff':'#ffe08a')}}
for(const[w,c]of[[15,'#ffe08a'],[9,'#fff2c4'],[4,'#fff']])arc(ex-2,ey+8,r+q*12,a-1.5,a+1.5,(w*(.35+.65*G))*v+1,c);
if(G>=1)for(let i=0;i<14;i++){const z=i*2.4,d=r*.5+q*(30+i*4);px(ex+Math.cos(z)*d,ey+8+Math.sin(z)*d*.7-q*14,v*3+1,v*3+1,i%2?'#fff':'#ffe08a')}}
const arc2=(x,y,r,w,c)=>{const n=Math.ceil(r*5);for(let i=0;i<n;i++){const a=i/n*6.2832;px(x+Math.cos(a)*r-w/2,y+Math.sin(a)*r-w/2,w,w,c)}};
