"""원본 무작위 플레이로 화면 지도에 실제로 나온 타일을 (블록,bpp,번호)로 모으기: u2.py 모드|@상태 시드 초 → out/u2/*.pk"""
import sys,random,time,pickle,os,ast,hashlib
A=sys.argv[1:];sys.argv=['x']
from ses import *
import numpy as np,lists
LS=pickle.load(open(ROOT+'/data/lists.pk','rb'));BK={}
for a in LS:
    for d,o,_,b in LS[a][1]:
        if d<0x3000 or 0x4000<=d<0x6000:
            try: q=lists.blk(o)
            except Exception: continue
            n=len(q)&~31
            if n and d*2+n<=0x10000 and any(q): BK[d,o]=bytes(q[:n])
MD=ast.literal_eval(open('gl.py',encoding='utf8').read().split('MD=')[1].split('\n')[0])
U=set();MM={}
def snap(v):
    h=hashlib.md5(v[:0xc000]).digest()
    if h in MM: return
    MM[h]=1;V=np.frombuffer(v,'<u2');cov={}
    for (d,o),q in BK.items():
        if v[d*2:d*2+32]==q[:32] or v[d*2+len(q)//2:d*2+len(q)//2+32]==q[len(q)//2:len(q)//2+32]:
            r=np.frombuffer(v[d*2:d*2+len(q)],np.uint8).reshape(-1,16);s=np.frombuffer(q,np.uint8).reshape(-1,16);cov[d,o]=(r==s).all(1)
    for b3,m0 in((0,0x3000),(1,0x3800)):
        for t in np.unique(V[m0:m0+0x800]&0x3ff).tolist():
            w=0x4000+t*8 if b3 else t*16
            if not v[w*2:w*2+(16 if b3 else 32)].strip(b'\0'): continue
            for (d,o),z in cov.items():
                i=(w-d)//8
                if 0<=i<len(z) and z[i] and (b3 or i+1<len(z) and z[i+1]): U.add((o,2 if b3 else 4,(w-d)//(8 if b3 else 16),L[0]))
if __name__=='__main__':
    m,sd,T=A[0],int(A[1]),float(A[2]);random.seed(sd*991+len(m));e=Emu(ROOT+'/data/orig.sfc');e.run(2);L=[0]
    if m[0]=='@': e.load(open(OUT+m[1:]+'.st','rb').read())
    else: e.load(open(OUT+'menu.st','rb').read());do(e,MD[m],[])
    pool=[e.save()];t0=time.time();K=['a']*9+['down','up','left','right']*2+['b','start','x','l','r','select'];st=0;n0=0;os.makedirs(OUT+'u2',exist_ok=True)
    while time.time()-t0<T:
        e.press(random.choice(K),3,random.choice((10,25,60,140)));snap(bytes(e.vram));st+=1
        if len(U)>n0+15 and random.random()<.3: pool.append(e.save())
        st=0 if len(U)>n0 else st+1;n0=len(U)
        if st>120: e.load(random.choice(pool));st=0
    pickle.dump({u[:3] for u in U},open(OUT+f'u2/{m.strip("@")}_{sd}.pk','wb'));print(m,len(U),len(MM),len(pool))
