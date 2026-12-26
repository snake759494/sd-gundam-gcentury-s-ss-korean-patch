import sys,re,os,struct,glob,shutil,unicodedata
sys.path[:0]=['tools','src']
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from asm import asm
from iso import Disc
import edc,boot_fix
from ext import B,ud
from tim import scan,idx
OB=open('work/fs/0.BIN','rb').read(); b=bytearray(OB)
FT={k:ImageFont.truetype('work/font/'+f,s) for k,(f,s) in {'c12':('Galmuri11-Condensed.ttf',12),'g11':('Galmuri11.ttf',12),'g14':('Galmuri14.ttf',15),'g7':('Galmuri7.ttf',8),'g9':('Galmuri9.ttf',10)}.items()}
def glyph(f,ch,w,h,x=0,y=0):
    i=Image.new('1',(w,h)); d=ImageDraw.Draw(i); d.fontmode='1'; d.text((x,y),ch,1,font=FT[f]); return np.array(i,np.uint8)
HG=lambda s:[c for c in s if '가'<=c<='힣']
i32=lambda a:int.from_bytes(OB[a-B:a-B+4],'big')
def s0(a): o=a-B; return OB[o:OB.find(b'\0',o)]
def put(a,x): b[a-B:a-B+len(x)]=x
def p32(a,v): put(a,struct.pack('>I',v))
def p16(a,v): put(a,struct.pack('>H',v&0xffff))
# ---------- 번역 읽기
BIGE='청적녹황군연합승리조건사령관본거지결정취소전멸유닛점령상황표이동성능름정렬순격자켬끔출턴인원대컨트롤러음악편시간초무제한효과나가기집화우움'   # 두 배 크기로 나오는 라벨 글자
ENG={}; NM={};PT={}   # 주소→한글, 주소→포인터 위치
for l in open('kr/names_addr.txt',encoding='utf8'):
    if l[0]=='#': continue
    k,_,t=l.rstrip('\n').partition('|'); x,_,q=k.partition(':'); x=int(x,16)
    if _ and '|' in l: NM[x]=t
    PT[x]=[int(i,16) for i in q.split(',')] if q else []

for a in range(0x609ac18,0x609ac48,4): NM[a]=' '+NM[a]
for l in open('kr/extra.txt',encoding='utf8'):
    if l[0]!='#': a,t=l.rstrip('\n').split('|'); a=[int(x,16) for x in a.split(',')]; NM[i32(a[0])]=t; PT[i32(a[0])]=a
# 영어 라벨. <낱말> 은 좁은 칸용으로 직접 그린 글자(8점 칸에 이어서 나눠 담음)
SQ={'우주세기':'''.###..#####..#.#.####.#
#...#...#....#.#.#..#.#
#...#..#.#...###.#..#.#
.###..#...#.#.##.#.#..#
............#.##.#.#..#
#####.#####....#.##...#
..#.....#......#.#....#
..#.....#......#.#....#''','뉴타입':'''#.....###.#..#..#
#.....#...#.#.#.#
#####.###.###.#.#
......#...#.#.#.#
#####.###.#..#..#
.#.#......#......
.#.#......#..#..#
.#.#......#..####
.............#..#
.............####''','에너지':'''.#..#.#.#...#.####.#
#.#.#.#.#...#...#..#
#.###.#.#.###...#..#
#.#.#.#.#...#..#.#.#
.#..#.#.###.#.#..#.#
....#.#.....#......#
....#.#.....#......#
....#.#.....#......#''','기체':'''###.#..#...#.#
..#.#.###..#.#
..#.#..#.###.#
.#..#.#.#..#.#
#...#.#..#.#.#
....#......#.#
....#......#.#''','전함':'''###..#..#...#.
.#..##.###..#.
.#...#..#...##
#.#..#.#.#..#.
.....#..#...#.
#...........#.
#......######.
#......#....#.
######.######.'''}
SG={}; SW={}
for w,m in SQ.items():
    m=m.split('\n'); n=(max(map(len,m))+7)//8; g=np.zeros((12,n*8),np.uint8)
    for y,l in enumerate(m): g[y+11-len(m),:len(l)]=[c=='#' for c in l]
    k=[chr(0xbd80+0x35+len(SG)+i) for i in range(n)]; SW[w]=''.join(k); SG.update({c:g[:,i*8:i*8+8] for i,c in enumerate(k)})
