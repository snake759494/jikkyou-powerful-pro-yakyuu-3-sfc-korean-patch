"""압축 블록 전수 수집(뱅크88 포인터 + 사슬 + 롬 전체 3바이트 포인터)"""
from lists import *
import numpy as np
ROMA=np.frombuffer(rom,np.uint8)
def ok(o):
    if o+3>len(rom): return None
    n=size(o)
    if n<8 or (o&0x7fff)+n>0x8000: return None
    d,p=dec(ROMA,o,0x10000)
    if p!=o+n or len(d)<16 or len(d)>=0x10000: return None
    return d
if __name__=='__main__':
    refs=collections.defaultdict(list)
    for i in range(len(rom)-2):
        b=rom[i+2]
        if 0x81<=b<=0xdf and rom[i+1]>=0x80: refs[l2p(b,rom[i]|rom[i+1]<<8)].append(i)
    cand=set(o for o,l in refs.items() if any(B<=i<B+0x2000 for i in l))
    good={}
    for o in cand:
        d=ok(o)
        if d is not None: good[o]=len(d)
    # 사슬
    st=list(good)
    while st:
        o=st.pop();e=o+size(o)
        if e not in good and e<len(rom):
            d=ok(e)
            if d is not None and size(e)>16: good[e]=len(d);st.append(e)
    # 다른 곳의 포인터: 사슬로 이어지는 것만
    for o in refs:
        if o in good: continue
        d=ok(o)
        if d is None: continue
        e=o+size(o)
        if e in good and size(o)>32: good[o]=len(d)
    json.dump({'%06x'%o:[size(o),good[o],flag(o),[('%06x'%i) for i in refs[o]][:12]] for o in sorted(good)},open(ROOT+'/data/blocks.json','w'),indent=0)
    print(len(good));last=None
    for o in sorted(good):
        g='' if last==o else ' ---틈 %x'%(o-(last or 0))
        print('%06x n%04x o%05x f%d r%s%s'%(o,size(o),good[o],flag(o),' '.join('%x'%i for i in refs[o][:5]),g));last=o+size(o)
