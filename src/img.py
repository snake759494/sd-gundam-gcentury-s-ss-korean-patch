# 이미지 글자 한글화 (build.py 안에서 exec; FILES 에 추가)
from tim import pal,img as timg
from collections import Counter
def rd(p): return bytearray(FILES[p]) if p in FILES else bytearray(open('work/fs/'+p,'rb').read())
JU=np.array([[c=='#' for c in r] for r in '''#########
....#....
...#.#...
.##...##.
#########
....#....
..#####..
.#.....#.
.#.....#.
..#####..'''.split('\n')],np.uint8)
def bits(f,s,pitch=None,gap=0):
    """비트맵 글꼴 한 줄 → 잉크만 남긴 0/1 배열. pitch 가 있으면 글자마다 그 간격으로"""
    if pitch is None: g=glyph(f,s,16*len(s)+16,20,1,1)
    else:
        g=np.zeros((20,pitch*len(s)+20),np.uint8)
        for i,c in enumerate(s): g[:,i*pitch:i*pitch+18]|=glyph(f,c,18,20,1,1)[:,:min(18,g.shape[1]-i*pitch)]
    y=np.flatnonzero(g.any(1)); x=np.flatnonzero(g.any(0)); return g[y[0]:y[-1]+1,x[0]:x[-1]+1]
def outl(m):
    o=np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8)
    for a in range(3):
        for c in range(3): o[a:a+m.shape[0],c:c+m.shape[1]]|=m
    return o
# ---------- SYS/FONT.DAT TIM0: 지도 메뉴·명령·계급
f=rd('SYS/FONT.DAT'); t0=scan(f)[0]; D=idx(f,t0).copy()
MENU={160:'이동 공격 포격 특수 발진 보급 방위 강하',176:'자폭 뉴타입 변형 기지 독 쏘아올림 발사 출격',192:'교환 장비 원격 상황표 유닛표 시스템 미니맵 우주',208:'달 지구 저장 전체보급 예 아니오 점령표 유닛'}
def cell(x,y,s,w=32,h=16,c=1):
    if len(s)==1 or len(s)==2: m=bits('g14',s,16)
    elif len(s)==3: m=bits('c12',s,10)
    else: m=bits('c12',s,8)
    assert m.shape[1]<=w and m.shape[0]<=h,(s,m.shape)
    D[y:y+h,x:x+w]=0; yy=y+(h-m.shape[0]+1)//2; xx=x+(w-m.shape[1])//2; D[yy:yy+m.shape[0],xx:xx+m.shape[1]][m>0]=c
for y,s in MENU.items():
    for i,w in enumerate(s.split()):
        cell(i*32,y,w)
_g=bits; bits=lambda f,s,p=None: _g('c12' if f=='g14' and s=='저장' else f,s,13 if s=='저장' and f=='g14' else p); cell(64+32,208-0,'   ') if 0 else None; cell(64,208,'저장'); bits=_g
cell(192,224,'불러오기'); cell(224,224,'계급'); cell(192,240,'격납고',c=15)
for y,s in ((120,'하사 중사 상사 소위 중위 대위 소령 중령 대령'),(132,'소장 중장 대장')):
    for i,w in enumerate(s.split()):
        m=bits('g9',w,11)
        if w[0]=='중': m=bits('g9','소'+w[1],11); q=np.zeros((max(10,m.shape[0]),m.shape[1]),np.uint8); q[:m.shape[0]]=m; q[:,:10]=0; q[:10,:9]=JU; m=q
        o=outl(m); x=i*24; D[y:y+12,x:x+24]=0
        assert o.shape[0]<=12 and o.shape[1]<=24,(w,o.shape); yy=y+(12-o.shape[0])//2; xx=x+(24-o.shape[1])//2
        r=D[yy:yy+o.shape[0],xx:xx+o.shape[1]]; r[o>0]=14; r[1:-1,1:-1][m>0]=1
pack4(f,t0,D); FILES['SYS/FONT.DAT']=f
# ---------- 외곽선 있는 매끈한 글자
def smooth(font,size,s,sp=0):
    F=ImageFont.truetype(font,size*4); i=Image.new('L',(size*4*(len(s)+2),size*8)); d=ImageDraw.Draw(i); x=size*2
    if sp:
        for c in s: d.text((x,size),c,255,font=F); x+=F.getlength(c)+sp*4
    else: d.text((x,size),s,255,font=F)
    return i.crop(i.getbbox())
