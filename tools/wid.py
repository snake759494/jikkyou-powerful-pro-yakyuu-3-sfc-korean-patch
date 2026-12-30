"""타일맵 조각(위젯): 뱅크8D(+8C). 주소는 0xBBAAAA"""
from lists import *
def w16(o): return rom[o]|rom[o+1]<<8
def L(a): return l2p(a>>16,a&0xffff)
def head(a):
    """-> (w,h,자료오프셋,길이)"""
    o=L(a);b=rom[o]
    if b&0x80: w=b&15;h=(b>>4)&7;return w,h,o+1,w*h*2
    return b//2,rom[o+1],o+2,(b//2)*rom[o+1]*2
def cells(a):
    w,h,o,n=head(a);return w,h,{(x,y):w16(o+(y*w+x)*2) for y in range(h) for x in range(w)}
# 오른쪽이 비어 있어 넓혀 그리는 위젯(동적 위젯 전용): 스태프 롤의 이름
WIDE={0x8df976:9,0x8df9d1:9,0x8dfa34:9,0x8dfb34:9}
head0,cells0=head,cells
def head(a):
    w,h,o,n=head0(a);return (WIDE[a],h,o,n) if a in WIDE else (w,h,o,n)
def cells(a):
    if a not in WIDE: return cells0(a)
    w,h,o,_=head0(a);c={(x,y):w16(o+(y*w+x)*2) for y in range(h) for x in range(w)}
    p=c[w-1,0]&0xfc00
    for y in range(h):
        for x in range(w,WIDE[a]): c[x,y]=p
    return WIDE[a],h,c
def imm(tgt,pre=24,bank=None):
    """JSL tgt 앞쪽의 LDX/LDY #imm 찾기"""
    r=[];pat=bytes([0x22,tgt&255,tgt>>8&255,tgt>>16])
    i=rom.find(pat)
    while i>=0:
        if i<0x100000:
            x=None
            for j in range(i-3,i-pre,-1):
                if rom[j]==0xa2 and rom[j+2]>=0x80: x=w16(j+1);break
            r.append((i,x,j if x else None))
        i=rom.find(pat,i+1)
    return r
if __name__=='__main__':
    r=imm(0x80e1be);xs=sorted({x for _,x,_ in r if x});print(len(r),len(xs),[hex(x) for x in xs[:10]],hex(xs[-1]))
    # 순차 해석
    def chain(a,stop):
        s=[]
        while a<stop:
            w,h,o,n=head(0x8d0000|a)
            if w==0 or h==0 or w>32 or h>32: break
            s.append(a);a=(o+n&0x7fff)|0x8000
        return s,a
    s,e=chain(xs[0],0xffff);print(len(s),hex(e),sum(x in s for x in xs),[hex(x) for x in xs if x not in s][:20])
    print(rom[L(0x8d8000):L(0x8d8000)+64].hex(' '))
