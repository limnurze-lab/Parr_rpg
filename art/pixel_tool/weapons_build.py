"""使い方: python3 weapons_build.py 素材フォルダ 出力.html [分けて置くフォルダ] → 大剣・刀・大鎌を切り替えて遊べる試作を作る(本編は変えない)
素材フォルダ: {taiken,katana,kama,ken}.png(コマのアトラス) と .json([コマ番号, 時間])、cut_*.png(目元)"""
import sys,os,re,base64,json,io,hashlib
from PIL import Image
D,O,*SP=sys.argv[1:];H=os.path.dirname(os.path.abspath(__file__));h=open(H+'/../../index.html',encoding='utf-8').read()
def one(a,b,s):
    assert s.count(a)==1,(s.count(a),a[:60]);return s.replace(a,b)
FS={}
def part(n,x,u):     # 大きい物は別のファイルにし、ページは名前だけを持つ(フォルダの指定が無ければ、今まで通りページへ埋め込む)。中身が変わると名前も変わる
    if not SP:return u
    a,e=n.rsplit('.',1);k=f'{a}.{hashlib.sha1(x).hexdigest()[:8]}.{e}';FS[k]=x;return k
def b(f,sp=False):     # 見た目を変えずに軽くする(劣化なしのWebP)
    q=io.BytesIO();im=Image.open(f'{D}/{f}.png').convert('RGBA');im.save(q,'WEBP',lossless=True,exact=True,method=4);q=q.getvalue();assert Image.open(io.BytesIO(q)).convert('RGBA').tobytes()==im.tobytes();u='data:image/webp;base64,'+base64.b64encode(q).decode();return part(f+'.webp',q,u) if sp else u
W=['taiken','katana','kama','ken','juu','tate'];hero={}
for w in W:
    a,d,*p=json.load(open(f'{D}/{w}.json'));hero[w]=dict(a=a,d=d,src=b(w,True),**({'p':p[0]} if p else {}))
