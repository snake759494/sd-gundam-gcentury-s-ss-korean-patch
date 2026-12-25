# 포인터가 가리키는 문자열 전부 추출 (UFONT 부호 또는 SJIS)
import struct
b=open('work/fs/0.BIN','rb').read(); B=0x6004000
U={1:'表',2:'順',3:'基',4:'台',5:'破',7:'通',8:'常',9:'全',0xb:'[同盟]',0xc:'[勝利]',0xd:'[条件]',0xe:'[司令]',0xf:'[飛行]',0x10:'[宇宙]',0x11:'[占領]',0x12:'[都市]',0x13:'[廃棄]',0x14:'[破壊]',0x15:'[通常]',0x16:'[全滅]',0x1a:'Ⅱ',0x1b:'Ⅲ',0x1c:'α',0x1d:'β',0x1e:'ν',0x1f:'旧'}
for i,c in enumerate('旧弾連剣粒散拡子砲主♥百式少小中大伍長軍曹尉佐将青赤緑黄合邦公帝国家'): U[0x7f+i]=c
for i,c in enumerate('官本拠地決定取消万能上水陸両固移動専用型性不可特殊球月面'): U[0xe0+i]=c
def ud(s):
    r=''
    for c in s:
        if c in U: r+=U[c]
        elif c==10: r+='\\n'
        elif 0x20<=c<0x7f: r+=chr(c)
        elif 0xa1<=c<=0xdf: r+=bytes([c]).decode('cp932')
        else: r+=f'<{c:02x}>'
    return r
def sj(s):
    """2바이트 전각이 든 SJIS 로 자연스러우면 문자열"""
    try: t=s.decode('cp932')
    except: return None
    return t
def cand():
    P={}
    for o in range(0,len(b)-3,2):
        v=struct.unpack_from('>I',b,o)[0]
        if B<=v<B+len(b) and (o%4==0): P.setdefault(v,[]).append(B+o)
    return P
