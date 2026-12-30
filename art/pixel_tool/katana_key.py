# 刀の子の納刀キーポーズ(承認待ち)。katana_cine.py の __main__ の直前で実行する試作で、まだ本体のモーションには反映していない
# 骨盤5度 TA={**dict(hip=(.12,H-.015,0),chest=(-.12,0,0),out=.45,cl=(.01,1.37,-3.1),cp=(.04,1.41,-5.40),fov=40.5,gaze=(0,0),eL=(-1,-.6,.2),shL=(0,-.05,0),palm=(-.005,1.725,-.205),d=(-.21,-1,.03),cr=(-4,3,2),head=(-32,-13,-13),hr=(-8,0,-13)),**dict(hip=(0.125,H-.015+0,0),chest=(-0.125,0,0),rig=dict(sk=.6),leg=dict(toeL=(-.3,-.5,-.8)),hr=(-8,0,5),cr=(-4,3,0),fR=(.06,0,.02),fL=(-.13,.045,-.13),up=0.102,)}
# 骨盤10度 TA={**dict(hip=(.12,H-.015,0),chest=(-.12,0,0),out=.45,cl=(.01,1.37,-3.1),cp=(.04,1.41,-5.40),fov=40.5,gaze=(0,0),eL=(-1,-.6,.2),shL=(0,-.05,0),palm=(-.005,1.725,-.205),d=(-.21,-1,.03),cr=(-4,3,2),head=(-32,-13,-13),hr=(-8,0,-13)),**dict(hip=(0.14,H-.015+0.008,0),chest=(-0.148,0,0),rig=dict(sk=.6),leg=dict(toeL=(-.3,-.5,-.8)),hr=(-8,0,10),cr=(-4,3,-2),fR=(.06,0,.02),fL=(-.13,.045,-.13),up=0.09,)}
# 骨盤15度 TA={**dict(hip=(.12,H-.015,0),chest=(-.12,0,0),out=.45,cl=(.01,1.37,-3.1),cp=(.04,1.41,-5.40),fov=40.5,gaze=(0,0),eL=(-1,-.6,.2),shL=(0,-.05,0),palm=(-.005,1.725,-.205),d=(-.21,-1,.03),cr=(-4,3,2),head=(-32,-13,-13),hr=(-8,0,-13)),**dict(hip=(0.155,H-.015+0.018,0),chest=(-0.173,0,0),rig=dict(sk=.6),leg=dict(toeL=(-.3,-.5,-.8)),hr=(-8,0,15),cr=(-4,3,-4),fR=(.06,0,.02),fL=(-.13,.045,-.13),up=0.076,)}
# キーポーズの試作(承認前なので本体には入れない)。数値は実際の座標: +x=画面左, -z=カメラ側
D0=dict(hip=(.09,H-.015,0),hr=(-4,0,-10),chest=(-.10,0,-.005),cr=(4,3,2),head=(-30,-12,-10),palm=(-.03,1.71,-.20),d=(-.24,-1,.04),out=.50,hold=.03,eR=(1,.35,-.15),eL=(-1,-.4,.0),shR=(.0,.05,0),shL=(0,0,0),fR=(.10,0,.0),fL=(-.08,0,.04),flat=(1,0,0),close=.42,ang=.35,mth=.15,gaze=(-14,10),lh=.055,cp=(.06,1.40,-5.40),cl=(.03,1.36,-3.1),fov=37)
g=dict(D0,**eval(os.environ['TA']))
for n in('hip','palm','cp','cl'):g[n]=(g[n][0],g[n][1]+g.get('up',0),g[n][2])     # 体・刀・カメラを同じだけ上げる(画面は同じで、脚だけ伸びる)
d=unit(V(*g['d']));L=np.linalg.norm(V(*I0['chest']))
q=dict(make(I0,g['hip'],0,0,0,g['head'],g['fR'],g['fL']),hipR=eu(*g['hr']),chest=(g['chest'][0],float(np.sqrt(L**2-g['chest'][0]**2)),g['chest'][2]),chestR=eu(*g['cr']),shR=g['shR'],shL=g['shL'],sword=tuple(d),flat=g['flat'],two=.1,rev=1,out=g['out'],hold=g['hold'],mode='sheath',**g.get('leg',{}),elbR=tuple(unit(V(*g['eR']))),elbL=tuple(unit(V(*g['eL']))),close=g['close'],ang=g['ang'],mth=g['mth'])
U=K.U;q.update(grip=g['palm'],handR=g['palm'],handL=(-.15,1.0,-.2))
for _ in range(8):     # 右の手のひらを決めた位置へ。左の手のひらは、鞘の円弧の上(鯉口の少し下)へ。左手の軸も鞘の接線に合わせる
    P=ps0(q);F=U.frame(P);C,tn,sn=U.arc(F,g['out']+g['lh']);A,o,h=P['T']['J_Bip_L_Hand'];e=V(*g['palm'])-P['grip'];f=C-(h+A@V(-.075,-.026,0))
    q=dict(q,dL=tuple(tn),grip=tuple(V(*q['grip'])+e),handR=tuple(V(*q['handR'])+e),handL=tuple(V(*q['handL'])+f-e))
