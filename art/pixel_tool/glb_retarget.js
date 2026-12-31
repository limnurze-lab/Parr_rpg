// glb_shot.js から読む: 騎士の動きを、Meshyで作った人型(mixamorigの骨)へ移す。騎士の体は隠し、剣だけ残す
window.retarget=(M,U,sw,S,o)=>{const V=THREE.Vector3,Q=THREE.Quaternion,K=n=>M.getObjectByName(n),X=n=>U.getObjectByName('mixamorig'+n)||U.getObjectByName('mixamorig:'+n);
const wp=b=>b.getWorldPosition(new V()),wq=b=>b.getWorldQuaternion(new Q());
const map=[['Hips','pelvis'],['Spine','spine_01','Spine1'],['Spine1','spine_02','Spine2'],['Spine2','spine_03'],['Neck','neck_01','Head'],['Head','head']];
[['Left','l'],['Right','r']].forEach(([A,s])=>{map.push([A+'Shoulder','clavicle_'+s,A+'Arm'],[A+'Arm','upperarm_'+s,A+'ForeArm'],[A+'ForeArm','lowerarm_'+s,A+'Hand'],[A+'Hand','hand_'+s,A+'HandMiddle1'],[A+'UpLeg','thigh_'+s,A+'Leg'],[A+'Leg','calf_'+s,A+'Foot'],[A+'Foot','foot_'+s,A+'ToeBase'],[A+'ToeBase','ball_'+s]);
['Index','Middle','Ring','Pinky','Thumb'].forEach(f=>[1,2,3].forEach(i=>map.push([A+'Hand'+f+i,f.toLowerCase()+'_0'+i+'_'+s,i<3?A+'Hand'+f+(i+1):null])))});
const back={};map.forEach(([u,k])=>back[u]=k);
M.traverse(e=>e.isSkinnedMesh&&(e.skeleton.pose(),e.visible=false));U.traverse(e=>{if(e.isSkinnedMesh){e.skeleton.pose();e.userData.id=o.skinId||100;e.frustumCulled=false}});S.add(U);M.updateMatrixWorld(true);U.updateMatrixWorld(true);
const leg=(f,a,b,c)=>wp(f(a)).distanceTo(wp(f(b)))+wp(f(b)).distanceTo(wp(f(c)));U.scale.multiplyScalar(leg(K,'thigh_l','calf_l','foot_l')/leg(X,'LeftUpLeg','LeftLeg','LeftFoot'));U.updateMatrixWorld(true);     // 脚の長さをそろえると、足の着き方がそのまま合う
const L=map.filter(([u,k])=>X(u)&&K(k)).map(([u,k,c])=>{const b=X(u),kb=K(k),r=wq(b),A=new Q();if(c&&back[c]&&u!=='Hips'){const d=wp(X(c)).sub(wp(b)).normalize(),e=wp(K(back[c])).sub(wp(kb)).normalize();A.setFromUnitVectors(d,e)}return{u,b,kb,ki:wq(kb).invert(),r:A.multiply(r)}});
const mid=(f,a,b)=>wp(f(a)).add(wp(f(b))).multiplyScalar(.5),grip=(f,n)=>n.reduce((a,x)=>a.add(wp(f(x)).multiplyScalar(1/n.length)),new V()),gK=s=>['index_01_','middle_02_','ring_02_','pinky_01_'].map(x=>x+s),gU=A=>['HandIndex1','HandMiddle2','HandRing2','HandPinky1'].map(x=>A+x);
const y0=wp(K('foot_l')).y-wp(X('LeftFoot')).y,ax=new V(),h=(o.hunch||0)*Math.PI/180,H={Spine:.45,Spine1:.8,Spine2:1,Neck:.7,Head:.25};console.log('移した骨',L.length,'倍率',U.scale.x);
return()=>{const f=wp(K('upperarm_l')).sub(wp(K('upperarm_r'))).setY(0).normalize();ax.copy(f);
L.forEach(j=>{const q=wq(j.kb).multiply(j.ki).multiply(j.r);if(h&&H[j.u])q.premultiply(new Q().setFromAxisAngle(ax,h*H[j.u]));j.b.quaternion.copy(wq(j.b.parent).invert().multiply(q));
if(j.u==='Hips'){j.b.updateWorldMatrix(true,true);const d=mid(K,'thigh_l','thigh_r').sub(mid(X,'LeftUpLeg','RightUpLeg')).add(new V(0,o.lift||0,0));j.b.position.copy(j.b.parent.worldToLocal(wp(j.b).add(d)))}j.b.updateWorldMatrix(false,true)});
const dr=grip(X,gU('Right')).sub(grip(K,gK('r')));sw.position.copy(sw.parent.worldToLocal(wp(sw).add(dr)));const l=S.getObjectByName('Longsword_L');if(l){const g=l.parent;g.position.set(0,0,0);g.updateWorldMatrix(true,false);g.position.copy(g.parent.worldToLocal(wp(g).add(grip(X,gU('Left')).sub(grip(K,gK('l'))))))}
sw.updateWorldMatrix(true,true);S.updateMatrixWorld(true)}};
