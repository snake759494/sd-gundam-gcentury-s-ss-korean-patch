import sys; sys.path.insert(0,'tools')
from ext import *
R=[(0x6062980,0x6062a34),(0x6068380,0x606a1ec),(0x609ac00,0x609b060),(0x60aa300,0x60aa580)]
def pool(a,e):
    r=[]
    while a<e:
        o=a-B
        if b[o]==0: a+=4; continue
        n=b.find(b'\0',o); r.append((a,b[o:n])); a=(B+n+4)&~3
    return r
if __name__=='__main__':
    import unicodedata
    U_={l.split('|')[0] for l in open('work/un.txt',encoding='utf8')}; P=cand()
    print(' '.join(f'{a&0xffffff:x}:{unicodedata.normalize("NFKC",ud(s)).replace(" ","_")}{"" if a in P else "!"}' for x in R for a,s in pool(*x) if f'{a:x}' not in U_))
    print(sum(len(pool(*x)) for x in R))
