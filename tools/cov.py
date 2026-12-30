"""mco.py 기록 합치기"""
import pickle,glob,numpy as np
CO=VV=CNT=CS=None;AL=[]
for f in glob.glob('../out/co/*.pk'):
    try: AL,DY,c,v,n,k=pickle.load(open(f,'rb'))
    except EOFError: continue
    N=len(AL);k=np.unpackbits(k)[:N*2048].reshape(N,2,1024).astype(bool);c=np.unpackbits(c)[:N*2048].reshape(N,2,1024).astype(bool);v=np.unpackbits(v)[:N*N].reshape(N,N).astype(bool)
    if CO is None: CO,VV,CNT,CS=c,v,n,k
    else: CO|=c;CS|=k;VV|=v;CNT+=n
I={a:i for i,a in enumerate(AL)}
for f in glob.glob('../out/cv/*.pk'):   # 추가 관찰: 함께 보인 쌍만 쓴다
    A,_,_,v,_,_=pickle.load(open(f,'rb'));N=len(A)
    if A==AL: VV|=np.unpackbits(v)[:N*N].reshape(N,N).astype(bool)
if CO is not None: VV|=VV.T
def seen(a): return 0 if a not in I else int(CNT[I[a]])
