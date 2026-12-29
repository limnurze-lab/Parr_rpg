// 使い方: node render.js three.min.jsの場所 作業フォルダ  → ゲームと同じカメラ・同じ倍率(2倍画面で等倍)で1024x1536に描く
const {chromium}=require('playwright'),fs=require('fs');const[,,THREEJS,DIR]=process.argv;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1024,height:1536}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.setContent('<body style="margin:0;background:transparent">');await p.addScriptTag({path:THREEJS});
await p.evaluate(()=>{window.R=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});R.setSize(1024,1536);R.setClearColor(0,0);
window.C=new THREE.PerspectiveCamera(50,780/1688,.1,60);C.position.set(1.05,2.05,4.7);C.lookAt(.15,1.25,-.6);C.updateMatrixWorld();
const px=v=>{const q=v.clone().project(C);return[(q.x+1)/2*780,(1-q.y)/2*1688]};window.F=px(new THREE.Vector3(0,0,1));C.setViewOffset(780,1688,F[0]-400,F[1]-1330,1024,1536);
window.dec=(s,T)=>new T(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer);
window.draw=(d,sil)=>{const S=new THREE.Scene(),g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(dec(d.v,Float32Array),3));g.setAttribute('normal',new THREE.BufferAttribute(dec(d.n,Float32Array),3));g.setAttribute('color',new THREE.BufferAttribute(dec(d.c,Float32Array),3));g.setIndex(new THREE.BufferAttribute(dec(d.f,Uint32Array),1));
const gm=new THREE.DataTexture(new Uint8Array([105,150,205,255]),4,1,THREE.LuminanceFormat);gm.minFilter=gm.magFilter=THREE.NearestFilter;gm.needsUpdate=true;
const G=new THREE.Group();G.position.z=1;S.add(G);
G.add(new THREE.Mesh(g,sil?new THREE.MeshBasicMaterial({color:'#101018',side:2}):new THREE.MeshToonMaterial({vertexColors:true,gradientMap:gm,side:2})));
if(!sil){const o=new THREE.MeshBasicMaterial({color:'#0a0716',side:THREE.BackSide});o.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <begin_vertex>','vec3 transformed=position+normal*.0045;').replace('void main() {','void main() {')};G.add(new THREE.Mesh(g,o));
S.add(new THREE.HemisphereLight('#cfd8ff','#3a2848',.5));const l=new THREE.DirectionalLight('#fff0dd',.52);l.position.set(-3,5,4);S.add(l);const r=new THREE.DirectionalLight('#ff6aa0',.35);r.position.set(4,2,-3);S.add(r)}
R.render(S,C);const J={};for(const k in d.J)J[k]=(q=>[q[0]-F[0]+400,q[1]-F[1]+1330])(px(new THREE.Vector3(...d.J[k]).add(new THREE.Vector3(0,0,1))));return J};
const base=C.clone();base.clearViewOffset();base.updateProjectionMatrix();const px2=v=>{const q=v.clone().project(base);return[(q.x+1)/2*780,(1-q.y)/2*1688]};
const dr=window.draw;window.draw=(d,s)=>{dr(d,s);const J={};for(const k in d.J){const q=px2(new THREE.Vector3(...d.J[k]).add(new THREE.Vector3(0,0,1)));J[k]=[q[0]-F[0]+400,q[1]-F[1]+1330]}return J}});
const meta={foot:await p.evaluate(()=>F)};
for(const f of fs.readdirSync(DIR).filter(f=>/^\d\d_\w+\.json$/.test(f))){const n=f.slice(0,-5),d=JSON.parse(fs.readFileSync(DIR+'/'+f));
for(const s of[false,true]){const[J,u]=await p.evaluate(([d,s])=>{const J=draw(d,s);return[J,R.domElement.toDataURL()]},[d,s]);fs.writeFileSync(`${DIR}/${n}${s?'_sil':''}.png`,Buffer.from(u.split(',')[1],'base64'));meta[n]={J,label:d.label}}}
fs.writeFileSync(DIR+'/meta.json',JSON.stringify(meta));console.log(JSON.stringify(meta.foot));await b.close()})()
