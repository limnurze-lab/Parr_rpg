"""SiroinoSotai(CC0, Siroino Works)を読む。FBX(バイナリ)から、形・骨・重み・体形キーだけ取り出して、holy.py の素体と同じ向き(前が-z)と背丈にそろえる
使い方: SIRO=SiroinoSotai_PC.fbx SHAPE="All_M=.6,Hips_01_L=.4" """
import struct,zlib,os,numpy as np
def parse(path):
    b=open(path,'rb').read();assert b[:18]==b'Kaydara FBX Binary';big=struct.unpack('<I',b[23:27])[0]>=7500;H=25 if big else 13
    def node(o):
        e,n,l=struct.unpack('<QQQ' if big else '<III',b[o:o+H-1]);k=b[o+H-1]
        if e==0:return None,o+H
        name=b[o+H:o+H+k].decode();o+=H+k;P=[];end=o+l;C=[]
        while o<end:
            t=chr(b[o]);o+=1
            if t in 'YCIFDL':f={'Y':'<h','C':'<b','I':'<i','F':'<f','D':'<d','L':'<q'}[t];s=struct.calcsize(f);P.append(struct.unpack(f,b[o:o+s])[0]);o+=s
            elif t in 'SR':n=struct.unpack('<I',b[o:o+4])[0];P.append(b[o+4:o+4+n]);o+=4+n
            else:n,enc,cl=struct.unpack('<III',b[o:o+12]);d=b[o+12:o+12+cl];P.append(np.frombuffer(zlib.decompress(d) if enc else d,{'f':'<f4','d':'<f8','l':'<i8','i':'<i4','b':'<i1'}[t],n));o+=12+cl
        while o<e:
            c,o=node(o)
            if c is None:break
            C.append(c)
        return (name,P,C),e
    o=27;R={}
    while o<len(b):
        c,o=node(o)
        if c is None:break
        R[c[0]]=c
    return R
get=lambda n,k:next((c[1][0] for c in n[2] if c[0]==k),None)
nm=lambda n:n[1][1].split(b'\0')[0].decode('utf8','replace')
NAME={'Hips':'C_Hips','Spine':'C_Spine','Chest':'C_Chest','Neck':'C_Neck','Head':'C_Head'}
for a,b in(('_L','L_'),('_R','R_')):
    NAME.update({k+a:b+k for k in('Shoulder','UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot')});NAME['Toe'+a]=b+'ToeBase';NAME['UpperArm_Twist'+a]=b+'UpperArm';NAME['LowerArm_Twist'+a]=b+'LowerArm';NAME['Breast'+a]=NAME[f'Breast{a}_end']='C_UpperChest'
    for f in('Index','Middle','Ring','Little'):
        for i,p in enumerate(('Proximal','Intermediate','Distal')):NAME[f+p+a]=f'{b}{f}{i+1}'
    for p in('Proximal','Intermediate','Distal'):NAME['Thumb'+p+a]=b+'Hand'
NAME['Breast_Root']='C_UpperChest'
def load(shape=None,neck=1.585):
    """頂点, 面, {骨:関節の位置}, {骨:頂点ごとの重み}"""
    R=parse(os.environ['SIRO']);O={n[1][0]:n for n in R['Objects'][2]};kid={}
    for c in R['Connections'][2]:kid.setdefault(c[1][2],[]).append(c[1][1])
    me=next(n for n in O.values() if n[0]=='Geometry' and n[1][2]==b'Mesh');v=get(me,'Vertices').reshape(-1,3).copy();ix=get(me,'PolygonVertexIndex');f=[];s=0
    for e in np.where(ix<0)[0]:p=[*ix[s:e],~ix[e]];s=e+1;f+=[[p[0],p[k],p[k+1]] for k in range(1,len(p)-1)]
    want=dict((a,float(b)) for a,b in(x.split('=') for x in (os.environ.get('SHAPE','') if shape is None else shape).split(',') if x));J={};W={};seen=set()
    for i,n in O.items():
        if n[0]!='Deformer':continue
        if n[1][2]==b'BlendShapeChannel' and nm(n) in want:
            seen.add(nm(n))
            for k in kid.get(i,[]):
                g=O[k]
                if g[0]=='Geometry':v[get(g,'Indexes')]+=get(g,'Vertices').reshape(-1,3)*want[nm(n)]
        if n[1][2]==b'Cluster':
            b=next(nm(O[k]) for k in kid[i] if O[k][0]=='Model');k=NAME[b];L=get(n,'TransformLink').reshape(4,4)
            if 'Twist' not in b and 'Breast' not in b and 'Thumb' not in b:J[k]=L[3,:3].copy()
            if get(n,'Indexes') is not None:W.setdefault(k,np.zeros(len(v)));W[k][get(n,'Indexes')]+=get(n,'Weights')
    assert seen==set(want),set(want)-seen
    return v,np.array(f),J,W
