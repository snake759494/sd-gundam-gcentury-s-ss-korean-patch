import sys
from capstone import *
BASE=0x6004000
b=open('work/fs/0.BIN','rb').read()
def dis(a,n,b=b,base=BASE):
    md=Cs(CS_ARCH_SH,CS_MODE_BIG_ENDIAN|CS_MODE_SH2); o=a-base
    while o<a-base+n:
        r=list(md.disasm(b[o:o+2],base+o))
        t=f'{r[0].mnemonic} {r[0].op_str}' if r else '??'
        w=int.from_bytes(b[o:o+2],'big')
        if w>>12==0xd: 
            p=((base+o)&~3)+4+(w&255)*4; t+=f' ; [{p:x}]={int.from_bytes(b[p-base:p-base+4],"big"):x}'
        if w>>12==0x9:
            p=base+o+4+(w&255)*2; t+=f' ; ={int.from_bytes(b[p-base:p-base+2],"big"):x}'
        print(f'{base+o:07x} {w:04x} {t}'); o+=2
if __name__=='__main__': dis(int(sys.argv[1],16),int(sys.argv[2],16))
