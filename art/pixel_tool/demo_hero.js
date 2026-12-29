// 試作用: 主人公をドット絵のコマで表示し、画面全体を同じドットの大きさで描く。判定とタイミングは本編のまま
(()=>{P.visible=false;
const SZ={f:[256,384,4],c:[160,240,6.4]},NC=8,NF=Object.values(ANIM).flat().length;let mode='f',rt1,rt2,rw,rh,dot;
const tx={};for(const m in ATLAS){const i=new Image(),t=tx[m]=new THREE.Texture();i.onload=()=>{t.image=i;t.needsUpdate=true};i.src=ATLAS[m];t.minFilter=t.magFilter=THREE.NearestFilter;t.generateMipmaps=false}
const cam=new THREE.OrthographicCamera(0,1,1,0,-1,1),quad=m=>{const s=new THREE.Scene(),q=new THREE.Mesh(new THREE.PlaneGeometry(1,1),m);q.position.set(.5,.5,0);q.frustumCulled=false;s.add(q);return s};
const vs='varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
// 背景と敵: 色数を絞り、4x4の網目でつなぐ
const qm=new THREE.ShaderMaterial({depthTest:false,uniforms:{t:{value:null},s:{value:new THREE.Vector2()}},vertexShader:vs,fragmentShader:`uniform sampler2D t;uniform vec2 s;varying vec2 u;
float b2(vec2 a){a=floor(a);return fract(a.x/2.+a.y*a.y*.75);}void main(){vec2 p=floor(u*s);vec3 c=texture2D(t,(p+.5)/s).rgb;float d=b2(p*.5)*.25+b2(p)-.47;
float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,1.06)*.92;c=pow(c,vec3(1.12));vec2 v=u-.5;c*=1.-dot(v,v)*.7;c=floor(c*11.+d*.75+.5)/11.;gl_FragColor=vec4(c+vec3(.012,.008,.03),1.);}`});
const hm=new THREE.ShaderMaterial({depthTest:false,transparent:true,uniforms:{t:{value:null},r:{value:new THREE.Vector4()},k:{value:new THREE.Vector4(1,1,1,0)},line:{value:0}},vertexShader:vs,fragmentShader:`uniform sampler2D t;uniform vec4 r,k;uniform float line;varying vec2 u;void main(){vec4 c=texture2D(t,r.xy+vec2(u.x,u.y)*r.zw);if(c.a<.5||line<.5&&distance(c.rgb,vec3(14.,9.,30.)/255.)<.004)discard;gl_FragColor=vec4(mix(c.rgb,k.rgb,k.a),1.);}`});
const fm=new THREE.ShaderMaterial({depthTest:false,uniforms:{t:{value:null}},vertexShader:vs,fragmentShader:'uniform sampler2D t;varying vec2 u;void main(){gl_FragColor=vec4(texture2D(t,u).rgb,1.);}'});
const qs=quad(qm),hs=quad(hm),fs=quad(fm),hq=hs.children[0];
function fit(){const pr=R.getPixelRatio();dot=Math.max(1,Math.round(SZ[mode][2]/2*innerHeight/844*pr))/pr;const w=Math.ceil(innerWidth/dot),h=Math.ceil(innerHeight/dot);if(w===rw&&h===rh)return;rw=w;rh=h;[rt1,rt2].forEach(r=>r&&r.dispose());const o={minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter};rt1=new THREE.WebGLRenderTarget(w,h,o);rt2=new THREE.WebGLRenderTarget(w,h,o)}
const DUR={parry:[.05,.05,.07,.07,.07,.05,.05,.05],charge:[.045,.045,.05],strike:[.034,.034,.034,.09,.08,.1,.12,.05,.05,.05],leap:[.05,.06,.06,9],land:[.034,.034,.034,.1,.12,.36,.06,.06,.06],dodgeR:[.05,.05,.1,.07,.07],hit:[.06,.1,.1,.08,.08]};DUR.parryB=DUR.parry;DUR.dodgeL=DUR.dodgeR;Object.assign(DUR,DUR2);
let cur='idle',el=0,flip=0,T=0,lastR=performance.now(),lastT=0,striking=false;const go=(n,e=0)=>{cur=n;el=e};
const sp0=setPose;setPose=(p,d)=>{sp0(p,d);if(p==='hit')go('hit');else if(striking)go('strike');else if(p==='fin')go(ch!==null?'charge':'land');else if(fin)go('leap');else{flip^=1;go(flip?'parry':'parryB',d<.2?.17:0)}};
const st0=strike;strike=()=>{striking=ch!==null;st0();striking=false};
const dg0=dodge;dodge=d=>{const s=side;dg0(d);if(side!==s&&side===d*1.1)go(d>0?'dodgeR':'dodgeL')};
function frameOf(){if(cur==='idle')return ANIM.idle[Math.floor(T*9)%12];const D=DUR[cur];let e=el,i=0;while(i<D.length&&e>=D[i])e-=D[i++];
if(cur==='charge'){if(ch===null)go('idle');if(i>=3)return ANIM.charge[3+Math.floor(e/((t-(ch||0))>=st.ct?.035:.075))%4];return ANIM.charge[i]}
if(cur==='land'&&over)i=Math.min(i,DUR.landHold||5);if(i>=D.length){go('idle');return ANIM.idle[Math.floor(T*9)%12]}return ANIM[cur][i]}
const v3=new THREE.Vector3(),pr3=(x,y,z)=>{v3.set(x,y,z).project(C);return[(v3.x+1)/2,(v3.y+1)/2]};
const bc=new THREE.PerspectiveCamera(50,390/844,.1,60);bc.position.set(1.05,2.05,4.7);bc.lookAt(.15,1.25,-.6);bc.updateMatrixWorld();const bh=new THREE.Vector3(0,1,1).project(bc).y-new THREE.Vector3(0,0,1).project(bc).y;
const rr0=R.render.bind(R),rr=(s,c)=>{if(!window.__skip)rr0(s,c)};
R.render=(s,c)=>{const now=window.__now||performance.now(),rd=Math.min(.05,(now-lastR)/1000);lastR=now;const dt=Math.max(0,t-lastT);lastT=t;T+=rd*(stop>0?.2:1);
// 振り始めの3コマは停止中も進め、振り抜いた形で止める
el+=(cur==='strike'||cur==='land')&&el<.103?rd:dt;
if(over&&fin){const q=C.aspect<.7?.6:0,j=()=>(Math.random()-.5)*shake;C.position.set(1.05-zoom*.15+j(),2.05-zoom*.12+j(),4.1-zoom*.3+q);C.lookAt(.15,1.25,-.6)}
C.updateMatrixWorld();fit();const f=frameOf(),[w,h]=SZ[mode],row=Math.ceil(NF/NC),a=pr3(side*(side>0?.4:.55),0,1),b=pr3(side*(side>0?.4:.55),1,1);let K=(b[1]-a[1])*2/bh;if(Math.abs(K-1)<.04)K=1;
hm.uniforms.t.value=tx[mode];hm.uniforms.r.value.set((f%NC)/NC,1-(Math.floor(f/NC)+1)/row,1/NC,1/row);
const full=ch!==null&&t-ch>=st.ct;if(cur==='hit'&&el<.12)hm.uniforms.k.value.set(1,.2,.3,.6);else if(full&&Math.floor(T*16)%2)hm.uniforms.k.value.set(1,.85,.5,.3);else hm.uniforms.k.value.set(1,1,1,0);
const jx=ch!==null&&cur==='charge'?Math.round((Math.random()-.5)*2*Math.min(1,(t-ch)/st.ct)):0,sw=Math.round(w*K),sh=Math.round(h*K),x=Math.round(a[0]*rw-sw*400/1024)+jx,y=Math.round(a[1]*rh-sh*(1-1330/1536));
hq.scale.set(sw/rw,sh/rh,1);hq.position.set((x+sw/2)/rw,(y+sh/2)/rh,0);
R.autoClear=true;R.setRenderTarget(rt1);rr(s,c);qm.uniforms.t.value=rt1.texture;qm.uniforms.s.value.set(rw,rh);R.setRenderTarget(rt2);rr(qs,cam);R.autoClear=false;rr(hs,cam);R.setRenderTarget(null);fm.uniforms.t.value=rt2.texture;rr(fs,cam)};
const mk=(b,f)=>{const e=document.createElement('button');e.style.cssText='position:fixed;right:12px;bottom:calc(env(safe-area-inset-bottom,0px) + '+b+'px);z-index:7;padding:10px 12px;font-size:13px;background:#171a33cc;color:#fff;border:1px solid #8f7bff';document.body.appendChild(e);['pointerdown','pointerup'].forEach(k=>e.addEventListener(k,q=>q.stopPropagation()));e.onclick=()=>f(e,1);f(e,0)};
let line=0;
mk(96,(e,c)=>{if(c){mode=mode==='f'?'c':'f';rw=0}e.textContent='ドット: '+(mode==='f'?'細かめ':'粗め')});
mk(146,(e,c)=>{if(c)line^=1;hm.uniforms.line.value=line;[P,E].forEach(g=>g.traverse(o=>{if(o.material===ink)o.visible=!!line}));e.textContent='輪郭線: '+(line?'あり':'なし')})})();