def down(i,w=None,h=None):
    w=w or -(-i.width//4); h=h or -(-i.height//4); return np.asarray(i.resize((w,h),Image.BOX if (w,h)==(-(-i.width//4),-(-i.height//4)) else Image.LANCZOS),float)/255
def near(P,rgb): 
    q=P.astype(int); return np.array([[int(((q-c)**2).sum(1).argmin()) for c in r] for r in rgb],np.uint8)
# ---------- SYS/FLAG.DAT TIM1: 連合 / 青赤緑黄軍
f=rd('SYS/FLAG.DAT'); t=scan(f)[1]; D=idx(f,t).copy(); P=pal(f,t)
for c,x,y,w in (('연',120,88,33),('합',155,88,33),('청',0,120,34),('적',40,120,34),('녹',80,120,34),('황',120,120,33),('군',159,120,34)):
    old=D[y:y+32,x:x+w]; cn=[k for k,_ in Counter(old.ravel().tolist()).most_common() if P[k].max()>40]
    fill=P[max(cn[:6],key=lambda k:int(P[k].sum()))].astype(float); oc=P[next(k for k in cn if P[k].sum()<fill.sum()*.62)].astype(float)
    g=smooth('SeoulHangangEB.ttf',30,c).resize(((w-4)*4,28*4),Image.LANCZOS); big=Image.new('L',(w*4,32*4)); big.paste(g,(8,8))
    from PIL import ImageFilter
    ol=big.filter(ImageFilter.MaxFilter(15)); a=down(big,w,32)[...,None]; o=down(ol,w,32)[...,None]
    rgb=(oc*o*(1-a)+fill*a); q=near(P,rgb); D[y:y+32,x:x+w]=np.where(o[...,0]<.35,0,q)
f[t['po']:t['po']+t['ww']*2*t['h']]=D.tobytes(); FILES['SYS/FLAG.DAT']=f
# ---------- 영어 그림 글자
from PIL import ImageFilter
rng=np.random.RandomState(7)
def shear(i,k=.18):
    w=i.width+int(i.height*k)+4; return i.transform((w,i.height),Image.AFFINE,(1,k,-i.height*k,0,1,0),Image.BICUBIC)
def words(font,size,s,w,h,it=False,ol=15,sq=0,cy=0):
    """w×h 칸 가운데에 글자 → (글자 농도, 외곽 농도). 넘치면 가로만 줄임"""
    g=smooth(font,size,s,sq); g=shear(g) if it else g; m=w*4-24
    if g.width>m: g=g.resize((m,g.height),Image.LANCZOS)
    B4=Image.new('L',(w*4,h*4)); assert g.height<=h*4-8,(s,g.size,h); B4.paste(g,((w*4-g.width)//2,(h*4-g.height)//2+cy*4)); return down(B4,w,h),down(B4.filter(ImageFilter.MaxFilter(ol)),w,h)
# FLAG TIM1: 결과 화면 제목
f=FILES['SYS/FLAG.DAT']; t=scan(f)[1]; D=idx(f,t).copy(); P=pal(f,t)
for s,x,y,w,h,sz,oc in (('게임 오버',0,0,250,28,24,(100,0,255)),('계속하기',0,31,174,24,20,(120,20,130)),('종료',176,31,67,24,20,(120,10,90)),('승 리',0,55,188,30,25,(170,20,10)),('무승부',0,87,119,30,25,(100,0,255)),('스테이지',0,151,136,30,25,(100,0,255)),('클리어',0,183,141,31,25,(100,0,255)),('축하합니다!',0,215,250,38,30,(100,0,255))):
    a,o=words('SeoulHangangEB.ttf',sz,s,w,h,ol=13); a=a[...,None]; q=near(P,(np.array(oc,float)*(1-a)+255*a)); D[y:y+h,x:x+w]=np.where(o<.35,0,q)
f[t['po']:t['po']+t['ww']*2*t['h']]=D.tobytes(); FILES['SYS/FLAG.DAT']=f
# FLAG TIM0: 메뉴 단추(양피지 위 글자를 지우고 다시 씀)
def wipe(rgb,mask):
    """가린 곳을 같은 줄 둘레의 안 가린 점으로 메움"""
    out=rgb.copy(); h,w=mask.shape
    for y,x in zip(*np.nonzero(mask)):
        best=[]
        for dy in sorted(range(-h,h),key=abs):
            if abs(dy)>2 and best: break
            if 0<=y+dy<h:
                xs=np.flatnonzero(~mask[y+dy])
                if len(xs): xs=xs[np.argsort(np.abs(xs-x))[:6]]; best+=[(y+dy,k) for k in xs]
        k=best[rng.randint(len(best))]; out[y,x]=rgb[k]
    return out
t=scan(f)[0]; D=idx(f,t).copy(); P=pal(f,t)
for s,x,y,w,sz in (('시나리오 모드',128,0,127,19),('싱글 모드',128,32,127,19),('월드 모드',128,64,127,19),('센추리 모드',128,96,127,19),('저장',128,128,127,19),('불러오기',128,160,127,19),('액션 배틀',128,192,127,19),('오리지널 편성',0,128,127,19),('설정',0,160,127,19),('모드 선택',0,224,159,21)):
    h=31; r=P[D[y:y+h,x:x+w]].astype(int); m=(r[...,2]>r[...,1]-8)&(r[...,2]>70); m[:3]=m[-3:]=False; m[:,:2]=m[:,-2:]=False
    m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(5)))>0; m[:2]=m[-2:]=False
    bg=wipe(r,m); a,o=words('SeoulHangangEB.ttf',sz,s,w,h,it=True,ol=17); a=a[...,None]; o=o[...,None]; fc=np.linspace(255,225,h)[:,None,None]*np.array((1,1,.98))
    q=near(P,(bg*(1-o)+np.array((140,100,160.))*o)*(1-a)+fc*a); old=D[y:y+h,x:x+w]; c=m|(o[...,0]>.05); old[c]=q[c]
f[t['po']:t['po']+t['ww']*2*t['h']]=D.tobytes(); FILES['SYS/FLAG.DAT']=f
# DOCK: 격납고 간판
f=rd('SYS/DOCK.DAT'); T=scan(f)
for k,s,x1 in ((0,'기체 격납고',85),(1,'전함 격납고',85),(2,'기체 공장',98),(3,'전함 공장',98)):
    t=T[k]; D=idx(f,t).copy(); P=pal(f,t); x0,y0,y1=16,17,35; r=P[D[y0:y1,x0:x1]].astype(int); m=np.asarray(Image.fromarray(((r.min(-1)>105)*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)))>0
    bg=wipe(r,m) if (~m).any(1).all() else np.full_like(r,56); w,h=x1-x0,y1-y0; g=bits('g11',s); M=np.zeros((h,w),bool); yy=(h-g.shape[0])//2; xx=(w-g.shape[1])//2; M[yy:yy+g.shape[0],xx:xx+g.shape[1]]=g>0
    S=np.zeros((h,w),bool); S[1:,1:]=M[:-1,:-1]; gr=np.linspace(250,185,h)[:,None,None]*np.ones(3); c=np.where(M[...,None],gr,np.where(S[...,None],(20,20,24),bg)); old=D[y0:y1,x0:x1]; q=near(P,c); u=m|M|S; old[u]=q[u]
    f[t['po']:t['po']+t['ww']*2*t['h']]=D.tobytes()
FILES['SYS/DOCK.DAT']=f
# BTLCOM: START / PRESS START BUTTON / AUTO / MANU (두 팔레트가 같은 그림을 씀)
f=rd('BTL/BTLCOM.DAT'); T=scan(f); t=T[1]; D=idx(f,t).copy(); O=D.copy()
PB=pal(f,t).astype(int)
def metal(s,x,y,w,h,a,o):   # 원래 글자의 줄별 색(가장 밝은 쪽)을 그대로 씀
    R=O[y:y+h,x:x+w]; e=min((k for k,_ in Counter(R.ravel().tolist()).most_common(6) if k and PB[k][0]>PB[k][2]+25),key=lambda k:PB[k].sum()); D[y:y+h,x:x+w]=0; g=[]
    for l in R:
        c=[(k,n) for k,n in Counter(l.tolist()).items() if k not in (0,e)]; g.append(max(c,key=lambda v:v[1])[0] if c else None)
    v=[k for k in g if k is not None]; ys=np.flatnonzero(a.any(1)); n=ys[-1]-ys[0]+1
    q=D[y:y+h,x:x+w]; q[o>0]=e
    for l in ys: q[l][a[l]>0]=v[(l-ys[0])*len(v)//n]
a,o=words('SeoulHangangEB.ttf',20,'시작!',95,23,ol=9,sq=4); metal('',0,160,95,23,a>.45,o>.35)
m=bits('c12','스타트 버튼을 누르세요',10); o=outl(m); A2=np.zeros((14,127),bool); O2=A2.copy(); yy=(14-o.shape[0])//2; xx=(127-o.shape[1])//2; O2[yy:yy+o.shape[0],xx:xx+o.shape[1]]=o>0; A2[yy+1:yy+1+m.shape[0],xx+1:xx+1+m.shape[1]]=m>0; metal('',0,184,127,14,A2,O2)
pack4(f,t,D)
t=T[2]; D=idx(f,t).copy(); P=pal(f,t).astype(int)
for s,x in (('자동',71),('수동',110)):
    x0,x1,y0,y1=x,x+28,235,245; r=D[y0:y1,x0:x1]; wt=P[r].min(-1)>200; ds=(P[r].max(-1)<120)&(P[r].max(-1)-P[r].min(-1)<25); bgc=Counter(r[~wt&~ds].tolist()).most_common(1)[0][0]; W=Counter(r[wt].tolist()).most_common(1)[0][0]; K=Counter(r[ds].tolist()).most_common(1)[0][0]
    r[wt|ds]=bgc; m=bits('g9',s,11); hh,ww=m.shape; yy=(y1-y0-hh)//2; xx=(x1-x0-ww)//2; D[y0+yy+1:y0+yy+1+hh,x0+xx+1:x0+xx+1+ww][m>0]=K; D[y0+yy:y0+yy+hh,x0+xx:x0+xx+ww][m>0]=W
pack4(f,t,D); FILES['BTL/BTLCOM.DAT']=f
# FONT TIM0: 지도 화면 소형 라벨·턴 종료·UP/DOWN
f=FILES['SYS/FONT.DAT']; t0=scan(f)[0]; D=idx(f,t0).copy(); O=D.copy(); D[112:120,0:224]=0
HI,LO=[k for k,_ in Counter(O[113:119,0:64].ravel().tolist()).most_common(3) if k][:2]
if pal(f,t0)[HI].sum()<pal(f,t0)[LO].sum(): HI,LO=LO,HI
TB={}
def lab(c,s,x,y,w,hi=None,lo=None):
    D[y:y+8,x:x+w]=0
    G=[glyph('g7',ch,8,8,0,0) for ch in s]
    if w==13: M=np.hstack([np.delete(G[0],3,1)[:,:6],G[1][:,:7]])   # 13폭: 앞 글자의 4번째 세로줄을 빼서 한 점 간격으로 붙임
    else: M=np.hstack(G)
    u=np.zeros_like(M); u[1:]=M[:-1]; r=D[y:y+8,x:x+M.shape[1]]; r[(u>0)&(M==0)]=lo or LO; r[M>0]=hi or HI
    b[0x6097d1c-B+c*8:0x6097d1c-B+c*8+8]=struct.pack('>4H',x,y,w,8)
A=[int(k) for k,_ in Counter(O[113:119,112:128].ravel().tolist()).most_common(3) if k]; A.sort(key=lambda k:-int(pal(f,t0)[k].sum()))
for c,s,x in ((0,'점수',0),(1,'자금',16),(2,'수입',32),(3,'기술',48),(4,'기체',64),(5,'전함',80),(8,'레벨',96),(9,'에이스',200),(0xa,'에너지',128),(0xb,'추진',144),(0xc,'기보',160),(0xd,'전보',176),(0xe,'가능',112)):
    if c==9: lab(c,s,136,104,24,A[0],A[1] if len(A)>1 else None)
    elif c==0xe: lab(c,s,160,104,16)
    elif c==0xa: lab(c,s,112,112,24)   # (176~207,80~111)은 화살표 커서 그림이라 비워 둠
    else: lab(c,s,x,112,13 if c in (4,5) else 16)   # 기체·전함은 원본 폭 13(뒤 숫자가 테두리에 닿지 않게)
lab(0x115,'뉴타입',192,112,24)
assert bytes(b[0x6065be7-B:0x6065bea-B])==b'\x0b\x0b%'; put(0x6065be8,b'\r'); put(0x6065bfb,b' '); assert bytes(b[0x6065c09-B:0x6065c0d-B])==b'\x0b\t\t%',bytes(b[0x6065bf8-B:0x6065c10-B]); put(0x6065c0b,b'%d\0\0')   # 말풍선: 세 글자 라벨만큼 숫자를 왼쪽으로
for x,w,s in ((216,16,'업'),(232,23,'다운')):
    r=D[0:16,x:x+w]; PF=pal(f,t0).astype(int); red=PF[r][...,0]-PF[r][...,1]>90; wt=int(max(np.unique(r[(r>0)&~red]),key=lambda k:PF[k].sum())); dk=int(min(np.unique(r[(r>0)&~red]),key=lambda k:PF[k].sum()))
    rd_=int(Counter(r[red].tolist()).most_common(1)[0][0]); r[:]=0; c=w//2
    for y in range(16):
        k=(y if s=='업' else 15-y); hw=min(k,7) if k<8 else 3
        if 0<k<15: r[y,c-hw:c+hw]=rd_
    m=bits('g9',s,10); o=outl(m); yy=(16-o.shape[0])//2; xx=(w-o.shape[1])//2; q=r[yy:yy+o.shape[0],xx:xx+o.shape[1]]; q[o>0]=dk; q[1:-1,1:-1][m>0]=wt
for x,s in ((64,'종료'),(96,'턴')):
    r=O[100:112,x:x+32]; cc=[k for k,_ in Counter(r.ravel().tolist()).most_common() if k]; cc.sort(key=lambda k:-int(pal(f,t0)[k].sum())); m=bits('g11',s,14); o=outl(m); D[100:112,x:x+32]=0; h,w=o.shape
    if h>12: o=o[:12]; m=m[:11]; h=12
    yy=(12-h)//2; xx=x+(32-w-8 if s=='턴' else 0); q=D[100+yy:100+yy+h,xx:xx+w]; q[o>0]=cc[-1]; q[1:1+m.shape[0],1:-1][m[:h-1]>0]=cc[0]
pack4(f,t0,D); FILES['SYS/FONT.DAT']=f
# ---------- CG/ST.DAT: 스테이지 제목 39장
ST='''0079 오데사|오데사 작전 발동
0079 자브로|자브로의 격전
0079 솔로몬 공략편|솔로몬 공략전
0079 솔로몬 방어편|빛나는 우주
0079 아 바오아 쿠|성1호 작전
0079 오거스타|오거스타 강습
0079 사이드 6 외부 우주|사이드 6 돌입 작전
0079 사이드 6 콜로니 내부|주머니 속의 전쟁
0083 트링턴|건담 강탈
0083 킴벌라이트|열사의 추격전
0083 솔로몬 관함식|솔로몬의 악몽
0083 아일랜드 이즈|스타더스트 메모리
0087 대기권|대기권 돌입
0087 자브로|자브로의 바람
0087 킬리만자로|킬리만자로의 폭풍
0087 폰 브라운|문 어택
0088 제단의 문|우주의 소용돌이
0088 다카르|다카르 공방전
0088 더블린 퇴피편|떨어져 내린 하늘
0088 더블린 방어편|중력 아래의 플 투
0088 액시즈|액시즈의 전투
0093 피프스 루나|역습의 샤아
0093 루나 투|모략의 루나 투
0093 액시즈|액시즈 강탈 작전
0093 액시즈|최후의 대결
0123 프런티어 1 도렐 기습편|크로스본 뱅가드 강습
0123 프런티어 1 자비네 기습편|프런티어 1 제압 작전
0123 프런티어 사이드|철가면의 야망
0153 아티 지브롤터|지브롤터 공방
0153 카이라스 길리|전략 위성을 쳐라
0153 탐피코|거대 롤러 작전
0153 엔젤 헤일로|천사의 고리 위에서
미래세기 60 신주쿠|건담 대 건담
미래세기 60 기아나 고지|데빌 포위망 돌파
미래세기 60 란타우 섬|사천왕 강습
미래세기 60 네오재팬|출격 건담 연합
애프터 콜로니 195 뉴에드워즈|유혈로 가는 시나리오
애프터 콜로니 195 생크 킹덤|생크 킹덤 공방전
애프터 콜로니 195 리브라|격돌하는 우주'''.split('\n')
f=rd('CG/ST.DAT'); T=scan(f); assert len(ST)==39
for k,s in enumerate(ST):
    t=T[k*2+1]; P=pal(f,t).astype(int); L=P[:,0]; d=L[idx(f,t)]; bk=int(L.argmin()); m=d>100
    r=np.flatnonzero(m.sum(1)>1); g=[x for x in np.split(r,np.flatnonzero(np.diff(r)>2)+1) if len(x)>=6]; assert len(g)==2,(k,[(x[0],x[-1]) for x in g])
    O=np.zeros((t['h'],t['w']))
    for x,w,(fn,sz,sp) in zip(g,s.split('|'),(('SeoulHangangB.ttf',12,.6),('SeoulHangangEB.ttf',19,.4))):
        xs=np.flatnonzero(m[x[0]:x[-1]+1].sum(0)>0); xs=xs[xs>40]; cx=(xs[0]+xs[-1])/2; cy=(x[0]+x[-1])/2
        a=down(smooth(fn,sz,w,sp)); yy=round(cy-a.shape[0]/2+.5); xx=round(cx-a.shape[1]/2+.5); O[yy:yy+a.shape[0],xx:xx+a.shape[1]]=np.minimum(1,a*1.15)
    q=np.abs(O[...,None]*255-L).argmin(-1).astype(np.uint8); q[O<.12]=bk; pack4(f,t,q)
FILES['CG/ST.DAT']=f
# ---------- CG/TITLE.DAT: 저작권 줄 + 로고 아래 작은 한글 제목
f=rd('CG/TITLE.DAT'); T=scan(f); t=T[3]; D=idx(f,t).copy(); P=pal(f,t).astype(int); wi=int(P.sum(1).argmax()); bk=int(D[40,250])
D[0:13,12:200]=bk; m=bits('g11','소츠 에이전시·선라이즈'); D[1:1+m.shape[0],13:13+m.shape[1]][m>0]=wi
D[13:28,12:200]=bk; m=bits('g11','반다이 1998'); D[17:17+m.shape[0],13:13+m.shape[1]][m>0]=wi
r=D[44:76]; oc=[k for k,_ in Counter(r.ravel().tolist()).most_common() if k!=bk]; blue=max(oc[:4],key=lambda k:P[k][2]-P[k][0]); a,o=words('SeoulHangangEB.ttf',18,'스타트 버튼을 누르세요',224,28,ol=17); r[:]=bk; q=D[46:74,0:224]; q[o>.4]=blue; P_=P; mid=near(P,np.array((255,255,255.))*a[...,None]+P[blue]*(1-a[...,None])); q[a>.15]=mid[a>.15]; pack4(f,t,D)
t=T[4]; px=np.frombuffer(bytes(f[t['po']:t['po']+t['ww']*2*t['h']]),'<u2').reshape(t['h'],-1).copy(); bg=px[120,200]
sm=smooth('SeoulHangangEB.ttf',13,'SD건담 G센추리 S',.6); W=Image.new('L',(sm.width+16,sm.height+16)); W.paste(sm,(8,8)); from PIL import ImageFilter
o=down(W.filter(ImageFilter.MaxFilter(9))); a=down(W)[...,None]; rgb=np.array((28,52,120.))*(1-a)+np.array((255,250,225.))*a; c=(rgb/8.23).astype(int)
v=(c[...,0]|c[...,1]<<5|c[...,2]<<10).astype('<u2')|(px[70,20]&0x8000); h,w=v.shape; TX,TY=138,92; assert TX+w<=248 and TY+h<=126,(w,h)
r=px[TY:TY+h,TX:TX+w]; r[o>.4]=v[o>.4]; f[t['po']:t['po']+t['ww']*2*t['h']]=px.tobytes(); FILES['CG/TITLE.DAT']=f
# ---------- 오프닝 동영상(자막은 src/movie.py 가 미리 만들어 둠)
for n in ('OP1','ED1'):
    if os.path.exists(f'work/krd/{n}.CPK'): FILES[f'CG/{n}.CPK']=open(f'work/krd/{n}.CPK','rb').read()
    else: print('동영상 자막 없음',n)
