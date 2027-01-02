"""使い方: python3 enemy_knight.py list 注文.json 種類 / pack 絵のフォルダ 出力名 種類(omo重装 ren連撃 gen幻惑 kisi精鋭 mou亡者 kari狩人) → 重装の騎士のコマ一覧と、1枚へのまとめ"""
import json,sys,numpy as np
from PIL import Image
OV,SL,HF,KN,DE='km_attack_overhead','km_attack_slash_sword','km_hit_front','km_kneel_oath','km_death_backward_inplace'
F=dict(idle=[('km_warrior_idle_b_sword',x) for x in(0,1.3,2.6,4,5.3,6.6)],up=[(OV,x) for x in(.3,.45,.6,.8,1.0)],cut=[(SL,x) for x in(.93,1.02,1.16)],rec=[(SL,x) for x in(1.4,1.65,1.9)],
 redup=[(SL,x) for x in(.05,.2)],redcut=[(SL,x) for x in(.62,.8,.93,1.02,1.16)],hit=[(HF,x) for x in(.3,.55,.8,1.05,1.5)],raise_=[('km_spin_slash',.1)],kneel=[(KN,x) for x in(.9,1.25,1.5,1.75,2.1,2.6)],death=[(DE,x) for x in(.1,.35,.6,.85,1.1,1.4,1.7,2.1)],
 side=[('km_walk_left@.42',1.6+i*1.0667/10) for i in range(10)],back=[('km_walk_backward@.5',.3667+i*1.1667/8) for i in range(8)],fwd=[('km_walk_forward_sword@.5',1.0333+i*1.2/8) for i in range(8)])
