"""뱅크88 로드 목록 완전판"""
from wid import *
def plist(a):
    p=B+(a&0x7fff);t=rom[p];q=p+2;e=[]
    if t==0:
        while rom[q]!=0xff:
            b=rom[q+4]
            if not 0x80<=b<0xe0 or len(e)>30: return None
            e.append((w16(q),l2p(b,w16(q+2)),q+2,b));q+=5
        return t,e,q+1
    if t==1:
        if rom[p+1]&0x80:   # 목적지 생략형
            while rom[q:q+2]!=b'\xff\xff':
                b=rom[q+2]
                if not 0x80<=b<0xe0 or len(e)>30: return None
                e.append((-1,l2p(b,w16(q)),q,b));q+=3
            return t,e,q+2
        while rom[q:q+2]!=b'\xff\xff':
            b=rom[q+5]
            if not 0x80<=b<0xe0 or len(e)>30: return None
            e.append((w16(q)|rom[q+2]<<16,l2p(b,w16(q+3)),q+3,b));q+=6
        return t,e,q+2
    return None
def call():
    c=collections.defaultdict(list)
    for i,x,_ in imm(0x80d072)+imm(0x80d081)+imm(0x80d093)+imm(0x80d098)+imm(0x80d09d): c[x].append(i)
    return c
if __name__=='__main__':
    c=call();bad=[];seen={}
    for x in sorted(k for k in c if k): 
        r=plist(x)
        if r is None: bad.append(hex(x));continue
        seen[x]=r
    # 사슬 확장
    for x in list(seen):
        a=seen[x][2]-B|0x8000
        while a not in seen:
            r=plist(a)
            if r is None or not r[1] and r[0]==0 and rom[B+(a&0x7fff)+1]: break
            seen[a]=r;a=r[2]-B|0x8000
    print(len(c),'나쁨',bad,'총',len(seen),'X없음',[hex(i) for i in c.get(None,[])])
    f=open(OUT:=ROOT+'/out/lists.txt','w')
    for a in sorted(seen):
        t,e,q=seen[a];f.write(f'{a:04x} t{t} {"*" if a in c else " "} '+' '.join(f'{d:x}<{o:06x}' for d,o,_,b in e)+'\n')
    f.close();import pickle;pickle.dump(seen,open(ROOT+'/data/lists.pk','wb'))
