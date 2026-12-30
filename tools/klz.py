"""코나미 LZ 해제기 (numba). 앞 2바이트=압축 길이(하위 15비트)"""
import numpy as np
from numba import njit
@njit(cache=True)
def _dec(rom,off,end,o,buf):
    p=off+2;w=0x3df;k=0;M=len(o);N=min(end,len(rom))
    while p<N and k<M-300:
        c=rom[p];p+=1
        if c<0x80:
            if p>=N: return k,-1
            pos=((c&3)<<8)|rom[p];p+=1
            for _ in range((c>>2)+2):
                b=buf[pos];o[k]=b;k+=1;buf[w]=b;w=(w+1)&1023;pos=(pos+1)&1023
            continue
        if c<0xa0: n=c&31;m=0
        elif c<0xc0: n=(c&31)+2;m=1
        elif c<0xe0:
            n=(c&31)+2;m=2
        elif c<0xff: n=(c&31)+2;m=3
        else:
            if p>=N: return k,-1
            n=rom[p]+2;p+=1;m=3
        for _ in range(n):
            if m<=1:
                if p>=N: return k,-1
                if m==1: o[k]=0;k+=1;buf[w]=0;w=(w+1)&1023
                b=rom[p];p+=1
            elif m==2:
                if p>=N: return k,-1
                b=rom[p]
            else: b=0
            o[k]=b;k+=1;buf[w]=b;w=(w+1)&1023
        if m==2: p+=1
    return k,p
_o=np.zeros(0x20000,np.uint8)
def dec(rom,off,maxn=0x20000):
    a=np.frombuffer(rom,np.uint8) if not isinstance(rom,np.ndarray) else rom
    n=(int(a[off])|int(a[off+1])<<8)&0x7fff
    k,p=_dec(a,off,off+n,_o[:maxn],np.zeros(1024,np.uint8))
    return bytes(_o[:k]),p
