"""動きが付いた素材をそのまま使う敵(ochi 堕ちた聖騎士 / 騎士団 omo重装 ren連撃 gen幻惑 kisi精鋭)。姿勢は1つも作らず、素材の時刻を選ぶだけ。 CG=購入素材の場所 騎士団は UAL2= と KN=Knight.glb も
python3 enemy_clip.py list 注文.json 敵.glb 姿勢.json ochi → glb_shot.js → python3 enemy_clip.py pack 絵 出力名 ochi
出力の sq: 動き→[[素材の秒, コマ, 前へ進んだ量], ...]  当たる瞬間の秒は week.js の MV に書く"""
import sys,os,json,glob
from enemy_knight import *
A=lambda s:[float(x) for x in s.split()]
SQ=dict(
 idle=('Idle',A('0 .5 1 1.5 2 2.5')),
 a1=('Attack_1',A('0 .1 .18 .26 .36 .46 .52 .58 .62 .66 .70 .74 .78 .84 .94 1.04 1.14 1.3 1.5 1.68 1.78 1.86 1.94 2.02 2.1 2.18 2.26 2.34 2.42 2.5')),
 a2=('Attack_2',A('.08 .2 .28 .34 .39 .43 .46 .49 .52 .56 .61 .67 .78 .94 1.06 1.14 1.2 1.3 1.4 1.5 1.6 1.7 1.8 1.9 2 2.1')),
 a3=('Attack_3',A('.1 .18 .26 .33 .38 .42 .46 .5 .54 .59 .65 .74 .82 .88 .93 .97 1.01 1.05 1.1 1.15 1.2 1.25 1.32 1.5 2.1 2.25 2.45 2.6 2.7 2.8 2.9 3 3.1 3.2 3.3 3.42')),
 low=('Sp_Idle',A('0 .5 1 1.5 2 2.5')),
 s1=('Sp_Skill_1',A('.08 .16 .26 .42 .54 .6 .65 .69 .73 .78 .85 .92 .98 1.1 1.25 1.4 1.48 1.6 1.72 1.8 1.85 1.89 1.93 1.98 2.3 2.6 2.75 2.9 3.02 3.16 3.35 3.6 3.9')),
 s2=('Sp_Skill_2',A('.08 .16 .26 .42 .52 .58 .62 .66 .7 .76 .83 .89 .93 .97 1.01 1.07 1.14 1.2 1.26 1.3 1.34 1.4 1.5 1.58 1.64 1.69 1.74 1.8 1.88 2.05 2.2 2.3 2.36 2.41 2.45 2.49 2.54 2.62 2.9 3.3 3.6 3.9 4.2 4.5')),
 hit=('Hit_L',A('.06 .14 .24 .36 .55 .8 1.05 1.3')),
 kneel=('Die',A('.1 .35 .6 .85 1 1.1')),death=('Die',A('1.2 1.3 1.4 1.5 1.6 1.7 1.85 2.1')),
 fwd=('Walk',[i*1.1333/8 for i in range(8)]),
 fwd2=('Sp_Walk_F',[i*1.1333/8 for i in range(8)]),back2=('SP_Walk_B',[i*1.1333/8 for i in range(8)]),side2=('SP_Walk_BL',[i*1.1333/8 for i in range(8)]))
