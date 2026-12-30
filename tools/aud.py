"""aud.py 모드 시드 초 : 무작위로 플레이하며, 화면 지도 칸의 타일을 '다른' 동적 문구가 덮어쓴 경우를 찾는다 → out/aud/모드_시드.pk"""
import sys,os,pickle,random,time
A=sys.argv[1:];sys.argv=['x']
from kgfx import untile
from ses import *
from gl0 import MD
import numpy as np,jpc
from kgfx import untile
dw,env,B=pickle.load(open(OUT+'dw.pk','rb'))
DD=[]
for k,v in dw.items():
    W,H,bpp,b3,runs,data,M=v[:7];data=bytes(untile(np.frombuffer(data,np.uint8).reshape(-1,8,8),bpp));s=bpp*8;o=0;bl=[]
    for t,n in runs: bl.append((((0x8000 if b3 else 0)+t*s),data[o:o+n*s],t,n));o+=n*s
    DD.append((k,W,H,bpp,b3,bl,[c for c in M]))
def check(e):
    v=bytes(e.vram);own={}
    for i,(k,W,H,bpp,b3,bl,M) in enumerate(DD):
        s=bpp*8
        for a,d,t,n in bl:
            if v[a:a+s]!=d[:s] and v[a+(n-1)*s:a+n*s]!=d[-s:]: continue
            for j in range(n):
                q=d[j*s:j*s+s]
                if any(q) and v[a+j*s:a+j*s+s]==q: own.setdefault((b3,t+j),[]).append(i)
    r={}
    for b3,bases in((True,(0x3800,0x3c00)),(False,(0x3000,0x3400))):
        for b in bases:
            m=np.frombuffer(v[b*2:b*2+2048],'<u2').reshape(32,32)
            for y in range(32):
                for x in range(32):
                    c=int(m[y,x]);O=own.get((b3,c&0x3ff))
                    if not O or not c: continue
                    ok=False
                    for i in O:
                        k,W,H,_,_,_,M=DD[i]
                        for p,z in enumerate(M):
                            if (z^c)&0x3ff: continue
                            X=x-p%W;Y=y-p//W;g=n=0
                            for q,zz in enumerate(M):
                                xx=X+q%W;yy=Y+q//W
                                if 0<=xx<32 and 0<=yy<32: n+=1;g+=not (int(m[yy,xx])^zz)&0x3ff
                            if n and (g>n*.6 or n<len(M)*.5 and g==n): ok=True;break
                        if ok: break
                    if not ok: r.setdefault((tuple('%x'%(DD[i][0][1]) for i in O),b),[]).append((x,y,c&0x3ff))
    return r
if __name__=='__main__':
    m,sd,T=A[0],int(A[1]),float(A[2]);R=A[3] if len(A)>3 else 'kor.sfc';random.seed(sd*977+len(m));e=Emu(OUT+R);e.run(2)
    if m[0]=='@': e.load(open(OUT+m[1:]+'.st','rb').read())
    else: e.load(open(OUT+'km.st','rb').read());do(e,MD[m],[])
    K=['a']*9+['down','up','left','right']*2+['b','start','x','l','r','select'];F={};t0=time.time();pool=[e.save()];st=0;n=0
    MM=np.asarray(Image.open(OUT+'mm.png').convert('L').resize((64,56)),np.int16)
    while time.time()-t0<T:
        e.press(random.choice(K),3,random.choice((10,25,60,140)));n+=1
        im=e.image()
        if m[0]=='@' and (np.abs(np.asarray(im.convert('L').resize((64,56)),np.int16)-MM)>40).mean()<.15: e.load(random.choice(pool));continue
        new=0
        if np.asarray(im.convert('L')).max()<90: continue
        for q,c in check(e).items():
            kk=(q,frozenset(z[2] for z in c))
            if kk not in F: F[kk]=(c,im.convert('RGB').tobytes(),im.size,n);new=1
        _v=bytes(e.vram)
        for q,c in [*jpc.find(_v).items(),*(('깨짐 '+q,c) for q,c in jpc.brk(_v).items())]:
            kk=(('원문 '+q,),frozenset())
            if kk not in F: os.makedirs(OUT+'aud',exist_ok=True);open(OUT+'aud/jp_%s_%d_%d.st'%(m.strip('@'),sd,n),'wb').write(e.save());F[kk]=([(x,y,b) for x,y,b in c],im.convert('RGB').tobytes(),im.size,n)
        st+=1
        if n%25==0: pool.append(e.save())
        if st>150: e.load(random.choice(pool));st=0
    os.makedirs(OUT+'aud',exist_ok=True);pickle.dump(F,open(OUT+f'aud/{m.strip("@")}_{sd}.pk','wb'));print(m,n,len(F))
