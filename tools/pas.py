"""대사 구간(번역 단위) 추출. P=[(시작,끝,토큰열)]"""
from scr import *
INL={0x01,0x0a,0x13,0x16,0x17,0x18,0x1f,0x0f,0x31,0x14,0x15,0x32,0x3b,0x3c,0x45,0x46,0x47,0x4e,0x4c,0x1c,0x1e}
SYM={0x01:'/',0x13:'{N}',0x16:'{I}',0x17:'{D}',0x18:'{K}',0x1f:'{Z}',0x0f:'{F}',0x31:'{M}',0x14:'{T}',0x15:'{H}',0x32:'{32}',0x3b:'{3b}',0x3c:'{G}',0x45:'{45}',0x46:'{46}',0x47:'{47}',0x4e:'{4e}'}
RANGES=[(0x8000,0xffff),(0,0x1634),(0x2210,0x3924)]
def toks():
    T=[]
    for a,b in RANGES: T+=sweep(a,b)
    return T
def bad(b):
    try: b.decode('cp932');return not(0x81<=b[0]<=0x9f or 0xe0<=b[0]<=0xea)
    except: return True
def passages():
    T=toks();tg=set();bd={};pv=2
    for a,k,b in T: bd[a]=pv;pv=k
    def add(a,v):
        if a>=0x8000: tg.add(v);return
        tg.add(v&0x7fff)
        if v>=0x8000 and bd.get(v) in(0x02,0x05,0x06): tg.add(v)
    for a,k,b in T:
        if k in TGT: j=b[-2:] if k!=0x3f else b[1:3];add(a,j[0]|j[1]<<8)
    P=[];cur=[]
    def fl():
        nonlocal cur
        # 앞뒤의 글자 아닌 토큰은 원본에 둔다
        while cur and cur[0][1] in(1,0x0a): cur.pop(0)
        while cur and cur[-1][1] in(1,0x0a): cur.pop()
        if any(k=='t' for a,k,b in cur): P.append((cur[0][0],cur[-1][0]+(2 if cur[-1][1]=='t' else 1+len(cur[-1][2])),cur))
        cur=[]
    for a,k,b in T:
        if a in tg: fl()
        if k=='t' and not bad(b) or k in INL: cur.append((a,k,b))
        else: fl()
    fl();return P,T,tg
def s(c):
    r=''
    for a,k,b in c:
        if k=='t': r+=b.decode('cp932')
        elif k==0x0a: r+='{c%d}'%b[0]
        elif k in SYM: r+=SYM[k]
        else: r+='{%02x%s}'%(k,b.hex())
    return r
if __name__=='__main__':
    import sys;sys.stdout.reconfigure(encoding='utf-8')
    P,T,tg=passages();print(len(P),len({s(p[2]) for p in P}),sum(len(s(p[2])) for p in P))
    seen={};f=open('../out/pas.txt','w',encoding='utf-8');e0=None;i=0
    starts={p[0]:p for p in P};ctx='';skip=0
    for a,k,b in T:
        if a<skip and skip-a<0x4000: continue
        if a in starts:
            p=starts[a];t=s(p[2]);skip=p[1]
            new=t not in seen;seen.setdefault(t,a)
            f.write(ctx+'\n');ctx=''
            f.write(f'{a:04x} {t}' if new else f'{a:04x} =');f.write('   ')
        else:
            skip=0
            c='%02x'%k if isinstance(k,int) else '?'
            if k==0x20: c='★%x'%b[0]
            if k in(0x02,0x05,0x06): c+='■'
            ctx+=' '+c
    f.close()
