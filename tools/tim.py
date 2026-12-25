import struct,sys,glob,os
import numpy as np
from PIL import Image
def parse(b,o):
    """TIM -> dict 또는 None"""
    if b[o:o+4]!=b'\x10\0\0\0' or o+20>len(b): return None
    f,=struct.unpack('<I',b[o+4:o+8])
    if f&~0xf or f&7>4: return None
    m=f&7; p=o+8; cl=None; r=dict(o=o,mode=m,flag=f)
    if f&8:
        n,x,y,w,h=struct.unpack('<IHHHH',b[p:p+12])
        if n!=12+w*h*2 or n>0x2100 or p+n>len(b): return None
        r.update(co=p+12,cw=w,ch=h,cx=x,cy=y); p+=n
    if p+12>len(b): return None
    n,x,y,w,h=struct.unpack('<IHHHH',b[p:p+12])
    if not w or not h or w>1024 or h>1024 or n<12+w*h*2-4 or n>12+w*h*2+4 or p+12+w*h*2>len(b): return None
    r.update(po=p+12,ww=w,h=h,x=x,y=y,end=p+n,w=w*{0:4,1:2}.get(m,1)); return r
def scan(b):
    out=[];o=0
    while True:
        o=b.find(b'\x10\0\0\0',o)
        if o<0: break
        t=parse(b,o)
        if t: out.append(t); o=max(o+4,t['end']&~3)
        else: o+=4 if o%4==0 else 1
    return out
def pal(b,t,i=0):
    n=16 if t['mode']==0 else 256
    c=np.frombuffer(b[t['co']+i*n*2:t['co']+(i+1)*n*2],'<u2').astype(int)
    return np.stack([(c&31)*255//31,(c>>5&31)*255//31,(c>>10&31)*255//31],-1).astype(np.uint8)
def idx(b,t):
    d=np.frombuffer(b[t['po']:t['po']+t['ww']*t['h']*2],np.uint8).reshape(t['h'],-1)
    if t['mode']==0: d=np.stack([d&15,d>>4],-1).reshape(t['h'],-1)
    return d
def img(b,t,i=0):
    if t['mode']==2:
        c=np.frombuffer(b[t['po']:t['po']+t['ww']*t['h']*2],'<u2').astype(int).reshape(t['h'],-1); return np.stack([(c&31)*8,(c>>5&31)*8,(c>>10&31)*8],-1).astype(np.uint8)
    d=idx(b,t)
    if 'co' not in t: 
        g=d*(17 if t['mode']==0 else 1); return np.stack([g]*3,-1).astype(np.uint8)
    P=pal(b,t,i); 
    if len(P)<256: P=np.vstack([P,np.zeros((256-len(P),3),np.uint8)])
    return P[d]
if __name__=='__main__':
    for f in sorted(glob.glob('work/fs/*/*.DAT')):
        b=open(f,'rb').read(); T=scan(b); from collections import Counter
        print(f.replace('\\','/')[8:],len(b),len(T),Counter((t['mode'],t['w'],t['h'],t.get('ch')) for t in T).most_common(8), 'cover',sum(t['end']-t['o'] for t in T))
