"""함께 보이는 문구·타일 수집: mco.py 시드 시작상태 초 [명령]  → out/co/시드.pk
 co[a]=위젯 a 가 그려진 뒤(그 타일이 다시 실리기 전까지) 화면에 쓰인 타일, vv=동시에 보인 위젯 쌍, n=본 횟수"""
from logrom import *
from wid import head,cells
from ses import do
import os,pickle,random,time,lists,numpy as np
LS=pickle.load(open(ROOT+'/data/lists.pk','rb'))
AL=sorted(pickle.load(open(OUT+'allw.pk','rb')));CH=pickle.load(open(OUT+'chg.pk','rb'));DYNS={k[1] for k,v in CH.items() if k[0]=='w' and v is None}
seed,start,T=int(sys.argv[1]),sys.argv[2],float(sys.argv[3]);CMD=sys.argv[4] if len(sys.argv)>4 else None;random.seed(seed)
BL={}
def bl(o):
    if o not in BL: BL[o]=len(lists.blk(o))
    return BL[o]
N=len(AL);WD=[]
KM=0xc3ff
for i,a in enumerate(AL):
    try: w,h,c=cells(a)
    except Exception: WD.append(None);continue
    if not 0<w<=32 or not 0<h<=32: WD.append(None);continue
    p=np.array([y*32+x for (x,y) in c]);v=np.array([c[k]&KM for k in c]);q=CH.get(('w',a),());WD.append((w,h,p,v,np.array([q is None or k in q for k in c],bool)))
CN=np.zeros(1<<16,int)
for z in WD:
    if z:
        for t in set(z[3].tolist()): CN[t]+=1
AN={}   # 닻: 가장 드문 칸
for i,z in enumerate(WD):
    if z and (z[3]&0x3ff).any():
        j=min(range(len(z[3])),key=lambda j:(z[3][j]&0x3ff==0,CN[z[3][j]]));AN.setdefault(int(z[3][j]),[]).append((i,j))
