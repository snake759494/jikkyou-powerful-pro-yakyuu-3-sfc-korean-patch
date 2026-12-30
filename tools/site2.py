"""위젯·목록의 코드 참조 위치 → 안 본 위젯의 후보 목록"""
from kcore import snes
from wsh import *
import collections
code=rom[:0x48000]
def refs(v,ops=(0xa2,0xa0,0xa9)):
    r=[];p=bytes([v&255,v>>8&255]);i=code.find(p)
    while i>=0:
        if i and code[i-1] in ops: r.append(i-1)
        i=code.find(p,i+1)
    return r
def tabs(v):
    r=[];p=bytes([v&255,v>>8&255]);i=code.find(p)
    while i>=0:
        if i and code[i-1] not in (0xa2,0xa0,0xa9): r.append(i)
        i=code.find(p,i+1)
    return r
WR={a:refs(a) for a in ALLW};LR={a:refs(a,(0xa2,)) for a in T0}
if __name__=='__main__':
    ls=sorted((i,a) for a,r in LR.items() for i in r)
    kn=sorted((i,a) for a,r in WR.items() for i in r if a in W)
    for a in ALLW:
        if a in W: continue
        r=WR[a];t=tabs(a) if not r else []
        s=[]
        for i in (r or t)[:4]:
            b=i>>15
            nl=[x for x in ls if x[0]>>15==b];nk=[x for x in kn if x[0]>>15==b]
            q=min(nk,key=lambda x:abs(x[0]-i),default=None);l=max([x for x in nl if x[0]<=i],default=None)
            s.append('%x(%s)%s'%(snes(i),'L%x'%(l[1]) if l else '-', ' W%x:%d'%(q[1]&0xffff,q[0]-i) if q else ''))
        print('%x'%(a&0xffff),'R' if r else 'T',s)
