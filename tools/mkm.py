import pickle,glob,os,sys
from llist import *
LS=pickle.load(open(ROOT+'/data/lists.pk','rb'))
W={};Q={};CG={}
for f in glob.glob(ROOT+'/out/mk/*.pk'):
    z=pickle.load(open(f,'rb'));w,q=z[:2]
    if len(z)>2:
        for k,v in z[2].items():
            if sum(v)>sum(CG.get(k,b'')): CG[k]=v
    for a,d in w.items():
        for k,v in d.items(): W.setdefault(a,{})[k]=v
    for x,s in q.items(): Q.setdefault(x,set()).update(s)
_T0=[a for a in sorted(LS) if LS[a][0]==0]
def loader(l,d,o):
    """목록 l 화면에서 (d,o)를 실은 목록 추정"""
    c=[a for a in _T0 if any(x[0]==d and x[1]==o for x in LS[a][1])]
    if l in c or not c: return l
    p=[a for a in c if a<l];return p[-1] if p else c[0]
def fix(l,e): return tuple(sorted(q if len(q)==3 and q[2] else (q[0],q[1],loader(l,q[0],q[1])) for q in e))
for x in list(Q): Q[x]={fix(x,e) for e in Q[x]}
for a in list(W): W[a]={(k[0],fix(v[1],k[1])):v for k,v in W[a].items()}
_add=set()
for f in glob.glob(ROOT+'/out/mkold/*.pk'):
    z=pickle.load(open(f,'rb'))
    for a,d in z[0].items():
        if a not in W: W[a]={};_add.add(a)
        if a in _add:
            for k,v in d.items(): W[a][(k[0],fix(v[1],k[1]))]=v
    for x,t in z[1].items():
        if x not in Q: Q[x]=set();_add.add(x)
        if x in _add: Q[x]|={fix(x,e) for e in t}
def chain(b,a,stop=0xffff):
    s=[]
    while a<stop:
        w,h,o,n=head(b<<16|a)
        if w==0 or h==0 or w>32 or h>32: break
        s.append(b<<16|a);a=(o+n&0x7fff)|0x8000
        if a==0x8000: break
    return s
if __name__=='__main__':
    t0=[a for a in LS if LS[a][0]==0]
    print('위젯',len(W),'목록',len(Q),'/',len(t0));print('못 본 목록',' '.join('%x'%a for a in t0 if a not in Q))
    s=chain(0x8d,0x8000);print(len(s),hex(s[-1]),'본것',sum(a in W for a in s),'사슬밖',[hex(a) for a in W if a not in s][:60])
