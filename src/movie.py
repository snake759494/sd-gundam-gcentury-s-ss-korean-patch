# 동영상에 한글 자막 넣기: 자막이 있는 GOP 만 다시 압축. movie.py [OP1|ED1] → work/krd/OP1.CPK, ED1.CPK
import av,numpy as np,struct,sys
from fractions import Fraction
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SUB=[(458,475,'건담'),(550,567,'Z건담  /  ZZ건담'),(643,660,'마스터 건담'),(731,748,'갓 건담'),(816,831,'V2건담'),(868,884,'ν건담  /  건담 F91'),(955,970,'건담 덴드로비움'),(1136,1152,'윙 건담 제로  /  건담 더블엑스'),(1262,1333,'SD건담 G센추리 S')]
NAME=sys.argv[1] if len(sys.argv)>1 else 'OP1'; SRC=f'work/fs/CG/{NAME}.CPK'; OUT=f'work/krd/{NAME}.CPK'
if NAME=='ED1': SUB=[(790,942,'끝')]
b=open(SRC,'rb').read(); H,=struct.unpack('>I',b[4:8]); n,=struct.unpack('>I',b[60:64])
S=[list(struct.unpack('>4I',b[64+i*16:80+i*16])) for i in range(n)]; D=[b[H+o:H+o+z] for o,z,_,_ in S]; V=[i for i,s in enumerate(S) if s[2]!=0xffffffff]
c=av.open(SRC,format='film_cpk'); F=[f.to_ndarray(format='rgb24') for f in c.decode(video=0)]
for i in range(1290,len(F) if NAME=='OP1' else 0):
    if np.abs(F[i].astype(int)-F[1300]).mean()<3: F[i]=F[1300]   # 멈춘 로고 화면은 같은 그림으로(용량 절약)
def draw(a,s,light):
    k=4; f=ImageFont.truetype('SeoulHangangEB.ttf',15*k); m=Image.new('L',(320*k,224*k)); d=ImageDraw.Draw(m); w=d.textlength(s,font=f); d.text(((320*k-w)/2,(134 if NAME=='ED1' else 204 if light else 196)*k-8*k),s,255,font=f)
    o=np.asarray(m.filter(ImageFilter.MaxFilter(9)).resize((320,224),Image.BOX),float)[...,None]/255; t=np.asarray(m.resize((320,224),Image.BOX),float)[...,None]/255
    r=a*(1-o)+np.array((24,30,90.))*o; return (r*(1-t)+np.array((255,255,255.))*t).round().astype(np.uint8)
def fit(p,key):   # 새턴 재생기는 모든 덩어리가 4바이트 단위여야 한다
    n=int.from_bytes(p[8:10],'big'); q=12; o=bytearray(p[:12]); o[0]=0 if key else 1
    for s in range(n):
        i,z=struct.unpack('>HH',p[q:q+4]); c=q+12; body=b''
        while c<q+z:
            ci,cz=struct.unpack('>HH',p[c:c+4]); x=p[c+4:c+cz]
            if ci>>8 in (0x20,0x22) and len(x)%4: x+=bytes(6); assert len(x)<=1536
            x+=bytes(-len(x)%4); body+=struct.pack('>HH',ci,len(x)+4)+x; c+=cz
        o+=struct.pack('>HH',0x1000 if key and s==0 else 0x1100,12+len(body))+p[q+4:q+12]+body; q+=z
    o[1:4]=(len(o)-8).to_bytes(3,'big'); return bytes(o)
new={}
for a,z,s in SUB:
    K=[i for i,v in enumerate(V) if S[v][2]>>31==0]; g0=max(k for k in K if k<=a); g1=min([k for k in K if k>z]+[len(F)]); e=None; out=[]
    for i in range(g0,g1):
        if i in K:
            if e: out+=e.encode(None)
            e=av.CodecContext.create('cinepak','w'); e.width,e.height=320,224; e.pix_fmt='rgb24'; e.time_base=Fraction(1,15); e.gop_size=99; e.options={'min_strips':'2','max_strips':'2'}; e.open(); k0=i
        x=F[i] if not a<=i<=z else draw(F[i],s,F[i][:40].mean()>200)
        fr=av.VideoFrame.from_ndarray(x,format='rgb24'); fr.pts=i-k0; out+=e.encode(fr)
    out+=e.encode(None); assert len(out)==g1-g0
    for i,p in zip(range(g0,g1),out):
        p=bytes(p); assert p[0]==0 or i not in K; S[V[i]][2]=S[V[i]][2]&0x7fffffff|(i not in K)<<31
        new[V[i]]=fit(p[:10]+b'\0\0'+p[10:],i in K)
    print(s,g0,g1,'원래',sum(len(D[V[i]]) for i in range(g0,g1)),'새',sum(len(new[V[i]]) for i in range(g0,g1)),flush=True)
o=0; st=bytearray(b[:H]); body=[]
for i in range(n):
    x=new.get(i,D[i]); st[64+i*16:76+i*16]=struct.pack('>3I',o,len(x),S[i][2]); body.append(x); o+=len(x)
r=bytes(st)+b''.join(body); assert len(r)<=len(b),(len(r),len(b)); open(OUT,'wb').write(r+bytes(len(b)-len(r)))

# 다시 풀어서 원본(자막 없는 곳)과 비교
c=av.open(OUT,format='film_cpk'); G=[f.to_ndarray(format='rgb24') for f in c.decode(video=0)]; assert len(G)==len(F)
print('확인: 바뀐 프레임 최대 오차',max(np.abs(F[i][:170].astype(int)-G[i][:170]).mean() for i in range(len(F))),'최대 크기',max(len(x) for x in new.values()))
