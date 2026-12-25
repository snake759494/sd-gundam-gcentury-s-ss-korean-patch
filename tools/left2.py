# 빌드 결과에 그대로 남은 일본어 문자열(제어문자 섞인 것 포함). 포인터로 가리켜지는 것만.
import re
o=open('work/fs/0.BIN','rb').read(); n=open('work/krd/0.new','rb').read(); B=0x6004000
P={}
for i in range(0,len(n)-3,2):
    v=int.from_bytes(n[i:i+4],'big')
    if B<=v<B+len(n): P.setdefault(v,[]).append(i+B)
for v in sorted(P):
    a=v-B; e=n.find(b'\0',a); s=n[a:e]
    if not 2<=len(s)<400 or s!=o[a:e]: continue
    try: t=s.decode('cp932')
    except: continue
    if any(ord(c)<0x20 and c not in '\n\f\r\t' for c in t): continue
    if any('぀'<=c<='ヿ' or '一'<=c<='鿿' or 'ｦ'<=c<='ﾟ' for c in t): print(hex(v),[hex(x) for x in P[v][:4]],repr(t))
