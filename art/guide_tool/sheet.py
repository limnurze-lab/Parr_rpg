"""使い方: python3 sheet.py 作業フォルダ 出力フォルダ → 背景付き下絵、影絵、注釈付き一覧を作る"""
import sys,json
from PIL import Image,ImageDraw,ImageFont
D,O=sys.argv[1:];M=json.load(open(D+'/meta.json'));F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',s)
N=[k for k in sorted(M) if k!='foot'];W,H=1024,1536
NOTE={'01_idle':['右足に体重。腰は右上がり、肩は右下がり','剣先は床すれすれ。重さで腕が伸びる','背中から腰のS字を髪で隠さない'],
'02_parry':['右足で踏ん張り、背中を反らせて受ける','腰は右、胸は左。逆にひねる','剣は輪の位置(右上)を横切る'],
'03_charge':['限界まで低く。胸だけ左へ巻き込む','剣は手前へ突き出し、剣先を大きく描く','次の右上への解放が予感できる形'],
'04_strike':['左足から剣先まで一本の斜め線','胸を右へ開き切り、左腕は後ろへ流す','髪と布は一拍遅れて左に残る'],
'05_finisher':['空中で弓なり。腰が右の頂点','頭上の剣は、振り下ろす直前','脚はそろえず、片膝を深く曲げる']}
sh=Image.new('RGB',(5*512+0,768+300),'#26262e');cols=[]
def curve(d,P,c,w):
    P=[(2*P[0][0]-P[1][0],2*P[0][1]-P[1][1])]+P+[(2*P[-1][0]-P[-2][0],2*P[-1][1]-P[-2][1])];o=[]
    for i in range(1,len(P)-2):
        for k in range(21):
            t=k/20;a,b,e,f=P[i-1:i+3];o.append(tuple(.5*(2*b[j]+(e[j]-a[j])*t+(2*a[j]-5*b[j]+4*e[j]-f[j])*t*t+(3*b[j]-a[j]-3*e[j]+f[j])*t**3) for j in(0,1)))
    d.line(o,fill=c,width=w,joint='curve')
SUP={'01_idle':'footR','02_parry':'footR','03_charge':'footL','04_strike':'footL','05_finisher':'footL'}
for i,n in enumerate(N):
    g=Image.open(f'{D}/{n}.png');bg=Image.new('RGB',(W,H),'#8c8c96');bg.paste(g,(0,0),g);bg.save(f'{O}/{n}.png',optimize=True)
    s=Image.open(f'{D}/{n}_sil.png');b=Image.new('RGB',(W,H),'#ffffff');b.paste(s,(0,0),s);b.convert('P',palette=Image.ADAPTIVE,colors=16).save(f'{O}/{n}_silhouette.png',optimize=True)
    a=bg.copy();d=ImageDraw.Draw(a);J={k:tuple(v) for k,v in M[n]['J'].items()}
    kn=[J[SUP[n]],tuple((J[SUP[n]][k]+J['hip'][k])/2 for k in(0,1)),J['hip'],J['waist'],J['chest'],J['neck'],J['head']]
    curve(d,[kn[0]]+kn[2:],'#ffe14d',9)
    def ax(p,q,c):
        v=[(q[k]-p[k])*.45 for k in(0,1)];d.line([(p[0]-v[0],p[1]-v[1]),(q[0]+v[0],q[1]+v[1])],fill=c,width=8)
    ax(J['shL'],J['shR'],'#4dd8ff');ax(J['hjL'],J['hjR'],'#7dff8a')
    d.line([(370,1330),(430,1330)],fill='#ff3b3b',width=7);d.line([(400,1300),(400,1360)],fill='#ff3b3b',width=7)
    d.line([(194,0),(194,H)],fill='#ffffff',width=2);d.line([(974,0),(974,H)],fill='#ffffff',width=2)
    sh.paste(a.resize((512,768),Image.LANCZOS),(i*512,0));q=ImageDraw.Draw(sh)
    q.text((i*512+18,784),f"{i+1} {M[n]['label']}",font=F(34),fill='#ffffff')
    for k,t in enumerate(NOTE[n]):q.text((i*512+18,838+k*36),'・'+t,font=F(22),fill='#e6e6f0')
q=ImageDraw.Draw(sh)
for x,c,t in((18,'#ffe14d','体の流れ'),(200,'#4dd8ff','肩の傾き'),(382,'#7dff8a','腰の傾き'),(564,'#ff3b3b','基準点(400,1330)'),(840,'#ffffff','白い縦線の間がゲーム画面で見える幅')):
    q.rectangle((x,1002,x+26,1010),fill=c);q.text((x+36,990),t,font=F(24),fill='#e6e6f0')
sh.save(f'{O}/sheet.png',optimize=True)
json.dump({n:{k:[round(x) for x in v] for k,v in M[n]['J'].items()} for n in N},open(f'{O}/landmarks.json','w'),indent=1)