q=at(q,0,Z)
P=ps0(q);T=P['T'];z=V(0,0,Z);ang_=lambda a,b,c:round(float(np.degrees(np.arccos(np.clip(unit(a-b)@unit(c-b),-1,1)))))
for n in 'RL':
    a,b,c_=[T[f'J_Bip_{n}_{x}'][2] for x in('UpperArm','LowerArm','Hand')];A=T[f'J_Bip_{n}_Hand'][0];w=unit(A@V(1 if n=='R' else -1,0,0));print(n,'肩',np.round(a-z,2),'肘',np.round(b-z,2),'手首',np.round(c_-z,2),'肘の角度',ang_(a,b,c_),'手首の曲がり',round(float(np.degrees(np.arccos(np.clip(w@unit(c_-b),-1,1))))),'コマ')
print('頭',np.round(T['J_Bip_C_Head'][2]-z,2),'手のひらのずれcm',np.round(100*np.linalg.norm(P['grip']-z-V(*g['palm'])),1),'コマ')
F=U.frame(P);print('刃の向き(+x=画面左)',np.round(F[2],2),'柄',np.round(F[1],2),'鯉口の接線',np.round(U.arc(F,g['out'])[1],2),'左手のずれmm',round(float(np.linalg.norm(U.arc(F,g['out']+g['lh'])[0]-(T['J_Bip_L_Hand'][2]+T['J_Bip_L_Hand'][0]@V(-.075,-.026,0)))*1000),1),'コマ')
bn0=k.bones;EI=[i for i,x in enumerate(v.ND) if x.get('name','').endswith('FaceEye')]
def bones(q):
    A,X=bn0(q);A=A.copy()
    for i in EI:A[i]=A[i]@Ro.from_euler('yx',g['gaze'],degrees=True).as_matrix()
    return A,X
k.bones=bones
for i in range(S0,B0):c=dict(CINE[i][3],p=list(g['cp']),l=list(g['cl']),f=g['fov']);CINE[i]=(dict(q,eye=g['cp']),OFF,None,c,CINE[i][4])
f_=unit(V(*g['cl'])-V(*g['cp']));rt_=unit(np.cross(f_,V(0,1,0)));pr=lambda p:(lambda w:np.array([w@rt_,-(w@np.cross(rt_,f_))])/(w@f_)*422/2/np.tan(np.radians(g['fov']/2)))(p+V(0,0,1)-V(*g['cp']))
j_=lambda n:pr(T['J_Bip_'+n][2]);ln=lambda a,b:round(float(np.linalg.norm(j_(a)-j_(b))),1)
print('画面での長さpx 左前腕',ln('L_LowerArm','L_Hand'),'右前腕',ln('R_LowerArm','R_Hand'),'肩幅',ln('L_UpperArm','R_UpperArm'),'右前腕の傾き度',round(float(np.degrees(np.arctan2(*(lambda v:(-v[1],v[0]))(j_('R_Hand')-j_('R_LowerArm')))))),'左前腕の傾き度',round(float(np.degrees(np.arctan2(*(lambda v:(-v[1],-v[0]))(j_('L_Hand')-j_('L_LowerArm')))))),'鍔',np.round(pr(F[0]),1),'鯉口',np.round(pr(U.arc(F,g['out'])[0]),1),'コマ')

G=lambda n:T['J_Bip_'+n][2]-z
a,b=G('R_UpperLeg'),G('L_UpperLeg');w=a-b;pa,pb=j_('R_UpperLeg'),j_('L_UpperLeg')
print('骨盤 右腰-左腰の高さcm',round(100*w[1],1),'骨格の傾き',round(float(np.degrees(np.arcsin(w[1]/np.linalg.norm(w)))),1),'画面の傾き(+=右下がり)',round(float(np.degrees(np.arctan2(pb[1]-pa[1],pb[0]-pa[0]))),1),'肩の線',round(float(np.degrees(np.arctan2(*(j_('L_UpperArm')-j_('R_UpperArm'))[::-1]))),1),'コマ')
print('膝の角度 右',ang_(G('R_UpperLeg'),G('R_LowerLeg'),G('R_Foot')),'左',ang_(G('L_UpperLeg'),G('L_LowerLeg'),G('L_Foot')),'右足x',round(G('R_Foot')[0],3),'左足x',round(G('L_Foot')[0],3),'右腰x',round(a[0],3),'首x',round(G('C_Neck')[0],3),'首y',round(G('C_Neck')[1],3),'左膝',np.round(G('L_LowerLeg'),2),'足首の高さ',round(G('R_Foot')[1],3),round(G('L_Foot')[1],3),'コマ')
k.RIG.update(g.get('rig',{}))
import json;json.dump({n:[float(x) for x in j_(n)] for n in('R_UpperLeg','L_UpperLeg','R_LowerLeg','L_LowerLeg','R_Foot','L_Foot','R_UpperArm','L_UpperArm','C_Neck','C_Head','C_Hips')},open(ARG[1]+'.json','w'))
