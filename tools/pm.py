"""화면 모형: 목록별 타일 환경"""
from mkm import *
import lists
from functools import lru_cache
blk=lru_cache(None)(lists.blk)
T0=[a for a in sorted(LS) if LS[a][0]==0]
def full(a):
    ds={d for d,*_ in LS[a][1]};return 0 in ds or 0x290 in ds
def merge(env,a):
    env=dict(env)
    for d,o,_,b in LS[a][1]:
        n=len(blk(o))//2
        for dd in list(env):
            if d<=dd<d+n: del env[dd]
        env[d]=(o,a)
    return env
ENVS={}   # 목록 → 환경 집합(tuple)
_l={}
PAR={0x8bdf:0x8c74,0x8bf1:0x8c74,0x8c15:0x8c67,0x8c1d:0x8c67,0x8c25:0x8c74,0x8c4b:0x8c74}
for a in T0:
    if a in Q: ENVS[a]={e for e in Q[a]}
    else:
        base={} if full(a) else _l
        ENVS[a]={tuple(sorted((d,)+x for d,x in merge(base,a).items()))}
    _l={d:(o,l) for d,o,l in sorted(ENVS[a])[0]}
for a,p in PAR.items():
    if a not in Q: ENVS[a]={tuple(sorted((d,)+x for d,x in merge({d:(o,l) for d,o,l in e},a).items())) for e in ENVS[p]}
def t4(e): return tuple((d,o) for d,o,l in e if d<0x3000)
if __name__=='__main__':
    G={}
    for a in T0:
        for e in ENVS[a]: G.setdefault(t4(e),set()).add(a)
    print(len(G))
    for k,v in sorted(G.items(),key=lambda q:min(q[1])): print(' '.join('%x<%05x'%q for q in k),'|',' '.join('%x'%a for a in sorted(v)))
