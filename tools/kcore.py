"""PP3 한글판 빌더 기반: 4MB 확장, 압축, 코드 삽입, 글꼴"""
from lib import *
from PIL import ImageFont
import numpy as np, collections
from klz import dec
import asm65,re
_rn=[0]
INVB={'bcc':'bcs','bcs':'bcc','beq':'bne','bne':'beq','bmi':'bpl','bpl':'bmi'}
def assemble(src,a,syms):
    """먼 분기는 자동으로 역분기+BRL 로 바꾼다"""
    while 1:
        try: return asm65.assemble(src,a,syms)
        except Exception as e:
            m=re.match(r'분기 초과\s+(\w+)\s+(\S+)',str(e))
            if not m: raise
            op,t=m[1].lower(),m[2];_rn[0]+=1
            r=f' brl {t}' if op=='bra' else f' {INVB[op]} rlx{_rn[0]}\n brl {t}\nrlx{_rn[0]}:'
            # 같은 줄이 여럿이면 차례로 모두 바꾼다
            src2=re.sub(rf'(?m)^ {op} {re.escape(t)}$',r,src,count=1);assert src2!=src,(op,t);src=src2
ORIG=open(ROOT+'/data/orig.sfc','rb').read()

def comp(d,flag):
    """코나미 LZ 압축"""
    n=len(d);o=bytearray();i=0;lit=bytearray();H=collections.defaultdict(list)
    def fl():
        k=0
        while k<len(lit):
            s=lit[k:k+31];o.append(0x80|len(s));o.extend(s);k+=31
        lit.clear()
    def add(j):
        if j+2<n: H[d[j:j+3]].append(j)
    while i<n:
        r=1
        while i+r<n and r<257 and d[i+r]==d[i]: r+=1
        bl=0;bp=0
        for j in reversed(H.get(d[i:i+3],())):
            if i-j>1000: break
            l=3
            while l<33 and i+l<n and d[j+l]==d[i+l]: l+=1
            if l>bl: bl=l;bp=j
            if l==33: break
        z=0
        while z<33 and i+2*z+1<n and d[i+2*z]==0: z+=1
        if d[i]==0 and r>=2 and r>=bl and r>=2*z-1:
            fl()
            if r<=32: o.append(0xe0|(r-2));L=r
            else: o+=bytes([255,r-2]);L=r
        elif r>=3 and r>=bl:
            r=min(r,33);fl();o+=bytes([0xc0|(r-2),d[i]]);L=r
        elif bl>=3 and bl>=z:
            fl();p=(0x3df+bp)&1023;o+=bytes([((bl-2)<<2)|p>>8,p&255]);L=bl
        elif z>=3:
            fl();o.append(0xa0|(z-2));o+=bytes(d[i+1:i+2*z:2]);L=2*z
        else: lit.append(d[i]);L=1
        for j in range(i,i+L): add(j)
        i+=L
    fl();t=len(o)+2;assert t<0x8000
    out=bytes([t&255,t>>8])+bytes(o)
    assert dec(out,0)[0]==bytes(d),'압축 검산 실패'
    return bytes([t&255,(t>>8)|(0x80 if flag else 0)])+bytes(o)

