"""使い方: python3 demo_build.py 作業フォルダ 出力.html → 本編のindex.htmlを写し、主人公だけ差し替えた試作を作る(本編は変えない)"""
import sys,os,re,base64,json
D,O=sys.argv[1:];H=os.path.dirname(os.path.abspath(__file__));h=open(H+'/../../index.html',encoding='utf-8').read()
b=lambda t:'data:image/png;base64,'+base64.b64encode(open(f'{D}/atlas_{t}.png','rb').read()).decode()
def cine():   # 決め技の専用カット(環境変数 CINE にフォルダ)
    c=os.environ.get('CINE')
    if not c:return 'const CINE=null;\n'
    j=json.load(open(c+'/cine.json'));j['src']='data:image/png;base64,'+base64.b64encode(open(c+'/atlas_x.png','rb').read()).decode()
    if 'ink' in j:j['isrc']='data:image/png;base64,'+base64.b64encode(open(c+'/atlas_i.png','rb').read()).decode();j['v']=os.environ.get('KV','C')
    return 'const CINE='+json.dumps(j)+';\n'
a="reset();hitT=Infinity;$('msg').textContent='';requestAnimationFrame(frame);";assert h.count(a)==1
h=h.replace(a,f"const ATLAS={{f:'{b('f')}',c:'{b('c')}'}},ANIM={open(D+'/anim.json').read()},DUR2={open(D+'/dur.json').read() if os.path.exists(D+'/dur.json') else '{}'};\n"+cine()+open(H+'/demo_hero.js',encoding='utf-8').read()+a)
h=h.replace('<title>パリィ手応えデモ</title>','<title>主人公モーション試作</title>').replace('<b>タップで開始</b>','<b>タップで開始</b><small>試作版: 主人公だけ作り込み。敵と背景は仮</small>')
h=re.sub(r'<meta name="claude:search"[^>]*>','<meta name="claude:search" content="背面視点のパリィアクションの試作。3Dから作ったドット絵の女剣士を操作し、パリィ、溜め、反撃、決め技、回避の動きを確かめられる。ドットの細かさを切り替えられる。スマホ縦画面向けのゲーム。">',h)
if os.environ.get('HERO')=='model_cross':h=h.replace('ドット絵の女剣士','黒革と深紅の衣装のドット絵の女剣士')
open(O,'w',encoding='utf-8').write(h)
