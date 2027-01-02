"""使い方: python3 font_build.py しっぽり明朝.ttf 出力.woff2 → 画面に出しうる字だけを抜き出した書体を作る
書体: Shippori Mincho SemiBold (The Shippori Mincho Project Authors, SIL Open Font License 1.1)。要 fonttools, brotli"""
import sys,os,glob
from fontTools import subset
def chars():
    H=os.path.dirname(os.path.abspath(__file__));c={chr(i) for i in range(32,127)}
    for f in [H+'/'+n for n in('text.js','weapons.js','week.js','foe.js','clipfoe.js','juu.js','tate.js','bgm.js','ame.js','koe.js','credits.js','se.js','lotus3.js','trail3.js','weapons_build.py')]:c|=set(open(f,encoding='utf-8').read())
    return {x for x in c if x.isprintable()}
if __name__=='__main__':
    o=subset.Options();o.flavor='woff2';o.layout_features=['kern','palt','vert'];o.hinting=False
    f=subset.load_font(sys.argv[1],o);s=subset.Subsetter(o);C=chars();s.populate(text=''.join(C));s.subset(f);subset.save_font(f,sys.argv[2],o)
    open(sys.argv[2]+'.txt','w',encoding='utf-8').write(''.join(sorted(C)));print(len(C),'字',os.path.getsize(sys.argv[2]))