# 騎士団: [コマの時刻, 'U:動き|秒'(記号は knight_motion.py)]。bl()=別の動きへ移る間のつなぎ。時刻は clipfoe.js の CF と合わせる
def cl(n,t,o=0):return [[round(x+o,3),f'{n}|{x:g}'] for x in (A(t) if isinstance(t,str) else t)]
def bl(a,b,t):t=A(t);m=len(t)+1;return [[x,f'{a}>{b}>{(lambda u:u*u*(3-2*u))((i+1)/m):.3f}'] for i,x in enumerate(t)]
TOWN=KIND in('nou','tai','nit','kubi','dan',*INQ)
if TOWN or KIND in('omo','ren','gen','kisi'):
    G,U_,NN='G:','U:Sword_','N:';C,D_,HV=U_+'Regular_Combo',U_+'Dash',U_+'Heavy_Combo';lp=lambda n,d,m=8,o=0:cl(n,[round(o+i*d/m,4) for i in range(m)])
    com=dict(hit=cl(G+'Hit_L','.06 .14 .24 .36 .55 .8 1.05 1.3'),kneel=cl(G+'Die','.1 .35 .6 .85 1 1.1'),death=cl(G+'Die','1.2 1.3 1.4 1.5 1.6 1.7 1.85 2.1'))
    wk=dict(fwd=lp(NN+'km_walk_forward_sword',1.2,8,1.0333),side=lp(NN+'km_walk_left',1.0667,8,1.6))
    if TOWN:     # 町民3種: 倒れ方と横歩きは騎士の素材、技はKayKit・UAL2・騎士の素材の、当たる瞬間に得物の先が正面を向く物
        F_=NN+'km_death_forward';V='K:';zw='U:Zombie_Walk_Fwd_Loop'
        hh={'nou':('hit_to_body_02','.15 .3 .42 .5 .7 .95 1.2 1.5'),'tai':('hit_to_stomach','.15 .3 .42 .5 .7 .95 1.2 1.45'),'nit':('hit_to_head','.2 .35 .5 .6 .8 1.05 1.3 1.6'),'kubi':('hit_to_body_02','.15 .3 .42 .5 .7 .95 1.2 1.5'),'dan':('hit_to_head','.2 .35 .5 .6 .8 1.05 1.3 1.6'),**dict.fromkeys(INQ,('hit_to_head','.2 .35 .5 .6 .8 1.05 1.3 1.6'))}[KIND]
        SQ=dict(hit=cl(NN+hh[0],hh[1]),kneel=cl(F_,'.5 .8 1 1.15 1.3 1.45'),death=cl(F_,'1.7 1.9 2.1 2.2 2.3 2.45 2.7 3.5',-.5),side=wk['side'])
        ba=lambda n,t,I,ts:bl(f'{n}|{t}',I,ts)+[[round(A(ts)[-1]+(A(ts)[1]-A(ts)[0]),3),I]]
        if KIND=='nou':
            I0=V+'2H_Melee_Idle|0';s,c=V+'2H_Melee_Attack_Stab',NN+'chop'
            SQ.update(idle=cl(V+'2H_Melee_Idle','0 .2 .4 .55 .75 .9'),st=bl(I0,s+'|0.1','-.2 -.1 0')+cl(s,'.1 .17 .24 .3 .34 .37 .39 .41 .43 .46 .5 .58 .7 .82 .95 1.05 1.2 1.35')+ba(s,1.35,I0,'1.43 1.51 1.59'),
                ch=bl(I0,c+'|1.4','1.1 1.2 1.3')+cl(c,'1.4 1.5 1.6 1.7 1.8 1.87 1.92 1.96 1.99 2.02 2.045 2.07 2.1 2.14 2.2 2.35 2.5')+ba(c,2.5,I0,'2.62 2.74 2.86 2.98'),fwd=lp('U:Walk_Carry_Loop',2))
        if KIND=='tai':
            I0='U:Idle_Lantern_Loop|0';k,h=V+'2H_Melee_Attack_Chop','U:OverhandThrow'
            SQ.update(idle=cl('U:Idle_Lantern_Loop','0 .42 .84 1.25 1.67 2.08'),k=bl(I0,k+'|0.3','0 .1 .2')+cl(k,'.3 .4 .5 .6 .65 .7 .74 .77 .8 .82 .84 .87 .92 1.05 1.2 1.35')+ba(k,1.35,I0,'1.43 1.51 1.59'),
                ov=bl(I0,h+'|0.08','-.1 -.04 .02')+cl(h,'.08 .14 .19 .23 .26 .285 .31 .33 .345 .36 .372 .385 .4 .42 .45 .5 .62 .8 .95 1.1 1.2')+ba(h,1.2,I0,'1.28 1.36 1.44'),fwd=lp(zw,1.3333))
        if KIND=='nit':
            I0='U:Zombie_Idle_Loop|0';d,e=V+'Dualwield_Melee_Attack_Chop',V+'Dualwield_Melee_Attack_Slice'
            SQ.update(idle=cl('U:Zombie_Idle_Loop','0 .22 .44 .67 .89 1.11'),du=bl(I0,d+'|0.15','-.15 -.05 .05')+cl(d,'.15 .25 .35 .4 .44 .46 .48 .5 .53 .58 .63 .7 .76 .8 .83 .86 .88 .9 .94 1 1.1 1.2')+ba(d,1.2,I0,'1.28 1.36 1.44'),
                sl=bl(I0,e+'|0.15','-.15 -.05 .05')+cl(e,'.15 .25 .33 .4 .48 .52 .55 .58 .6 .62 .64 .67 .7 .74 .78 .84 .95 1.1')+ba(e,1.1,I0,'1.18 1.26 1.34'),fwd=lp(zw,1.3333))
        if KIND=='kubi':     # 処刑人: 片手で高く振りかぶって叩き込む / 両手の薙ぎ / 赤は肩に担いで溜め、体ごと一回転
            a_,b_,c_=NN+'km_attack_slash',V+'2H_Melee_Attack_Slice',V+'2H_Melee_Attack_Spin';I0=a_+'|0'
            SQ.update(idle=cl(a_,'0 .08 .16 .24 .16 .08'),sl=cl(a_,'0 .1 .2 .3 .36 .42 .48 .55 .62 .68 .74 .8 .86 .92 .96 .99 1.02 1.045 1.07 1.09 1.11 1.15 1.25 1.35 1.45 1.55 1.7 1.95 2.2 2.45')+ba(a_,2.45,I0,'2.53 2.61'),
                tw=bl(a_+'|1.35',b_+'|0.2','-.1 0 .1')+cl(b_,'.2 .28 .33 .36 .38 .4 .42 .44 .47 .52 .58 .68 .8 .95 1.08')+ba(b_,1.08,I0,'1.18 1.26 1.34'),
                sp=bl(I0,c_+'|0.3','0 .1 .2')+cl(c_,'.3 .4 .5 .6 .64 .67 .7 .73 .76 .8 .84 .88 .93 .98 1.03 1.08 1.13 1.17 1.2 1.23 1.25 1.28 1.32 1.38 1.46 1.55 1.7 1.85 2 2.15')+ba(c_,2.15,I0,'2.25 2.33 2.41'),fwd=wk['fwd'])
        if KIND=='sin':     # 剣の審問官: 腰を落として振り抜く4つ。赤は身を沈めて溜め、体をひねりながら飛び込んで突き立てる。腕だけで振る動き(KayKitの片手など)は攻撃に見えなかったので使わない
            m_,R_g,H_,D_g,s_=NN+'km_attack_combo',U_+'Regular_Combo',U_+'Heavy_Combo',U_+'Dash',G+'Sp_Skill_3';I0=m_+'|0'
            re=lambda a:[[0,a]]+bl(a,I0,'.1 .2 .3 .4 .5')+[[.6,I0]]
            SQ.update(idle=cl(m_,'0 .05 .1 .15 .1 .05'),
                q=bl(I0,H_+'|0.1','-.1 0')+cl(H_,'.1 .17 .23 .3 .36 .41 .44 .47 .49 .505 .52 .54 .58 .65 .72')+bl(H_+'|0.72',R_g+'|0.1','.8 .88 .96')+cl(R_g,'.1 .14 .18 .21 .23 .25 .27 .29 .33 .38 .44 .5 .57 .63 .67 .7 .72 .735 .75 .77 .8 .86',.94)+bl(R_g+'|0.86',D_g+'|0.2','1.88 1.96')+cl(D_g,'.2 .24 .27 .29 .305 .32 .335 .35 .37 .41 .5 .8 1.15 1.45',1.84)+bl(D_g+'|1.45',I0,'3.37 3.45 3.53')+[[3.61,I0]],
                qa=re(H_+'|0.65'),qb=re(R_g+'|0.33'),qc=re(R_g+'|0.86'),qd=re(D_g+'|0.5'),     # 飛び込みを避けられた後(va)は、素材の中で伏せて止まっている間だけ飛ばして立ち上がる
                va=[[0,s_+'|1.41'],[.06,s_+'|1.5']]+bl(s_+'|1.5',s_+'|2.5','.13 .2')+cl(s_,'2.5 2.62 2.72 2.82 2.95 3.1',-2.23)+bl(s_+'|3.1',I0,'.95 1.02')+[[1.1,I0]],
                v=bl(I0,s_+'|0.1','-.16 -.08 0')+cl(s_,'.1 .2 .3 .4 .5 .56 .61 .65 .68 .7 .73 .77 .81 .85 .9 .95 1 1.05 1.1 1.15 1.2 1.24 1.28 1.31 1.34 1.37 1.41 1.5 1.8 2.3 2.5 2.62 2.72 2.82 2.95 3.1')+bl(s_+'|3.1',I0,'3.18 3.26 3.34')+[[3.42,I0]],fwd=lp(NN+'km_walk_forward_sword',1.2,8,1.0333))
        # 書記と捕り手: Meshyで体に付けた動き。当たる瞬間に得物が真正面を通る時刻は測って決めた(ずれ5度以内)
        if KIND=='syo':     # 大槌を 薙ぐ→頭上から叩き込む→すくい上げる。赤は沈んで溜め、跳び上がって地面へ叩きつける
            T_,J_='M:Triple_Combo_Attack','M:Basic_Jump';I0=T_+'|0'
            re=lambda a:[[0,a]]+bl(a,I0,'.12 .24 .36 .48 .6')+[[.72,I0]]
            SQ.update(idle=cl(T_,'0 .04 .08 .12 .08 .04'),
                w=cl(T_,'0 .12 .24 .34 .44 .52 .6 .65 .69 .72 .75 .78 .81 .86 .95 1.05 1.15 1.25 1.35 1.42 1.47 1.5 1.525 1.54 1.56 1.59 1.62 1.66 1.74 1.85 1.95 2.05 2.12 2.17 2.21 2.23 2.245 2.265 2.3 2.34 2.42 2.6 2.9 3.2 3.5 3.8 4.05')+[[4.3,I0]],
                wa=re(T_+'|0.86'),wb=re(T_+'|1.66'),wc=re(T_+'|2.34'),
                ja=[[0,J_+'|2.5']]+bl(J_+'|2.5',J_+'|3.3','.08 .16')+cl(J_,'3.3 3.45 3.6 3.75 4',-3.06)+bl(J_+'|4',I0,'1 1.06')+[[1.12,I0]],     # 叩きつけを避けられた後: 伏せた所から素材どおりに立ち上がる
                j=bl(I0,J_+'|1.5','1.1 1.2 1.3 1.4')+cl(J_,'1.5 1.6 1.68 1.74 1.8 1.86 1.92 1.98 2.05 2.12 2.2 2.27 2.33 2.37 2.41 2.44 2.455 2.47 2.5 2.7 3 3.3 3.45 3.6 3.75 4')+bl(J_+'|4',I0,'4.1 4.2 4.3')+[[4.4,I0]],fwd=lp(NN+'km_walk_forward_sword',1.2,8,1.0333))
        if KIND=='tor':     # 長柄の鉤: 背を向けて一回転して薙ぐ→跳んで振り下ろす。赤は低く構えてから、回りながら跳び込む。フェイントは背を向けた所で止まる
            X_,D2='M:Axe_Spin_Attack','M:Double_Blade_Spin';I0=X_+'|0';hi='1.16 1.24 1.32 1.4 1.46 1.5 1.53 1.56 1.585 1.61 1.635 1.66 1.7 1.76 1.85 2'
            SQ.update(idle=cl(X_,'0 .04 .08 .12 .08 .04'),
                s=cl(X_,'0 .1 .2 .3 .4 .5 .58 .66 .74 .8 .85 .9 .94 .97 .99 1.01 1.04 1.08 1.13 1.2')+bl(X_+'|1.2',D2+'|1','1.28 1.36')+cl(D2,'1 1.08 '+hi,.44)+bl(D2+'|2',I0,'2.56 2.68 2.8 2.92 3.04')+[[3.16,I0]],
                sa=[[0,X_+'|1.2']]+bl(X_+'|1.2',I0,'.12 .24 .36 .48 .6')+[[.72,I0]],
                d=bl(I0,D2+'|0.1','-.1 0')+cl(D2,'.1 .2 .28 .35 .42 .5 .57 .64 .71 .78 .85 .92 1 1.08 '+hi)+bl(D2+'|2',I0,'2.12 2.24 2.36 2.48 2.6')+[[2.72,I0]],fwd=lp(NN+'km_walk_forward_sword',1.2,8,1.0333))
        if KIND=='cho':     # 審問長: 素手。z=左の払い→右腕の振り回し m=引っかき→鉤爪→大振り b=両手の叩きつけ(赤) hj=跳びかかり(赤) zt=引いて溜めてから体ごと突く(赤) pp=右の大振りから左へ ra=本気になる瞬間(Skill_01。攻撃ではない)。zs,zb,bz,hj,pp,zt は技から技へ姿勢を飛ばさず移るためのつなぎ
            z_,a_,k_,s_,h_,p_,v_='X:zp','X:za','M:Skill_01','U:Zombie_Scratch','U:Melee_Hook',NN+'pitch_baseball',NN+'volleyball';I0=z_+'|3.8';SQ.pop('side')
            q_,t_=NN+'pitch_baseball_mirror',NN+'km_attack_thrust';PT='1.56 1.62 1.68 1.73 1.77 1.8 1.83 1.85 1.87 1.89 1.92 1.97 2.05 2.2';TT='.4 .55 .7 .85 .95 1.02 1.07 1.1 1.13 1.17 1.22 1.32 1.45 1.6 1.8'     # 剣の振りのうち、ほかの敵が使っておらず体ごと踏み込む物は突きだけ。左の大振りは素材に付いている左腕版
            n_,e_,g_,x_='M:Weapon_Combo','M:Weapon_Combo_2','M:Reaping_Swing','M:Right_Hand_Sword_Slash';re=lambda a:[[0,a]]+bl(a,I0,'.12 .24 .36 .48 .6')+[[.72,I0]]     # 体に付けてもらった剣の連撃。c=4連 e=3連 g=3連(最後は一回転) x=1振り。全部 白
            SC='.1 .2 .28 .35 .42 .48 .52 .545 .57 .59 .61 .64 .68 .74';HK='.04 .1 .15 .19 .22 .245 .27 .295 .33 .38 .45';VB='1.6 1.68 1.74 1.8 1.86 1.92 1.98 2.03 2.07 2.11 2.14 2.17 2.2 2.24 2.28 2.4';AT=' '.join('.7 .75 .8 .86 .94 1.02 1.1 1.18 1.24 1.29 1.33 1.37 1.4 1.43 1.47 1.5 1.53 1.57'.split())
            SQ.update(idle=cl(z_,'3 3.17 3.33 3.5 3.67 3.8'),
                z=bl(I0,z_+'|0.15','-.05 .03 .09')+cl(z_,'.15 .25 .35 .45 .55 .68 .8 .87 .9 .93 .96 1.01 1.04 1.08 1.12 1.15 1.18 1.21 1.24 1.27 1.3 1.33 1.36 1.42 1.5 1.6 1.75 1.95 2.1 2.3 2.5')+bl(z_+'|2.5',I0,'2.62 2.72')+[[2.82,I0]],
                b=bl(I0,a_+'|0.15','-.05 .03 .09')+cl(a_,'.15 .3 .45 .55 .63 '+AT+' 1.63 1.75 1.9 2.05 2.15 2.25 2.35 2.45 2.55 2.65')+bl(a_+'|2.65',I0,'2.75 2.85')+[[2.95,I0]],
                m=bl(I0,s_+'|0.1','-.1 -.03 .03')+cl(s_,SC)+bl(s_+'|0.74',h_+'|0.04','.82 .9 .98')+cl(h_,HK,1.02)+bl(h_+'|0.45',p_+'|1.56','1.55 1.63 1.71')+cl(p_,'1.56 1.62 1.68 1.73 1.77 1.8 1.83 1.85 1.87 1.89 1.92 1.97 2.05 2.2',.23)+bl(p_+'|2.2',I0,'2.55 2.67 2.79 2.91')+[[3.03,I0]],
                ms=cl(s_,'.74 .85 1 1.15 1.3 1.45 1.6',-.74)+bl(s_+'|1.6',I0,'.96 1.06')+[[1.15,I0]],mh=[[0,h_+'|0.45']]+bl(h_+'|0.45',I0,'.12 .24 .36 .48 .6')+[[.72,I0]],
                h=bl(I0,h_+'|0.04','-.35 -.27 -.19 -.11 -.03')+cl(h_,HK),
                zs=[[0,z_+'|1.42']]+bl(z_+'|1.42',s_+'|0.28','.07 .14 .21')+cl(s_,SC[6:]),
                zb=[[0,z_+'|1.42']]+bl(z_+'|1.42',a_+'|0.7','.08 .16 .24 .32 .4')+cl(a_,AT,-.22),
                bz=[[0,a_+'|1.57']]+bl(a_+'|1.57',z_+'|0.55','.09 .18 .27 .36 .45')+cl(z_,'.55 .68 .8 .87 .9 .93 .96 1.01'),
                hj=[[0,h_+'|0.45']]+bl(h_+'|0.45',v_+'|1.6','.08 .16 .24 .32')+cl(v_,VB,-1.2),
                jr=[[0,v_+'|2.28'],[.1,v_+'|2.4']]+bl(v_+'|2.4',I0,'.25 .37 .49 .61 .73')+[[.85,I0]],
                pp=[[0,p_+'|1.97']]+bl(p_+'|1.97',q_+'|1.56','.1 .2 .3 .4')+cl(q_,PT,-1.06)+bl(q_+'|2.2',I0,'1.26 1.38 1.5 1.62')+[[1.74,I0]],
                zt=[[0,z_+'|1.42']]+bl(z_+'|1.42',t_+'|0.4','.08 .16 .24 .32')+cl(t_,TT)+bl(t_+'|1.8',I0,'1.9 2 2.1')+[[2.2,I0]],
                c=bl(I0,n_+'|0.25','-.05 .03 .11 .19')+cl(n_,'.25 .35 .43 .5 .55 .59 .62 .645 .67 .7 .74 .8 .9 1 1.07 1.13 1.18 1.215 1.245 1.27 1.3 1.34 1.4 1.5 1.62 1.74 1.86 1.97 2.05 2.11 2.155 2.19 2.23 2.27 2.32 2.4 2.5 2.6 2.68 2.74 2.79 2.83 2.87 2.91 2.96 3.05 3.2 3.4')+bl(n_+'|3.4',I0,'3.52 3.64 3.76')+[[3.88,I0]],cr=re(n_+'|1.4'),
                e=bl(I0,e_+'|0.6','.28 .36 .44 .52')+cl(e_,'.6 .72 .84 .93 1 1.05 1.09 1.13 1.17 1.22 1.3 1.42 1.55 1.65 1.75 1.83 1.89 1.94 1.97 2 2.03 2.08 2.15 2.27 2.42 2.56 2.7 2.8 2.88 2.94 2.99 3.03 3.07 3.13 3.25 3.4 3.6 3.8 4')+bl(e_+'|4',I0,'4.12 4.24 4.36')+[[4.48,I0]],er=re(e_+'|2.15'),
                g=bl(I0,g_+'|2.1','1.7 1.8 1.9 2')+cl(g_,'2.1 2.2 2.3 2.38 2.44 2.49 2.53 2.57 2.61 2.66 2.74 2.84 2.94 3.03 3.1 3.15 3.19 3.23 3.27 3.32 3.4 3.5 3.6 3.7 3.8 3.88 3.95 4.01 4.06 4.1 4.14 4.2 4.3 4.45 4.6 4.8 5')+bl(g_+'|5',I0,'5.12 5.24 5.36')+[[5.48,I0]],gr=re(g_+'|3.4'),
                x=bl(I0,x_+'|0.1','-.25 -.16 -.07 .02')+cl(x_,'.1 .2 .28 .35 .41 .46 .5 .53 .56 .6 .68 .8 .95 1.1 1.25 1.4')+bl(x_+'|1.4',I0,'1.5 1.6 1.7')+[[1.8,I0]],
                ra=bl(I0,k_+'|0','.08 .16 .24')+cl(k_,'0 .035 .065 .1 .14 .2 .27 .32 .345 .365 .385 .4 .415 .43 .45 .5 .6 .8 1.04',.32)+bl(k_+'|1.04',I0,'1.85 1.97 2.09 2.21')+[[2.33,I0]],
                fwd=[[round(i*.1,2),f'M:Slow_Orc_Walk|{i*2.75/12:.4f}'] for i in range(12)],
                hit2=cl(NN+'hit_to_body_02','.15 .3 .42 .5 .7 .95 1.2 1.5'),hit3=cl(NN+'hit_to_stomach','.15 .3 .42 .5 .7 .95 1.2 1.45'))     # よろけ方は3通り
        if KIND=='dan':     # 断頭台を背負う大男(3週目の精鋭): q=薙ぎ下ろし→返し→叩き込みの3連 c=叩き込みだけ j=深く沈んでから跳ね起き、刃を頭上に掲げて止め、落とす(赤) t=断頭台ごと体当たり(赤)。j2,t2 は前の技の終わりから移るつなぎ
            m_,X_,T_=NN+'km_attack_combo','M:Axe_Stance',NN+'km_shoulder_charge';I0=m_+'|0';re=lambda a:[[0,a]]+bl(a,I0,'.14 .28 .42 .56 .7')+[[.84,I0]]
            C3='2.1 2.16 2.22 2.3 2.4 2.48 2.53 2.57 2.6 2.63 2.66 2.7 2.74 2.79 2.85 3 3.2 3.4 3.6 3.8 3.95';JX='2.3 2.42 2.52 2.6 2.68 2.76 2.84 2.92 3 3.1 3.2 3.3 3.42 3.55 3.7';TX='.3 .4 .5 .6 .68 .76 .84 .9 .95 1 1.05 1.1 1.15'
            J=lambda a:bl(a,X_+'|2.3','.1 .2 .3 .4')+cl(X_,JX,-1.8)+bl(X_+'|3.7',m_+'|2.3','1.98 2.06 2.14')+cl(m_,C3[C3.index('2.3'):],-.08)+bl(m_+'|3.95',I0,'3.99 4.11')+[[4.23,I0]]
            SQ.update(idle=cl(m_,'0 .05 .1 .15 .1 .05'),
                q=cl(m_,'0 .1 .2 .3 .4 .5 .6 .7 .78 .86 .92 .96 1 1.04 1.08 1.12 1.15 1.18 1.21 1.24 1.27 1.3 1.33 1.36 1.4 1.44 1.47 1.5 1.525 1.55 1.58 1.61 1.65 1.7 1.75 1.85 1.95 2.04 '+C3)+bl(m_+'|3.95',I0,'4.07 4.19')+[[4.31,I0]],
                qa=re(m_+'|1.4'),qb=re(m_+'|1.75'),
                c=[[1.5,I0]]+bl(I0,m_+'|2.1','1.6 1.7 1.8 1.9 2')+cl(m_,C3)+bl(m_+'|3.95',I0,'4.07 4.19')+[[4.31,I0]],
                j=[[0,I0]]+J(I0),j2=[[0,m_+'|2.85']]+J(m_+'|2.85'),
                t=[[0,I0]]+bl(I0,T_+'|0.3','.07 .15 .23')+cl(T_,TX),t2=[[0,m_+'|1.75']]+bl(m_+'|1.75',T_+'|0.3','.07 .15 .23')+cl(T_,TX),tr=re(T_+'|1.15'),
                fwd=lp(NN+'km_walk_forward_sword',1.2,8,1.0333),hit2=cl(NN+'hit_to_body_02','.15 .3 .42 .5 .7 .95 1.2 1.5'),hit3=cl(NN+'hit_to_stomach','.15 .3 .42 .5 .7 .95 1.2 1.45'))
    elif KIND=='omo':     # 堕ちた聖騎士(購入した大剣の動き)と同じに見えないよう、全部 騎士の素材に付いている動きだけで作る
        # 技は、当たる瞬間に剣先が正面を向く物だけを選ぶ(片手の km_attack_slash_sword は刃が体の外へ落ちて横振りに見えた)。剣先の向き: o1=-7度 o2=9度
        S_,K_,F_=NN+'km_attack_slash_sword',NN+'slash',NN+'km_death_forward';I0=S_+'|0'
        SQ=dict(hit=cl(NN+'hit_to_body_02','.15 .3 .42 .5 .7 .95 1.2 1.5'),kneel=cl(F_,'.5 .8 1 1.15 1.3 1.45'),death=cl(F_,'1.7 1.9 2.1 2.2 2.3 2.45 2.7 3.5',-.5),idle=cl(S_,'0 .1 .2 .28 .2 .1'),
            o1=bl(I0,K_+'|1.18','.84 .93 1.02 1.1')+cl(K_,'1.18 1.24 1.3 1.38 1.5 1.62 1.72 1.84 1.92 1.96 1.985 2.01 2.035 2.06 2.08 2.1 2.14 2.25 2.4'),o1r=[[0,K_+'|2.4']]+bl(K_+'|2.4',I0,'.12 .22 .32 .42 .52')+[[.62,I0]],
            o2=bl(K_+'|2.4',HV+'|2.05','1.72 1.81 1.9 1.98')+cl(HV,'2.05 2.2 2.3 2.37 2.43 2.47 2.51 2.54 2.57 2.6 2.62 2.635 2.66 2.75 2.9 3.1')+bl(HV+'|3.1',I0,'3.2 3.3 3.4 3.5')+[[3.6,I0]],**wk)
    else:
        I0={'ren':NN+'km_idle_combat|0','gen':U_+'Block|0.3','kisi':G+'Sp_Idle|0'}[KIND]
        c=bl(I0,C+'|0.2','-.06 .02 .1')+cl(C,'.2 .23 .27 .31 .36 .43 .5 .57 .63 .67 .7 .72 .735 .75 .77 .8 .86 .95 1.03 1.08 1.12 1.15 1.18 1.21 1.25 1.3 1.38 1.45 1.49 1.52 1.55 1.58 1.61 1.65 1.7 1.75 1.95 2.05 2.15 2.25')+bl(C+'|2.25',I0,'2.33 2.41 2.49')+[[2.57,I0]]
        fr=C+'|1.75' if KIND=='ren' else I0;d=bl(fr,D_+'|0.2','-.04 .04 .12')+cl(D_,'.2 .23 .26 .285 .305 .32 .335 .35 .37 .41 .5 .8 1.15 1.25 1.35 1.45')+bl(D_+'|1.45',I0,'1.53 1.61 1.69')+[[1.77,I0]]
        ar=cl(U_+'Regular_A_Rec','.05 .15 .25 .35 .45 .6')+bl(U_+'Regular_A_Rec|0.6',I0,'.68 .76 .84')+[[.92,I0]];br=cl(U_+'Regular_B_Rec','.05 .15 .25 .35 .45 .6')+bl(U_+'Regular_B_Rec|0.6',I0,'.68 .76 .84')+[[.92,I0]]
        if KIND=='ren':SQ=dict(com,idle=cl(NN+'km_idle_combat','0 .4 .8 1.2 1.6 2'),c=c,d=d,ar=ar,br=br,**wk)
        if KIND=='gen':SQ=dict(com,idle=cl(U_+'Block','.3 .4 .5 .6 .5 .4'),c=c,d=d,ar=ar,br=br,**wk)
        if KIND=='kisi':
            h=bl(I0,HV+'|0.1','-.2 -.1 0')+cl(HV,'.1 .17 .23 .3 .36 .4 .44 .47 .49 .505 .52 .54 .58 .65 .75 .82 .88 .95 1 1.05 1.09 1.12 1.145 1.165 1.19 1.22 1.27 1.35 1.5 1.65 1.72 1.76 1.785 1.81 1.83 1.86 1.9 1.95 2.05 2.2 2.3 2.37 2.47 2.54 2.57 2.6 2.635 2.66 2.75 2.9 3.1 3.3 3.45 3.6 3.75')+bl(HV+'|3.75',I0,'3.83 3.91 3.99')+[[4.07,I0]]
            re=lambda t:[[0,f'{HV}|{t}']]+bl(f'{HV}|{t}',I0,'.12 .22 .32 .42 .52')+[[.62,I0]]
            w=lambda n:[[x,G+n+f'|{x:g}'] for x in[round(i*1.1333/8,4) for i in range(8)]];SQ=dict(com,idle=cl(G+'Sp_Idle','0 .5 1 1.5 2 2.5'),h=h,h1r=re(.65),h2r=re(1.27),h3r=re(1.95),fwd=w('Sp_Walk_F'),back=w('SP_Walk_B'),side=w('SP_Walk_BL'))
