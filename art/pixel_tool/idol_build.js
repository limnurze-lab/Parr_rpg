// ラスボス(棘冠の人形)を組み立てる部品: idolDress(THREE, GLTFの中身) → 黒い漆と銀の継ぎ目に塗り替え、首と手足を伸ばし、布・棘の光輪・数珠・剣を付ける
// 体は非公開の素材。ここには寸法と付け足す物の作り方だけを置く
window.idolDress=function(THREE,root){
const G=new THREE.Group();G.add(root);let sk=null;const b={};root.traverse(o=>{if(o.isSkinnedMesh)sk=o;if(o.isBone)b[o.name.replace(/^mixamorig:?/,'')]=o});sk.frustumCulled=false;
// 首と手足を伸ばす(子の骨を遠ざける)
const L={Head:1.75,LeftForeArm:1.1,RightForeArm:1.1,LeftHand:1.16,RightHand:1.16,LeftLeg:1.1,RightLeg:1.1,LeftFoot:1.14,RightFoot:1.14,LeftHandMiddle1:1.12,RightHandMiddle1:1.12};for(const k in L)b[k].position.multiplyScalar(L[k]);
// 素材の灰色を黒い漆へ。白い線は銀の継ぎ目として残し、細いひびを足す
const im=sk.material.map.image,c=document.createElement('canvas');c.width=c.height=1024;const g=c.getContext('2d');g.drawImage(im,0,0,1024,1024);const d=g.getImageData(0,0,1024,1024),mm=g.createImageData(1024,1024);
for(let i=0;i<d.data.length;i+=4){const v=(d.data[i]+d.data[i+1]+d.data[i+2])/765,s=Math.min(1,Math.max(0,(v-.5)/.22));d.data[i]=10+s*190;d.data[i+1]=10+s*192;d.data[i+2]=13+s*200}g.putImageData(d,0,0);
let r=7;const R=()=>(r=(r*16807)%2147483647)/2147483647;g.strokeStyle='rgba(150,152,165,.55)';g.lineWidth=1;for(let n=0;n<26;n++){let x=R()*1024,y=R()*1024,a=R()*6.3;g.beginPath();g.moveTo(x,y);for(let k=0;k<9;k++){a+=(R()-.5)*1.3;x+=Math.cos(a)*(8+R()*14);y+=Math.sin(a)*(8+R()*14);g.lineTo(x,y)}g.stroke()}
const tx=new THREE.CanvasTexture(c);tx.flipY=false;tx.encoding=THREE.sRGBEncoding;
sk.material=new THREE.MeshStandardMaterial({map:tx,metalness:.25,roughness:.2,skinning:true});
const black=new THREE.MeshStandardMaterial({color:'#050507',metalness:.5,roughness:.35,envMapIntensity:.6}),silver=new THREE.MeshStandardMaterial({color:'#d6d9e4',metalness:.85,roughness:.22}),steel=new THREE.MeshStandardMaterial({color:'#8d92a3',metalness:.9,roughness:.25}),cloth=new THREE.MeshStandardMaterial({color:'#09090c',metalness:0,roughness:1,envMapIntensity:.12,side:THREE.DoubleSide});
G.updateMatrixWorld(true);return{G,b,sk,mats:{black,silver,steel,cloth}}};
// 姿勢が決まってから呼ぶ: 付け足す物を骨の位置に合わせて作る
window.idolProps=function(THREE,I,sway=0){
const{G,b,sk,mats:{black,silver,steel,cloth}}=I;if(I.P)G.remove(I.P);const P=I.P=new THREE.Group();G.add(P);G.updateMatrixWorld(true);const at=n=>b[n].getWorldPosition(new THREE.Vector3()),H=at('Head'),N=at('Neck'),sl=at('LeftArm'),sr=at('RightArm'),top=H.y+.27,hc=new THREE.Vector3(H.x,H.y+.135,H.z+.02);
// 布: 頭の上から肩を通って床まで。前は開ける
{const pr=[[0,top-.006,.004,.004],[.03,top-.016,.05,.055],[.08,top-.055,.088,.1],[.16,hc.y,.108,.128],[.26,H.y-.02,.112,.12],[.36,N.y+.03,.15,.125],[.44,sl.y+.045,.225,.135],[.5,sl.y-.04,.265,.16],[.62,sl.y-.35,.33,.24],[.8,.55,.5,.4],[.93,.1,.72,.6],[1,.005,.95,.8]],nu=150,nv=90,V=[],X=[];
const q=v=>{let i=0;while(i<pr.length-2&&pr[i+1][0]<v)i++;const a=pr[i],c=pr[i+1],h=c[0]-a[0],u=Math.min(1,Math.max(0,(v-a[0])/h)),sl_=(i,k)=>{if(i<=0||i>=pr.length-1)return 0;const A=(pr[i][k]-pr[i-1][k])/(pr[i][0]-pr[i-1][0]),B=(pr[i+1][k]-pr[i][k])/(pr[i+1][0]-pr[i][0]);return A*B<=0?0:2*A*B/(A+B)};return[1,2,3].map(k=>{const m=sl_(i,k)*h,n=sl_(i+1,k)*h,u2=u*u,u3=u2*u;return(2*u3-3*u2+1)*a[k]+(u3-2*u2+u)*m+(-2*u3+3*u2)*c[k]+(u3-u2)*n})};     // 段にならない、なめらかなつなぎ
for(let j=0;j<=nv;j++){const v=j/nv,[y,rx,rz]=q(v),k=(a,b)=>{const u=Math.min(1,Math.max(0,(v-a)/(b-a)));return u*u*(3-2*u)},op=.95+.62*k(.42,.6)-.3*k(.75,1),cz=hc.z-.02+(N.z-.01-hc.z+.02)*k(.3,.45)-.13*k(.44,.62);
for(let i=0;i<=nu;i++){const t=i/nu,a=op+t*(Math.PI*2-2*op),f=Math.max(0,v-.34)/.66,w=f*(.055*Math.sin(a*13+1)+.04*Math.sin(a*23+2.1+v*2)+.02*Math.sin(a*41));V.push(hc.x+Math.sin(a)*rx*(1+w)+sway*f*f*.25,y+(v>.97?.012*Math.sin(a*9):0),cz+Math.cos(a)*rz*(1+w))}}
for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,e=a+nu+1;X.push(a,e,a+1,a+1,e,e+1)}
const B=new THREE.BufferGeometry();B.setAttribute('position',new THREE.Float32BufferAttribute(V,3));B.setIndex(X);B.computeVertexNormals();P.add(new THREE.Mesh(B,cloth))}
// 棘の光輪
{const h=I.halo=new THREE.Group();h.position.set(hc.x,hc.y+.035,hc.z-.15);const ring=.205;h.add(new THREE.Mesh(new THREE.TorusGeometry(ring,.011,8,80),black));h.add(new THREE.Mesh(new THREE.TorusGeometry(ring*.9,.005,6,80),black));const n=40;for(let i=0;i<n;i++){const a=Math.PI/2+(i-(n-1)/2)*(Math.PI*1.5/(n-1)),l=i%4===0?.34:i%2?.15:.23,m=new THREE.Mesh(new THREE.ConeGeometry(i%2?.007:.0105,l,6),black);m.position.set(Math.cos(a)*(ring+l/2),Math.sin(a)*(ring+l/2),0);m.rotation.z=a-Math.PI/2;h.add(m);const s=new THREE.Mesh(new THREE.SphereGeometry(.0065,8,6),silver);s.position.set(Math.cos(a)*ring,Math.sin(a)*ring,.012);h.add(s)}P.add(h)}
// 数珠: 体の表面へ前から落として沿わせる
{const rc=new THREE.Raycaster(),bead=(x,y,z,s=.004)=>{const m=new THREE.Mesh(new THREE.SphereGeometry(s,8,6),silver);m.position.set(x,y,z);P.add(m)},on=(x,y)=>{rc.set(new THREE.Vector3(x,y,3),new THREE.Vector3(0,0,-1));const h=rc.intersectObject(sk)[0];return h?h.point.z+.006:null};let lz=null;
const strand=(A,B_,sag,n,drop)=>{for(let i=0;i<=n;i++){const u=i/n,x=A[0]+(B_[0]-A[0])*u,y=A[1]+(B_[1]-A[1])*u-sag*4*u*(1-u),z=drop??on(x,y);if(z!==null)bead(x,y,z,i%6===0?.0062:.0036)}};
const sy=sl.y+.01,sx=sl.x-.03;strand([-sx,sy],[sx,sy],.1,34);strand([-sx,sy],[sx,sy],.17,40);strand([0,sy-.07],[0,sy-.34],0,16);bead(0,sy-.36,(on(0,sy-.36)||.1)+.004,.009);
for(const s of[-1,1]){strand([s*sx,sy],[s*(sx-.005),sy-.5],0,26,(on(s*sx,sy)||.05)+.03);for(let i=0;i<=24;i++){const u=i/24,y=hc.y+.09-u*(hc.y+.09-sy),x=s*(.088+.02*u+(sx-.108)*u*u*u);bead(x,y,hc.z+.07-.05*u,i%6===0?.0058:.0034)}}
for(let i=0;i<7;i++)bead(0,top-.02-i*.015,hc.z+.06+Math.sqrt(i)*.022,i===6?.0075:.004)}
// 細身の長剣(右手。切っ先は下)
{const w=I.sword=new THREE.Group(),L_=1.3,sh=new THREE.Shape();sh.moveTo(-.026,0);sh.lineTo(-.016,-L_*.86);sh.lineTo(0,-L_);sh.lineTo(.016,-L_*.86);sh.lineTo(.026,0);const bl=new THREE.Mesh(new THREE.ExtrudeGeometry(sh,{depth:.006,bevelEnabled:true,bevelThickness:.005,bevelSize:.006,bevelSegments:1}),steel);bl.position.z=-.003;w.add(bl);
const gr=new THREE.Mesh(new THREE.CylinderGeometry(.011,.013,.27,8),black);gr.position.y=.15;w.add(gr);for(const s of[-1,1]){const k=new THREE.Mesh(new THREE.ConeGeometry(.012,.19,6),black);k.rotation.z=-s*(Math.PI/2+.22);k.position.set(s*.1,.0,0);w.add(k)}const pm=new THREE.Mesh(new THREE.ConeGeometry(.014,.09,6),black);pm.position.y=.33;w.add(pm);P.add(w);
const h=at('RightHand'),f=at('RightHandMiddle1'),m=h.clone().lerp(f,.85);w.position.copy(m);w.rotation.set(-.35,0,-.62);w.position.add(new THREE.Vector3(0,-.13,0).applyEuler(w.rotation));w.position.z+=.02}
};
