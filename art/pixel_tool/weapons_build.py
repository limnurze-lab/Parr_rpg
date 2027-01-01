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
js=f'const VFX={json.dumps(dict(m=json.load(open(D+"/vfx.json")),src=b("vfx")))};\n'+f'const SED={open(D+"/se.json").read()};\n'+f'const BGM={json.dumps({k:dict(v,d=part(k+".mp3",base64.b64decode(v["d"]),"data:audio/mpeg;base64,"+v["d"])) for k,v in json.load(open(D+"/bgm.json")).items()})};\n'+f'const HERO={json.dumps(hero)},CUTS={json.dumps({w:b("cut_"+w) for w in W})};\n'+f'const EMB={open(D+"/emblem.json").read()};\n'+f'const BGI={json.dumps([b("bg"),b("bg_hall")])};\n'+f'const ORDER={json.dumps({k:dict(json.load(open(f"{D}/foe_{k}.json")),src=b("foe_"+k)) for k in ("omo","ren","gen","kisi","mou","kari","ochi","nou","tai","nit")})};\n'+open(H+'/weapons.js',encoding='utf-8').read().replace('//FOE',open(H+'/foe.js',encoding='utf-8').read().replace('//CLIPFOE',open(H+'/clipfoe.js',encoding='utf-8').read())).replace('//WEEK',open(H+'/week.js',encoding='utf-8').read()).replace('//JUU',open(H+'/juu.js',encoding='utf-8').read()).replace('//TATE',open(H+'/tate.js',encoding='utf-8').read()).replace('//LOTUS3',open(H+'/lotus3.js',encoding='utf-8').read()).replace('//TRAIL3',open(H+'/trail3.js',encoding='utf-8').read()).replace('//BGM',open(H+'/bgm.js',encoding='utf-8').read()).replace('//SE\n',open(H+'/se.js',encoding='utf-8').read())
h=h[:i]+js+"\n$('ld').remove();"+h[j:]
s=h.index('<body>');e=h.index('<script src=')
body='''<body>
<div id="ld">読み込み中…</div><script>onerror=(m,u,l)=>{const e=document.getElementById('ld');if(e)e.textContent='始められませんでした。この画面を送ってください: '+m+' '+l}</script>
<div class="ui" id="top"><div id="en"></div><div class="ln"><u id="ehu"></u><i id="eh"></i></div><div class="ln po"><i id="br"></i></div></div>
<canvas id="fx"></canvas><div id="fl"></div><div id="aim"></div><div id="ring"></div><div id="msg"></div>
<div id="cut"><img id="cuti" alt=""><span id="cutn"></span></div>
<div id="ttl"></div>
<div class="ui" id="bot"><div id="own"></div><div id="stock"></div><div class="ln"><u id="hpu"></u><i id="hp"></i></div></div>
<div id="kc"></div><button id="cfg" aria-label="設定"></button><button class="cf" id="quit">やめる</button><button class="cf" id="jv">火花 1</button><button class="cf" id="tv">軌跡 新しい</button><button class="cf" id="bv">場所 広間</button><button class="cf" id="mv">曲 自動</button><div id="panel" class="p"></div>
'''
h=h[:s]+body+h[e:]
h,n=re.subn(r'<script src="[^"]*three\.min\.js"[^>]*></script>',lambda _:'<script>'+open(D+'/three.min.js',encoding='utf-8').read()+'</script>',h);assert n==1     # 外から読まない
css='''@font-face{font-family:Mincho;src:url(FONT) format("woff2");font-display:block}
:root{--bone:#e6dcc6;--dim:#a59c88;--gold:#cdb074;--ink:#07060c}
.ui,#kc,#msg{z-index:1}.ui,#msg,#ttl,#cut,#kc,.num,#cfg,.cf{font-family:Mincho,serif;color:var(--bone);font-weight:400;font-style:normal}
#top{left:0;right:0;padding:calc(env(safe-area-inset-top,0px) + 14px) 13% 30px;text-align:center;background:linear-gradient(#07060ce6,#07060c8c 55%,#07060c00)}
#en{font-size:17px;letter-spacing:.24em;margin:0 -.24em 9px 0;line-height:1.3;text-shadow:0 0 8px #000,0 1px 2px #000}#en i{font-style:normal;font-size:12px;color:var(--dim);letter-spacing:.1em;margin-left:.6em}
.ln{position:relative;height:3px;background:linear-gradient(90deg,#fff0,#e6dcc62e 8%,#e6dcc62e 92%,#fff0);margin:0 0 7px;transform:none}.ln i,.ln u{position:absolute;left:0;top:0;height:100%;width:100%;display:block}.ln u{transition:width .55s .3s ease-out}
.ln::before,.ln::after{content:"";position:absolute;top:50%;width:5px;height:5px;margin:-2.5px;background:var(--gold);transform:rotate(45deg)}.ln::before{left:0}.ln::after{right:0}
#eh{background:linear-gradient(#f0e7d2,#a99f88)}#ehu{background:#6f6552}
.ln.po{height:3px;margin:0 9%}.ln.po::before,.ln.po::after{display:none}#br{left:50%!important;transform:translateX(-50%);width:0;background:linear-gradient(90deg,#b08a45,#f2dba0 50%,#b08a45)}.ln.po.hot #br{box-shadow:0 0 8px #e8cf92}
#bot{left:0;right:0;padding:34px 20% calc(env(safe-area-inset-bottom,0px) + 22px);background:linear-gradient(#07060c00,#07060c99 60%,#07060ccc)}#bot .ln{margin:0}
#hp{background:linear-gradient(#b7c9ac,#6f8a69)}#hpu{background:#7d7462}.ln.low #hp{animation:low 1.4s ease-in-out infinite}@keyframes low{50%{opacity:.45}}
#stock{font-size:12px;letter-spacing:.16em;color:#c4baa4;margin:0 -20% 8px;text-shadow:0 1px 2px #000}#stock:empty{display:none}
#fx{position:fixed;left:0;top:0;pointer-events:none;image-rendering:pixelated}
#ring,#aim{position:fixed;border-width:2px;filter:drop-shadow(0 0 2px #000a)}#aim{border:1px solid #e8cf92;border-radius:50%;box-sizing:border-box;pointer-events:none;display:none}
#msg{top:27%;font-size:16px;letter-spacing:.2em;text-shadow:0 0 8px #000,0 1px 3px #000}
#ttl{position:fixed;left:0;right:0;top:38%;padding:20px 0;z-index:2;text-align:center;font-size:40px;line-height:1.25;letter-spacing:.34em;text-indent:.34em;pointer-events:none;opacity:0;background:linear-gradient(#07060c00,#07060cd9 28%,#07060cd9 72%,#07060c00);text-shadow:0 0 18px #0008}
#ttl.long{font-size:24px;letter-spacing:.2em;text-indent:.2em}#ttl.on{animation:ttl 1.5s ease-out both}#ttl.on.stay{animation:ttls 1.1s ease-out both}#ttl.gold{color:#e8cf92}#ttl.pale{color:#b9b2a3}
@keyframes ttl{0%{opacity:0;letter-spacing:.2em}25%,70%{opacity:1}100%{opacity:0;letter-spacing:.42em}}@keyframes ttls{0%{opacity:0;letter-spacing:.2em}100%{opacity:1}}
#cut{left:0;width:100%;top:42%;padding:0;height:150px;background:linear-gradient(90deg,#07060c,#15111c 40%,#07060c);display:flex;align-items:center;justify-content:center;gap:16px;font-size:34px;letter-spacing:.16em;color:#ecd59c;overflow:hidden;-webkit-mask:var(--brush) center/100% 100% no-repeat;mask:var(--brush) center/100% 100% no-repeat;text-shadow:0 0 14px #cdb07466}
#cut img{height:126px;width:44vw;max-width:252px;object-fit:cover;image-rendering:pixelated;-webkit-mask:linear-gradient(90deg,#000 84%,#0000);mask:linear-gradient(90deg,#000 84%,#0000)}#cut.on{animation:cut .8s ease-out}
@keyframes cut{0%{opacity:0;transform:translateX(-7%);clip-path:inset(0 100% 0 0)}22%{opacity:1;transform:none;clip-path:inset(0 0 0 0)}78%{opacity:1;clip-path:inset(0 0 0 0)}100%{opacity:0;transform:translateX(3%);clip-path:inset(0 0 0 0)}}
#own{display:flex;gap:9px;align-items:center;justify-content:center;margin:0 -20% 12px;min-height:16px;--c:#dcbf80}#own.katana{--c:#eab9ca}#own.kama{--c:#bfaee2}#own.ken{--c:#aecfe9}
#own b{font-size:13px;font-weight:400;letter-spacing:.16em;margin-right:4px;color:#c4baa4;text-shadow:0 1px 2px #000}#own i{width:9px;height:9px;background:#07060c8c;border:1px solid #e6dcc680;box-sizing:border-box;transform:rotate(45deg);transition:background .2s,box-shadow .2s}
#own.katana i{width:13px;height:13px;border-radius:50% 0}#own.ken i{width:20px;height:3px;transform:none}
#own .on{background:var(--c);border-color:var(--c);box-shadow:0 0 6px var(--c)}#own.full b{color:var(--c)}#own.full .on{animation:own 1.1s ease-in-out infinite}@keyframes own{50%{background:#fff;box-shadow:0 0 11px var(--c)}}
#own.juu{gap:6px;height:32px}#own.juu i{width:11px;height:28px;transform:none;transition:none;border:1px solid #07060c;border-radius:6px 6px 1px 1px;background:linear-gradient(#c08055 0 34%,#4a2c14 34% 39%,#dcb763 39% 84%,#7d5b20 84% 89%,#dcb763 89%)!important;opacity:.2;filter:grayscale(1);box-shadow:none}#own.juu i.on{opacity:1;filter:none}#own.juu i.p{background:linear-gradient(#eaffff 0 34%,#1c5a78 34% 39%,#93d3ea 39% 84%,#1c5a78 84% 89%,#93d3ea 89%)!important;box-shadow:0 0 8px #93d3ea}#own.juu i.l{transform:translateY(-6px);box-shadow:0 0 8px #e8cf92}#own.juu i.s{width:17px;border-radius:3px 3px 1px 1px;background:linear-gradient(#a5603d 0 66%,#dcb763 66%)!important}
#kc{position:fixed;right:16px;top:36%;text-align:right;pointer-events:none;display:none;text-shadow:0 0 10px #000,0 1px 3px #000}#kc b{display:block;font-weight:400;font-size:46px;line-height:1;color:#e3c98c;transform-origin:100% 50%}#kc.up b{animation:kcu .7s ease-out}@keyframes kcu{0%{transform:scale(1.6);color:#fff;text-shadow:0 0 18px #cfe6ff}100%{transform:scale(1)}}
#kc i{display:block;font-style:normal;font-size:16px;letter-spacing:.06em;transform-origin:100% 50%;font-variant-numeric:tabular-nums}
.num{position:fixed;transform:translate(-50%,0);font-size:21px;letter-spacing:.04em;pointer-events:none;text-shadow:0 0 6px #000,0 1px 2px #000;animation:num .9s ease-out forwards;z-index:2}.num.big{font-size:30px}.num.fin{font-size:58px;letter-spacing:.08em;animation-duration:1.3s;text-shadow:0 0 16px #000,0 0 26px #cdb07488}
@keyframes num{0%{opacity:0;margin-top:8px}14%{opacity:1;margin-top:0}65%{opacity:1}100%{opacity:0;margin-top:-34px}}
#cfg{position:fixed;right:4px;top:calc(env(safe-area-inset-top,0px) + 2px);z-index:4;width:48px;height:48px;padding:0;background:none;border:0}#cfg::before{content:"";position:absolute;left:16px;width:17px;top:17px;height:13px;background:linear-gradient(#e6dcc6c0 0 1px,#0000 1px 6px,#e6dcc6c0 6px 7px,#0000 7px 12px,#e6dcc6c0 12px)}
.cf{position:fixed;right:0;z-index:4;min-height:44px;padding:0 18px 0 44px;font-size:14px;letter-spacing:.1em;text-align:right;border:0;background:linear-gradient(90deg,#07060c00,#07060cd9 45%);display:none}body.cfg .cf{display:block}
#quit{top:calc(env(safe-area-inset-top,0px) + 56px)}#jv{top:calc(env(safe-area-inset-top,0px) + 106px)}#tv{top:calc(env(safe-area-inset-top,0px) + 156px)}#bv{top:calc(env(safe-area-inset-top,0px) + 206px)}#mv{top:calc(env(safe-area-inset-top,0px) + 256px)}body.cfg .cf.no{display:none}
#panel .cr{font-size:12px;color:#9da2d6}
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
#panel .mh{width:100%;max-width:420px;margin:0 auto}#panel .vit{display:flex;align-items:center;gap:12px;width:74%;margin:0 auto 4px;font-size:12px;letter-spacing:.08em;color:#c4baa4;white-space:nowrap}#panel .vit .ln{flex:1;margin:0}
#panel .map{position:relative;height:clamp(390px,51vh,500px);width:100%;max-width:420px;margin:0 auto}#panel .map svg{position:absolute;inset:0;width:100%;height:100%}#panel .map line{stroke:#e6dcc62b;stroke-width:1;vector-effect:non-scaling-stroke}
#panel .map .can{stroke:#ecd59c;stroke-width:1.5}#panel .map .did{stroke:#e6dcc6b0;stroke-width:1.5}
#panel .map em{position:absolute;left:2px;transform:translateY(-50%);font-style:normal;font-size:12px;letter-spacing:.06em;color:#8f8775}#panel .map em.now{color:#ecd59c;font-size:14px}
#panel .nd{position:absolute;width:52px;min-height:48px;height:52px;padding:0;margin:-26px 0 0 -26px;background:none;border:0;display:grid;place-items:center;opacity:1}#panel .nd span{width:42px;height:42px;display:grid;place-items:center;border-radius:50%;background:#0a080f;box-shadow:0 0 0 1px #e6dcc638}#panel .nd img{width:40px;height:40px;image-rendering:pixelated;transform:scale(.72);opacity:.42}
#panel .nd.can span{box-shadow:0 0 0 1px #ecd59c,0 0 14px #cdb07470;animation:nd 2.2s ease-in-out infinite}@keyframes nd{50%{box-shadow:0 0 0 1px #ecd59c,0 0 22px #ecd59cb0}}#panel .nd.can img{opacity:1}#panel .nd.did span{box-shadow:0 0 0 1px #e6dcc6b0}#panel .nd.did img{opacity:.75}
#panel .nd.sel{z-index:1}#panel .nd.sel::before,#panel .nd.big::before{content:"";position:absolute;inset:-14px;background:var(--halo) center/80px no-repeat}#panel .nd.big:not(.can)::before{opacity:.4}#panel .nd.sel span,#panel .nd.big span{position:relative;animation:none;background:none;box-shadow:none}#panel .nd.sel img{transform:scale(1);opacity:1;filter:drop-shadow(0 0 6px var(--c))}#panel .nd.big img{transform:none}
#panel .info{min-height:5.2em;margin:10px auto 0!important;max-width:340px;line-height:1.7!important}#panel .info b{display:block;font-weight:400;font-size:18px;letter-spacing:.18em;color:#ecd59c}#panel .have{font-size:13px;margin:0}
#panel .hv{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:4px 14px;min-height:40px;margin:2px auto 8px;font-size:13px;color:#c4baa4}#panel .hv span{display:inline-flex;align-items:center;gap:3px}#panel .hv img{width:40px;height:40px;margin:-5px;image-rendering:pixelated;transform:scale(.7)}
#panel .gear{display:flex;justify-content:center;align-items:flex-end;gap:22px;margin:0 auto 4px;font-size:11px;letter-spacing:.1em;color:#a59c88}#panel .gear>div{display:flex;gap:8px}#panel .sl{width:50px;text-align:center}#panel .sl i,#panel .bag i{display:grid;place-items:center;height:50px;margin-bottom:5px;background:#0a080f;box-shadow:inset 0 0 0 1px #e6dcc63d}#panel .sl img{width:40px;height:40px;image-rendering:pixelated;opacity:.2}
#panel .bag{display:block!important;text-align:center}#panel .bag div{display:grid;grid-template-columns:repeat(3,23px);gap:4px}#panel .bag i{height:23px;margin:0}#panel .bag div+span{display:block;margin-top:5px}
#panel.map .row{position:sticky;bottom:0;z-index:2;background:linear-gradient(#07060c00,#07060c 25%)}
@media (max-height:780px){#panel.map{padding-top:8px;padding-bottom:6px}#panel.map h1{font-size:18px;margin-bottom:4px}#panel.map h1::after{margin-top:5px}#panel .map{height:clamp(308px,47vh,390px)}#panel .nd span{width:36px;height:36px}#panel .nd.sel::before,#panel .nd.big::before{background-size:70px}#panel .nd.sel img{transform:scale(.85)}#panel .nd.big img{transform:scale(.85)}#panel .info{min-height:4.9em;margin-top:2px!important;font-size:13px!important;line-height:1.6!important}#panel .info b{font-size:16px}#panel .hv{min-height:32px;margin:0 auto 4px;gap:0 10px;font-size:12px}#panel .hv img{margin:-8px -5px;transform:scale(.6)}#panel .sl{width:38px}#panel .sl i{height:38px;margin-bottom:2px}#panel .sl img{width:32px;height:32px}#panel .bag div{grid-template-columns:repeat(6,23px)}#panel .bag i{height:23px}#panel .bag div+span{margin-top:2px}#panel.map .row{margin-top:0}#panel.map .row button{min-height:48px;padding:6px}}
#panel:is(.god,.perk,.taboo,.forge,.rest,.map,.note){font-family:Mincho,serif;color:var(--bone);gap:0;padding-left:12px;padding-right:12px;text-align:center;background:radial-gradient(ellipse at 50% 46%,#0d0b13e0,#07060cf7 75%)}
#panel:is(.god,.perk,.taboo,.forge,.rest,.map,.note) h1{font-weight:400;font-size:23px;letter-spacing:.22em;margin:0 -.22em 12px 0}#panel:is(.god,.perk,.taboo,.forge,.rest,.map,.note) h1::after{content:"";display:block;width:190px;height:1px;margin:14px auto 0;transform:translateX(-.11em);background:linear-gradient(90deg,#0000,var(--gold) 30%,var(--gold) 70%,#0000)}
#panel:is(.god,.perk,.taboo,.forge,.rest,.map,.note) p{color:#c4baa4;font-size:14px;letter-spacing:.1em;line-height:1.9;margin:0 0 6px}#panel.taboo p b{font-weight:400;color:#f2dba0}
#panel .fus{display:flex;flex-wrap:wrap;justify-content:center;gap:10px 8px;margin:14px auto 10px;width:100%;max-width:460px}
#panel .fu{--l:#e6dcc640;flex:0 0 calc(33.333% - 6px);max-width:146px;min-height:330px;display:flex;flex-direction:column;align-items:center;padding:20px 8px 18px;border:0;border-radius:0;color:var(--bone);text-align:center;line-height:1.75;position:relative;background:linear-gradient(#15121bd9,#0b0910f2 60%,#07060cf2);transition:transform .22s,filter .22s;animation:fu .5s ease-out both;touch-action:pan-y}
#panel .fu:nth-child(2){animation-delay:.08s}#panel .fu:nth-child(3){animation-delay:.16s}@keyframes fu{0%{opacity:0;transform:translateY(16px);pointer-events:none}99%{pointer-events:none}100%{opacity:1}}
#panel .fu::before,#panel .fu::after{content:"";position:absolute;inset:0;pointer-events:none}#panel .fu::before{background:linear-gradient(90deg,#0000,var(--l) 20% 80%,#0000) 0 0/100% 1px no-repeat,linear-gradient(90deg,#0000,var(--l) 20% 80%,#0000) 0 100%/100% 1px no-repeat,linear-gradient(#0000,var(--l) 12% 88%,#0000) 0 0/1px 100% no-repeat,linear-gradient(#0000,var(--l) 12% 88%,#0000) 100% 0/1px 100% no-repeat}
#panel .fu::after{inset:auto;left:50%;bottom:-3px;width:6px;height:6px;margin-left:-3px;transform:rotate(45deg);background:var(--l)}
#panel .fu .em{width:96px;height:96px;display:grid;place-items:center;background:var(--halo) center/96px no-repeat;margin-bottom:14px;flex:none}#panel .fu .em img{width:60px;height:60px;image-rendering:pixelated;filter:drop-shadow(0 0 7px color-mix(in srgb,var(--c) 55%,#0000))}
#panel .fu b{font-weight:400;font-size:19px;letter-spacing:.14em;margin-right:-.14em;line-height:1.35;min-height:1.35em}#panel .fu b.l{font-size:15px;letter-spacing:.04em;margin-right:0;line-height:1.5;word-break:keep-all}#panel .fu i{font-style:normal;font-size:13px;letter-spacing:.1em;margin:5px 0 0;color:#ecd59c}
#panel .fu span.tx{font-size:13px;color:#cfc5b0;margin-top:12px;padding-top:12px;word-break:auto-phrase;line-break:strict;background:linear-gradient(90deg,#0000,#e6dcc64d,#0000) 50% 0/70% 1px no-repeat;width:100%}
#panel .fu.on{--l:#ecd59c;transform:translateY(-8px);background:linear-gradient(#221c20e6,#100d13f5 60%,#0b0910f5)}#panel.perk .fu:not(.on){filter:brightness(.62)}#panel .fu:active{--l:#ecd59c}
#panel .tx1{background:none;border:0;color:#c4baa4;font-size:14px;letter-spacing:.14em;padding:12px 20px;min-height:48px;width:auto;display:block;margin:0 auto}#panel .tx1.on{color:#ecd59c;background:linear-gradient(90deg,#0000,#ecd59c,#0000) 50% 84%/80% 1px no-repeat}
#panel:is(.perk,.map,.note) .row{margin:10px auto 0;width:100%;max-width:400px}#panel:is(.perk,.map,.note) .row button{background:none;border:0;color:#c4baa4;font-weight:400;font-size:17px;letter-spacing:.3em;text-indent:.3em;min-height:56px}#panel:is(.perk,.map,.note) .row .go{color:#f2dba0;font-size:20px;background:linear-gradient(90deg,#0000,#cdb07433 50%,#0000),linear-gradient(90deg,#0000,var(--gold),#0000) 50% 100%/90% 1px no-repeat}
@media (max-height:700px){#panel .fu{min-height:0;padding:12px 7px 12px}#panel .fu .em{margin-bottom:6px;width:84px;height:84px;background-size:84px}#panel .card:not(.fu):not(.tx1){padding:9px 14px}#panel{gap:7px}}
</style>'''
FT=open(D+'/mincho.woff2.txt',encoding='utf-8').read();import font_build;miss=font_build.chars()-set(FT);assert not miss,('書体に無い字。font_build.py をやり直す',miss)
css=css.replace('url(FONT)','url(data:font/woff2;base64,'+base64.b64encode(open(D+'/mincho.woff2','rb').read()).decode()+')')
h=one('</style>',css,h)
h=one('<title>パリィ手応えデモ</title>','<title>武器の手触り試作</title>',h)
h=re.sub(r'<meta name="claude:search"[^>]*>','<meta name="claude:search" content="背面視点のパリィアクションの試作。大剣・刀・大鎌・拳・銃を選び、武器ごとに違う反撃の操作と、始めの権能、異界の神の権能の噛み合いを8体の敵で確かめる。スマホ縦画面向けのゲーム。">',h)
if SP:
    os.makedirs(SP[0],exist_ok=True);[os.remove(f'{SP[0]}/{f}') for f in os.listdir(SP[0]) if f.endswith(('.webp','.mp3','.html'))]
    for k,x in FS.items():open(f'{SP[0]}/{k}','wb').write(x)
    O=SP[0]+'/index.html'
open(O,'w',encoding='utf-8').write(h);print(len(h.encode()),{k:len(x) for k,x in FS.items()})
