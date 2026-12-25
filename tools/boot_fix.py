import struct
def apply(b,base=0x6004000,cave=0x608bf00):
    """SGL 초기화 경쟁 방지 지연 (0x6082be8 의 호출 대상을 지연 코드로)"""
    def put(a,x): b[a-base:a-base+len(x)]=x
    assert b[0x6082c74-base:0x6082c78-base]==bytes.fromhex('0608ccf8') and not any(b[cave-base:cave-base+0x20])
    put(cave,struct.pack('>8H',0xD002,0x4010,0x8BFD,0xD002,0x402B,0x0009,0,0)[:12]+struct.pack('>II',0x8000,0x0608ccf8))
    put(0x6082c74,struct.pack('>I',cave))
