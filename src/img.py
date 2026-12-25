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
MENU={160:'이동 공격 포격 특수 발진 보급 방위 강하',176:'자폭 NT 변형 기지 독 쏘아올림 발사 출격',192:'교환 장비 원격 상황표 유닛표 시스템 미니맵 우주',208:'달 지구 저장 전체보급 예 아니오 점령표 유닛'}
def cell(x,y,s,w=32,h=16,c=1):
    if len(s)==1 or len(s)==2: m=bits('g14',s,16)
    elif len(s)==3: m=bits('c12',s,10)
    else: m=bits('c12',s,8)
    assert m.shape[1]<=w and m.shape[0]<=h,(s,m.shape)
    D[y:y+h,x:x+w]=0; yy=y+(h-m.shape[0]+1)//2; xx=x+(w-m.shape[1])//2; D[yy:yy+m.shape[0],xx:xx+m.shape[1]][m>0]=c
for y,s in MENU.items():
    for i,w in enumerate(s.split()):
        if w!='NT': cell(i*32,y,w)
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
0093 5th 루나|역습의 샤아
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
F.C.60 신주쿠|건담 대 건담
F.C.60 기아나 고지|데빌 포위망 돌파
F.C.60 란타우 섬|사천왕 강습
F.C.60 네오재팬|출격 건담 연합
AC195 뉴에드워즈|유혈로 가는 시나리오
AC195 생크 킹덤|생크 킹덤 공방전
AC195 리브라|격돌하는 우주'''.split('\n')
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
D[0:13,12:200]=bk; m=bits('g11','소츠 에이전시·선라이즈'); D[1:1+m.shape[0],13:13+m.shape[1]][m>0]=wi; pack4(f,t,D)
t=T[4]; px=np.frombuffer(bytes(f[t['po']:t['po']+t['ww']*2*t['h']]),'<u2').reshape(t['h'],-1).copy(); bg=px[120,200]
sm=smooth('SeoulHangangEB.ttf',13,'SD건담 G센추리 S',.6); W=Image.new('L',(sm.width+16,sm.height+16)); W.paste(sm,(8,8)); from PIL import ImageFilter
o=down(W.filter(ImageFilter.MaxFilter(9))); a=down(W)[...,None]; rgb=np.array((28,52,120.))*(1-a)+np.array((255,250,225.))*a; c=(rgb/8.23).astype(int)
v=(c[...,0]|c[...,1]<<5|c[...,2]<<10).astype('<u2')|(px[70,20]&0x8000); h,w=v.shape; TX,TY=138,92; assert TX+w<=248 and TY+h<=126,(w,h)
r=px[TY:TY+h,TX:TX+w]; r[o>.4]=v[o>.4]; f[t['po']:t['po']+t['ww']*2*t['h']]=px.tobytes(); FILES['CG/TITLE.DAT']=f
# ---------- 오프닝 동영상(자막은 src/movie.py 가 미리 만들어 둠)
if os.path.exists('work/krd/OP1.CPK'): FILES['CG/OP1.CPK']=open('work/krd/OP1.CPK','rb').read()
