# MODE1 섹터 EDC/ECC 재계산
import numpy as np
_e=[]
for i in range(256):
    x=i
    for _ in range(8): x=(x>>1)^(0xD8018001 if x&1 else 0)
    _e.append(x)
_f=[0]*256;_b=[0]*256
for i in range(256):
    j=(i<<1)^(0x11d if i&0x80 else 0); _f[i]=j&255; _b[i^(j&255)]=i
F=np.array(_f,np.uint8); B=np.array(_b,np.uint8); E=np.array(_e,np.uint32)
def fix(S):
    """S: (n,2352) uint8 배열을 제자리에서 고침"""
    n=len(S); e=np.zeros(n,np.uint32)
    for i in range(0x810): e=E[(e^S[:,i])&255]^(e>>8)
    for k in range(4): S[:,0x810+k]=(e>>(8*k))&255
    S[:,0x814:0x81c]=0
    def p(mj,mn,mm,mi,src,dst):
        sz=mj*mn
        for j in range(mj):
            ix=(j>>1)*mm+(j&1); a=np.zeros(n,np.uint8); b=a.copy()
            for _ in range(mn):
                t=S[:,12+ix]; ix+=mi
                if ix>=sz: ix-=sz
                a=F[a^t]; b=b^t
                pass
            a=B[F[a]^b]; S[:,dst+j]=a; S[:,dst+j+mj]=a^b
    p(86,24,2,86,0,0x81c); p(52,43,86,88,0,0x8c8)