for l in open('kr/eng.txt',encoding='utf8'):
    if l[0]!='#':
        a,t=l.rstrip('\n').split('|'); a=int(a,16); k=struct.pack('>I',a); q=[]; o=OB.find(k)
        while o>=0:
            if o%4==0: q.append(o+B)
            o=OB.find(k,o+1)
        t=re.sub('<(.*?)>',lambda m:SW[m[1]],t); assert q and a not in NM,hex(a); NM[a]=t; PT[a]=q; ENG[a]=t
TALK={int(l[:6],16)+B:l.rstrip('\n').split('|',1)[1] for l in open('kr/talk.txt',encoding='utf8') if '|' in l}
SCE={}
for x in 'abc':
    for l in open(f'kr/sce_{x}.txt',encoding='utf8'):
        m=re.match(r'#(\d+) (.*)',l.rstrip('\n'))
        if m: SCE[int(m[1])]=m[2]
MS=[];sec='';MSG={}   # 포인터 목록→글
for l in open('kr/msg.txt',encoding='utf8'):
    l=l.rstrip('\n')
    if not l or l[0]=='#': continue
    if l[0]=='@': sec=l[1:]; continue
    if sec=='terrain': 
        for k,t in enumerate(l.split(',')): MSG[('C',('T',k))]=t
    elif sec=='stage':
        for k,t in enumerate(l.split(',')): MSG[('C',('S',k))]=t
    elif sec=='ptr': a,t=l.split('|',1); MSG[('P',a)]=t
    elif sec=='sys': a,t=l.split('|',1); MSG[('Y',int(a,16))]=t
CP={'609ad20','609ad1c','609ad18','609ad14','609ad10','609ad0c','609ad08','609ad04','609ad00'}
# ---------- 글자 배정
nmset=sorted(set(HG(''.join(t for a,t in NM.items() if a not in ENG))+list('청적녹황군특납'))); N8=len(nmset)   # 라벨에만 쓰는 글자는 뒤에(8x8 글꼴·이름 입력판 없음)
nmset+=sorted(set(HG(''.join(ENG.values())+BIGE))-set(nmset))
al=set(HG(''.join(TALK.values())+''.join(SCE.values())+''.join(MSG.values())))
SY=nmset+sorted(al-set(nmset)); N12=len(nmset)
half=set(c for t in list(TALK.values())+[t.replace('/','') for t in SCE.values()]+[t for k,t in MSG.items()] for c in t if not '가'<=c<='힣')|set('/')
half-=set('０１２３４５６７８９\n\f\\＝－＋□△○×▼▲《》'); half|={'‘'}
HF=[' ']+sorted(half-{' '}); assert len(HF)<=63,(len(HF),HF)
def lin(L): h,l=divmod(L,188); return bytes([0x81+h,l+0x40+(l>=0x3f)])
L0=19*188
KC={c:lin(L0+63+i) for i,c in enumerate(SY)}; HC={c:lin(L0+i) for i,c in enumerate(HF)}
assert KC[SY[-1]][0]<=0x9e
Q=lambda t:re.sub(r"(^|[\s(])'",lambda m:m[1]+'‘',t)
def encC(t):
    t=Q(t); return b''.join(b'\n' if c=='\n' else KC.get(c) or HC[c] for c in t)
encT=lambda t:encC(t).replace(HC[' '],b' ')   # 콘솔 C 직접 출력용
SYM='＝－＋□△○×▼▲《》０１２３４５６７８９'   # 원본 그림 그대로 쓰는 지도 기호
def encN(t): return b''.join(KC[c] if c in KC else c.encode('cp932') for c in t)
wid=lambda t:sum(2 if '가'<=c<='힣' else 1 for c in t)
def wrap(t,w):
    out=[]
    for para in t.split('\n'):
        ln=''
        for wd in para.split(' '):
            while wid(wd)>w: 
                k=len(wd)
                while wid(wd[:k])>w: k-=1
                if ln: out.append(ln); ln=''
                out.append(wd[:k]); wd=wd[k:]
            n=wd if not ln else ln+' '+wd
            if wid(n)<=w: ln=n
            else: out.append(ln); ln=wd
        out.append(ln)
    return out
