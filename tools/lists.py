"""뱅크88 로드 목록 해석. L[주소]=(type,flag,[(목적지,블록오프셋,포인터위치)])"""
import os,re,collections,json
from klz import dec
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom=open(ROOT+'/data/orig.sfc','rb').read()
B=8*0x8000
def l2p(b,a): return (b&0x7f)*0x8000+(a&0x7fff)
def p2l(o): return 0x80|o>>15,(o&0x7fff)|0x8000
def blk(o):
    d=dec(rom,o)[0]
    if flag(o):   # 16바이트마다 [짝수8][홀수8] → 번갈아
        import numpy as np
        a=np.frombuffer(d+bytes(-len(d)%16),np.uint8).reshape(-1,16);d=a[:,[0,8,1,9,2,10,3,11,4,12,5,13,6,14,7,15]].tobytes()[:len(d)]
    return d
def flag(o): return rom[o+1]>>7
def size(o): return (rom[o]|rom[o+1]<<8)&0x7fff
def parse():
    L=collections.OrderedDict();p=B
    while True:
        a=(p-B)|0x8000;t=rom[p];f=rom[p+1];q=p+2;e=[]
        if t==0:
            while rom[q]!=0xff:
                e.append((rom[q]|rom[q+1]<<8,l2p(rom[q+4],rom[q+2]|rom[q+3]<<8),q+2,rom[q+4]));q+=5
            q+=1
        elif t==1:
            while rom[q:q+2]!=b'\xff\xff':
                e.append((rom[q]|rom[q+1]<<8|rom[q+2]<<16,l2p(rom[q+5],rom[q+3]|rom[q+4]<<8),q+3,rom[q+5]));q+=6
            q+=2
        else: break
        L[a]=(t,f,e);p=q
    return L,p
if __name__=='__main__':
    L,p=parse();print(len(L),hex(p))
    bs=collections.OrderedDict();bad=0
    for a,(t,f,e) in L.items():
        for d,o,q,b in e: bs.setdefault(o,[]).append((a,d))
    print('블록',len(bs));res={}
    for o in sorted(bs):
        try: d=blk(o);res[o]=len(d)
        except Exception as x: bad+=1;res[o]=-1
    print('실패',bad,'압축',sum(size(o) for o in bs),'해제',sum(res.values()))
    print('목록끝 이후',rom[p:p+80].hex(' '))
    cov=0
    s=sorted(bs)
    ga=[(s[i]+size(s[i]),s[i+1]) for i in range(len(s)-1) if s[i]+size(s[i])!=s[i+1]]
    for x,y in ga: print('틈 %06x-%06x %x'%(x,y,y-x))
    print('%06x-%06x'%(s[0],s[-1]+size(s[-1])))