WALK=('side','back','fwd')
INQ=('sin','syo','tor','cho')
KIND=sys.argv[-1] if sys.argv[-1] in('omo','ren','gen','kisi','mou','kari','ochi','nou','tai','nit','kubi','sin','syo','tor','cho','dan') else 'omo'
if KIND in('ren','mou'):F['idle']=[('km_attack_thrust',x) for x in(.05,.12,.2,.28,.2,.12)]
if KIND=='gen':F['idle']=[('km_rising_cut',x) for x in(.05,.15,.25,.35,.25,.15)]
if KIND=='kisi':F['idle']=[('km_idle_combat',x) for x in(0,.7,1.4,2.1,1.4,.7)]
N=224 if KIND in('mou','ochi') else 296 if KIND=='kari' else 368 if KIND in('kubi','syo','tor','dan') else 320;COLS=8;SS=3;SPAN=3.46*N/224     # 1マス=ゲーム画面の1.5ドット(敵と背景だけ粗くする)
R_=lambda *a:np.array([[int(h[k:k+2],16) for k in(0,2,4)] for h in a],float)
# 種類ごとの色(暗→明の6段): 鉄, 錆や飾り, 下の布, 着せた布
PAL=dict(omo=(R_('0d0c1a','222236','3e4158','686d82','a4a8b2','e2e2dc'),R_('140b16','341d26','5e342e','8e563a','c08858','e8c492'),R_('0b0914','161222','261e32','3a2e44','544458','6e5c6c'),R_('0b0914','161222','261e32','3a2e44','544458','6e5c6c')),
 ren=(R_('100d18','292430','4a4148','75686a','a89a92','ded2c0'),R_('160b12','3a1c20','6c3428','9c5434','c88654','ecc08a'),R_('0d0a12','1c1620','32272f','4c3d42','6c5a58','8c7a72'),R_('140e14','2c2024','4c3a38','74604f','a08c70','cabb98')),
 gen=(R_('0c0d1c','1e2238','363e58','586480','8e9cb0','d0dce0'),R_('120f18','2c2632','4e4650','7a7076','a89e9c','d8d0c4'),R_('0c0c16','191a2a','2a2c40','40445a','5c6278','7c8496'),R_('100e1c','211d33','38314c','574b66','7d6f80','a89c9e')),
 mou=(R_('0f0e18','272632','474653','6c6a72','9a9790','d2ccbc'),R_('150c12','35201e','5c382a','845438','b07c50','d8b080'),R_('0d0e12','1f221f','363b2f','525843','747a5c','9ca07e'),R_('1a1420','42343a','6e5a54','9a8470','c4b092','eadcbc')),
 kari=(R_('0a0a14','171926','282d3d','40475a','656c80','9aa1ae'),R_('110b10','2a1c1c','4a3428','6e5038','94744e','c2a06e'),R_('09080f','15131c','24202a','37313a','50484c','746a68'),R_('1c1826','3c3846','6a6470','98909a','c4bcbc','ece6da')),
 ochi=(R_('0a0912','191826','2f2f42','4f5164','81838e','c9c8c4'),R_('140d12','32231c','5c4322','8a6a30','b8954c','e6cf92'),R_('0c0b16','181a2e','262b48','3a4164','586084','8890ac'),R_('1b1722','3a3240','5f5462','887b86','b3a8ac','ddd6d4')),
 nou=(R_('0f0d14','26222a','453e40','6b6058','96876f','c4b594'),R_('150c12','35201e','5c382a','845438','b07c50','d8b080'),R_('10140f','263024','42523c','657858','8fa27c','c0cda4'),R_('1c1614','3c3026','5e4e38','84704e','a8946a','ccbc90')),
 tai=(R_('0b0d18','1b2234','303a52','4c5a74','74849c','a8b8c4'),R_('120c12','2a1c1e','4a342c','6c4e3e','947056','c0a07c'),R_('10140f','263024','42523c','657858','8fa27c','c0cda4'),R_('1c1820','443a3a','74645a','a08c78','c8b498','ece0c4')),
 nit=(R_('130c14','2e2028','50383c','78564f','a07c6a','ccae90'),R_('120c12','2e1e1c','523628','7a5238','a67a52','d0a87c'),R_('10140f','263024','42523c','657858','8fa27c','c0cda4'),R_('1c1a20','42404a','74727a','a09ea0','c8c4bc','ece8dc')),
 kubi=(R_('0c0b14','1c1b26','343440','53535e','7c7c84','b4b4b2'),R_('110d14','251d22','40332f','5e4c42','82705e','ac9c84'),R_('0b0a12','17151e','282430','3c3642','564e56','776e70'),R_('1a1824','3a3742','66625f','938d7e','c0b8a0','e6dec6')),
 sin=(R_('0a0a12','1a1b26','31333f','4f525c','7c7e82','b6b4ac'),R_('110d12','2a2220','4a3c2e','70604a','9a8868','c6b48e'),R_('08080f','11121b','1b1d29','292c3a','3d4150','5b5f6c'),R_('12191a','26332f','415049','627264','88977f','b2bc9e')),     # 剣の審問官: 黒い法衣、肩布と縁は灰緑
 syo=(R_('0a0a12','1a1b26','31333f','4f525c','7c7e82','b6b4ac'),R_('110d12','2a2220','4a3c2e','70604a','9a8868','c6b48e'),R_('08080f','11121b','1b1d29','292c3a','3d4150','5b5f6c'),R_('1c1a1c','3a3634','5e5850','86806f','afa78f','d6cfb6')),     # 書記: 肩布は骨色
 tor=(R_('0a0a12','1a1b26','31333f','4f525c','7c7e82','b6b4ac'),R_('110d12','2a2220','4a3c2e','70604a','9a8868','c6b48e'),R_('08080f','11121b','1b1d29','292c3a','3d4150','5b5f6c'),R_('18150f','332c1c','54492b','786a3e','9c8d58','c2b67e')),     # 捕り手: 肩布は黄土(赤と紛れないよう黄緑寄り)
 cho=(R_('0c0a14','1c1926','332e3c','514a54','7a7176','aca39c'),R_('0f0b10','221a1c','382b2a','54433c','786456','a08c78'),R_('07070e','100f19','1a1926','292736','3c3a4a','595664'),R_('241f28','4c444a','7c7270','aaa094','d2cab6','f4efdd')),     # 審問長: 裂けた骨色の布。服の血は黒ずんだ茶に沈める(赤は攻撃の合図)
 kisi=(R_('09080f','17151f','2b2833','484450','7c7680','cfc6b8'),R_('1a0f12','48290f','825018','b98228','e0b450','fbe8a0'),R_('0b0914','161222','261e32','3a2e44','544458','6e5c6c'),R_('0a0f1c','131f36','1e3350','2e4c6c','4a6f8a','7898a8')))
