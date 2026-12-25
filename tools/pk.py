# 상태 파일 메모리 고치기: pk.py 원래 새이름 주소=16진 ...   (주소 602.. / 20...)
import sys; sys.path.insert(0,'tools')
from yss import *
def poke(a,b,P):
    d=bytearray(open('work/st/'+a,'rb').read()); o=chunks(bytes(d))['OTHR'][0]+0x10000
    for x in P:
        q,v=x.split('='); q=int(q,16); q=q-0x6000000 if q>=0x6000000 else q-0x200000+0x100000
        for i,c in enumerate(bytes.fromhex(v)): d[o+((q+i)^1)]=c
    open('work/st/'+b,'wb').write(d)
if __name__=='__main__': poke(sys.argv[1],sys.argv[2],sys.argv[3:])