def untile(t,bpp):
    n=len(t);r=np.zeros((n,bpp*8),np.uint8)
    for p in range(bpp):
        r[:,(p//2)*16+(p&1):(p//2)*16+16:2]=np.packbits((t>>p)&1,axis=2)[:,:,0]
    return r.tobytes()

class Rom:
    """확장: E0:8000(0x300000)~FF:FFFF. 뱅크 FF=코드"""
    def __init__(s,start=0x300000):
        s.d=bytearray(ORIG)+bytearray(b'\xff'*0x100000);s.d[0x7fd7]=0x0c
        s.p=start;s.cp=0x3f8000;s.syms={};s.log=[]
    def w16(s,a): return s.d[a]|s.d[a+1]<<8
    def alloc(s,b,align=1):
        if (s.p&0x7fff)+len(b)>0x8000: s.p=(s.p|0x7fff)+1
        a=s.p;s.d[a:a+len(b)]=b;s.p+=len(b);assert s.p<=0x3f8000,'확장 공간 초과';return a
    def at(s,snes,b,old=None):
        o=(snes>>16&0x7f)*0x8000+(snes&0x7fff)
        if old is not None: assert s.d[o:o+len(old)]==old,(hex(snes),s.d[o:o+len(old)].hex())
        s.d[o:o+len(b)]=b
    def asm(s,src,at=None):
        """at 없으면 FF 코드뱅크에 추가"""
        a=at if at else 0xff8000|(s.cp&0x7fff);b,S=assemble(src,a,s.syms)
        if at: s.at(a,b)
        else: s.d[s.cp:s.cp+len(b)]=b;s.cp+=len(b);assert s.cp<=0x400000
        s.syms.update({k:(v if v>0xffff else (a&0xff0000)|v) for k,v in S.items() if k not in s.syms});return a,len(b),S
    def save(s,path):
        d=s.d;d[0x7fdc:0x7fe0]=b'\xff\xff\0\0';c=sum(d)&0xffff
        d[0x7fdc:0x7fe0]=bytes([(c^0xffff)&255,(c^0xffff)>>8,c&255,c>>8]);open(path,'wb').write(d)
def snes(o): return (0x80|o>>15)<<16|(o&0x7fff)|0x8000

FD=ROOT+'/fonts/';BD=os.path.dirname(ROOT)+'/'
_fc={}
def font(name,sz):
    k=(name,sz)
    if k not in _fc: _fc[k]=ImageFont.truetype(name if ':' in name else FD+name,sz)
    return _fc[k]
SZ={'Galmuri7.ttf':8,'Galmuri9.ttf':10,'Galmuri11.ttf':12,'Galmuri11-Bold.ttf':12,'Galmuri11-Condensed.ttf':12,'Galmuri14.ttf':15}
def gl(c,fn='Galmuri11.ttf'):
    """픽셀 글꼴 글자 → (마스크, 기준선 기준 위 오프셋)"""
    k=(c,fn)
    if k in _fc: return _fc[k]
    f=font(fn,SZ[fn]);im=Image.new('L',(32,32));ImageDraw.Draw(im).text((8,24),c,font=f,fill=255,anchor='ls')
    g=np.array(im)>127;ys,xs=np.where(g)
    r=(np.zeros((0,3),bool),0) if len(ys)==0 else (g[ys.min():ys.max()+1,xs.min():xs.max()+1],24-ys.min())
    _fc[k]=r;return r
def outline(m,diag=True):
    p=np.pad(m,1);H,W=m.shape;o=np.zeros_like(m)
    for dy,dx in((0,1),(1,0),(0,-1),(-1,0))+(((1,1),(1,-1),(-1,1),(-1,-1)) if diag else ()): o|=p[1+dy:1+dy+H,1+dx:1+dx+W]
    return o&~m
def line(s,W,H,fn='Galmuri11.ttf',pitch=None,x0=0,base=None,sp=4,gap=1,align='c'):
    """한 줄 글자 마스크. pitch 지정 시 칸 가운데, 아니면 비례폭"""
    m=np.zeros((H,W),bool)
    if base is None: base=(H+10)//2+0
    if pitch:
        for i,c in enumerate(s):
            g,t=gl(c,fn)
            if not g.size: continue
            x=x0+i*pitch+(pitch-g.shape[1])//2;m[base-t:base-t+g.shape[0],x:x+g.shape[1]]|=g
        return m
    ws=[sp if c==' ' else gl(c,fn)[0].shape[1] for c in s];tot=sum(ws)+gap*(len(s)-1)
    assert tot<=W,(s,tot,W)
    x=x0 if align=='l' else (W-tot if align=='r' else (W-tot)//2)
    for c,w in zip(s,ws):
        g,t=gl(c,fn)
        if c!=' ': m[base-t:base-t+g.shape[0],x:x+w]|=g
        x+=w+gap
    return m
