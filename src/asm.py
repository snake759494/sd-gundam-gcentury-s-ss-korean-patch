# 아주 작은 SH-2 어셈블러: 한 줄 한 명령, '이름:' 표식, '=값' 은 32비트 상수풀
import re,struct
R=lambda s:15 if s=='sp' else int(s[1:])
def num(s,L):
    s=s.strip()
    return L[s] if s in L else int(s,0)
D1={'rts':0x000b,'nop':0x0009,'clrt':0x0008}
N1={'shll':0x4000,'shlr':0x4001,'shll2':0x4008,'shlr2':0x4009,'shll8':0x4018,'shlr8':0x4019,'shll16':0x4028,'shlr16':0x4029,'shar':0x4021,'shal':0x4020,'dt':0x4010,'movt':0x0029,'cmp/pl':0x4015,'cmp/pz':0x4011}
N2={'add':0x300c,'sub':0x3008,'and':0x2009,'or':0x200b,'xor':0x200a,'tst':0x2008,'cmp/eq':0x3000,'cmp/hs':0x3002,'cmp/ge':0x3003,'cmp/hi':0x3006,'cmp/gt':0x3007,'extu.b':0x600c,'extu.w':0x600d,'exts.b':0x600e,'exts.w':0x600f,'neg':0x600b,'not':0x6007,'muls.w':0x200f,'mulu.w':0x200e,'mul.l':0x0007,'mov':0x6003}
BR={'bt':0x8900,'bf':0x8b00,'bt/s':0x8d00,'bf/s':0x8f00}
def asm(src,base,ext={}):
    ls=[]
    for l in src.split('\n'):
        l=l.split(';')[0].strip()
        if l: ls.append(l)
    items=[];pool=[];
    def flush():
        items.append(('pool',list(dict.fromkeys(pool)))); pool.clear()
    for l in ls:
        if l.endswith(':'): items.append(('lab',l[:-1])); continue
        if l=='.pool': flush(); continue
        m=re.search(r'=([\w+]+)',l)
        if m and l.startswith('mov.l'): pool.append(m[1])
        items.append(('op',l))
    flush()
    L=dict(ext); P=[]
    for ps in (0,1):
        a=base; out=bytearray(); np=0
        def w(x): out.extend(struct.pack('>H',x&0xffff))
        pls=P; newP=[]; k=0
        for t,x in items:
            a=base+len(out)
            if t=='lab': L[x]=a; continue
            if t=='pool':
                if a&2 and x: w(9); a+=2
                d={}
                for s in x:
                    d[s]=base+len(out)
                    if s.startswith('w!'): pass
                    v=sum(num(q,L) if (q in L or re.match(r'-?(0x|\d)',q)) else 0 for q in s.split('+')) if ps==0 else sum(num(q,L) for q in s.split('+'))
                    out.extend(struct.pack('>I',v&0xffffffff))
                newP.append(d); k+=1; continue
            op,_,ar=x.partition(' '); ar=[]if not ar.strip() else [q.strip() for q in re.findall(r'@\([^)]*\)|[^,]+',ar) if q.strip()]
            if op=='.word': [w(num(q,L)) for q in ar]; continue
            if op=='.byte': out.extend(bytes(num(q,L)&255 for q in ar)); continue
            if op in D1: w(D1[op]); continue
            if op in('bra','bsr'): 
                d=(num(ar[0],L)-a-4)//2 if ps else 0; assert -2048<=d<2048,x; w((0xa000 if op=='bra' else 0xb000)|d&0xfff); continue
            if op in BR:
                d=(num(ar[0],L)-a-4)//2 if ps else 0; assert -128<=d<128,x; w(BR[op]|d&255); continue
            if op=='jmp': w(0x402b|R(ar[0][1:])<<8); continue
            if op=='jsr': w(0x400b|R(ar[0][1:])<<8); continue
            if op=='sts': w({'macl':0x001a,'mach':0x000a,'pr':0x002a}[ar[0]]|R(ar[1])<<8); continue
            if op=='sts.l': w(0x4f22 if ar[0]=='pr' else 0x4f12); continue
            if op=='lds.l': w(0x4f26 if ar[1]=='pr' else 0x4f16); continue
            if op in N1: w(N1[op]|R(ar[0])<<8); continue
            if op=='cmp/eq' and ar[0][0]=='#': assert ar[1]=='r0'; w(0x8800|num(ar[0][1:],L)&255); continue
            if op in('and','or','tst','xor') and ar[0][0]=='#': assert ar[1]=='r0'; w({'tst':0xc800,'and':0xc900,'xor':0xca00,'or':0xcb00}[op]|num(ar[0][1:],L)&255); continue
            if op in('add','mov') and ar[0][0]=='#':
                v=num(ar[0][1:],L); assert -128<=v<128,x; w((0x7000 if op=='add' else 0xe000)|R(ar[1])<<8|v&255); continue
            if op in N2: w(N2[op]|R(ar[1])<<8|R(ar[0])<<4); continue
            if op[:4]=='mov.':
                z={'b':0,'w':1,'l':2}[op[4]]; s,d=ar
                if s[0]=='=':
                    if ps: 
                        t=P[k][s[1:]]; q=(t-(a&~3)-4)//4; assert 0<=q<256,x
                    else: q=0
                    w(0xd000|R(d)<<8|q); continue
                rg=r'^(r\d+|sp)$'
                if re.match(rg,s):
                    n=R(s)
                    if d[:2]=='@-': w(0x2004+z|R(d[2:])<<8|n<<4)
                    elif d[:2]=='@(':
                        i,m=[q.strip() for q in d[2:-1].split(',')]
                        if i=='r0': w(0x0004+z|R(m)<<8|n<<4)
                        elif z==2: v=num(i,L); assert 0<=v<64; w(0x1000|R(m)<<8|n<<4|v//4)
                        else: assert n==0,x; v=num(i,L)>>z; assert v<16; w((0x8000|z<<8)|R(m)<<4|v)
                    else: w(0x2000+z|R(d[1:])<<8|n<<4)
                else:
                    n=R(d)
                    if s[-1]=='+': w(0x6004+z|n<<8|R(s[1:-1])<<4)
                    elif s[:2]=='@(':
                        i,m=[q.strip() for q in s[2:-1].split(',')]
                        if i=='r0': w(0x000c+z|n<<8|R(m)<<4)
                        elif z==2: v=num(i,L); assert 0<=v<64; w(0x5000|n<<8|R(m)<<4|v//4)
                        else: assert n==0,x; v=num(i,L)>>z; assert v<16; w((0x8400|z<<8)|R(m)<<4|v)
                    else: w(0x6000+z|n<<8|R(s[1:])<<4)
                continue
            raise ValueError(x)
        P=newP
    return bytes(out),L
