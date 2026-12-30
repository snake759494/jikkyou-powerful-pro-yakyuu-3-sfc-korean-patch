"""석세스 스크립트 선형 해독. 주소: 89뱅크 8000~FFFF, AF뱅크는 0000~7FFF 로 표기"""
from lists import rom
ARG={**{i:2 for i in range(0x50,0x5f)},0x03:2,0x04:2,0x05:2,0x08:2,0x0a:1,0x0b:5,0x0c:6,0x0d:5,0x0e:6,0x11:1,0x1c:2,0x1e:2,0x20:1,0x26:1,0x28:3,0x29:4,0x2a:3,0x2b:4,0x2c:3,0x2d:4,0x2e:5,0x2f:6,0x30:4,0x33:1,0x34:1,0x35:2,0x37:2,0x3f:3,0x40:6,0x41:4,0x42:4,0x43:5,0x44:6,0x49:1,0x4c:2}
TGT={0x05:0,0x08:0,0x0b:3,0x0c:4,0x0d:3,0x0e:4,0x2e:3,0x2f:4,0x37:0,0x3f:1,0x40:4,0x43:3,0x44:4}
def off(a): return 9*0x8000+(a&0x7fff) if a>=0x8000 else 0x2f*0x8000+a
def sweep(a,end):
    r=[]
    while a<end:
        if a in(0xc03,0xc1f): r.append((a,'?',b''));a+=8;continue   # 이름 가리킴 표
        o=off(a);c=rom[o]
        if c>=0x80: r.append((a,'t',rom[o:o+2]));a+=2
        elif c<0x5f: n=ARG.get(c,0);r.append((a,c,rom[o+1:o+1+n]));a+=1+n
        else: r.append((a,'?',rom[o:o+1]));a+=1
    return r
def show(r):
    s=''
    for a,k,b in r:
        if k=='t':
            try: s+=b.decode('cp932')
            except: s+='{%s}'%b.hex()
        elif k=='?': s+='<??%s>'%b.hex()
        else: s+='<%02x%s>'%(k,' '+b.hex() if b else '')
        if k in(0x02,0x09,0x05,0x06): s+='\n%04x '%(a+1+len(b))
    return s
if __name__=='__main__':
    import sys;sys.stdout.reconfigure(encoding='utf-8')
    a,b=int(sys.argv[1],16),int(sys.argv[2],16);print('%04x '%a+show(sweep(a,b)))
