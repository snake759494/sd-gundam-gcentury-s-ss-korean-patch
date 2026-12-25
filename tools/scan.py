import re,sys
def scan(b,mn=2):
    r=[]
    for m in re.finditer(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\r\n])+',b):
        s=m.group()
        try:t=s.decode('cp932')
        except:continue
        if sum(1 for c in t if ord(c)>255)>=mn: r.append((m.start(),t))
    return r
if __name__=='__main__':
    for f in sys.argv[1:]:
        b=open(f,'rb').read(); g=[(a,t) for a,t in scan(b,3) if sum(0x3040<=ord(c)<0x3100 or c in '、。ー' for c in t)>=2 and len(t)<5000]
        print(f,len(b),len(g),[(hex(a),t[:30]) for a,t in g[:5]])
