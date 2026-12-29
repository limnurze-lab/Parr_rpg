// 三角形を、材質番号・明るさ・輪郭光・奥行きの画像にする。カメラはゲームと同じ
const {chromium}=require('playwright'),fs=require('fs');const[,,THREEJS,DIR]=process.argv;
(async()=>{const fl=fs.readdirSync(DIR).filter(f=>f.endsWith('.bin')).sort(),b=await chromium.launch();await Promise.all([0,1,2].map(async w=>{const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.route('http://x/**',r=>{const f=r.request().url().slice(9);f?r.fulfill({body:fs.readFileSync(DIR+'/'+f)}):r.fulfill({body:'<body>',contentType:'text/html'})});await p.goto('http://x/');await p.addScriptTag({path:THREEJS});
await p.evaluate(()=>{window.R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setClearColor(0);
window.C=new THREE.PerspectiveCamera(50,780/1688,1,12);C.position.set(1.05,2.05,4.7);C.lookAt(.15,1.25,-.6);C.updateMatrixWorld();const q=new THREE.Vector3(0,0,1).project(C),F=[(q.x+1)/2*780,(1-q.y)/2*1688];C.setViewOffset(780,1688,F[0]-400,F[1]-1330,1024,1536);
window.M=new THREE.ShaderMaterial({side:2,uniforms:{D:{value:0}},vertexShader:`attribute float mat;varying float m,z;varying vec3 N,W;void main(){m=mat;N=normal;vec4 w=modelMatrix*vec4(position,1.);W=w.xyz;vec4 v=viewMatrix*w;z=-v.z;gl_Position=projectionMatrix*v;}`,
fragmentShader:`uniform float D;varying float m,z;varying vec3 N,W;void main(){if(D>.5){float d=clamp((z-1.)/8.,0.,1.)*255.;gl_FragColor=vec4(floor(d)/255.,fract(d),0.,1.);return;}
vec3 V=normalize(cameraPosition-W),n=normalize(N);if(dot(n,V)<0.)n=-n;vec3 L=normalize(vec3(-.55,.72,.62)),H=normalize(L+V);float id=floor(m+.001);
float l=dot(n,L)*.5+.5;l=l*l*.95+.04*n.y;l*=mix(.82,1.,smoothstep(0.,1.5,W.y));float sp=pow(max(dot(n,H),0.),id==2.?14.:26.);l+=sp*(id==2.?.34:id==6.||id==7.?.55:id==5.?.16:id==4.?.12:.06);
if(id==7.)l+=.22*sin(W.x*7.+W.y*5.);if(id==9.)l=fract(m)/.9;
float r=pow(1.-max(dot(n,V),0.),2.2)*smoothstep(.05,.5,dot(n,normalize(vec3(.85,.25,-.45))));gl_FragColor=vec4(id*20./255.,clamp(l,0.,1.),clamp(r*1.6,0.,1.),1.);}`});
window.go=async(f,W,H)=>{if(window.nm!==f){const a=await(await fetch('/'+f)).arrayBuffer(),n=a.byteLength/28;if(window.G)G.dispose();G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.BufferAttribute(new Float32Array(a,0,n*3),3));G.setAttribute('normal',new THREE.BufferAttribute(new Float32Array(a,n*12,n*3),3));G.setAttribute('mat',new THREE.BufferAttribute(new Float32Array(a,n*24,n),1));nm=f;window.S=new THREE.Scene();const m=new THREE.Mesh(G,M);m.frustumCulled=false;m.position.z=1;S.add(m)}
R.setSize(W,H);const o=[];for(const d of[0,1]){M.uniforms.D.value=d;R.render(S,C);o.push(R.domElement.toDataURL())}return o}});
for(let i=w;i<fl.length;i+=3)for(const[t,W,H]of[['f',1024,1536],['c',640,960]]){const o=await p.evaluate(a=>go(...a),[fl[i],W,H]);o.forEach((u,d)=>fs.writeFileSync(`${DIR}/${fl[i].slice(0,-4)}_${t}${d}.png`,Buffer.from(u.split(',')[1],'base64')))}}));await b.close()})()