IRON,RUST,CLOTH,DRESS=PAL.get(KIND,PAL['omo'])
# 種類ごとの体つき(布 cape/robe/mantle/veil/scarf/tail/loin は質感が合わないので今は着せない)
BODY=dict(omo=dict(sword=1.42,blade=dict(json='dk/bl_heavy.json',len=1.02,wide=2.1,grip=1.7,thick=1.7,bevel=.4,two=1),bones=dict(pauldron_l=1.32,pauldron_r=1.32,hand_l=1.16,hand_r=1.16,head=1.04)),
 ren=dict(sword=.98,blade=dict(json='dk/bl_dao.json',len=1.12,wide=2.5,grip=1.4,thick=1.8,bevel=.75),dual=1,hide=['Knight_Skirt'],bones=dict(pauldron_l=.01,pauldron_r=.01,hand_l=1.1,hand_r=1.1)),
 gen=dict(sword=1.45,thin=[.72,1,1],bones=dict(pauldron_l=1.45,pauldron_r=.01,hand_l=1.05,hand_r=1.05)),
 mou=dict(sword=.9,dual=1,hunch=24),     # 亡者(Meshyで作った体)。体のGLBは list の最後から2番目に渡す
 kari=dict(sword=1.34,hunch=9,blade=dict(json='dk/bl_saw.json',len=1,wide=1.25,grip=1.2,thick=1.5,bevel=.5)),     # 狩人(Horror Cityの探偵の体、ノコギリ鉈は saw_blade.py)
 ochi=dict(sword=1.3,hunch=0,ids=dict(Armor=36,Body=72,tights=108,Hair=144),blade=dict(json='dk/bl_heavy.json',len=.92,wide=1.7,grip=1.2,thick=1.6,bevel=.45,two=1)),     # 堕ちた聖騎士(Stylized Paladin。動きは enemy_clip.py)
 # 町民3種(Horror Cityの町民の体に、動き付き素材をそのまま移す)。得物は farm_tools.py
 nou=dict(sword=1.75,hunch=8,hat='straw',blade=dict(json='dk/bl_fork.json',len=1,wide=1.25,grip=1.3,thick=1.3)),tai=dict(sword=.85,hunch=8,hat='sack',blade=dict(json='dk/bl_torch.json',len=1,wide=1.15,grip=1.3,thick=1.2)),nit=dict(sword=.66,dual=1,hunch=8,hat='wrap',blade=dict(json='dk/bl_cleaver.json',len=1,wide=1.25,grip=1.3,thick=1.5)),
 kubi=dict(sword=1.35,hunch=-3,neck=1.75,skull=1.16,hat='none',blade=dict(json='dk/bl_axe.json',len=1,wide=1.15,grip=1.5,thick=2)),     # 処刑人(Meshyで作った大男)。得物は大斧
 # 剣の審問官(Meshyで作った体と面)。裾は脚に合わせて動かす
 sin=dict(sword=1.2,blade=dict(json='dk/bl_hoso.json',len=1.12,wide=.62,grip=.72,thick=1.1,bevel=.5,two=1),hat='none',mask=['dk/mask_tate.json',.52,.05,.115],hem=[['Bone_014','Bone_013','Bone_012'],['Bone_017','Bone_016','Bone_015'],['Bone_020','Bone_019','Bone_018'],['Bone_023','Bone_022','Bone_021']]),
 syo=dict(sword=1.25,blade=dict(json='dk/bl_tuchi.json',len=1.0,wide=1,grip=1,thick=1),hat='none',mask=['dk/mask_kaku.json',.40,.05,.10],hem=[['Bone_014','Bone_013','Bone_012'],['Bone_017','Bone_016','Bone_015'],['Bone_020','Bone_019','Bone_018'],['Bone_023','Bone_022','Bone_021']]),     # 書記: 四角い面、大槌
 tor=dict(sword=1.55,hunch=8,blade=dict(json='dk/bl_kagi.json',len=1.05,wide=1.1,grip=1,thick=1.2),hat='none',mask=['dk/mask_wara.json',.40,.05,.13],hem=[['Bone_014','Bone_013','Bone_012'],['Bone_017','Bone_016','Bone_015'],['Bone_020','Bone_019','Bone_018'],['Bone_023','Bone_022','Bone_021']]),     # 捕り手: 笑う丸い面、長柄の鉤
 cho=dict(bare=1,hat='none',mask=['dk/mask_cho.json',.52,.14,.0,20]),     # 審問長: 素手。頭は肋骨の檻に入った白い顔(glb_slim.py で元の頭を外して付ける)
 dan=dict(sword=1.3,hat='none',blade=dict(json='dk/bl_dan.json',len=1.02,wide=1.15,grip=1.1,thick=1.3)),     # 3週目の精鋭: 断頭台を背負い、断頭台の刃を振る大男(体も得物もMeshy。得物は weapon_json.py)
 kisi=dict(sword=1.6,bones=dict(pauldron_l=1.5,pauldron_r=1.5,hand_l=1.18,hand_r=1.18),cloth=['crown']))
