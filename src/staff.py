# 스태프롤 한글화 (build.py 안에서 exec): 전용 글꼴(UFONT.DAT 다섯째 그림)과 글을 바꿈
STF='''총괄 프로듀서
마니와 에이사쿠
프로듀서
우시무라 노리히코
아사누마 마코토
디렉터
카미자와 아츠시
게임 기획
마나카 테츠야
츠루나가 코지
우마구치 아오
오쿠보 쇼고
요코세 사치코
스즈키 히로히사
키마타 카즈미츠
프로그램
고토 토시오
키무라 코지
토사키 요시히로
우메하라 타다시
오쿠보 쇼고
마나카 테츠야
히노 아키히로
사토 히데히로
쿼프
안도 미유키
뮤시안
음악
시모다이라 후토시
다나카 차키
기타
이와타 아키히로
후쿠시마 토시유키
추가 베이스
나카무라 신이치로
믹싱
야스카와 고로
그래픽 디자인
츠루나가 코지
키마타 카즈미츠
요코세 사치코
스즈키 히로히사
카미야 준이치
카미자와 아츠시
아포!
게임 밸런스
뱅가드
타이틀 로고
패키지 디자인
레이업
고마운 분들
타케우치 테츠야
에리타테
미야타케
카와모토
나카하시 아츠시
다이텐
도이츠 진
나카지마 테츠로
재팬 아트 미디어
반다이'''.split('\n')
_o=s0(0x6097660).split(b'\n'); _k=[i for i,l in enumerate(_o) if l.strip()]; assert len(_k)==len(STF),(len(_k),len(STF))
_c=sorted(set(''.join(STF))-{' '}); assert len(_c)<=127; print('스태프롤 글자',len(_c))
_e=lambda s:bytes(0x20 if c==' ' else 0x21+_c.index(c) for c in s)
for i,s in zip(_k,STF): _o[i]=(b'\t' if _o[i][:1]==b'\t' else b'')+_e(s)
ST_T=0x60974e4; ST_X=ST_T+4*(len(_c)+1); _x=b'\n'.join(_o)+b'\0'; assert ST_X+len(_x)<=0x6097a88
put(ST_T,b'\0'*(0x6097a88-ST_T)); put(ST_T,bytes((0,0,5,16))+b''.join(bytes(((i+1)%16*16,(i+1)//16*16,8 if c in '!' else 15,16)) for i,c in enumerate(_c))); put(ST_X,_x)
patch(0x602e868,0x60974e4,ST_T); patch(0x602e870,0x6097464,ST_T-0x80); patch(0x605c144,0x60a0b58,ST_T); patch(0x602e94c,0x6097660,ST_X)
ops(0x602e79c,'e27e','e2ff'); ops(0x605c100,'e15e','e1%02x'%len(_c))
hole(0x60a0b58,380); hole((ST_X+len(_x)+3)&~3,(0x6097a88-ST_X-len(_x)-4)&~3)
_u=FILES['SYS/UFONT.DAT']; _t=scan(_u)[4]; from tim import pal as _pal
_P=_pal(_u,_t).astype(int); _g=_P[:,1]*2-_P[:,0]-_P[:,2]; _D=np.zeros((_t['h'],_t['w']),np.uint8); _r=[int(k) for k in set(idx(_u,_t).ravel().tolist()) if k]; _hi=max(_r,key=lambda k:_g[k])
_F=ImageFont.truetype('SeoulHangangEB.ttf',56)
for i,c in enumerate(_c):
    m=Image.new('L',(64,64)); ImageDraw.Draw(m).text((2 if c!='!' else 0,2),c,255,font=_F); a=np.asarray(m.resize((16,16),Image.BOX),float)/255; a[:,15]=0
    q=np.abs(a[...,None]*_P[_hi][1]-np.array([0]+[_P[k][1] for k in _r])).argmin(-1); y,x=(i+1)//16*16,(i+1)%16*16; _D[y:y+16,x:x+16]=np.array([0]+_r,np.uint8)[q]
_u[_t['po']:_t['po']+_t['ww']*2*_t['h']]=(_D[:,0::2]|_D[:,1::2]<<4).astype(np.uint8).tobytes()
Image.fromarray(_P[_D].astype(np.uint8)).save('work/png/staff.png')