FILES={}
# ---------- KANJI.FON
fon=bytearray(open('work/fs/CG/KANJI.FON','rb').read())
def bits16(g): return b''.join(int(''.join(map(str,r)),2).to_bytes(2,'big') for r in g)
for c,k in list(KC.items())+list(HC.items()):
    L=(k[0]-0x81)*188+k[1]-0x40-(k[1]>0x7f)
    g=glyph('g14',c,16,16,0,0) if c in KC else glyph('g11',"'" if c=='‘' else c,16,16,4 if c=='‘' else 3 if c=='(' else 0,2)
    if c in HC: g[:,8:]=0
    fon[L*32:L*32+32]=bits16(g)
FILES['CG/KANJI.FON']=fon
# ---------- 시나리오
sc=bytearray(open('work/fs/CG/SCETXT.DAT','rb').read()); SAME={49:31,55:31,67:31}
for l in open('kr/sce_same.txt',encoding='utf8'):
    m=re.match(r'#(\d+)=(\d+)',l)
    if m: SAME[int(m[1])]=int(m[2])
for n in range(len(sc)//2048):
    t=SCE.get(n) or SCE.get(SAME.get(n,-1))
    if not t: continue
    raw=bytes(sc[n*2048:n*2048+2048]).split(b'\0')[0]; 
    tail=len(re.search(rb'(\r\n)*$',raw)[0])//2
    ls=wrap((t if '//' in t else t.replace('/','//')).replace('//','\n\n').replace('/','\n'),36)
    e=b'\r\n'.join(encC(x) for x in ls)+b'\r\n'*tail; e+=b'\0'
    assert len(e)<=2048 and len(set(''.join(ls)))<250,(n,len(e))
    olen=len(raw)+1
    sc[n*2048:n*2048+max(olen,len(e))]=e.ljust(max(olen,len(e)),b'\0')
FILES['CG/SCETXT.DAT']=sc
# ---------- 0.BIN 후크
S0=0x6068380; END=0x606cc30
d={'TEXK':0x6098808+(0x362+0xA5)*4,'TEX':0x591,'TEXA':0x6098808+0x591*4,'F12':0x206000,'N12':N12}
d['F8']=0x206000+N12*12; NS=56; d['NS']=NS; d['CACHE']=S0; d['F8']=0x206000+N8*12; d['MAGP']=(d['F8']+N8*8+3)&~3; NX=N12-N8; d['NX']=NX; d['EXT']=S0; d['MAGIC']=0x4b524731
assert d['MAGP']+4<=0x208000,hex(d['MAGP'])
for i,c in enumerate('청적녹황군특'): d[f'S{i}']=nmset.index(c)*12
SGN=[(p+' '+q) for q in ('격납고','공장') for p in ('기체','전함')]   # 지도 격납고·공장 간판
assert not [c for c in HG(''.join(SGN)) if c not in nmset[:N8]],[c for c in HG(''.join(SGN)) if c not in nmset[:N8]]
for i,t in enumerate(SGN):
    e=encN(t).ljust(12,b'\0'); assert len(e)==12
    for j in range(6): d[f'G{i}{j}']=int.from_bytes(e[j*2:j*2+2],'big')
BIG=sorted({nmset.index(c) for c in BIGE}); d['NBIG']=len(BIG)+5; d['TEXB']=0x591+N12; d['TEXBA']=0x6098808+d['TEXB']*4; assert len(BIG)<=99
d['BIGT']=S0; K0=16+142; NSB=50; d['NSB']=NSB; d['TEXS']=0x6098808+(0x487+K0)*4   # 지도 글꼴의 빈 칸 = 큰 이름 저장소
code,LB=asm(open('src/hook.s',encoding='utf8').read(),S0,d); d['BIGT']=S0+len(code); d['CACHE']=(d['BIGT']+len(BIG)*2+2+3)&~3; d['EXT']=d['CACHE']+NS*2+4
code,LB=asm(open('src/hook.s',encoding='utf8').read(),S0,d); code+=struct.pack(f'>{len(BIG)+1}h',*BIG,-1); free=d['CACHE']; assert free>=S0+len(code); EXT=d['EXT']; assert EXT==free+NS*2+4; free=(EXT+NX*12+3)&~3
def btn(c):   # 무기 단추 글자(굵게)
    g=glyph('g11',c,16,12,0,0); g[:,1:]|=g[:,:-1].copy(); return g
# 글꼴 자료 8KB
data=bytearray(8192); xt=b''
for i,c in enumerate(nmset):
    g=SG[c] if c in SG else glyph('c12',c,8,12,0,0); g=np.packbits(g,1).tobytes()
    if i>=N8: xt+=g; continue
    data[i*12:i*12+12]=g
    g=glyph('g7',c,8,8,0,0); o=N8*12+i*8; data[o:o+8]=np.packbits(g,1).tobytes()
struct.pack_into('>I',data,d['MAGP']-0x206000,d['MAGIC'])
uf=bytearray(open('work/fs/SYS/UFONT.DAT','rb').read()); uf[7*2048:11*2048]=data
bd=b''.join(np.packbits(glyph('g11',nmset[k],16,12,2,0),1).tobytes() for k in BIG)+b''.join(np.packbits(btn(c),1).tobytes() for c in 'BCAZ')+bytes(24); uf[11*2048:11*2048+len(bd)]=bd; FILES['SYS/UFONT.DAT']=uf
def patch(a,old,new): assert i32(a)==old,(hex(a),hex(i32(a))); p32(a,new)
patch(0x604fd94,0x604fc14,LB['fc14x']); patch(0x604fe70,0x604f1ac,LB['fixx']); patch(0x604ff7c,0x604f1ac,LB['fixx'])

patch(0x604fa2c,0x604f838,LB['fbx']); patch(0x606da90,0x606dc74,LB['kpS']); patch(0x606daf8,0x606dc74,LB['kpS']); patch(0x606da9c,0x606df98,LB['kps']); patch(0x6018838,0x601867c,LB['hudx']); patch(0x6018d40,0x601867c,LB['hudx']); patch(0x604db18,0x6050444,LB['scx'])
patch(0x6018d38,0x6096826,LB['hwid']); put(0x6018c44,bytes.fromhex('d13c410b0009a0240009'))   # 전투 화면 오른쪽 이름 폭
def jump(a,t):
    assert a%4==0; put(a,bytes.fromhex('d101412b00090009'.replace(' ',''))+struct.pack('>I',t))
for q in (0x606f7cc,0x606fa4c): patch(q,0x606d7e8,LB['sgn'])
jump(0x604fba0,LB['wid']); jump(0x604fb24,LB['widb']); jump(0x605e5d8,LB['load'])
put(0x6097d1c+0xA5*8,struct.pack('>4H',0,0,8,12))
for c in range(0xA6,0xA6+NS): put(0x6097d1c+c*8+4,struct.pack('>HH',8,8))
for c in range(0x7f,0x83): put(0x6097d1c+c*8+4,struct.pack('>HH',8,8))   # 안 쓰는 한자 칸을 줄여 늘어난 라벨만큼 자리를 되돌림(안 하면 뒤의 '턴 종료' 판 그림이 깨짐)
# ---------- 이름 입력(한글 5쪽) · 640폭 콘솔 글자
KN=lambda i:int.from_bytes(lin(L0+63+i),'big')
assert N8<=5*85
d2=dict(KEYP=0x60c3294,LMASK=8,RMASK=0x80,PGV=0x604fba0-16,TBL=0x60a2cec,ENDC=KN(N8))
c3,L3=asm(open('src/hook3.s',encoding='utf8').read(),0x604fbac,d2); assert len(c3)<=104,len(c3); put(0x604fbac,c3)
d2['fill']=L3['fill']; c2,L2=asm(open('src/hook2.s',encoding='utf8').read(),0x604fb30,d2); assert len(c2)<=96,len(c2); put(0x604fb30,c2)
put(0x604fba0-16,struct.pack('>I5H2x',0,*[KN(i*85) if i*85<N8 else KN(N8) for i in range(5)]))
for i in range(85): p16(0x60a2cec+i*2,KN(i))
p16(0x60a2cec+(6*17+16)*2,0x2000)
patch(0x6062768,0x6064470,L2['nmp'])
for a in (0x6026ca0,0x601a478,0x603442c): patch(a,0x605057c,L3['w2x'])
def ops(a,old,new): assert OB[a-B:a-B+len(old)//2].hex()==old,(hex(a),OB[a-B:a-B+len(old)//2].hex()); put(a,bytes.fromhex(new))
ops(0x606279a,'7122611c31668d03','0009611c21188d03')
ops(0x6062658,'6180611c31508d0462736180611c31608b02','716ce20a312689076273'+'0009'*4)
ops(0x601a374,'61837104','8484610c'); ops(0x601a380,'2e316110','73062e31'); ops(0x601a386,'611c','0009')   # 저장 목록 연도 숫자 여섯 점 오른쪽
ops(0x601a286,'7310','7308')   # 저장 목록 연도 라벨 왼쪽으로
ops(0x60342dc,'710c','7104')   # 연도 라벨 왼쪽으로
ops(0x603431c,'712c','7138')   # 연도 숫자 두 점 오른쪽
assert i32(0x6060510)>>16==0xc4; p16(0x6060510,0xd0)   # 뉴타입 숫자
assert i32(0x60607b4)==0xe80108; p16(0x60607b4,0xea); p16(0x60607b6,0x10f)   # 유닛표 에너지·추진 라벨과 숫자
ops(0x605867c,'a500','2f00'); ops(0x60587c4,'73cc','73bc'); assert 0x6cee0+N12*48+6*104+(len(BIG)+5)*96<=0x74000
ops(0x6062460,'e102','e101'); ops(0x6062490,'e402','e401')
p16(0x605072a,-0x9440); p16(0x6050612,0xe100|62); p16(0x605061c,9)   # 그림은 16칸 그대로
ops(0x60506dc,'d1186111611d21188d01e300e302','d118410b0009'+'0009'*4); patch(0x6050740,0x60c3304,LB['advh'])
# ---------- 문자열 배치
REQ={}; HOLES=[]; HO=[]
def hole(a,r):
    if not S0<=a<END: HOLES.append([a,r]); HO.append((a,r))
def place(s,ps): REQ.setdefault(s+b'\0',[]).extend(ps)
def place_all():
    global free
    blob=bytearray()
    for s in sorted(REQ,key=lambda x:-len(x)):
        o=blob.find(s)
        h=min((h for h in HOLES if h[1]>=len(s)),key=lambda h:h[1],default=None) if o<0 else None
        if h:
            put(h[0],s); 
            for p in REQ[s]: p32(p,h[0])
            h[0]+=len(s); h[1]-=len(s); continue
        if o<0: o=len(blob); blob+=s
        for p in REQ[s]: p32(p,free+o)
    left=END-free-len(blob); print('문자열',len(blob),'남음',left); assert left>=0
    put(free,blob); free+=len(blob)
put(S0,b'\0'*(END-S0)); put(S0,code); put(EXT,xt)
exec(open('src/staff.py',encoding='utf8').read())
TP=list(range(0x60ab4c8,0x60ab8c4,4))+[0x60ab8c4]; bad=[]
for p in TP:
    a=i32(p); t=TALK.get(a,TALK.get(a-1))
    if t is None: t=NM.get(a) or ('델리 칼베스' if a==0x6068360 else None)
    if t is None: bad.append((hex(p),hex(a))); continue
    ls=wrap(t,32)
    if len(ls)>2: bad.append((hex(a-B),t,ls))
    place(encT('\n'.join(ls)),[p])
nn=0
for a,t in NM.items():
    if a not in PT: continue
    e=encN(t); r=len(s0(a)); r+=4-r%4
    if not S0<=a<END and len(e)<r: put(a,e.ljust(r,b'\0')); continue
    q=[p for p in PT[a] if not TP[0]<=p<=TP[-1]]
    if q:
        place(e,q); nn+=len(q)
        if len(q)==len(PT[a]): hole(a,r)
for p in range(0x60aa580,0x60ab4c8,4):   # 쓰지 않는 번호 이름(세 자리 숫자)
    if re.fullmatch(rb'\d{3}',s0(i32(p)) if B<=i32(p)<B+len(b) else b''): place(b'---',[p])
# 메시지: 제자리에 들어가면 제자리
def inplace(ps,e):
    a=i32(ps[0]); room=len(s0(a)); room=room+4-(room%4)
    if len(e)<room and not S0<=a<END: put(a,e.ljust(room,b'\0'))
    else:
        place(e,ps); hole(a,room)
DT=set()
for (k,a),t in MSG.items():
    t=t.replace('\\n','\n').replace('\\f','\f')
    if k=='C': 
        ps=[0x60961d4-a[1]*4 if a[0]=='T' else 0x609b090+a[1]*4]
        inplace(ps,encT(t))
    elif k=='P':
        ps=[int(x,16) for x in a.split(',')]
        if a in CP: inplace(ps,encT(t))
        else: DT|=set(HG(t))|{c for c in t if c in SYM}; inplace(ps,encN(t))
    else:
        r=len(s0(a)); room=r+4-r%4; e=encT(t)
        if len(e)<room: put(a,e.ljust(room,b'\0'))
        else:
            assert a in PT,hex(a); place(e,PT[a]); hole(a,room)
place_all()
RP={p for ps in REQ.values() for p in ps}   # 빈자리로 쓴 곳을 아직 가리키는 다른 포인터가 없는지
for o in range(0,len(b)-3,4):
    v=int.from_bytes(b[o:o+4],'big')
    if o+B not in RP and v not in (0x60aa578,0x609afbc) and any(a<=v<a+r for a,r in HO): print('주의: 빈자리 참조',hex(o+B),hex(v),s0(v))
# 색 이름(지도 메시지 %s)
for a in (0x6048440,0x6048444,0x6048448,0x604844c):
    c={'青':'청','赤':'적','緑':'녹','黄':'황'}[s0(a).decode('cp932')]; put(a,KC[c]); DT.add(c)
# ---------- D 글자표
f=bytearray(open('work/fs/SYS/FONT.DAT','rb').read()); t1=scan(f)[1]; DT|=set('０１２３４５６７８９'); DL=sorted(DT); print('지도 글자',len(DL)); assert len(DL)<=K0-16
D=idx(f,t1).copy(); D0=D.copy(); D[K0//16*16:,:]=np.where((np.arange(D.shape[1])//16+np.arange(K0//16*16,D.shape[0])[:,None]//16*16>=K0)&(np.arange(K0//16*16,D.shape[0])[:,None]//16*16+np.arange(D.shape[1])//16<K0+NSB),0,D[K0//16*16:,:]); OLD=OB[0x6098654-B:0x6098654-B+448].decode('cp932','replace')
for i,c in enumerate(DL):
    k=16+i; put(0x6098654+k*2,KC[c] if c in KC else c.encode('cp932')); D[k//16*16:k//16*16+16,k%16*16:k%16*16+16]=glyph('g14',c,16,16,0,0) if c in KC else D0[(o:=OLD.index(c))//16*16:o//16*16+16,o%16*16:o%16*16+16]
def pack4(f,t,D): f[t['po']:t['po']+t['ww']*2*t['h']]=(D[:,0::2]|D[:,1::2]<<4).astype(np.uint8).tobytes()
pack4(f,t1,D); FILES['SYS/FONT.DAT']=f
boot_fix.apply(b); FILES['0.BIN']=b
print('글자',len(SY),'이름',N12,'반칸',len(HF),'코드',len(code),'남은 문자열',END-free,'이름포인터',nn); print('확인',bad)
if os.path.exists('src/img.py'): exec(open('src/img.py',encoding='utf8').read())
# ---------- 디스크 쓰기
def write(out):
    assert os.path.basename(out) not in ['t%d.bin'%i for i in range(2,28)],'음악 트랙 이름과 겹침'
    if os.path.exists(out): assert os.stat(out).st_nlink==1,'원본과 연결된 파일'
    src=[p for p in glob.glob('rom/*Track 01*.bin') if 'Korean' not in p][0]
    if not os.path.exists(out) or os.path.getsize(out)!=os.path.getsize(src): shutil.copyfile(src,out)
    D=Disc(src); fs={n:(l,z) for n,l,z,_,_ in D.files()}
    with open(out,'r+b') as g:
        for n,x in FILES.items():
            l,z=fs[n]; assert len(x)==z,(n,len(x),z)
            x=bytes(x).ljust((z+2047)//2048*2048,b'\0'); k=len(x)//2048
            g.seek(l*2352); S=np.frombuffer(g.read(k*2352),np.uint8).reshape(k,2352).copy()
            S[:,16:2064]=np.frombuffer(x,np.uint8).reshape(k,2048); edc.fix(S); g.seek(l*2352); g.write(S.tobytes())
if __name__=='__main__' and len(sys.argv)>1: write(sys.argv[1])
if len(sys.argv)>1:
    open('work/krd/0.new','wb').write(bytes(b)); open('work/krd/f.new','wb').write(bytes(data))
