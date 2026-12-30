"""jpc: 화면 지도에 번역 전 원본 글자가 남아 있는지 찾는다. mk() → out/jp.pk, find(vram) → {이름:[(x,y,지도)]}"""
import pickle,collections,re
import numpy as np
from lib import OUT
from kgfx import tiles
def mk():
    import kgfxt as K,io,contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        E=K.Eng();E.raw(0x94d7e1,4,1,4,K.ARR)
        for n in range(1,8): getattr(K,'part%d'%n)(E)
        K.logos(E)
    H={};P=[];seen=set()
    for k,x,y,w,h,im,nm,o in E.req:
        b3=bool(next(iter(E.env[k]))[0]);c=[]
        for j in range(h):
            for i in range(w):
                q=o[j*8:j*8+8,i*8:i*8+8];r=im[j*8:j*8+8,i*8:i*8+8]
                if q.min()==q.max() or (q==r).all(): continue
                c.append((i,j,H.setdefault((b3,q.astype(np.uint8).tobytes()),len(H)+1)))
        if len(c)<3 or (b3,tuple(c)) in seen: continue
        seen.add((b3,tuple(c)));P.append((str(nm)+'%s'%(['%x'%z for z in k[1:]]),b3,c))
    pickle.dump((H,P),open(OUT+'jp.pk','wb'));print(len(H),len(P))
_L=None
def find(v):
    global _L
    if _L is None:
        H,P=pickle.load(open(OUT+'jp.pk','rb'));I=collections.defaultdict(list)
        for n,(nm,b3,c) in enumerate(P):
            for i,j,h in c: I[h].append((n,i,j))
        _L=H,P,I
    H,P,I=_L;R={}
    for b3,bases,T in((True,(0x3800,0x3c00),tiles(v[0x8000:0xc000],2)),(False,(0x3000,0x3400),tiles(v[:0x6000],4))):
        T=np.asarray(T,np.uint8);C={}
        for b in bases:
            m=np.frombuffer(v[b*2:b*2+2048],'<u2').reshape(32,32);g=np.zeros((32,32),int)
            for y in range(32):
                for x in range(32):
                    c=int(m[y,x])&0xc3ff
                    if c not in C:
                        t=c&0x3ff
                        if t>=len(T): C[c]=0
                        else:
                            q=T[t];q=q[:,::-1] if c&0x4000 else q;q=q[::-1] if c&0x8000 else q;C[c]=H.get((b3,q.tobytes()),0)
                    g[y,x]=C[c]
            V=collections.Counter()
            for y,x in zip(*np.where(g)):
                for n,i,j in I[g[y,x]]: V[n,x-i,y-j]+=1
            for (n,x,y),z in V.items():
                if z>=3 and z>=.7*len(P[n][2]): R.setdefault(P[n][0],[]).append((int(x),int(y),b))
    return R
_S=None
def brk(v):
    """고정 문구의 지도는 화면에 있는데 타일 그림이 다른 곳(깨짐). 다른 문구로 설명되는 칸은 뺀다"""
    global _S
    if _S is None:
        P=pickle.load(open(OUT+'st.pk','rb'));n0=len(P)
        for k_,z in pickle.load(open(OUT+'dw.pk','rb'))[0].items():
            W,H,bpp,b3,runs,data,M=z[:7];a=np.frombuffer(data,np.uint8).reshape(-1,64);D={};o=0
            for t,n in runs:
                for q in range(n): D[t+q]=a[o].tobytes();o+=1
            P.append(('dyn%x'%k_[1],bool(b3),[(p%W,p//W,int(c),D[c&0x3ff]) for p,c in enumerate(M) if c&0x3ff in D]))
        I=collections.defaultdict(list)
        for n,(nm,b3,c) in enumerate(P):
            u=collections.Counter(w&0x3ff for _,_,w,_ in c)
            for i,j,w,_ in sorted(c,key=lambda q:u[q[2]&0x3ff])[:6]: I[b3,w&0xc3ff].append((n,i,j))
        _S=P,I,n0
    P,I,n0=_S;R={};G=set();Q=[]
    for b3,bases,T in((True,(0x3800,0x3c00),tiles(v[0x8000:0xc000],2)),(False,(0x3000,0x3400),tiles(v[:0x6000],4))):
        T=np.asarray(T,np.uint8);TB=[t.tobytes() for t in T]
        for b in bases:
            m=np.frombuffer(v[b*2:b*2+2048],'<u2').reshape(32,32).astype(int);V=collections.Counter()
            for y in range(32):
                for x in range(32):
                    for n,i,j in I.get((b3,m[y,x]&0xc3ff),()): V[n,x-i,y-j]+=1
            for (n,x,y),z in V.items():
                nm,_,c=P[n]
                if z<min(6,len(c)) or x<0 or y<0 or len(c)<2: continue
                try: g=[(i,j,w,e) for i,j,w,e in c if (m[y+j,x+i]^w)&0xc3ff==0]
                except IndexError: continue
                if len(g)<len(c)*.95: continue
                good=[(x+i,y+j,b) for i,j,w,e in g if (w&0x3ff)<len(TB) and TB[w&0x3ff]==e];bad=[(x+i,y+j,b) for i,j,w,e in g if (w&0x3ff)<len(TB) and TB[w&0x3ff]!=e]
                if len(good)>=len(g)*.5: G.update(good)
                if n<n0 and len(bad)>=max(2,len(c)*.12): Q.append((nm,bad,len(g),len(good)))
    for nm,bad,n,ng in Q:
        q=re.match(r'm[0-9a-f]{4}(?::[0-9a-f]+)?:(\d+),(\d+)\[',nm)
        if nm[0]=='+' or q and min((abs(x-int(q[1]))+abs(y-int(q[2])) for x,y,_ in bad),default=9)>2: continue   # 지도 문구는 제자리에서만
        r=[c for c in bad if c not in G]
        if len(r)>=max(2,n*.12): R.setdefault(nm,[]).extend(r)
    return R
if __name__=='__main__': mk()