TH=(104,3,26);EDGE=(9,7,20);RT=14
def smooth(a,m,idm):     # 同じ部品の中だけで、面の向きをならす
    s=a*0;t=a*0
    for dy in(-1,0,1):
        for dx in(-1,0,1):
            b=np.roll(a,(dy,dx),(0,1));k=(np.roll(idm,(dy,dx),(0,1))==idm)&np.roll(m,(dy,dx),(0,1));f=k*(2 if dx==dy==0 else 1);s+=b*f;t+=f
    return s/np.maximum(t,1)
def paint(D,k):
    """面の向き・元の色・部品・奥行き → 主人公と同じ、段のある塗り+輪郭線"""
    g=lambda t:np.array(Image.open(f'{D}/{k}_{t}.png').convert('RGBA')).astype(float).reshape(N,SS,N,SS,4)
    n,c,p,d=map(g,'ncid');w=(p[...,3]>127)*1.;cv=w.sum((1,3));m=cv>=SS*SS*.5;q=np.maximum(cv,1);av=lambda a:(a*w[...,None]).sum((1,3))/q[...,None]
    V=av(n)[...,:3]/127.5-1;idm=np.where(w>0,p[...,0],0).max((1,3));V=np.dstack([smooth(V[...,j],m,idm) for j in range(3)]);V/=np.linalg.norm(V,axis=-1,keepdims=True)+1e-6;col=av(c)[...,:3];dep=av(d)[...,0]
    def blur(a,r):
        def b1(x,ax):y=np.cumsum(np.concatenate([np.zeros_like(np.take(x,[0],ax)),x],ax),ax);L=x.shape[ax];i=np.arange(L);hi=np.minimum(i+r+1,L);lo=np.maximum(i-r,0);return np.take(y,hi,ax)-np.take(y,lo,ax)
        k_=b1(b1(m*1.,0),1);return b1(b1(a*m,0),1)/np.maximum(k_,1)
    l=col@[.3,.59,.11];det=np.clip((l-blur(l,3))/40,-1,1)
    L=np.array([-.52,.62,.58]);L/=np.linalg.norm(L);H=L+[0,0,1];H/=np.linalg.norm(H)
    dif=V@L;sp=np.clip(V@H,0,1)**14;rim=np.clip(V@np.array([.85,.25,-.25]),0,1)
    sword=idm>240;v=.06+.50*np.clip(dif,-.1,1)+.42*sp**1.6+.10*det;v=np.where(sword,v+.16+(.30*np.clip((l-blur(l,2))/22,-1,1) if BODY[KIND].get('blade') else 0),v);v=np.where((idm>195)&(idm<215),.12+.62*np.clip(dif*.5+.5,0,1)+.05*sp,v)
    y=(np.arange(N)[:,None]/N);v-=.10*np.clip((y-.52)/.3,0,1)     # 足元ほど暗くして、床になじませる
    if KIND in INQ:v=np.where(sword,.30+.34*np.clip(dif,-.2,1)+.18*sp,np.where((idm>236)&(idm<240),v+.13,v))     # 細い剣は模様を拾うと点々になるので、面の向きだけで塗る
    if KIND=='mou':ll=blur(l,1);v=v+np.where(sword,0,np.where(ll>TH[0],.17,.03))+np.where((ll>140)&~sword,.1,0)     # 骨の肌と包帯は明るく
    if KIND=='ochi':v=v*1.12+np.where(sword,.04,np.where((idm>126)&(idm<162),.20,np.where((idm>54)&(idm<90),.16,np.where(idm<54,.05+.17*np.clip((l-60)/120,0,1),.02))))     # 髪と肌と明るい板金を浮かせる
    lv=np.clip(np.floor(v*6.2),0,5).astype(int)
    for _ in range(3):     # 1ドットだけの点々を消す
        P=np.pad(lv,1,'edge');nb=np.stack([P[:-2,1:-1],P[2:,1:-1],P[1:-1,:-2],P[1:-1,2:]]);al=(nb!=lv).all(0);lv=np.where(al,np.sort(nb,0)[1],lv)
    sat=blur(col[...,0]-col[...,2],2);wear=(idm>195)&(idm<215);gold=(idm>218)&(idm<235);rust=((blur(sat,2)>RT)&~sword&~wear)|gold;rust|=sword&(blur(sat,1)>16)&bool(BODY[KIND].get('blade'));dark=(blur(l,2)<30)&~wear&~gold
    o=np.where(rust[...,None],RUST[lv],np.where((dark&~sword)[...,None],CLOTH[lv],IRON[lv]));o=np.where(wear[...,None],DRESS[lv],o)
    if KIND=='mou':     # 亡者: 元の色から 鉄・革・布・骨の肌 を見分ける(包帯は肌より一段明るく)
        cr,cg,cb=(blur(col[...,j],1) for j in range(3));ll=blur(l,1);sk=(ll>TH[0])&~sword;gr=(cg-(cr+cb)/2>TH[1])&~sk&~sword;br=(cr-cb>TH[2])&~gr&~sk&~sword
        o=np.where(sk[...,None],DRESS[lv],np.where(gr[...,None],CLOTH[lv],np.where(br[...,None],RUST[lv],IRON[lv])))
    if KIND=='kari':     # 狩人: 外套は暗い紺、革は茶、首の布だけ明るく。顔は帽子の影に沈める
        cr,cg,cb=(blur(col[...,j],1) for j in range(3));ll=blur(l,1);wh=(ll>150)&(cr-cb<78)&~sword;skin=(cr-cb>45)&(ll>95)&~sword&~wh;br=(cr-cb>14)&~skin&~wh&~sword;dk=(ll<48)&~br&~sword&~wh
        o=np.where(wh[...,None],DRESS[lv],np.where(skin[...,None],CLOTH[np.minimum(lv,2)],np.where(br[...,None],RUST[lv],np.where((dk&~sword)[...,None],CLOTH[np.minimum(lv,2)],IRON[lv]))))
        o=np.where(sword[...,None],np.where(rust[...,None],RUST[lv],PAL['omo'][0][lv]),o)
    if KIND in('nou','tai','nit'):     # 町民: 病んだ緑がかった肌、革、明るいシャツ、暗い服。帽子と頭袋(205)は DRESS の色
        cr,cg,cb=(blur(col[...,j],1) for j in range(3));ll=blur(l,1);bd=~sword&~wear;sk=bd&(cg-cr>-1)&(cg-cb>14)&(ll>55);sh=bd&(ll>88)&~sk;br=bd&(cr-cg>11)&(cr-cb>20)&~sk&~sh
        o=np.where(bd[...,None],np.where(sk[...,None],CLOTH[lv],np.where(sh[...,None],DRESS[lv],np.where(br[...,None],RUST[lv],IRON[lv]))),o);o=np.where(sword[...,None],np.where(rust[...,None],RUST[lv],PAL['omo'][0][lv]),o);o=np.where((idm==216)[...,None],np.array(EDGE),o)     # 216=頭袋の目の穴
    if KIND=='kubi':     # 処刑人: 血の気のない肌、さびてくすんだ鉄(橙は赤攻撃と紛れるので使わない)、暗い腰布
        cr,cg,cb=(blur(col[...,j],3) for j in range(3));ll=blur(l,3);hu=(cr-cb)/(ll+1);sk=(ll>68)&(hu<.40)&~sword;ir=(hu>.36)&~sk&~sword;lv=np.where(sk,np.clip(np.floor(v*6.2+.9+.5*det),0,5),np.clip(np.floor(v*6.2+np.where(sword,1.,.35)),0,5)).astype(int)
        o=np.where(sword[...,None],np.where(rust[...,None],RUST[lv],PAL['omo'][0][lv]),np.where(sk[...,None],DRESS[lv],np.where(ir[...,None],np.where((lv>2)[...,None],IRON[lv],RUST[lv]),CLOTH[lv])))
    if KIND=='ochi':     # 堕ちた聖騎士: 黒ずんだ板金、くすんだ金、紺の布、灰の髪、血の気のない肌
        cr,cg,cb=(blur(col[...,j],1) for j in range(3));ll=blur(l,1);hair=(idm>126)&(idm<162);skin=(idm>54)&(idm<90);tig=(idm>90)&(idm<126);ar=idm<54;au=ar&(cr-cb>34);na=ar&~au&(cb-cr>3)
        o=np.where(hair[...,None],DRESS[lv],np.where(skin[...,None],np.array(R_('1a1420','3a2c36','6a5258','94797a','b9a09c','d8c6be'))[lv],np.where(tig[...,None],CLOTH[np.minimum(lv,2)],np.where(au[...,None],RUST[lv],np.where(na[...,None],CLOTH[lv],IRON[np.clip(lv+(ll>120)*(lv>1),0,5)])))))
        o=np.where(sword[...,None],np.where(rust[...,None],RUST[lv],PAL['omo'][0][lv]),o)
    if KIND in INQ:     # 審問官: 黒い法衣。元の白い布(肩布と縁)を種類ごとの色に。面の飾りは骨色
        cr,cg,cb=(blur(col[...,j],1) for j in range(3));ll=blur(l,1);mk=(idm>236)&(idm<240);wh=(ll>112)&~sword&~mk;br=(cr-cb>20)&(ll>34)&~wh&~sword&~mk
        o=np.where(sword[...,None],PAL['omo'][0][lv],np.where(mk[...,None],np.where((l>58)[...,None],R_('3a3630','5e584c','8a8270','b0a88e','d0c8ac','e8e2ca')[lv],IRON[lv]),np.where(wh[...,None],DRESS[lv],np.where(br[...,None],RUST[lv],CLOTH[lv]))))
    if KIND=='cho':     # 頭(肋骨の檻と白い顔)は、元の絵の色のまま。面の向きで明るさを6段に分けるだけ
        wl=(ll>92)&~mk&~wh;o=np.where(wl[...,None],DRESS[lv],o);sh=np.array([.38,.58,.78,.95,1.08,1.16])[np.clip(np.floor((.48+.55*dif)*6),0,5).astype(int)]
        o=np.where(mk[...,None],np.clip(col*sh[...,None]+np.array([6,4,14.])*(1-sh[...,None]),0,255),o)
    if KIND=='dan':     # 断頭台を背負う大男: もらった絵の色のまま。面の向きで明るさを6段に分けるだけ。刃の血は、赤い攻撃の合図と紛れないよう乾いた暗い色に
        b=np.clip(.46+.42*dif+.30*sp*(.4+.6*sword)+.16*det,0,.999);sh=np.array([.42,.66,.90,1.14,1.38,1.62])[np.floor(b*6).astype(int)];cl_=col*1.0;rd=np.clip((col[...,0]-col[...,1:].max(-1)-14)/40,0,1)[...,None];gy=l[...,None];cl_=cl_*(1-.55*rd)+(gy*np.array([.95,.62,.60]))*.55*rd
        br=np.clip((blur(col[...,0]-col[...,2],1)-8)/16,0,1)*(l<135)*~sword;st=np.maximum(np.clip(1-(blur(col[...,0]-col[...,2],1)-2)/10,0,1)*(l<150),sword)     # 木と革は暗い茶、鉄と刃は青みの灰に寄せて、刃と体が混ざらないように
        cl_=cl_*(1-.32*br[...,None]);cl_=cl_*(1-.5*st[...,None])+gy*np.array([.90,.99,1.16])*.5*st[...,None];cl_=np.where(sword[...,None],cl_*1.28+8,cl_);bd=(sword*np.clip((blur(col[...,0]-col[...,1:].max(-1),1)-20)/16,0,1))[...,None];cl_=cl_*(1-bd)+np.array([92,44,46.])*bd;cl_=np.where((l>150)[...,None]&~sword[...,None],cl_*.86,cl_)
        o=np.clip(cl_*sh[...,None]+np.array([12,10,24.])*np.clip(1.3-sh[...,None],0,1),0,236)
    o=np.where(((rim>.62)&(lv<4)&~sword)[...,None],np.array([112,92,190.]),o)     # 奥からの紫の照り返し
    P=np.pad(dep*m,1);I=np.pad(idm*m,1);jump=np.zeros((N,N),bool)
    for a,b in((0,1),(2,1),(1,0),(1,2)):q=P[a:a+N,b:b+N];jump|=(q-P[1:-1,1:-1]>8)&m
    M=np.pad(m,1);out=(M[:-2,1:-1]|M[2:,1:-1]|M[1:-1,:-2]|M[1:-1,2:])&~m
    o=np.where((jump&~sword)[...,None],o*.42+np.array(EDGE)*.58,o);R=np.zeros((N,N,4),np.uint8);R[m]=np.c_[o[m],np.full(m.sum(),255)];R[out]=(*EDGE,255);return Image.fromarray(R)
