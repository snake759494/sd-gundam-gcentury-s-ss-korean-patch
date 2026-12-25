import struct,glob,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Disc:
    def __init__(s,p): s.f=open(p,'rb')
    def sec(s,l,n=1):
        s.f.seek(l*2352); b=s.f.read(2352*n)
        return b''.join(b[i*2352+16:i*2352+2064] for i in range(n))
    def files(s):
        r=s.sec(16)[156:190]; out=[]
        def walk(l,sz,pre,doff):
            d=s.sec(l,(sz+2047)//2048); p=0
            while p<sz:
                n=d[p]
                if n==0: p=(p//2048+1)*2048; continue
                e,=struct.unpack('>I',d[p+6:p+10]); z,=struct.unpack('>I',d[p+14:p+18])
                nm=d[p+33:p+33+d[p+32]]
                if nm not in(b'\0',b'\1'):
                    nm=nm.decode('ascii','replace').split(';')[0]
                    if d[p+25]&2: walk(e,z,pre+nm+'/',0)
                    else: out.append((pre+nm,e,z,l,p))
                p+=n
        walk(struct.unpack('>I',r[6:10])[0],struct.unpack('>I',r[14:18])[0],'',0)
        return out
if __name__=='__main__':
    p=glob.glob(ROOT+'/rom/*Track 01*.bin')[0]; d=Disc(p); fs=d.files()
    print(d.sec(0)[:0x100])
    for n,l,z,_,_ in fs:
        q=ROOT+'/work/fs/'+n; os.makedirs(os.path.dirname(q),exist_ok=True)
        with open(q,'wb') as g: g.write(d.sec(l,(z+2047)//2048)[:z])
    for n,l,z,_,_ in sorted(fs,key=lambda x:x[1]): print(l,z,n)
