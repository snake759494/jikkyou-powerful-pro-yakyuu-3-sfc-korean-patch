"""telall.py k n : 대본의 모든 진입점(종료 토큰 다음)을 강제로 실행해 글상자 화면을 모은다 → out/g/tele_k.pk"""
import sys;K,N=map(int,sys.argv[1:3]);sys.argv=['x']
from ses import *
import numpy as np,pickle,time,pas
P,TK,tg=pas.passages();ent=[];new=True;st=set(p[0] for p in P);cur=None
for a,k,b in TK:
    if new: cur=a;new=False
    if a in st and cur is not None: ent.append(cur);cur=None
    if k in(0x02,0x05,0x06): new=True
if K<0: print(len(ent),len(P));sys.exit()
base=open(OUT+os.environ.get('ST','skc')+'.st','rb').read();R=[];T0=time.time()
f=OUT+f'g/tele_{K}.pk';done=0
if os.path.exists(f): done,R=pickle.load(open(f,'rb'))
e=Emu(ROOT+'/out/kor.sfc');e.run(2);L=ent[K::N]
for j in range(done,len(L)):
    if time.time()-T0>100: break
    a=L[j];e.load(base);e.wram[0x1582]=a&255;e.wram[0x1583]=a>>8;e.wram[0x15b6]=0;e.wram[0x15b7]=0
    end=next((x for x,k,b in TK if x>=a and k in(2,5,6) and (x<0x8000)==(a<0x8000)),a);n=sum(1 for p in P if a<=p[0]<=end)
    last=None;same=0;e.run(8)
    for i in range(min(26,2*n+1)):
        e.run(70);m=e.image().convert('RGB').resize((256,224),0);z=np.asarray(m).astype(int)
        if last is None or (abs(z-last)>40).mean()>.003: R.append((a,m.crop((14,60,248,230))));same=0
        else: same+=1
        last=z
        if same>2: break
        e.press('a',3,12)
    done=j+1
pickle.dump((done,R),open(f,'wb'));print(K,done,len(L),len(R))
