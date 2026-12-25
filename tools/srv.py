# 창 없는 새턴 서버. 사용: srv.py cue 포트 ; 명령은 c.py
import sys,socket,os,math; sys.path.insert(0,'tools')
from ret import *
from yss import chunks
import ctypes; k=ctypes.windll.kernel32; k.GetCurrentProcess.restype=ctypes.c_void_p; k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()),0x8000)
e=Emu(W+sys.argv[1]); s=socket.socket(); s.bind(('127.0.0.1',int(sys.argv[2]))); s.listen(1); s.settimeout(1500)
MB={'S':'start','U':'up','D':'down','L':'left','R':'right','A':'b','B':'a','C':'r','X':'y','Y':'x','Z':'l','1':'l2','2':'r2'}
while True:
    try: c,_=s.accept()
    except TimeoutError: break
    b=c.recv(65536).decode(); ims=[]; out=[]
    if b=='quit': c.send(b'bye'); break
    try:
        for t in b.split()[1:]:
            if t.isdigit(): e.run(int(t))
            elif t=='!': ims.append(e.shot().resize((320,224)))
            elif t[:2]=='f:': e.shot().save('work/png/'+t[2:]+'.png')
            elif t[:2]=='s:': open('work/st/'+t[2:],'wb').write(e.state())
            elif t[:2]=='l:': e.run(2); e.load(open('work/st/'+t[2:],'rb').read())
            elif t[:2]=='h:': e.run(int(t[2]),' '.join(MB[x] for x in t[3:]))
            elif t[:2]=='m:': open('work/st/'+t[2:],'wb').write(bytes(e.mem(2)))
            elif t[:2]=='g:':   # 지도 커서를 x,y 로
                X,Y=map(int,t[2:].split(','))
                for _ in range(90):
                    d=e.state(); o=chunks(d)['OTHR'][0]+0x10000+0xdd010; x,y=d[o],d[o+2]
                    if x==X and y==Y: break
                    e.press('right' if x<X else 'left' if x>X else 'down' if y<Y else 'up',hold=2); e.run(8)
            elif t[:2]=='w:':
                a,v=t[2:].split('='); m=e.mem(2); 
                for i,x in enumerate(bytes.fromhex(v)): m[(int(a,16)+i)]=x
            else:
                k,_,n=t.partition('*'); k,_,h=k.partition('@')
                for _ in range(int(n or 1)): e.press(' '.join(MB[x] for x in k),hold=int(h or 4))
        if ims:
            C_=4; r=Image.new('RGB',(C_*322,math.ceil(len(ims)/C_)*226),(255,0,255))
            for i,m in enumerate(ims): r.paste(m,(i%C_*322,i//C_*226))
            r.save('work/png/'+b.split()[0]+'.png')
        out.append('ok')
    except Exception as x: out.append(repr(x))
    try: c.send(' '.join(out).encode()); c.close()
    except OSError: pass
