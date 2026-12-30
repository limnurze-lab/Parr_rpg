// 試作用: 主人公をドット絵のコマで表示し、画面全体を同じドットの大きさで描く。判定とタイミングは本編のまま
(()=>{P.visible=false;
const SZ={f:[320,384,4],c:[200,240,6.4]},NC=8,NF=Object.values(ANIM).flat().length;let mode='f',rt1,rt2,rw,rh,dot;
const tx={};for(const m in ATLAS){const i=new Image(),t=tx[m]=new THREE.Texture();i.onload=()=>{t.image=i;t.needsUpdate=true};i.src=ATLAS[m];t.minFilter=t.magFilter=THREE.NearestFilter;t.generateMipmaps=false}
const cam=new THREE.OrthographicCamera(0,1,1,0,-1,1),quad=m=>{const s=new THREE.Scene(),q=new THREE.Mesh(new THREE.PlaneGeometry(1,1),m);q.position.set(.5,.5,0);q.frustumCulled=false;s.add(q);return s};
const vs='varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
// 背景と敵: 色数を絞り、4x4の網目でつなぐ
const qm=new THREE.ShaderMaterial({depthTest:false,uniforms:{t:{value:null},s:{value:new THREE.Vector2()},rd:{value:0},dk:{value:0},bm:{value:1}},vertexShader:vs,fragmentShader:`uniform sampler2D t;uniform vec2 s;uniform float rd,dk,bm;varying vec2 u;
float b2(vec2 a){a=floor(a);return fract(a.x/2.+a.y*a.y*.75);}void main(){vec2 p=floor(u*s);vec3 c=texture2D(t,(p+.5)/s).rgb;float d=b2(p*.5)*.25+b2(p)-.47;
float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,1.06)*.92;c=mix(c,vec3(1.,.13,.17)*(l*1.7+.05)+max(vec3(0.),c-.6)*1.5,rd);c=pow(c,vec3(1.12));vec2 v=u-.5;c*=1.-dot(v,v)*.7;c*=1.-dk*(.75+.5*dot(v,v));c=floor(c*bm*11.+d*.75*min(1.,bm*4.)+.5)/11.;gl_FragColor=vec4(c+vec3(.012,.008,.03)*bm,1.);}`});
const hm=new THREE.ShaderMaterial({depthTest:false,transparent:true,uniforms:{t:{value:null},r:{value:new THREE.Vector4()},k:{value:new THREE.Vector4(1,1,1,0)},line:{value:0},al:{value:1},lt:{value:new THREE.Vector4(0,0,0,0)},ey:{value:new THREE.Vector3(0,0,0)},ig:{value:new THREE.Vector2(0,1)},hb:{value:1}},vertexShader:vs,fragmentShader:`uniform sampler2D t;uniform vec4 r,k,lt;uniform vec3 ey;uniform vec2 ig;uniform float line,al,hb;varying vec2 u;void main(){vec4 c=texture2D(t,r.xy+vec2(u.x,u.y)*r.zw);if(c.a<.5||line<.5&&distance(c.rgb,vec3(14.,9.,30.)/255.)<.004)discard;if(lt.w>0.){float e=abs(u.y-(u.x-.5)*.10*.64-lt.x),b=e<lt.y?1.:e<lt.y+.006?.45:0.;c.rgb=mix(c.rgb*(1.-lt.w)*vec3(.92,.9,1.12),c.rgb*1.08+vec3(.05,.06,.10),b*lt.z);}if(hb<1.||lt.w>0.){float dn=1.-lt.w,iris=0.;if(ey.z>0.){vec4 o=texture2D(t,r.xy+u*r.zw);iris=smoothstep(.10,.22,o.r-max(o.g,o.b)*1.25)*step(length((u-.5)*vec2(.64,1.)-ey.xy),ey.z);c.rgb=mix(c.rgb,o.rgb*vec3(1.10,.80,.82)*pow(dn,.62),iris*step(.001,lt.w));}c.rgb*=mix(hb,pow(hb,.7),iris);}
if(ey.z>0.&&(ig.x>0.||ig.y>1.)){vec4 o=texture2D(t,r.xy+u*r.zw);vec2 q=(u-.5)*vec2(.64,1.)-ey.xy;float z=ey.z/.075,g=max(o.g,o.b),m;     // 虹彩だけを深紅に: 寄りは左右の虹彩の円の中、引きは目の周りの赤だけ。黒い瞳孔・睫毛・白目・肌は対象外
if(z>2.){vec2 e=q-(q.x<0.?vec2(-.0418,-.0022):vec2(.0430,-.0020))*z;m=step(length(e*vec2(1.,1.27)),.0150*z)*step(q.x<0.?-.0101*z:-.0092*z,e.y)*step(e.y,.0068*z)*(1.-max(step(0.,e.y),step(.0112*z,abs(e.x)))*smoothstep(.55,.65,o.r))*smoothstep(1.22,1.45,o.r/max(g,.01))*smoothstep(.20,.36,o.r);}
else m=smoothstep(.10,.22,o.r-g*1.25)*step(length(q),ey.z);
vec3 c1=vec3(c.rg,min(c.b,mix(c.b,c.g*1.08,.8)));float l=dot(c1,vec3(.3,.59,.11));vec3 k2=max(vec3(0.),l+(c1-l)*(1.+ig.x))*ig.y;float h=max(k2.r,max(k2.g,k2.b));if(h>.72)k2*=(.72+.28*(1.-exp(-(h-.72)/.28)))/h;     // 明るい所は頭を丸め、模様が単色に潰れないように
c.rgb=mix(c.rgb,k2,m);}gl_FragColor=vec4(mix(c.rgb,k.rgb,k.a),al);}`});
const fm=new THREE.ShaderMaterial({depthTest:false,uniforms:{t:{value:null},bl:{value:new THREE.Vector3()}},vertexShader:vs,fragmentShader:'uniform sampler2D t;uniform vec3 bl;varying vec2 u;void main(){vec3 c=texture2D(t,u).rgb;if(dot(bl,bl)>0.){c*=2.;for(int i=0;i<12;i++)c+=texture2D(t,u+(bl.xy+(u-.5)*bl.z)*(float(i)/11.-.5)).rgb;c/=14.;}gl_FragColor=vec4(c,1.);}'});
const qs=quad(qm),hs=quad(hm),fs=quad(fm),hq=hs.children[0];
function fit(){const pr=R.getPixelRatio();dot=Math.max(1,Math.round(SZ[mode][2]/2*innerHeight/844*pr))/pr;const w=Math.ceil(innerWidth/dot),h=Math.ceil(innerHeight/dot);if(w===rw&&h===rh)return;rw=w;rh=h;[rt1,rt2].forEach(r=>r&&r.dispose());const o={minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter};rt1=new THREE.WebGLRenderTarget(w,h,o);rt2=new THREE.WebGLRenderTarget(w,h,o)}
const DUR={parry:[.05,.05,.07,.07,.07,.05,.05,.05],charge:[.045,.045,.05],strike:[.034,.034,.034,.09,.08,.1,.12,.05,.05,.05],leap:[.05,.06,.06,9],land:[.034,.034,.034,.1,.12,.36,.06,.06,.06],dodgeR:[.05,.05,.1,.07,.07],hit:[.06,.1,.1,.08,.08]};DUR.parryB=DUR.parry;DUR.dodgeL=DUR.dodgeR;Object.assign(DUR,DUR2);
let cur='idle',el=0,flip=0,T=0,lastR=performance.now(),lastT=0,striking=false;const go=(n,e=0)=>{cur=n;el=e};
const sp0=setPose;setPose=(p,d)=>{sp0(p,d);if(p==='hit')go('hit');else if(striking)go('strike');else if(p==='fin'){if(!(cur==='spin'&&ch!==null&&el<1.2))go(ch!==null?'charge':'land')}else if(fin)go('leap');else if(ANIM.spin&&n===1&&clean&&d>.4)go('spin');   // 最後の一撃をさばいたら、銃を腰の周りで回す
else{flip^=1;go(flip?'parry':'parryB',d<.2?.17:0)}};
const st0=strike;strike=()=>{striking=ch!==null;st0();striking=false};
const dg0=dodge;dodge=d=>{const s=side;dg0(d);if(side!==s&&side===d*1.1)go(d>0?'dodgeR':'dodgeL')};
function frameOf(){if(cur==='idle')return ANIM.idle[Math.floor(T*4.8)%12];const D=DUR[cur];let e=el,i=0;while(i<D.length&&e>=D[i])e-=D[i++];
if(cur==='spin'&&ch!==null&&i>=D.length-4){go('charge',.31);e=el;i=0;while(i<DUR.charge.length&&e>=DUR.charge[i])e-=DUR.charge[i++]}   // 回し切ったら、溜めの続きへ
if(cur==='charge'){if(ch===null)go('idle');if(i>=D.length)return ANIM.charge[D.length+Math.floor(e/((t-(ch||0))>=st.ct?.035:.075))%4];return ANIM.charge[i]}
if(cur==='land'&&over)i=Math.min(i,DUR.landHold||5);if(i>=D.length){go('idle');return ANIM.idle[Math.floor(T*4.8)%12]}return ANIM[cur][i]}
const v3=new THREE.Vector3(),pr3=(x,y,z)=>{v3.set(x,y,z).project(C);return[(v3.x+1)/2,(v3.y+1)/2]};
const bc=new THREE.PerspectiveCamera(50,390/844,.1,60);bc.position.set(1.05,2.05,4.7);bc.lookAt(.15,1.25,-.6);bc.updateMatrixWorld();const bh=new THREE.Vector3(0,1,1).project(bc).y-new THREE.Vector3(0,0,1).project(bc).y;
const rr0=R.render.bind(R),rr=(s,c)=>{if(!window.__skip)rr0(s,c)};
R.render=(s,c)=>{const now=window.__now||performance.now(),rd=Math.min(.05,(now-lastR)/1000);lastR=now;const dt=Math.max(0,t-lastT);lastT=t;T+=rd*(stop>0?.2:1);if(!CINE)kneel();
// 振り始めの3コマは停止中も進め、振り抜いた形で止める
el+=cur==='spin'&&ch!==null?dt*2.4:(cur==='strike'||cur==='land')&&el<.103?rd:dt;
if(over&&fin){const q=C.aspect<.7?.6:0,j=()=>(Math.random()-.5)*shake;C.position.set(1.05-zoom*.15+j(),2.05-zoom*.12+j(),4.1-zoom*.3+q);C.lookAt(.15,1.25,-.6)}
if(cur==='strike'&&DUR.strikeDrop&&el>=DUR.strikeDrop&&el-dt<DUR.strikeDrop){shake=Math.max(shake,.07);beep(90,.16,'triangle',.12)}   // 剣が床に落ちる重み(見た目と音だけ)
C.updateMatrixWorld();fit();const f=frameOf(),[w,h]=SZ[mode],row=Math.ceil(NF/NC),a=pr3(side*(side>0?.4:.55),0,1),b=pr3(side*(side>0?.4:.55),1,1);let K=(b[1]-a[1])*2/bh;if(Math.abs(K-1)<.04)K=1;
hm.uniforms.t.value=tx[mode];hm.uniforms.r.value.set((f%NC)/NC,1-(Math.floor(f/NC)+1)/row,1/NC,1/row);
const full=ch!==null&&t-ch>=st.ct;if(cur==='hit'&&el<.12)hm.uniforms.k.value.set(1,.2,.3,.6);else if(full&&Math.floor(T*16)%2)hm.uniforms.k.value.set(1,.85,.5,.3);else hm.uniforms.k.value.set(1,1,1,0);
const jx=ch!==null&&cur==='charge'?Math.round((Math.random()-.5)*2*Math.min(1,(t-ch)/st.ct)):0,sw=Math.round(w*K),sh=Math.round(h*K),x=Math.round(a[0]*rw-sw*656/1280)+jx,y=Math.round(a[1]*rh-sh*(1-1330/1536));
hq.scale.set(sw/rw,sh/rh,1);hq.position.set((x+sw/2)/rw,(y+sh/2)/rh,0);
R.autoClear=true;R.setRenderTarget(rt1);rr(s,c);qm.uniforms.t.value=rt1.texture;qm.uniforms.s.value.set(rw,rh);R.setRenderTarget(rt2);rr(qs,cam);R.autoClear=false;rr(hs,cam);R.setRenderTarget(null);fm.uniforms.t.value=rt2.texture;rr(fs,cam)};
// ---- 決め技の専用カット。時間 t を止めて流すので、判定の長さは変わらない
// 決め技の共通ルール: ひざまずきは LIM 秒だけ。最大まで溜めて離すと寄りの決め技、途中で離すとその場で溜め攻撃、時間切れは立て直される
const LIM=2;let full=0,bt=0;
const ready=()=>brk&&!fin&&!over,btn=x=>x.target.closest&&x.target.closest('button'),press=()=>{held=true;down=null;soft=null;if(ch===null){ch=t;go('charge')}};
const release=()=>{const c=Math.min(1,(t-ch)/st.ct);held=false;ch=null;brk=0;bt=0;full=c>=1;if(full){fin=t+.25;setPose('parry',.3);return}
br=0;open=0;hitT=Infinity;ehp=Math.max(0,ehp-dmg(7+15*c));striking=true;setPose('parry2',.45);striking=false;burst(12+30*c|0,c>.5?pink:'#fff');stop=.06+.10*c;shake=.05+.09*c;zoom=.3+.7*c;$('fl').style.opacity=.1+.3*c;beep(700-250*c,.15+.2*c,'sawtooth',.2);bars();if(ehp)next();else fin=t+.4;say(c>.3?'溜め攻撃':'反撃')};
const kneel=()=>{if(!ready()){bt=0;return}if(!bt)bt=t;if(t>bt+LIM){const c=ch!==null;brk=0;bt=0;ch=null;br=50;n=1;clean=false;if(c){hurt('離し遅れ！');if(hp)say('離し遅れ！')}else{bars();next();say('立て直された！')}return}
if(ch===null&&held&&t>bt+.3)press();const c=ch===null?0:Math.min(1,(t-ch)/st.ct);if(ch!==null)shake=Math.max(shake,c*.03);$('msg').textContent=ch===null?'長押しで決め技！':c<1?'溜め '+Math.round(c*100)+'%':'離せ!';msgT=.1;$('win').style.width=Math.max(0,(bt+LIM-t)/LIM*100)+'%'};
addEventListener('pointerdown',x=>{if(ready()&&!btn(x)){press();x.preventDefault();x.stopImmediatePropagation()}},true);
['pointerup','pointercancel'].forEach(n=>addEventListener(n,x=>{if(ready()&&ch!==null){release();x.stopImmediatePropagation()}},true));
['keydown','keyup'].forEach(n=>addEventListener(n,x=>{if(!ready()||x.code!=='Space')return;if(n==='keydown'){if(!x.repeat)press()}else if(ch!==null)release();else return;x.preventDefault();x.stopImmediatePropagation()},true));
if(CINE){const N=CINE.dur.length,ct=new THREE.Texture(),im=new Image();im.onload=()=>{ct.image=im;ct.needsUpdate=true};im.src=CINE.src;ct.minFilter=ct.magFilter=THREE.NearestFilter;ct.generateMipmaps=false;
const sty=document.createElement('style');sty.textContent='body.cine #cue,body.cine #win,body.cine #aim,body.cine #ring,body.cine #msg{visibility:hidden}#top,#bot{transition:opacity .15s}body.cine #top,body.cine #bot,body.pre #top,body.pre #bot{opacity:0}body.pre #msg{top:72%}body.flat::after{opacity:0}body.cine.plain #cut,body.cine.plain #fl{visibility:hidden}body.pre #ring,body.pre #cue,body.pre #aim{visibility:hidden}';document.head.appendChild(sty);if(CINE.plain)document.body.classList.add('plain');     // plain: 動きとカメラだけの検証用。閃光・技名・火花・揺れを出さない
const fr=new THREE.ShaderMaterial({depthTest:false,transparent:true,uniforms:{a:{value:0},s:{value:new THREE.Vector2()},k:{value:0}},vertexShader:vs,fragmentShader:`uniform float a,k;uniform vec2 s;varying vec2 u;void main(){vec2 p=(floor(u*s)+.5)/s-vec2(.5,.52);float r=length(p*vec2(.8,1.)),g=floor(atan(p.y,p.x)*26.),h=fract(sin(g*12.9+k*7.7)*43758.5);if(r<.30+h*.35||h<.55||a<.01)discard;gl_FragColor=vec4(1.,.86,.93,a);}`}),fs2=quad(fr);
// 飛ぶ斬撃: 三日月の刃と、後ろに引く残光。背景と一緒にドットになる
const wv=[0,1,2].map(k=>{const p=[],c=[],ix=[],n=28,C3=[[1,.97,.94],[.95,.16,.22],[.75,.05,.12],[0,0,0]];for(let a=0;a<=n;a++){const v=a/n*2-1,h=v*1.35,m=Math.pow(Math.max(0,1-v*v),.7);[[0,0],[.13,0],[.24,1],[.62,3]].forEach(([d,q],j)=>{p.push(Math.sin(h)*1.7,0,-Math.cos(h)*1.15+d*m);c.push(...C3[q].map(x=>x*[1,.45,.22][k]))});if(a<n)for(let j=0;j<3;j++){const o=a*4+j;ix.push(o,o+1,o+4,o+1,o+5,o+4)}}
const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));g.setIndex(ix);const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({vertexColors:true,side:2,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending}));m.visible=false;m.frustumCulled=false;m.renderOrder=9;m.rotation.set(.62,0,.20);S.add(m);return m});
const wave=(w,big)=>{wv.forEach((m,k)=>{const q=w-k*.024;m.visible=w>=0&&q>=0&&q<.34;if(!m.visible)return;const s=(big?1.0:.82)*(.75+Math.min(1,q/.05)*.25)*(q>.2?1-(q-.2)*5:1);m.scale.set(s,s,s*1.15);m.position.set(.12,1.12+q*.9,1.0-q*(big?17:19));m.material.depthTest=q>.17});qm.uniforms.rd.value=w<0?0:Math.min(1,w/.03)*Math.max(0,1-Math.max(0,w-.16)/.28)*(big?.85:.7)};
let tf0=-1,te=0,wt=-1;let i=-1,e=0,boom=0,kick=0,HT=CINE.hit,EN=N,tf=-1,ht=0,held1=0;const len=CINE.dur,LN=k=>len[k]+(k===HT&&CINE.var?CINE.var[CINE.v][1]:0),X=CINE.x,STEP=X?-9:CINE.step;
const start=()=>{i=full?Math.max(0,tf0):CINE.short;document.body.classList.remove('pre');tf0=-1;if(X){[i,EN,HT]=full?X.full:X.short;$('cut').textContent=X.name[full?0:1];ht=0;wt=-1}e=0;boom=0;kick=0;document.body.classList.add('cine');stop=.1;$('msg').textContent='';msgT=0};
const end=()=>{i=-1;document.body.classList.remove('flat');if($('msg').textContent==='決め技!'){$('msg').textContent='';msgT=0}wave(-1);zoom=0;shake=0;document.body.classList.remove('cine');stop=0;C.fov=50;C.near=.1;C.updateProjectionMatrix();C.position.set(1.05,2.05,4.1+(C.aspect<.7?.6:0));C.lookAt(.15,1.25,-.6);if(ch!==null)go('charge',ANIM.spin?.31:0);else if(ANIM.spin&&!over)go('spin',DUR.spin.slice(0,-4).reduce((a,b)=>a+b)-.35);else{T=0;go('idle')}};
const sp1=setPose;setPose=(p,d)=>{const f=fin,was=i;sp1(p,d);if(was<0&&f&&p==='parry'&&br>=100)start()};
addEventListener('pointerdown',x=>{if(i>=0&&!(x.target.closest&&x.target.closest('button'))){held=true;x.preventDefault();x.stopImmediatePropagation()}},true);
['pointerup','pointercancel'].forEach(n=>addEventListener(n,x=>{if(i>=0){held=false;down=null;x.stopImmediatePropagation()}},true));
['keydown','keyup'].forEach(n=>addEventListener(n,x=>{if(i>=0&&/^(Space|Arrow)/.test(x.code)){if(x.code==='Space')held=n==='keydown';x.preventDefault();x.stopImmediatePropagation()}},true));
const hero0=R.render;let lr=performance.now();window.cineAt=()=>i;
R.render=(s,c)=>{const now=window.__now||performance.now(),rd=Math.min(.05,(now-lr)/1000);lr=now;kneel();
if(X&&ct.image&&ready()&&ch!==null){const c1=Math.min(1,(t-ch)/st.ct);if(c1<1)tf=-1;else if(tf<0){tf=0;beep(2600,.18,'sine',.08)}else tf+=rd;i=Math.min(X.hold-1,Math.floor(c1*X.hold));held1=1;draw(s,c);i=-1;return}
// 溜め切ると、離すのを待つ間に目元のカットを先に流し、最後のコマで待つ。離すとその続きから始まる
if(CINE.pre&&ct.image&&i<0&&ready()&&ch!==null&&(t-ch)/st.ct>=1){if(tf0<0){tf0=0;te=0;beep(2600,.18,'sine',.08);document.body.classList.add('pre')}te+=rd;while(tf0<CINE.pre-1&&te>=len[tf0]){te-=len[tf0];tf0++}i=tf0;held1=1;E.visible=false;draw(s,c);E.visible=true;i=-1;return}
if(tf0>=0&&i<0){tf0=-1;document.body.classList.remove('pre')}
if(held1){held1=0;if(i<0){C.fov=50;C.near=.1;C.updateProjectionMatrix();C.position.set(1.05,2.05,4.1+(C.aspect<.7?.6:0));C.lookAt(.15,1.25,-.6)}}
if(i<0||!ct.image)return hero0(s,c);
e+=rd;if(X){if(wt>=0)wt+=rd;else if(i>=(full?X.full:X.short)[0]+X.flash+1)wt=0;wave(wt,full);if(!full&&i>=HT)wv.forEach(m=>m.visible=false)}
while(i<EN&&e>=LN(i)){e-=LN(i);i++;if(!X&&full&&i===CINE.short)i=CINE.join;if(i===STEP){kick=1;beep(120,.14,'square',.14)}if(X&&i===(full?X.full:X.short)[0]+X.flash)beep(1500,.22,'sawtooth',.07);if(i===CINE.click){beep(3400,.05,'square',.10);beep(1900,.09,'triangle',.12)}if(i===HT){t=fin+.001;stop=0;boom=1;if(X&&full){beep(3200,.10,'square',.10);beep(70,.5,'sawtooth',.16);wave(-1)}}}
if(i>=EN){end();return hero0(s,c)}
if(boom===1&&stop>.05){boom=2;sparks.forEach(q=>{if(q.v.lengthSq()){q.m.position.add(new THREE.Vector3(-.1,-.6,-1.7));q.life=.7}else{q.m.position.set(.1,1.2,-1.1);q.life=.3}})}
if(!(boom===1))stop=.1;if(CINE.plain)sparks.forEach(q=>q.m.visible=false);
if(i>=HT){ht+=rd;const d=rd*(i<HT+2?.25:1);sparks.forEach(q=>{q.m.position.addScaledVector(q.v,d);q.life-=d})}
const back=i>=HT?Math.min(1,(i-HT)/8):0,B=over?1:Math.sin(back*Math.PI*.75);
kick*=Math.exp(-rd*(i<STEP+3?1.5:9));
if(i<HT){E.position.y+=(-.75-.17*kick-E.position.y)*(kick>.5?.6:.3);eb.rotation.x=.65+.10*kick;E.position.z=-1.8;ea.rotation.x=-.05}else{eb.rotation.x=over?.65-1.55*back:.65-1.0*B;E.position.z=over?-1.8-1.5*back:-1.8-.7*B;if(over)E.position.y=-.75*(1-back);ea.rotation.x=over?.8*back:.4*B}
E.position.x*=.8;eb.rotation.y=0;blade.material.color.set('#8f86b8');blade.material.emissive.set('#000');
E.visible=CINE.en?!!CINE.en[i]||CINE.cam[i].p[2]>=1:!(CINE.solo&&CINE.cam[i].p[2]<1);const far=CINE.en&&CINE.en[i]&&CINE.cam[i].p[2]<1?3.4:0;E.position.z+=far;E.position.x+=far*.12;draw(s,c);E.position.z-=far;E.position.x-=far*.12;E.visible=true};   // 前から写す間は敵を隠し、主人公だけを見せる
const WQ=()=>{const a=CINE.wt[i],f=Math.min(1,e/len[i]);return a[0].map((v,k)=>v+(a[1][k]-v)*f)};let RW=[0,1,1];
function draw(s,c){document.body.classList.toggle('flat',!!CINE.wt&&(i>=CINE.line&&i<=CINE.still||i>=CINE.click&&i<HT));if(CINE.wt){const f=i<CINE.still?0:1;RW=WQ();qm.uniforms.bm.value=f?RW[1]:1;hm.uniforms.hb.value=f?RW[2]:1;const y=CINE.eyes[i];hm.uniforms.ig.value.set(...irisSet);hm.uniforms.ey.value.set(...(y?[y[0],y[1],y[2]*.075]:[0,0,0]));draw2(s,c);qm.uniforms.bm.value=1;hm.uniforms.hb.value=1;hm.uniforms.ey.value.z=0}else draw2(s,c)}
function draw2(s,c){if(CINE.dark){qm.uniforms.dk.value=CINE.dark[i];fm.uniforms.bl.value.set(CINE.blur[i][0],CINE.blur[i][1],CINE.blur[i][2]||0)}draw1(s,c);qm.uniforms.dk.value=0;fm.uniforms.bl.value.set(0,0,0)}
function draw1(s,c){const lb=CINE.lt&&CINE.lt[i];hm.uniforms.lt.value.set(...(lb||[0,0,0,0]));if(lb&&lb[2]&&i===CINE.pre-1){hm.uniforms.lt.value.x+=.004*Math.sin(T*2.6);hm.uniforms.lt.value.z*=.92+.08*Math.sin(T*9)}const m=CINE.cam[i],O=m.o||[0,0,0],sh=CINE.plain?0:i>=HT?.10*Math.exp(-(i-HT)*.45):i>=STEP&&i<STEP+3?.05:0,j=()=>(Math.random()-.5)*sh;
C.fov=m.f;C.near=.05;C.updateProjectionMatrix();C.position.set(m.p[0]+O[0]+j(),m.p[1]+O[1]+j(),m.p[2]+O[2]);C.lookAt(m.l[0]+O[0],m.l[1]+O[1],m.l[2]+O[2]);C.rotateZ(m.r);C.updateMatrixWorld();
if(rh!==422){rh=422;rw=Math.round(422*innerWidth/innerHeight);[rt1,rt2].forEach(q=>q.dispose());const o={minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter};rt1=new THREE.WebGLRenderTarget(rw,rh,o);rt2=new THREE.WebGLRenderTarget(rw,rh,o)}
const cl=CINE.cols||8,row=Math.ceil((CINE.n||N)/cl),x=Math.round((rw-270)/2),cel=i=>hm.uniforms.r.value.set((i%cl)/cl,1-(Math.floor(i/cl)+1)/row,1/cl,1/row);hm.uniforms.t.value=ct;cel(i);hm.uniforms.k.value.set(1,1,1,i===HT&&!X&&!CINE.rift&&!CINE.plain?.55:0);
hq.scale.set(270/rw,1,1);hq.position.set((x+135)/rw,.5,0);
fr.uniforms.a.value=!X&&!CINE.plain&&i>=CINE.join&&i<=CINE.hit+1?.75:0;fr.uniforms.k.value=i;fr.uniforms.s.value.set(rw,rh);
R.autoClear=true;R.setRenderTarget(rt1);rr(s,c);qm.uniforms.t.value=rt1.texture;qm.uniforms.s.value.set(rw,rh);R.setRenderTarget(rt2);rr(qs,cam);R.autoClear=false;rr(fs2,cam);const sp=(X&&full||CINE.wt&&CINE.cam[i].p[2]<1)&&i>=HT;if(!sp)rr(hs,cam);const gh=CINE.ghost&&CINE.ghost[i];if(gh){const U=hm.uniforms;U.lt.value.set(0,0,0,0);U.k.value.set(.62,.45,1,.45);gh.forEach(([n,a])=>{cel(n);U.al.value=a;rr(hs,cam)});U.al.value=1;cel(i)}R.setRenderTarget(null);if(X){iai(m,O);rr(xs,cam);if(sp)rr(hs,cam)}else if(CINE.rift){fm.uniforms.t.value=rt2.texture;R.setRenderTarget(rt1);rr(fs,cam);if(CINE.wt)rays();rift(m);R.setRenderTarget(null);rr(xs,cam);if(i>=HT&&CINE.cam[i].p[2]<1)rr(hs,cam)}else{fm.uniforms.t.value=rt2.texture;rr(fs,cam)}
if(CINE.ink){const f=CINE.ink[i],V=CINE.var[CINE.v],k=i===HT&&e<V[1]?CINE.inkhit+Math.min(4,Math.floor(e*30)):f>=CINE.inkhit-V[0]?f:-1;if(k>=0){inked(s,c,k);document.body.classList.add('flat')}}R.autoClear=true}
// 線画の一瞬: 紙の白に、描き起こした本人の線を重ねる。直撃では奥の敵も輪郭線だけにする
let it=null,im2=null,iq=null,rti=null,nm=null;
function inked(s,c,k){if(!it.image)return;const hit=k>=CINE.inkhit,w=Math.round(844*innerWidth/innerHeight);if(!rti||rti.width!==w){if(rti)rti.dispose();rti=new THREE.WebGLRenderTarget(w,844,{minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter})}
if(hit){s.overrideMaterial=nm;R.autoClear=true;R.setRenderTarget(rti);rr(s,c);R.setRenderTarget(null);R.autoClear=false;s.overrideMaterial=null}
const U=im2.uniforms;U.t.value=rti.texture;U.n.value=it;U.s.value.set(w,844);U.h.value=hit?1:0;const nc=CINE.icols,nr=Math.ceil((CINE.inkhit+5)/nc),q=hit?.006*Math.exp(-e*9):0;U.g.value.set(1/nc,1/nr);U.c.value.set(k%nc,nr-1-Math.floor(k/nc));U.j.value.set(Math.sin(e*230)*q,Math.cos(e*190)*q*.6);rr(iq,cam)}
if(CINE.ink){it=new THREE.Texture();const g=new Image();g.onload=()=>{it.image=g;it.needsUpdate=true};g.src=CINE.isrc;it.minFilter=it.magFilter=THREE.LinearFilter;it.generateMipmaps=false;nm=new THREE.MeshNormalMaterial();
im2=new THREE.ShaderMaterial({depthTest:false,uniforms:{t:{value:null},n:{value:null},s:{value:new THREE.Vector2()},c:{value:new THREE.Vector2()},g:{value:new THREE.Vector2()},j:{value:new THREE.Vector2()},h:{value:0}},vertexShader:vs,fragmentShader:`uniform sampler2D t,n;uniform vec2 s,c,g,j;uniform float h;varying vec2 u;
void main(){vec2 u=u+j;vec3 p=vec3(.98,.976,.968);if(h>.5){vec2 d=1.2/s;vec3 a=texture2D(t,u).rgb,x=abs(a-texture2D(t,u+vec2(d.x,0.)).rgb)+abs(a-texture2D(t,u+vec2(0.,d.y)).rgb);float l=smoothstep(.10,.35,x.r+x.g+x.b);p=mix(p,vec3(.10,.095,.12),l*.9);}
vec2 q=vec2((u.x-.5)*s.x/540.+.5,u.y);if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){vec4 k=texture2D(n,(q+c)*g);p=mix(p,k.rgb,k.a);}gl_FragColor=vec4(p,1.);}`});iq=quad(im2);}
// 多方向の反射光: 出どころは鯉口の一点、向きは無数。どの光も納まり切るまで画面の端まで届き、納刀率で本数・太さ・明るさが減って、最後は細く漏れる数本だけになる。三角形の集まりを2回(当たった所を明るくする分と、光そのもの)で描く
const RN=24,mkR=(n,o)=>{const g=new THREE.BufferGeometry(),p=new Float32Array(n*9),c=new Float32Array(n*9),m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({vertexColors:true,transparent:true,depthTest:false,depthWrite:false,side:2,toneMapped:false,...o})),s=new THREE.Scene();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('color',new THREE.BufferAttribute(c,3));m.frustumCulled=false;s.add(m);return{g,p,c,s,v:0}},
RL=mkR(RN*6+20,{blending:THREE.AdditiveBlending}),RI=mkR(RN*4,{blending:THREE.CustomBlending,blendEquation:THREE.AddEquation,blendSrc:THREE.DstColorFactor,blendDst:THREE.OneFactor});     // RI: 下の絵を1+c倍に明るくする
window.irisSet={N:[0,1],A:[.20,1.3],B:[.35,1.5]}[new URLSearchParams(location.search).get('iris')]||[.50,2];     // 瞳: [彩度の増し, 明るさの倍率]。C案に決定(N=調整前, A・Bは比較用)
window.rayMax=+(new URLSearchParams(location.search).get('rays')||CINE.rays||16);window.rayInfo=null;
const rh1=(a,b)=>{const x=Math.sin(a*127.1+b*311.7+7.3)*43758.5453;return x-Math.floor(x)},lp1=(x,X,Y)=>{let k=0;while(k<X.length-2&&x>X[k+1])k++;return Y[k]+(Y[k+1]-Y[k])*Math.max(0,Math.min(1,(x-X[k])/(X[k+1]-X[k])))},WK=[0,.25,.5,.75,.9,1],fold=x=>{x=((x+1)%4+4)%4;return x<2?x-1:3-x};
function rays(){const E6=CINE.edge[i],w=RW[0],a0=CINE.nou;if(!E6||i<a0||i>=CINE.click){window.rayInfo={w,n:0};return}
let tm=e;for(let k=a0;k<i;k++)tm+=len[k];const nx=CINE.edge[Math.min(i+1,CINE.click-1)]||E6,f=Math.min(1,e/len[i]),ed=E6.map((p,k)=>[p[0]+(nx[k][0]-p[0])*f,p[1]+(nx[k][1]-p[1])*f]),o=ed[0];
const n=rayMax*lp1(w,WK,[.80,1,.80,.50,.26,.12])*Math.min(1,.35+tm*6),reach=1.35,wf=lp1(w,WK,[1,1,.80,.52,.30,.20]),sp=lp1(w,WK,[Math.PI,Math.PI,2.9,2.6,2.2,2.0]),zig=Math.max(0,Math.min(1,(w-.15)/.3)),ax=Math.atan2(ed[5][1]-o[1],ed[5][0]-o[0]),asp=rh/rw,gain=lp1(w,WK,[.38,.45,.85,1.35,1.6,1.6]);
RL.v=RI.v=0;let cnt=0;const put=(B,x,y,c)=>{const q=B.v*3;B.p[q]=.5+x*asp;B.p[q+1]=.5+y;B.c[q]=c[0];B.c[q+1]=c[1];B.c[q+2]=c[2];B.v++},quad4=(B,p,a,L0,L1,w0,w1,c0,c1)=>{const mn=.72/rh;w0=Math.max(mn,w0);w1=Math.max(mn,w1);const dx=Math.cos(a),dy=Math.sin(a),P=(l,h)=>[p[0]+dx*l-dy*h,p[1]+dy*l+dx*h],A=P(L0,w0),D=P(L0,-w0),F=P(L1,w1),G=P(L1,-w1);put(B,...A,c0);put(B,...D,c0);put(B,...F,c1);put(B,...D,c0);put(B,...G,c1);put(B,...F,c1)};
for(let j=0;j<RN;j++){const on=Math.max(0,Math.min(1,n-j));if(!on)continue;const blink=j%5===3,T=blink?.16+.10*rh1(j,1):.38+.55*rh1(j,1),u=tm/T+rh1(j,2),k=Math.floor(u),x=u-k;if(blink&&rh1(j,k+50)<.35)continue;
const R=q=>rh1(j*3.7+q,k+q*13.1),dir=(j+k)%2?1:-1,spd=blink?1.2:1.6+6.4*R(1)*R(1)+1.2*R(2),ps=(R(3)*2-1)*.98+dir*spd*(x*T)/Math.max(1.5,sp)+zig*.30*fold(R(4)*4+x*T*(5+5*R(2)));     // zig: 中盤から、走る向きが素早く折り返す
const A=ax+sp*(sp>3?ps:fold(ps)),ty=(j*7+k)%10,nb=Math.abs(Math.atan2(Math.sin(A-ax),Math.cos(A-ax))),al=(.2+.8*Math.max(0,Math.min(1,(nb-.05)/.17)))*on*Math.min(1,x/.10,(1-x)/.16)*(.55+.45*R(5))*(.55+.45*wf);if(al<=.02)continue;cnt++;
const L=reach,tip=.42,co=R(7)<.5?[.93,.97,1]:[.62,.82,1],C=q=>co.map(y=>y*q*al);let hw;
if(ty<4){hw=(.0014+.0016*R(8))*(.5+.5*wf);quad4(RL,o,A,0,L,.0008,hw,C(1),C(tip+.25))}                                             // 細く鋭い線
else if(ty<7){hw=L*(.018+.045*R(8))*wf;quad4(RL,o,A,0,L,.0006,hw,C(.72),C(tip*.55));quad4(RL,o,A+(R(9)<.5?1:-1)*hw/L*.86,0,L,.0008,.0016,C(.9),C(tip+.1))}   // 先へ広がる三角と、縁の筋
else{const N=.10+.05*R(9);hw=(.011+.013*R(8))*wf;quad4(RL,o,A,0,L*N,.0008,hw*.8,C(.62),C(.52));quad4(RL,o,A,L*N,L,hw*.8,hw,C(.52),C(tip*.7));quad4(RL,o,A,0,L*.95,.0012,.0026,C(.7),C(tip))}   // 太い帯(根元は一点に絞る)と芯
const g=gain*al,h2=Math.max(hw*2.2,L*.045*wf);quad4(RI,o,A,0,L,.001,h2,[g,g,g*1.05],[g*.6,g*.6,g*.66])}     // 光が当たった服・顔・床が、その間だけ明るくなる
const sh0=(tm*.8)%1.6-.3;for(let k=0;k<5;k++){const p=ed[k],q=ed[k+1],a=Math.atan2(q[1]-p[1],q[0]-p[0]),l=Math.hypot(q[0]-p[0],q[1]-p[1]),G=z=>{const v=(.05+.15*Math.max(0,1-Math.abs(z-sh0)*4))*(1-.5*w);return[v,v,v*1.1]};quad4(RL,p,a,0,l,.0012,.0012,G(k/5),G((k+1)/5))}   // 刀身は薄い金属光沢だけ
window.rayInfo={w,n:cnt,reach,sp,tri:(RL.v+RI.v)/3};if(window.__area){let g=0;for(const B of[RL,RI])for(let q=0;q<B.v*3;q+=9)g+=Math.abs((B.p[q+3]-B.p[q])*(B.p[q+7]-B.p[q+1])-(B.p[q+6]-B.p[q])*(B.p[q+4]-B.p[q+1]))/2;window.rayInfo.area=g}
for(const B of[RI,RL]){B.g.setDrawRange(0,B.v);B.g.attributes.position.needsUpdate=B.g.attributes.color.needsUpdate=true;rr(B.s,cam)}}
// 居合の光と空間の断裂。強い光は溜め切った時と斬る直前の1回ずつだけ
const xm=new THREE.ShaderMaterial({depthTest:false,uniforms:{t:{value:null},s:{value:new THREE.Vector2()},g:{value:new THREE.Vector3()},q:{value:new THREE.Vector4()},w:{value:0},dk:{value:0},T:{value:0}},vertexShader:vs,fragmentShader:`uniform sampler2D t;uniform vec2 s;uniform vec3 g;uniform vec4 q;uniform float w,dk,T;varying vec2 u;
float h(vec2 a){return fract(sin(dot(a,vec2(12.99,78.23)))*43758.5);}
void main(){vec2 p=(floor(u*s)+.5)/s;float y=p.y-(.57+(p.x-.5)*.10),sd=y>0.?1.:-1.,a=abs(y),ed=q.y*(.75+.5*h(vec2(floor(p.x*22.),1.)));vec3 c;
if(a<ed){float z=h(floor(p*s*.5)+floor(T*12.));c=mix(vec3(.05,.01,.12),vec3(.36,.10,.62),a/ed);if(z>.965)c=vec3(1.,.8,.95);if(ed-a<2.5/s.y)c=vec3(1.);}
else{c=texture2D(t,p+vec2(sd*q.x,-sd*q.y*.6)).rgb*(1.-dk);if(q.y>.002)c+=vec3(.75,.35,.9)*exp(-(a-ed)*26.)*min(1.,q.y*30.);}
if(q.z>0.&&a<q.z*(1.-abs(p.x-.5)*1.3)&&p.x<q.w)c=vec3(1.,.97,.95);
if(g.z>0.){vec2 d=abs(p-g.xy)*vec2(s.x/s.y,1.);float l=max(0.,1.-d.x/(.34*g.z))*step(d.y,.0035+.004*g.z*(1.-d.x/(.34*g.z)))+max(0.,1.-d.y/(.13*g.z))*step(d.x,.003),r=max(0.,1.-length(d)/(.085*g.z));c+=vec3(1.,.93,.85)*(l+floor(r*4.)/4.*.55);}
gl_FragColor=vec4(mix(c,vec3(1.,.98,.96),w),1.);}`}),xs=quad(xm);
// 刀の決め技: 刃に走る光 → 白い一閃 → 鍔が鳴ると、奥の敵ごと空間が割れ、閉じると同時に背面へ戻る
function rift(m){const U=xm.uniforms,pr=pr3(...m.g),u=i>=HT&&m.p[2]<1?ht:-1,L=CINE.ln[i],o=Math.min(1,u/.06),v=Math.max(0,1-Math.max(0,u-.30)/.12);U.t.value=rt1.texture;U.s.value.set(rw,rh);U.T.value+=1/60;U.g.value.set(pr[0],pr[1],CINE.gl[i]);U.dk.value=L?.75:u>=0?.22*v:0;U.w.value=u>=0&&u<.03?.30:0;
if(CINE.wt){const v2=ht>=0&&u>=0?Math.max(0,1-Math.max(0,u-.32)/.12):0,o2=Math.min(1,Math.max(0,u-.035)/.06);U.dk.value=0;U.w.value=L?[.35,.96,.90][i-CINE.line]*(i===CINE.line+2?1-.35*Math.min(1,e/len[i]):1):i===CINE.still?.42*Math.max(0,1-e/len[i]):0;if(L)U.q.value.set(0,0,.004,2);else if(u>=0)U.q.value.set(.10*o2*v2,.050*o2*v2,u<.09?.0055:0,Math.min(1.1,u/.03));else U.q.value.set(0,0,0,2)}else if(L)U.q.value.set(0,0,CINE.ln[i+1]?.010:.004,2);else if(u>=0)U.q.value.set(.10*o*v,.050*o*v,u<.05?.006:0,2);else U.q.value.set(0,0,0,2);if(u>=0)$('fl').style.opacity=Math.min(+$('fl').style.opacity||0,.05)}
function iai(m,O){const U=xm.uniforms,a=full?X.full[0]:X.short[0],hold=i<X.hold,fl=!hold&&i<a+X.flash,pr=pr3(m.g[0]+O[0],m.g[1]+O[1],m.g[2]+O[2]);U.t.value=rt2.texture;U.s.value.set(rw,rh);U.T.value+=1/60;
let g=0,w=0,dk=0,k=[0,0,0,2];const sl=i-a-X.flash;
if(hold){const c1=Math.min(1,(t-ch)/st.ct),b=tf>=0?Math.exp(-tf*7):0;g=.12+.45*c1*c1+1.1*b;w=.22*b;dk=.45*c1}
else if(fl){g=1.7;dk=.6;w=i===a?.1:.45}
else if(sl<3)dk=.35
else if(full&&i<HT){dk=.22;if(i===HT-1)g=.55}
else if(full){const v=Math.max(0,1-Math.max(0,ht-.34)/.10),o=Math.min(1,ht/.07);if(i<HT+8){k=[.085*o*v,.040*o*v,ht<.05?.006:0,2];dk=.25*v;w=ht>.40&&ht<.5?.35*(1-(ht-.40)/.1):0}}
else if(i>=HT&&i<HT+3)k=[0,0,.007*(1-(i-HT)/3),2];
if(i>=HT&&!full)dk=Math.max(0,.4-ht*1.6);
if(i>=HT&&ht<.5)$('fl').style.opacity=Math.min(+$('fl').style.opacity||0,full?.22:.4);
U.g.value.set(pr[0],pr[1],g);U.w.value=w;U.dk.value=dk;U.q.value.set(...k)}}
// ---- JUSTパリィ: 0.1秒だけ寄って火花を増やす。輪の位置は動かさない
let punch=0,lp=performance.now();const pa0=parry;parry=p=>{pa0(p);if(p){punch=1;for(let k=0;k<16;k++){const a=Math.random()*6.28,m=new THREE.Mesh(new THREE.BoxGeometry(.03,.03,.4),new THREE.MeshBasicMaterial({color:k%3?'#fff2b0':'#fff'})),v=new THREE.Vector3(Math.cos(a),Math.sin(a),.4).multiplyScalar(5+Math.random()*4);m.position.set(.1,1.75,.2);m.lookAt(m.position.clone().add(v));S.add(m);sparks.push({m,v,life:.22})}}};
const r9=R.render;R.render=(s,c)=>{const now=window.__now||performance.now(),d=Math.min(.05,(now-lp)/1000);lp=now;if(punch>0){punch-=d/(punch>.55?.22:.13);const u=Math.max(0,Math.min(1,punch*1.8));C.fov=50-9*u*u*(3-2*u);C.updateProjectionMatrix();r9(s,c);C.fov=50;C.updateProjectionMatrix()}else r9(s,c)};
const mk=(b,f)=>{const e=document.createElement('button');e.style.cssText='position:fixed;right:12px;bottom:calc(env(safe-area-inset-bottom,0px) + '+b+'px);z-index:7;padding:10px 12px;font-size:13px;background:#171a33cc;color:#fff;border:1px solid #8f7bff';document.body.appendChild(e);['pointerdown','pointerup'].forEach(k=>e.addEventListener(k,q=>q.stopPropagation()));e.onclick=()=>f(e,1);f(e,0)};
let line=0;
if(CINE&&CINE.ink)mk(196,(b,c)=>{if(c)CINE.v='BCA'['ABC'.indexOf(CINE.v)];b.textContent='演出: '+CINE.v});
mk(96,(e,c)=>{if(c){mode=mode==='f'?'c':'f';rw=0}e.textContent='ドット: '+(mode==='f'?'細かめ':'粗め')});
mk(146,(e,c)=>{if(c)line^=1;hm.uniforms.line.value=line;[P,E].forEach(g=>g.traverse(o=>{if(o.material===ink)o.visible=!!line}));e.textContent='輪郭線: '+(line?'あり':'なし')})})();
