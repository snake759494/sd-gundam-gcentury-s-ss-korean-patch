import struct,re
def chunks(s):
    r={}; p=s.find(b'YSS')
    i=p+0x14 if False else s.find(b'CART')
    while i<len(s)-12:
        n=s[i:i+4]; v,z=struct.unpack('<II',s[i+4:i+12]); r[n.decode('latin1').strip()]=(i+12,z,v); i+=12+z
        if not re.match(rb'[A-Z0-9 ]{4}',s[i:i+4]): break
    return r
