# 빌드된 0.BIN 에서 참조되는데 아직 일본어인 문자열
import sys,struct,re; sys.path[:0]=['tools','src']; sys.argv=['x']
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('src/build.py',encoding='utf8').read().split("# ---------- 디스크 쓰기")[0])
n=len(b); P={}
for o in range(0,n-3,4):
    v=int.from_bytes(b[o:o+4],'big')
    if B<=v<B+n: P.setdefault(v,[]).append(o+B)
for a in sorted(P):
    e=bytes(b).find(b'\0',a-B); s=bytes(b[a-B:e])
    if not 2<=len(s)<=80: continue
    if any(0x94<=c<=0x9e for c in s): continue
    k=sum(0xa6<=c<=0xdf for c in s)
    try: t=s.decode('cp932')
    except: continue
    if all(' '<=c or c in '\n\r' for c in t) and any(ord(c)>127 for c in t): print(hex(a),t.replace('\n','|'),[hex(x) for x in P[a]][:4])