else:SQ={k:(c,T) for k,(c,T) in SQ.items()}
WK=('fwd','fwd2','back2','side2','side','back')
if isinstance(next(iter(SQ.values())),tuple):SQ={k:[[t,f'{c}|{round(t,3):g}'] for t in T] for k,(c,T) in SQ.items()}
if sys.argv[1]=='list':
    kn=KIND!='ochi';B={};L=[]
    if kn:
        from knight_motion import Knight;m=Knight(sys.argv[3]);m.lf=KIND=='nit';m.full=TOWN;at=m.key
        if KIND=='kubi':     # 叩き込みは素材のままだと斧が体の横へ落ちるので、踏み込みに合わせて全身の向きだけをこちらへ回す(姿勢は変えない)
            at0=m.at;from scipy.spatial.transform import Rotation as Ro
            def turn(n,t):
                r=dict(at0(n,t))
                if 'km_attack_slash' in n:
                    Y=Ro.from_euler('y',float(np.interp(t,[.55,.99,1.35,2.2],[0,52,52,0])),degrees=True);r['R']={k:(Y*Ro.from_quat(q)).as_quat().round(5).tolist() for k,q in r['R'].items()}
                    for k in('hip','dr','fr','dl','fl'):
                        if k in r:r[k]=Y.apply(r[k]).round(4).tolist()
                    r['o']=[r['hip'][0],r['hip'][2]]
                return r
            m.at=turn
        if KIND=='syo':     # 跳ぶ高さだけを半分にする(そのままだと画面の上へ消える)。姿勢は変えない
            at0=m.at
            def low(n,t):r=dict(at0(n,t));h=r['hip'];r['hip']=[h[0],round(min(h[1],.9+(h[1]-.9)*.5),4),h[2]] if h[1]>.9 and 'Jump' in n else h;return r
            m.at=low
    else:
        from foe_motion import Mover;cg=os.environ['CG'];m=Mover(sys.argv[3],glob.glob(cg+'/**/CombatGirl_GreatSword.fbx',recursive=True)[0],cg+'/**/GS_{}.fbx')
        def at(q):c,t=q.split('|');x=m.at(c,float(t));x['o']=[x['hip'][0],x['hip'][2]];return x
    for k,T in SQ.items():
        for i,(t,q) in enumerate(T):
            if q in B:continue     # 同じ姿勢は1枚だけ描いて使い回す
            B[q]=at(q)
            L.append([f'{k}_{i}',*((q,0) if kn else (q.split('|')[0],round(t,3)))])
    if kn:B={q+'|0':x for q,x in B.items()}
    json.dump(B,open(sys.argv[4],'w'));json.dump({'opt':{'w':N*SS,'h':N*SS,'span':SPAN,'cy':1.2,'pass':1,**BODY[KIND],**({'kn':1,**({'skin':os.environ['SKIN']} if TOWN else {})} if kn else {'skin':sys.argv[3]}),'bake':sys.argv[4],'follow':[]},'list':L},open(sys.argv[2],'w'));print(len(L))
