"""曲を、つなぎ目の目立たないループに整えて軽くする。 python3 -I bgm_build.py 出力.json 名前=曲.wav,BPM,締めに入る秒[,low] ...
つなぐのは4小節(4拍子)単位だけ。拍の途中でつなぐとリズムがつまずく
環境音は @名前=長さ秒,音:始める秒:大きさ:低音を切るHz,... と書くと、重ねて継ぎ目を溶かす
声=ステム.wav を足すと、曲から声だけ抜いた版と声だけの版(名前V)に分ける。2つは同じ所で繰り返すので、重ねれば元の曲に戻る
low = 低い音ばかりの曲。小さなスピーカーでも聞こえるように、低音を減らして倍音を足す"""
import sys,json,base64,subprocess,numpy as np
SR=32000;OUT={}
def flt(x,g):
    n=len(x);w=np.fft.rfftfreq(n,1/SR);return np.fft.irfft(np.fft.rfft(x,axis=0)*g(w)[:,None],n,axis=0)
def rd(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).astype(float)
def put(k,y,rate):     # 前後にも同じ音の続きを付ける(圧縮で頭がずれても、繰り返しは途切れない)
    pad=int(.3*SR);z=np.r_[y[-pad:],y,y[:pad]];b=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-b:a',rate,'-f','mp3','-'],input=z.astype('f4').tobytes(),capture_output=True,check=True).stdout;OUT[k]=dict(s=.15,n=len(y)/SR,d=base64.b64encode(b).decode());return len(b)//1024
for a in sys.argv[2:]:
    if a[0]=='!':     # !名前=音 … 1回だけ鳴らす音
        k,f=a[1:].split('=');y=rd(f);y*=.5/np.abs(y).max();print(k,'%.1fs %dKB'%(len(y)/SR,put(k,y,'64k')));continue
    if a[0]=='@':
        k,f=a[1:].split('=');n,*f=f.split(',');L=int(float(n)*SR);q=3*SR;y=0
        for s in f:
            p,t,g,c=s.split(':');x=rd(p)
            while len(x)<L+q:x=np.r_[x,x]     # 短い輪の音はくり返す
            i=min(int(float(t)*SR),len(x)-L-q);x=flt(x[i:i+L+q],lambda w:1/(1+(float(c)/np.maximum(w,1))**4)**.5);u=np.linspace(0,1,q)[:,None]
            z=x[:L].copy();z[:q]=x[:q]*np.sin(u*np.pi/2)+x[L:]*np.cos(u*np.pi/2);y=y+z/np.sqrt((z**2).mean())*float(g)
        y=np.tanh(y/np.sqrt((y**2).mean())*.05/.6)*.6;print(k,'%.1fs %dKB peak %.2f'%(L/SR,put(k,y,'64k'),np.abs(y).max()));continue
    k,f=a.split('=',1);f,bpm,end,*o=f.split(',');vx=[z[2:] for z in o if z[:2]=='声='];o=[z for z in o if z=='low'];PH=960/float(bpm);x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2).astype(float)
    x=x[:int(float(end)*SR)];band=lambda w,l,h:1/(1+(l/np.maximum(w,1))**4)**.5/(1+(w/h)**4)**.5
    if o:
        lo=flt(x,lambda w:band(w,45,170));e=np.abs(lo).max();H=np.tanh(lo/e*4);H=flt(H+.5*np.abs(H),lambda w:band(w,190,900));x=flt(x,lambda w:np.where(w<170,.42,1.)+0*w)+H*np.sqrt((x**2).mean()/(H**2).mean())*.5
    eq=lambda w:(1-.28*np.exp(-((np.log2(np.maximum(w,1)/3200))/.7)**2))*(1/(1+(35/np.maximum(w,1))**4)**.5);x=flt(x,eq)     # 2〜5kHzをほんの少し空け、パリィの音を通す
    # つなぎ目: 終わりの方と頭の方で、音色と波形がいちばん似ている組を探す
    m=x.mean(1);N=2048;h=512;S=np.log1p(np.array([np.abs(np.fft.rfft(m[i:i+N]*np.hanning(N)))[:400] for i in range(0,len(m)-N,h)])*8);S/=np.linalg.norm(S,axis=1)[:,None]+1e-9;F=int(1.5*SR/h);best=[]
    q=int((2 if o else .75)*SR);n=int((len(m)/SR-2*q/SR-.1)/PH);assert n>0;L0=round(n*PH*SR)
    for i in range(q,len(m)-L0-q-1,h):
        a,b=i//h,(i+L0)//h
        if a>=F and b+F<=len(S):best.append(((S[a-F:a+F:3]*S[b-F:b+F:3]).sum(1).mean(),i,i+L0))
    best.sort(reverse=True);_,i,j=best[0];r=m[i-q:i+q];s=m[j-q-320:j+q+320];c=np.fft.irfft(np.fft.rfft(s,2**17)*np.conj(np.fft.rfft(r,2**17)),2**17)[:641];j+=int(c.argmax())-320;cc=c.max()/np.sqrt((r**2).sum()*(s[int(c.argmax()):][:2*q]**2).sum())
    L=j-i;t=np.linspace(0,1,2*q)[:,None];p=max(cc,0);u=np.sin(t*np.pi/2);v=np.cos(t*np.pi/2);nrm=np.sqrt(u*u+v*v+2*u*v*p)
    def lp_(x):y=x[i-q:j-q].copy();y[:2*q]=(x[i-q:i+q]*u+x[j-q:j+q]*v)/nrm;return y
    y=lp_(x)
    g0=.17/np.sqrt((y**2).mean());sat=lambda y:np.tanh(y*g0/.9)*.9;f0=sat(y);g=.1/np.sqrt((f0**2).mean());g=min(g,.95/np.abs(f0).max());y=f0*g
    if vx:V=flt(rd(vx[0])[:len(x)],eq);yv=sat(lp_(V))*g;print(k+'V',put(k+'V',yv,'80k'),'KB');y=sat(lp_(x-V))*g
    kb=put(k,y,'96k');OUT[k]['o']=(i-q)/SR
    st=abs(np.diff(np.r_[y[-2000:],y[:2000]].mean(1)));print(k,'loop %.2f→%.2f (%.1fs) 似かた %.3f 波形 %.2f  %dKB  継ぎ目の段差 %.4f / 周り %.4f'%(i/SR,j/SR,L/SR,best[0][0],cc,kb,st[1999],st.max()))
json.dump(OUT,open(sys.argv[1],'w'))