i=h.index('let t=0,hitT,');j=h.rindex('</script>')
js=f'const VFX={json.dumps(dict(m=json.load(open(D+"/vfx.json")),src=b("vfx")))};\n'+f'const SED={open(D+"/se.json").read()};\n'+f'const BGM={json.dumps({k:dict(v,d=part(k+".mp3",base64.b64decode(v["d"]),"data:audio/mpeg;base64,"+v["d"])) for k,v in json.load(open(D+"/bgm.json")).items()})};\n'+f'const HERO={json.dumps(hero)},CUTS={json.dumps({w:b("cut_"+w) for w in W})};\n'+f'const BGI={json.dumps([b("bg"),b("bg_hall")])};\n'+f'const ORDER={json.dumps({k:dict(json.load(open(f"{D}/foe_{k}.json")),src=b("foe_"+k)) for k in ("omo","ren","gen","kisi","mou","kari","ochi","nou","tai","nit")})};\n'+open(H+'/weapons.js',encoding='utf-8').read().replace('//FOE',open(H+'/foe.js',encoding='utf-8').read().replace('//CLIPFOE',open(H+'/clipfoe.js',encoding='utf-8').read())).replace('//WEEK',open(H+'/week.js',encoding='utf-8').read()).replace('//JUU',open(H+'/juu.js',encoding='utf-8').read()).replace('//TATE',open(H+'/tate.js',encoding='utf-8').read()).replace('//LOTUS3',open(H+'/lotus3.js',encoding='utf-8').read()).replace('//TRAIL3',open(H+'/trail3.js',encoding='utf-8').read()).replace('//BGM',open(H+'/bgm.js',encoding='utf-8').read()).replace('//SE\n',open(H+'/se.js',encoding='utf-8').read())
h=h[:i]+js+"\n$('ld').remove();"+h[j:]
s=h.index('<body>');e=h.index('<script src=')
body='''<body>
<div id="ld">読み込み中…</div><script>onerror=(m,u,l)=>{const e=document.getElementById('ld');if(e)e.textContent='始められませんでした。この画面を送ってください: '+m+' '+l}</script>
<div class="ui" id="top"><small>敵の体力</small><div class="bar"><i id="eh" style="background:#9f7bff"></i></div><small>敵の体勢</small><div class="bar"><i id="br"></i></div><small style="color:#7dffb0">自分の体力</small><div class="bar"><i id="hp" style="background:#7dffb0"></i></div></div>
<canvas id="fx"></canvas><div id="fl"></div><div id="aim"></div><div id="ring"></div><div id="msg"></div><div id="cue">長押し!</div>
<div id="cut"><img id="cuti" alt=""><span id="cutn"></span></div>
<div class="ui" id="bot"><div id="own"></div><div id="stock"></div><small id="tip"></small><div class="bar"><i id="win" style="width:0;background:#fff;margin:auto"></i></div></div>
<div id="kc"></div><button id="quit">やめる</button><button id="jv">火花 1</button><button id="tv">軌跡 新しい</button><button id="bv">場所 広間</button><button id="mv">曲 自動</button><div id="panel" class="p"></div>
'''
h=h[:s]+body+h[e:]
h,n=re.subn(r'<script src="[^"]*three\.min\.js"[^>]*></script>',lambda _:'<script>'+open(D+'/three.min.js',encoding='utf-8').read()+'</script>',h);assert n==1     # 外から読まない
css='''#top{background:linear-gradient(#0b0a1acc,#0b0a1a99 70%,#0b0a1a00);padding-bottom:22px}#top small{text-shadow:1px 1px 0 #0b0a1a,0 0 5px #0b0a1a;opacity:1}
#fx{position:fixed;left:0;top:0;pointer-events:none;image-rendering:pixelated}
#ring,#aim{position:fixed}#aim{border:3px solid #ffd23f;border-radius:50%;box-sizing:border-box;pointer-events:none;display:none}
#tip{text-shadow:1px 1px 0 #171a33,0 0 6px #171a33}
#cut{top:44%;padding:0;height:132px;background:linear-gradient(90deg,#0b0714,#1b1030 30%,#0b0714);border-block:3px solid var(--w,#fff);display:flex;align-items:center;justify-content:center;gap:18px;font-size:36px;overflow:hidden}
#cut img{height:126px;width:48vw;max-width:252px;object-fit:cover;image-rendering:pixelated}#cut.on{animation:cut .8s ease-out}
#own{display:flex;gap:8px;align-items:center;justify-content:center;margin-bottom:8px;--c:#ffd23f}#own.katana{--c:#ff9fc4}#own.kama{--c:#b79bff}#own.ken{--c:#8fd0ff}#own.ken i{width:22px;height:11px}
#kc{position:fixed;right:12px;top:36%;text-align:right;pointer-events:none;display:none;text-shadow:2px 2px 0 #171a33}#kc b{display:block;font:italic 900 54px/1 system-ui,sans-serif;color:#ffe296}#kc.up b{animation:kcu .7s ease-out}@keyframes kcu{0%{transform:scale(1.9);color:#fff;text-shadow:0 0 18px #8fd0ff}100%{transform:scale(1)}}#kc b{transform-origin:100% 50%}
#kc i{display:block;font:italic 800 18px system-ui,sans-serif;color:#fff;transform-origin:100% 50%;font-variant-numeric:tabular-nums}
#own b{font-size:14px;margin-right:4px;text-shadow:1px 1px 0 #171a33,0 0 6px #171a33}#own i{width:34px;height:12px;background:#171a33;border:2px solid #ffffff59;box-sizing:border-box;transform:skewX(-24deg)}
#own.katana i{width:20px;height:20px;border-radius:50% 0;transform:rotate(45deg)}#own.kama i{width:15px;height:15px;transform:rotate(45deg)}#own.juu{gap:6px;height:32px}#own.juu i{width:12px;height:30px;transform:none;border:1px solid #171a33;border-radius:6px 6px 1px 1px;background:linear-gradient(#d98a5a 0 34%,#5a3414 34% 39%,#ffd36a 39% 84%,#8a5a1a 84% 89%,#ffd36a 89%)!important;opacity:.18;filter:grayscale(1)}#own.juu i.on{opacity:1;filter:none}#own.juu i.p{background:linear-gradient(#eaffff 0 34%,#1c5a78 34% 39%,#7fe0ff 39% 84%,#1c5a78 84% 89%,#7fe0ff 89%)!important;box-shadow:0 0 8px #7fe0ff}#own.juu i.l{transform:translateY(-6px);box-shadow:0 0 8px #ffd36a}#own.juu i.s{width:18px;border-radius:3px 3px 1px 1px;background:linear-gradient(#b9643c 0 66%,#ffd36a 66%)!important}
#own .on{background:var(--c);border-color:#fff}
#own.full b{color:var(--c);font-size:16px}#own.full .on{animation:own .5s steps(2) infinite}@keyframes own{50%{background:#fff}}
#stock{font-size:13px;font-weight:700;margin-bottom:4px;min-height:1.4em;text-shadow:1px 1px 0 #171a33}
.num{position:fixed;transform:translate(-50%,0);font:italic 900 24px system-ui,sans-serif;pointer-events:none;text-shadow:2px 2px 0 #171a33;animation:num .9s ease-out forwards;z-index:2}.num.big{font-size:42px}
@keyframes num{0%{opacity:0;margin-top:10px;scale:1.5}12%{opacity:1;scale:1}70%{opacity:1}100%{opacity:0;margin-top:-46px}}
#quit{position:fixed;right:12px;top:calc(env(safe-area-inset-top,0px) + 132px);z-index:4;padding:10px 14px;background:#171a33cc;color:#fff;border:1px solid #8f7bff;font:13px system-ui,sans-serif}
#tv{top:calc(env(safe-area-inset-top,0px) + 236px)!important}#mv{top:calc(env(safe-area-inset-top,0px) + 340px)!important}#bv{top:calc(env(safe-area-inset-top,0px) + 288px)!important}#jv,#tv,#bv,#mv{position:fixed;right:12px;top:calc(env(safe-area-inset-top,0px) + 184px);z-index:4;padding:10px 14px;min-height:44px;background:#171a33cc;color:#ffd23f;border:1px solid #ffd23f;font:13px system-ui,sans-serif}#panel .cr{font-size:12px;color:#9da2d6}
#panel{position:fixed;inset:0;z-index:5;background:#12142be0;display:none;flex-direction:column;gap:10px;padding:calc(env(safe-area-inset-top,0px) + 20px) 20px calc(env(safe-area-inset-bottom,0px) + 20px);overflow-y:auto;touch-action:pan-y;box-sizing:border-box}
#panel::before,#panel::after{content:"";margin:auto}
#panel>*{flex-shrink:0}#panel h1{font-size:24px;margin:0 0 4px}#panel p{margin:0 0 6px;color:#c9cbe8}
#panel button{font:inherit;color:#fff;background:#2b3060;border:2px solid #4a4f8f;padding:14px 16px;min-height:48px}
#panel .card{text-align:left;display:block;width:100%;line-height:1.55;border-left:6px solid var(--c)}#panel .card.on{border-color:var(--c);background:#3a3f7a}
#panel .card b{font-size:19px;display:block}#panel .card i{font-size:13px;font-weight:400;margin-left:10px;color:var(--c)}#panel .card span{font-size:14px;color:#dcdef2}
#panel .row{display:flex;gap:10px;margin-top:6px}#panel .row button{flex:1}#panel .go{background:#ff4d8d;border-color:#ff4d8d;color:#1a0712;font-weight:800}
#panel .chk{padding:10px 2px;display:flex;gap:10px;align-items:center}#panel .chk input{width:22px;height:22px;accent-color:#ff4d8d}
#panel dl{display:grid;grid-template-columns:1fr auto;gap:8px 16px;margin:8px 0;font-variant-numeric:tabular-nums}#panel dt{color:#c9cbe8}#panel dd{margin:0;font-weight:700}
#ld{position:fixed;inset:0;z-index:9;display:grid;place-items:center;padding:30px;background:#12142b;color:#fff;font:700 17px system-ui,sans-serif;text-align:center}
#lw{position:fixed;inset:0;z-index:8;display:none;place-items:center;padding:30px;background:#12142bd9;color:#fff;font:700 17px system-ui,sans-serif;text-align:center}
#panel .seg button{padding:14px 4px;font-size:15px;white-space:nowrap}#panel .seg button.on{border-color:#ffd23f;background:#3a3f7a}#panel button:disabled:not(.nd){opacity:.45}
#panel .mh{display:flex;justify-content:space-between;align-items:baseline}#panel .mh span{color:#7dffb0;font-weight:700;font-variant-numeric:tabular-nums}
#panel .map{position:relative;height:clamp(400px,58vh,540px);margin:0 0 4px}#panel .map svg{position:absolute;inset:0;width:100%;height:100%}#panel .map line{stroke:#5a60a8;stroke-width:2;vector-effect:non-scaling-stroke;stroke-dasharray:3 6}
#panel .map .can{stroke:#ffd23f;stroke-dasharray:none;stroke-width:3}#panel .map .did{stroke:#fff;stroke-dasharray:none;stroke-width:3}
#panel .map em{position:absolute;left:0;transform:translateY(-50%);font:13px system-ui,sans-serif;color:#9da2d6}#panel .map em.now{color:#ffd23f;font-weight:700}
#panel .nd{position:absolute;width:48px;min-height:48px;height:48px;padding:0;margin:-24px 0 0 -24px;background:none;border:0;display:grid;place-items:center;opacity:1}#panel .nd span{width:36px;height:36px;display:grid;place-items:center;background:#1d2048;border:2px solid color-mix(in srgb,var(--c) 60%,#1d2048);color:color-mix(in srgb,var(--c) 75%,#1d2048);font-weight:800;font-size:17px;box-sizing:border-box}
#panel .nd.big span{width:52px;height:46px;font-size:22px}#panel .nd.can span{border-color:var(--c);color:var(--c);box-shadow:0 0 0 3px #12142b,0 0 0 5px #ffd23f}#panel .nd.sel span{background:var(--c);color:#12142b}#panel .nd.did span{background:#fff;border-color:#fff;color:#12142b}
#panel .info{min-height:3.2em;margin:0;color:#fff;line-height:1.6}#panel .have{font-size:13px;margin:0}#panel.map{background:#12142b}
@media (max-height:700px){#panel .card{padding:9px 14px}#panel{gap:7px}}
</style>'''
h=one('</style>',css,h)
h=one('<title>パリィ手応えデモ</title>','<title>武器の手触り試作</title>',h)
h=re.sub(r'<meta name="claude:search"[^>]*>','<meta name="claude:search" content="背面視点のパリィアクションの試作。大剣・刀・大鎌・拳・銃を選び、武器ごとに違う反撃の操作と、始めの権能、異界の神の権能の噛み合いを8体の敵で確かめる。スマホ縦画面向けのゲーム。">',h)
if SP:
    os.makedirs(SP[0],exist_ok=True);[os.remove(f'{SP[0]}/{f}') for f in os.listdir(SP[0]) if f.endswith(('.webp','.mp3','.html'))]
    for k,x in FS.items():open(f'{SP[0]}/{k}','wb').write(x)
    O=SP[0]+'/index.html'
open(O,'w',encoding='utf-8').write(h);print(len(h.encode()),{k:len(x) for k,x in FS.items()})