if __name__=='__main__' and sys.argv[1]=='list':json.dump({'opt':{'w':N*SS,'h':N*SS,'span':SPAN,'cy':1.2,'pass':1,**BODY[KIND],**({'skin':sys.argv[3]} if KIND in('mou','kari') else {}),'follow':[F[k][0][0] for k in WALK]},'list':[[f'{k}{i}',*x] for k,v in F.items() for i,x in enumerate(v)]},open(sys.argv[2],'w'))
elif __name__=='__main__':
    D,O=sys.argv[2:4];I=json.load(open(D+'/info.json'));A={};P=[];n=sum(map(len,F.values()));W=Image.new('RGBA',(N*COLS,N*-(-n//COLS)));q=0
    for k,v in F.items():
        A[k]=[]
        for i,_ in enumerate(v):W.paste(paint(D,f'{k}{i}'),(q%COLS*N,q//COLS*N));A[k].append(q);z=I[f'{k}{i}'];P.append([*z['eye'],*z['a'],*z['b']]);q+=1
    a=np.array(W);m=a[...,3]>127;im=Image.fromarray(a[...,:3]);pal=im.quantize(47,method=2,dither=0);r=np.array(pal);r[~m]=47;o=Image.fromarray(r,'P');pp=pal.getpalette()[:47*3];o.putpalette(pp+[0]*(768-len(pp)));o.save(O+'.png',transparency=47,optimize=True)
    mv={}
    for k in WALK:     # 着いている足が動かないように、体の方を何歩ぶん進めるか
        f=[I[f'{k}{i}']['ft'] for i in range(len(F[k]))];R=[]
        for i in range(len(f)):
            a,b=f[i-1],f[i];j=2 if a[3]+b[3]<a[6]+b[6] else 5;R.append([round(((a[j]-a[0])-(b[j]-b[0]))*1.5,3),round(((a[j+2]-a[1])-(b[j+2]-b[1]))*1.5,3),j//5])
        mv[k]=R;print(k,[round(sum(r[c] for r in R),2) for c in(0,1)],R)
    json.dump(dict(m=mv,a=A,p=P,n=N,cols=COLS,rows=-(-n//COLS)),open(O+'.json','w'));print(n,W.size)