EX=np.full(4096,-1,int);EC=np.zeros(4096,bool);MB={};MC={}
for a in LS:
    if LS[a][0]==0:
        for d,o,_,_ in LS[a][1]:
            if 0x3000<=d<0x4000:
                b=lists.blk(o);MB[a,d]=np.frombuffer(b[:len(b)&~1],'<u2')[:0x4000-d].astype(int)&KM;MC[a,d]=np.zeros(len(MB[a,d]),bool);n=len(b)//2
                for x,y in CH.get(('m',a,o),()):
                    i=(y%32)*32+x%32+1024*((x//32)+2*(y//32) if n>1024 else 0)
                    if i<len(MC[a,d]): MC[a,d][i]=True
def initex(v):
    EX[:]=-1;EC[:]=False;M=v[0x3000:0x4000].astype(int)&KM
    for p in range(4):
        b=(0,None)
        for (a,d),q in MB.items():
            if d-0x3000<=p*1024<d-0x3000+len(q):
                z=q[p*1024-(d-0x3000):][:1024];n=(M[p*1024:p*1024+len(z)]==z).sum()
                if len(z)==1024 and n>b[0]: b=(n,z,MC[a,d][p*1024-(d-0x3000):][:1024])
        if b[0]>500: EX[p*1024:p*1024+1024]=b[1];EC[p*1024:p*1024+1024]=b[2]
co=np.zeros((N,2,1024),bool);cs=co.copy();PM={};ta=np.zeros((N,2,1024),bool);vv=np.zeros((N,N),bool);cnt=np.zeros(N,int);prev=[set(),set()]
def vis(m,cov,ex):
    """지도 하나에서 보이는 위젯 → 집합. cov: 동적 위젯이 덮은 칸"""
    r=set();k=m&KM
    for t in np.unique(k).tolist():
        for i,j in AN.get(t,()):
            w,h,p,v,cg=WD[i]
            for q in np.where(k==t)[0].tolist():
                b=(q-int(p[j]));y,x=b>>5,b&31
                if b<0 or x+w>32: 
                    px=((q&31)-(int(p[j])&31))%32;py=((q>>5)-(int(p[j])>>5))%32
                else: px,py=x,y
                Q=((p>>5)+py)%32*32+((p&31)+px)%32
                if (k[Q]==v).all():
                    r.add(i)
                    if cg.any() and (ex[Q]!=v).any(): cov[Q[cg]]=True
    return r
def snap(e,ch):
    r=e.wram[0x1f60]
    if r&0x80 or not r&15:
        for z in(0,1): prev[z]=set()
        PM.clear();return
    v=np.frombuffer(bytes(e.vram),'<u2')
    for b,ms in((0,(0x3000,0x3400,0x5c00)),(1,(0x3800,0x3c00))):
        S=set();U=np.zeros(1024,bool);V=np.zeros(1024,bool)
        for m in ms:
            M=v[m:m+1024];z=m-0x3000;o=PM.get(m);PM[m]=M
            if m==0x5c00: U[M&0x3ff]=True;continue
            cov=np.zeros(1024,bool);S|=vis(M,cov,EX[z:z+1024])
            if o is None: continue
            k=M&KM;st=o==M;q=st&EC[z:z+1024]&(k==EX[z:z+1024]);U[(M&0x3ff)[st&~cov&~q]]=True;V[(M&0x3ff)[q]]=True
        L=sorted(S);cnt[L]+=1;T_=sorted(S&prev[b])
        for i in L: vv[i,L]=True
        for i in T_: co[i,b]|=ch[b]
        ta[T_,b]=True;A=np.where(ta[:,b].any(1))[0];co[A,b]|=ta[A,b]&U;cs[A,b]|=ta[A,b]&V;prev[b]=S
def ev(L,ch):
    for kind,x,y in L.drain():
        if kind&255==4: R=[(y,y+x//2)];rt=1
        elif kind==3 and x in LS and LS[x][0]==0:
            R=[(d,d+bl(o)//2) for d,o,_,_ in LS[x][1]];rt=0
            for d,o,_,_ in LS[x][1]:
                if (x,d) in MB: q=MB[x,d];EX[d-0x3000:d-0x3000+len(q)]=q;EC[d-0x3000:d-0x3000+len(q)]=MC[x,d]
        else: continue
        for a,z in R:
            if a<0x3000: s=slice(a//16,(min(z,0x3000)+15)//16);b=0
            elif 0x4000<=a<0x6000: s=slice((a-0x4000)//8,(z-0x4000+7)//8);b=1
            else: continue
            ta[:,b,s]=False;ch[b][s]|=bool(rt)
e=Emu(ROOT+'/out/logd.sfc');e.run(2);e.load(open(OUT+start+'.st','rb').read());L=Log(e);t0=time.time();initex(np.frombuffer(bytes(e.vram),'<u2'));stag=0;fr=0
KEYS=['a']*8+['b']*2+['start']*1+['down','up','left','right']*2+['x','y','l','r','select'];cm=CMD.split() if CMD else []
def adv(n):
    global fr
    while n>0:
        k=min(n,8);e.run(k);fr+=k;n-=k;ch=np.zeros((2,1024),bool);ev(L,ch);snap(e,ch)
while time.time()-t0<T:
    if cm:
        c=cm.pop(0);k,_,m=c.partition('*')
        for _ in range(int(m or 1)):
            if k[0]=='w' and k[1:].isdigit(): adv(int(k[1:]))
            elif k!='s': e.press(k,3,3);adv(6)
        if not cm: start_=0
        continue
    e.press(random.choice(KEYS),3,1);adv(random.choice((8,12,30,60,150)));stag+=1
    if stag>random.choice((150,400,1200)):
        stag=0;e.load(open(OUT+random.choice([start,start,'menu']+['m%d'%i for i in range(9)])+'.st','rb').read());L.clear();initex(np.frombuffer(bytes(e.vram),'<u2'));ta[:]=False;prev=[set(),set()];PM.clear()
os.makedirs(OUT+os.environ.get('COD','co'),exist_ok=True)
pickle.dump((AL,sorted(DYNS),np.packbits(co),np.packbits(vv),cnt,np.packbits(cs)),open(OUT+os.environ.get('COD','co')+f'/{seed}.pk','wb'));print(seed,fr,(cnt>0).sum())
