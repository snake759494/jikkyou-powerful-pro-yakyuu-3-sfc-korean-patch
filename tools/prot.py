"""prot.py : 번역하지 않는 위젯이 쓰는 타일이 똑같은 그림으로 들어 있는 다른 목록의 자리도 보호 → out/u2/zprot.pk"""
import sys;sys.argv=['x']
import kgfx,glob,pickle
from kgfx import *
from wsh import ALLW,W,wid
C=pickle.load(open(OUT+'chg.pk','rb'));TR={k[1] for k in C if k[0]=='w'}
import view
VV={}
def V(e):
    if e not in VV: VV[e]=view.vram(e)
    return VV[e]
def owner(e,b3,t):
    bpp=2 if b3 else 4;a=(0x4000 if b3 else 0)+t*bpp*4
    for d,o,L in reversed(e):
        if 0x3000<=d<0x4000 or 0x5400<=d<0x6000 and o not in kgfx.TILE5 or d>=0x6000: continue
        if d<=a<d+(len(blk(o))//2+bpp*4-1)//(bpp*4)*(bpp*4): return (o,bpp,(a-d)//(bpp*4))
P=set();R={}
E=[(l,e) for l,es in ENVS.items() for e in es]
for a in W:
    if a in TR: continue
    try: w,h,cells=wid.cells(a)
    except Exception: continue
    ts=sorted({t&0x3ff for t in cells.values()})
    for b3,e0 in {(k[0],tuple(sorted(k[1]))) for k in W[a]}:
        n=16 if b3 else 32;b=0x8000 if b3 else 0;v0=V(e0);D=[(t,v0[b+t*n:b+t*n+n]) for t in ts];Z=[t for t,d in D if any(d)]
        if len({d for _,d in D if len(set(d))>2})<4: continue
        for l,e in E:
            v=V(e)
            if all(v[b+t*n:b+t*n+n]==d for t,d in D):
                for t in Z:
                    q=owner(e,b3,t)
                    if q: P.add(q);R.setdefault((l,q),a)
for a in TR:   # 번역하는 위젯이 쓰는 타일은 뺀다
    w,h,c=wid.cells(a);T_={t&0x3ff for t in c.values()};c=C[('w',a)]
    for b3,e in [(k[0],tuple(sorted(k[1]))) for k in W.get(a,{})]+[(bool(b),e) for b,l in kgfx.UE.get(a,()) for e in ENVS[l]]:
        for t in T_: P.discard(owner(e,b3,t))
old=set().union(*[pickle.load(open(f,'rb')) for f in glob.glob(OUT+'u2/*.pk') if 'zprot' not in f])
print(len(P),'새것',len(P-old));import collections
print(collections.Counter(hex(q[0]) for q in P-old).most_common(40))
P={q for q in P if q[0] not in(0xbb0d4,0x14b599)}   # 환경이 잘못 잡힌 위젯(f1ee d0ed ce04 …)뿐인 블록
pickle.dump(P,open(OUT+'zprot.pk','wb'))