else:
    from multiprocessing import Pool
    D,O,Q=sys.argv[2:5];COL=16;I=json.load(open(D+'/info.json'));B=json.load(open(Q));RP={};[RP.setdefault(q,f'{k}_{i}') for k,T in SQ.items() for i,(t,q) in enumerate(T)];nm=list(RP.values())
    def g(x):return paint(D,x)
    with Pool(4) as P:im=P.map(g,nm,8)
    W=Image.new('RGBA',(N*COL,N*-(-len(nm)//COL)));[W.paste(x,(i%COL*N,i//COL*N)) for i,x in enumerate(im)];ix={n:i for i,n in enumerate(nm)}
    edge=[n for n,x in zip(nm,im) if (lambda a:a[0].any() or a[:,0].any() or a[:,-1].any() or a[-1].any())(np.array(x)[...,3]>0)];print('端で切れたコマ',edge)
    a=np.array(W);m=a[...,3]>127;pal=Image.fromarray(a[...,:3]).quantize(47,method=2,dither=0);r=np.array(pal);r[~m]=47;o=Image.fromarray(r,'P');pp=pal.getpalette()[:141];o.putpalette(pp+[0]*(768-len(pp)));o.save(O+'.png',transparency=47,optimize=True)
    TR={}
    if KIND in('cho','dan'):     # コマが多いので余白を詰めて並べる(展開した時の大きさが半分以下になる)。of=そのコマの左上が元のマスのどこか。見た目は変わらない
        R=np.array(o);bx=[]
        for i in range(len(nm)):y,x=np.where(R[i//COL*N:i//COL*N+N,i%COL*N:i%COL*N+N]!=47);bx.append((x.min(),y.min(),x.max()+1,y.max()+1))
        cw,ch=(max(b[k+2]-b[k] for b in bx)+4 for k in(0,1));cw+=cw%2;ch+=ch%2;C2=int(5120//cw);rw=-(-len(nm)//C2);Z=np.full((rw*ch,C2*cw),47,np.uint8);of=[]
        for i,b in enumerate(bx):
            ox,oy=min(max(0,b[0]-2),N-cw),min(max(0,b[1]-2),N-ch);of.append([int(ox),int(oy)]);Z[i//C2*ch:i//C2*ch+ch,i%C2*cw:i%C2*cw+cw]=R[i//COL*N:i//COL*N+N,i%COL*N:i%COL*N+N][oy:oy+ch,ox:ox+cw]
            assert (R[i//COL*N:i//COL*N+N,i%COL*N:i%COL*N+N]!=47).sum()==(Z[i//C2*ch:i//C2*ch+ch,i%C2*cw:i%C2*cw+cw]!=47).sum()
        o=Image.fromarray(Z,'P');o.putpalette(pp+[0]*(768-len(pp)));o.save(O+'.png',transparency=47,optimize=True);TR=dict(of=of,cw=int(cw),ch=int(ch),cols=C2,rows=rw);print('詰めた',o.size,cw,ch)
    sq={k:[[round(t,3),ix[RP[q]],round(B[q if q in B else q+'|0']['o'][1],3)] for i,(t,q) in enumerate(T)] for k,T in SQ.items()};mv={};fr={k:[q[1] for q in v] for k,v in sq.items()};fr.setdefault('back',fr['fwd'][::-1])
    for k in WK:     # 着いている足が動かないように、体の方を進める(foot lock)
        if k not in fr or fr[k][0] is None:continue
        f=[I[nm[i]]['ft'] for i in fr[k]];R=[]
        for i in range(len(f)):a,b=f[i-1],f[i];j=2 if a[3]+b[3]<a[6]+b[6] else 5;R.append([round(((a[j]-a[0])-(b[j]-b[0]))*1.5,3),round(((a[j+2]-a[1])-(b[j+2]-b[1]))*1.5,3),j//5])
        mv[k]=R;print(k,[round(sum(x[c] for x in R),2) for c in(0,1)])
    P=[[*I[n]['eye'],*I[n]['a'],*I[n]['b'],*I[n].get('a2',[]),*I[n].get('b2',[])] for n in nm];json.dump(dict(m=mv,a=fr,sq=sq,p=P,n=N,**{'cols':COL,'rows':-(-len(nm)//COL),**TR}),open(O+'.json','w'));print(len(nm),W.size)
