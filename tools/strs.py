# 0.BIN 의 널 종료 문자열 추출
import re
def strs(b):
    r=[];
    for m in re.finditer(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\r\n\t])+\0',b):
        s=m.group()[:-1]; a=m.start()
        try:t=s.decode('cp932')
        except:continue
        # 앞 바이트가 널이 아니면 4바이트 정렬 위치부터
        if b[a-1]!=0:
            k=(-a)%4
            try:t=s[k:].decode('cp932')
            except:continue
            a+=k
        j=[c for c in t if ord(c)>255]
        if not j: continue
        kan=[c for c in t if 0x3040<=ord(c)<0x3100 or ord(c)>=0xff00 or c in '、。・ー']
        try: lv1=all(c.encode('cp932')[0]<0x98 for c in j)
        except: lv1=False
        if (b[a-1]==0 and lv1 and len(j)>=1) or len(kan)>=2 and lv1: r.append((a,t))
    return r
if __name__=='__main__':
    b=open('work/fs/0.BIN','rb').read(); g=strs(b)
    with open('work/0bin.txt','w',encoding='utf8') as f:
        for a,t in g: f.write(f'{a:06x}|{t!r}\n')
    print(len(g))
