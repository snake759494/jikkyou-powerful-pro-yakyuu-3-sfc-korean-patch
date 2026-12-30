"""그림 글자 엔진: 지도·위젯의 일본어 그림을 한글로 바꾸고 타일을 다시 배치"""
from ue import *
from functools import lru_cache
from kcore import comp,untile,gl,line,outline,font,FD,BD
import wid,lists,rtv,cov
G11='Galmuri11.ttf';GB='Galmuri11-Bold.ttf';GC='Galmuri11-Condensed.ttf';G9='Galmuri9.ttf';G7='Galmuri7.ttf';G14='Galmuri14.ttf'
def wid_(s,fn,gap,sp): return sum(sp if c==' ' else gl(c,fn)[0].shape[1] for c in s)+gap*(len(s)-1)
FITS=((G11,1,5),(G11,1,4),(G11,1,3),(GC,1,3),(GC,1,2),(G9,1,2),(G9,0,2),(G7,1,2),(G7,0,1))
def fitf(s,W,fits=FITS):
    for f in fits:
        if wid_(s,*f)<=W: return f
    raise Exception(('폭 초과',s,W))
# ---- 큰 글자(나눔스퀘어네오)
FN={'H':BD+'NanumSquareNeo-eHv.ttf','E':BD+'NanumSquareNeo-dEb.ttf'}
_b={}
def body(f):
    if f not in _b:
        F=font(FN[f],160);bs=[F.getbbox(c,anchor='ls') for c in '홈뽑를빼많'];_b[f]=(F,min(b[1] for b in bs),max(b[3] for b in bs))
    return _b[f]
def glyph(c,w,h,f,th):
    F,t,b=body(f);x0,y0,x1,y1=F.getbbox(c,anchor='ls')
    im=Image.new('L',(x1-x0,b-t));ImageDraw.Draw(im).text((-x0,-t),c,font=F,fill=255,anchor='ls')
    return np.array(im.resize((w,h),Image.BOX))>=255*th
def big(s,w,h,f='H',gap=2,maxr=1.2,th=.45,sp=.4,al='c'):
    F,t,b=body(f);k=h/(b-t);ws=[sp*h if c==' ' else (F.getbbox(c,anchor='ls')[2]-F.getbbox(c,anchor='ls')[0])*k for c in s]
    g=gap*(len(s)-1);r=min((w-g)/sum(ws),maxr);m=np.zeros((h,w),bool);W=[max(2,int(round(q*r))) for q in ws]
    while sum(W)+g>w: W[W.index(max(W))]-=1
    x={'c':(w-sum(W)-g)//2,'l':0,'r':w-sum(W)-g}[al]
    for c,q in zip(s,W):
        if c!=' ': m[:,x:x+q]|=glyph(c,q,h,f,th)
        x+=q+gap
    return m
def place(H,W,m,x,y):
    o=np.zeros((H,W),bool);h,w=m.shape;y0,x0=max(0,y),max(0,x);p=m[y0-y:H-y,x0-x:W-x];o[y0:y0+p.shape[0],x0:x0+p.shape[1]]=p;return o
def shf(m,dx,dy):
    H,W=m.shape;o=np.zeros_like(m);o[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=m[max(0,-dy):H-max(0,dy),max(0,-dx):W-max(0,dx)];return o
def mode(v): return collections.Counter(v.tolist()).most_common(1)[0][0] if len(v) else None
def box(o,cols):
    p=np.isin(o,cols);q=p.copy();q[0]=q[-1]=0;q[:,0]=q[:,-1]=0
    ys,xs=np.where(q if q.any() else p);return (xs.min(),ys.min(),xs.max()+1,ys.max()+1) if len(ys) else (0,0,o.shape[1],o.shape[0])
HR=None   # 칸 바로 바깥의 원본 색에서 얻은 줄별 바탕색 후보 [(왼쪽,오른쪽)..]
def wipe(im,cols,b):
    """b 상자 안의 글자를 그 줄의 바탕색으로(좌우 바깥 점이 같으면 줄 전체)"""
    if HR and len(HR)==im.shape[0]:
        cs=set(cols);o=im.copy();x0,y0,x1,y1=max(0,b[0]),max(0,b[1]),min(im.shape[1],b[2]),min(im.shape[0],b[3]);R={}
        for y in range(y0,y1):
            r=im[y,x0:x1];c=[v for v in HR[y] if v is not None and v not in cs]
            if len(c)==2 and c[0]!=c[1]: c=[max(c,key=lambda v:(im==v).sum())]
            if c: R[y]=c[0]
        if R:
            for y in range(y0,y1):
                m=np.isin(im[y,x0:x1],cols)
                if m.any(): o[y,x0:x1][m]=R[y] if y in R else R[min(R,key=lambda q:(abs(q-y),q))]
            return o
    x0,y0,x1,y1=b;H,W=im.shape;x0=max(0,x0);y0=max(0,y0);x1=min(W,x1);y1=min(H,y1);o=im.copy();cs=set(cols)
    for e in range(0,4):
        X0,Y0,X1,Y1=x0-e+1,y0-e+1,x1+e-1,y1+e-1
        if X0<0 or Y0<0 or X1>W or Y1>H: break
        r=np.concatenate([im[Y0,X0:X1],im[Y1-1,X0:X1],im[Y0:Y1,X0],im[Y0:Y1,X1-1]])
        if (r==r[0]).all() and r[0] not in cs: o[Y0:Y1,X0:X1]=r[0];return o
    a=im[y0:y1,x0:x1];nc=~np.isin(a,cols);g=mode(a[nc]);g=0 if g is None else g;w=x1-x0;cf={}
    for q in(y0,y0-1):   # 글자 바로 윗줄이 한 색이고 상자 안에도 꽤 있으면 그 색이 바탕
        if q<0: continue
        t=mode(im[q,x0:x1])
        if t not in cs and (im[q,x0:x1]==t).mean()>.9 and (a[nc]==t).mean()>.12: g=t;break
    for y in range(y0,y1):
        r=im[y,x0:x1][nc[y-y0]];c=mode(r)
        if c is None: continue
        k=(r==c).sum()
        if k>=w*.3 or c==g and k>=w*.12: cf[y]=int(c)
    for y in cf:   # 그림자 무늬 줄: 주된 바탕색이 조금이라도 있으면 그 색(색이 바뀌는 바탕에는 없다)
        if cf[y]!=g and (im[y,x0:x1]==g).sum()>=3: cf[y]=int(g)
    for y in range(y0,y1):
        if not np.isin(im[y,x0:x1],cols).any(): continue
        c=cf.get(y)
        if c is None: c=cf[min(cf,key=lambda q:(abs(q-y),q))] if cf else g
        o[y,x0:x1]=c
    for y in range(y1,min(H,y1+2)):   # 상자 아래로 삐져나온 그림자
        r=im[y,x0:x1]
        if (r==g).sum()>=3 and set(r.tolist())<=cs|{g}: o[y,x0:x1]=g
    return o
def aink(o):
    """잉크색 자동: 둘레가 한 색(외곽선)으로 둘러싸인 색"""
    c=collections.Counter(o[1:-1,1:-1].ravel().tolist() or o.ravel().tolist());bg=c.most_common(1)[0][0];n=o.size;r=[]
    for k,v in c.items():
        if k==bg or v<max(4,n*.02): continue
        m=o==k;p=outline(m,False)&~m;q=o[p]
        if not len(q): continue
        a=mode(q);f=(q==a).mean()*(.5 if a==bg else 1);r.append((f,v,k))
    if not r: return 1
    m=max(r)[0];return max((v,k) for f,v,k in r if f>=m-.06)[1]
def bgc(o,t,l):
    """글자 상자 안의 바탕색: 그림자(외곽선 바로 아래·오른쪽에만 있는 색)를 뺀 최빈색"""
    c=collections.Counter(o[~t].tolist());s=shf(l,0,1)|shf(l,1,0)|shf(l,1,1)
    for k,v in c.most_common():
        m=(o==k)&~t
        if (m&s).sum()<m.sum()*.86: return k
    return c.most_common(1)[0][0] if c else None
def sty(o,ink=1):
    """(외곽선색, 그림자색)"""
    m=o==ink;m[0]=m[-1]=0;m[:,0]=m[:,-1]=0;m=m if m.any() else o==ink;p=outline(m,False);ol=mode(o[p&(o!=ink)]);t=m|(o==ol)
    b=box(o,[ink]);bg=bgc(o[b[1]:b[3],b[0]:b[2]],t[b[1]:b[3],b[0]:b[2]],(o==ol)[b[1]:b[3],b[0]:b[2]]);d=shf(o==ol,0,1)&~t;d[:b[1]]=0;d[min(b[3]+1,o.shape[0]):]=0
    c=collections.Counter(o[d].tolist());n=sum(c.values());sh=None
    for k,v in c.most_common(2):
        if k!=bg and v>n*.3: sh=k
    return ol,sh,bg
def ink_(im,m,ink,ol,sh=None,diag=False):
    o=outline(m,diag);t=m|o
    if sh is not None:
        s=(shf(o,0,1)|shf(o,1,1))&~t;im[s]=sh
    im[o]=ol;im[m]=ink;return im
def lab(*segs,ink=1,ol=None,sh='a',fits=FITS,diag=False,fr=0,dy=0,wp=None):
    """작은 문구. seg='글' 또는 (글,x0,x1,정렬,기준선[,ink])"""
    def g(o):
        a,s,_=sty(o,ink);a=ol if ol is not None else a;s=s if sh=='a' else sh
        H,W=o.shape;inks=[ink]+[q[5] for q in segs if not isinstance(q,str) and len(q)>5]
        b=box(o,inks);cols=inks+[a]+([s] if s is not None else []);w=wp or (max(b[0]-2,fr),max(b[1]-2,fr),min(b[2]+3,W-fr),min(b[3]+3,H-fr))
        im=wipe(o,cols,w);base0=(b[1]+b[3]+11)//2+dy;fm=3 if o[H//2,0] and o[H//2,-1] and W>16 else 1
        for q in segs:
            if isinstance(q,str): q=(q,)
            t=q[0];x0=q[1] if len(q)>1 and q[1] is not None else 0;x1=q[2] if len(q)>2 and q[2] is not None else W;al=q[3] if len(q)>3 and q[3] else 'c';bs=q[4] if len(q)>4 and q[4] is not None else base0;ik=q[5] if len(q)>5 else ink
            if not t: continue
            fn,gp,sp=fitf(t,x1-x0-2*(fm if x0<=0 or x1>=W else 1),fits);gp+=2 if gp==1 and fn==G11 and len(t)==2 and wid_(t,fn,3,sp)<=min(x1-x0-10,b[2]-b[0]) and al=='c' else 0;bs=min(bs-{G9:1,G7:2}.get(fn,0),H-1)
            m=np.zeros((H,W),bool);m[:,x0+1:x1-1]=line(t,x1-x0-2,H,fn,base=bs,sp=sp,gap=gp,align=al);ink_(im,m,ik,a,s,diag)
        return im
    return g
PINK=dict(o=2,f=5,hi=4,lo=3,c=1,s1=6,s2=7);GOLD=dict(o=2,f=9,hi=10,lo=8,c=10,s1=12,s2=None);WHT=dict(o=2,f=1,hi=1,lo=1,c=1,s1=None,s2=None)
def bevel(im,m,C):
    ol=outline(m,True);t=m|ol
    s1=(shf(t,1,0)|shf(t,0,1)|shf(t,1,1))&~t;s2=(shf(t,2,2)|shf(t,1,2)|shf(t,2,1))&~t&~s1
    if C.get('s2') is not None: im[s2]=C['s2']
    if C.get('s1') is not None: im[s1]=C['s1']
    im[ol]=C['o'];im[m]=C['f'];u=~shf(m,0,1);l=~shf(m,1,0);d=~shf(m,0,-1);r=~shf(m,-1,0)
    im[m&(d|r)]=C['lo'];im[m&(u|l)]=C['hi'];im[m&u&l]=C['c'];return im
def bev(s,C=PINK,w=None,h=None,f='H',gap=2,maxr=1.2,dx=0,dy=0,th=.45,wp=None):
    """입체 큰 글자: 원본 글자 상자에 맞춘다. s 는 글 또는 [(글,x,y,w,h)...]"""
    def g(o):
        H,W=o.shape;b=wp or box(o,[C['o']]);cols=[v for v in set(C.values()) if v is not None]
        im=wipe(o,cols,(b[0]-1,b[1]-1,b[2]+3,b[3]+3))
        it=s if isinstance(s,list) else [(s,None,None,w or b[2]-b[0]-2,h or b[3]-b[1]-2)]
        for q in it:
            t,x,y,ww,hh=q;x=(b[0]+b[2]-ww)//2+dx if x is None else x;y=(b[1]+b[3]-hh)//2+dy if y is None else y
            bevel(im,place(H,W,big(t,ww,hh,f,gap,maxr,th),x,y),C)
        return im
    return g
def vert(s,ink=1,fn=None,dy=0,wp=None,ys=None,gap=None,area=None):
    """세로쓰기: 글자(또는 '|'로 나눈 줄)를 아래로"""
    def g(o):
        a,sh,_=sty(o,ink);H,W=o.shape;b=box(o,[ink]);cols=[ink,a]+([sh] if sh is not None else [])
        if (H,W)==(40,16) and len(set(o[0,1:15].tolist()))==len(set(o[1,1:14].tolist()))==1 and o[1,14]!=o[1,1]!=o[1,15]:   # 튀어나온 단추: 테두리만 남기고 새로 칠한다
            im=o.copy();r=o[1].copy();r[0]=mode(o[1:36,0]);im[1:38]=r
        else: im=wipe(o,cols,wp or (b[0]-2,b[1]-2,b[2]+3,b[3]+3))
        L=s.split('|') if '|' in s else list(s);n=len(L)
        cx=(b[0]+b[2])/2;top,bot=area or (b[1],b[3]);f=fn or (GB if (bot-top)/n>=12 else G11 if (bot-top)/n>=11.5 else G9)
        hh={GB:11,G11:11,G9:9,G7:7,G14:14}[f];pit=(bot-top-hh)/(n-1) if n>1 else 0
        pit=min(pit,hh+5) if gap is None else hh+gap;t0=(top+bot)/2-(pit*(n-1)+hh)/2
        for i,t in enumerate(L):
            w=wid_(t,f,1,3);x=int(round(cx-w/2));y=int(round(t0+pit*i))+dy;m=np.zeros((H,W),bool)
            q=line(t,w,40,f,base=20,gap=1,sp=3);r=np.where(q.any(1))[0]
            top_=20-hh+1 if f!=G14 else 20-13
            for yy in r:
                Y=y+yy-top_
                if 0<=Y<H:
                    for xx in np.where(q[yy])[0]:
                        if 0<=x+xx<W: m[Y,x+xx]=1
            ink_(im,m,ink,a,sh)
        return im
    return g
def rows_(m):
    r=m.any(1);o=[];y=0
    while y<len(r):
        if r[y]:
            k=y
            while k<len(r) and r[k]: k+=1
            o.append([y,k]);y=k
        else: y+=1
    return o
BOLD=((GB,1,4),(GB,1,3),(GB,0,3),(GC,1,2),(G9,1,2),(G9,0,2),(G7,1,2),(G7,0,1))
def txt(s,ink=None,fits=FITS,al=None,sh='a',pit=None,cols=None,dy=0,bases=None,ol=None,mg=None):
    """여러 줄 문구. '줄|줄' 또는 [줄..], 줄=글 또는 [(글,x0)|(글,x0,ink)..]"""
    L=s.split('|') if isinstance(s,str) else s
    def g(o):
        ik=ink or (1 if (o==1).sum()>=8 else aink(o));a,z,_=sty(o,ik);a=ol if ol is not None else a;z=z if sh=='a' else sh;H,W=o.shape;iks=[ik]+[q[2] for l in L if not isinstance(l,str) for q in l if len(q)>2]
        b=box(o,iks);c=list(iks)+([a] if ol is None else [])+[q[3] for l in L if not isinstance(l,str) for q in l if len(q)>3]+([z] if z is not None else [])+(cols or []);im=wipe(o,c,(b[0]-1,b[1]-1,b[2]+2,b[3]+2));n=len(L)
        if bases: B=list(bases)
        else:
            m=np.isin(o,iks);m[:b[1]]=0;m[b[3]:]=0;m[:,:b[0]]=0;m[:,b[2]:]=0;R=[r for r in rows_(m) if r[1]-r[0]>=5]
            if len(R)==n: B=[(r[0]+r[1]+11)//2 for r in R]
            else:
                c0=(b[1]+b[3])/2;p=pit or min(13,(H-2)/n);B=[int(round(c0+(i-(n-1)/2)*p+5.5)) for i in range(n)]
        fr=(3 if W>24 else 1) if o[H//2,0] and o[H//2,-1] and o[0,0] else 1
        if mg is not None: fr=mg
        A=al
        if A is None: A='l' if (W-b[2])-b[0]>=14 else 'c'
        for l,bs in zip(L,B):
            if isinstance(l,str): l=[(l,b[0] if A=='l' else None)]
            for q in l:
                t,x=q[:2];i2=q[2] if len(q)>2 else ik
                if not t: continue
                aw=W-fr*2 if x is None else W-1-x
                if x is not None and wid_(t,*fits[0])>aw and len(l)==1: x=None;aw=W-fr*2
                fn,gp,sp=fitf(t,aw,fits);w=wid_(t,fn,gp,sp)
                x=(W-w)//2 if x is None else x
                m=np.zeros((H,W),bool);bb=min(bs-{G9:1,G7:2}.get(fn,0),H-(H>8))+dy;full=line(t,w,H+24,fn,base=bb+12,sp=sp,gap=gp)[12:12+H];m[:,x:x+w]=full[:,:W-x]
                ink_(im,m,i2,q[3] if len(q)>3 else a,z)
        return im
    return g
def sub(x0,y0,x1,y1,fn):
    def g(o):
        global HR
        h=HR;HR=None;im=o.copy();im[y0:y1,x0:x1]=fn(o[y0:y1,x0:x1].copy());HR=h;return im
    return g
def flat(s,ink=None,fits=FITS,al='c'):
    """외곽선 없는 한 색 글자(단색 바탕)"""
    L=s.split('|')
    def g(o):
        H,W=o.shape;k=ink
        if k is None:
            c=collections.Counter(o.ravel().tolist()).most_common(3);k=c[1][0]
        b=box(o,[k]);im=wipe(o,[k],(b[0]-1,b[1]-1,b[2]+1,b[3]+1));n=len(L);p=min(12,(b[3]-b[1]+1)/n)
        for i,t in enumerate(L):
            fn,gp,sp=fitf(t,max(b[2]-b[0]+2,1),fits);w=wid_(t,fn,gp,sp);x=(b[0]+b[2]-w)//2 if al=='c' else b[0];bs=int(round((b[1]+b[3])/2+(i-(n-1)/2)*p+5.5))-{G9:1,G7:2}.get(fn,0)
            q=line(t,w,H+24,fn,base=bs+12,sp=sp,gap=gp)[12:12+H]
            for yy,xx in zip(*np.where(q)):
                if 0<=x+xx<W: im[yy,x+xx]=k
        return im
    return g
TILE5=(0xc6d68,0xb046f,0x14ebc8,0x14a215)
STAT={a for a in ALLW if 0x8d9bb8<=a<0x8d9cd8};DMIN=4
DY4={0x8dd1db,0x8d8b01,0x8dc01f,0x8d8d69,0x8d8d7e,0x8d8a14,0x8d8a41}|{0x8d9bb3,0x8dbfc7,0x8ddd54,*range(0x8d896c,0x8d8a14),0x8ddf78,0x8ddf91,0x8d96f0,0x8dab6e,0x8dabab,0x8dabed}|{a for a in ALLW if 0x8dc210<=a<=0x8dc79b}|{a for a in ALLW if 0x8d9540<=a<=0x8d9580}|{a for a in ALLW if 0x8daed0<=a<=0x8db0c0 or 0x8dbfd0<=a<=0x8dc00d or 0x8da78d<=a<=0x8da8d2}
FLUSH='''
.a16
.x16
; 원래 대기열은 원본과 똑같이 전부 보내고, 한글판이 더한 타일은 따로 둔 고리 대기열(7E2400~27FF, 머리 1F38·꼬리 1F3A)에서 시간이 남는 만큼만 보낸다
flushq:
 lda $1F60
 and #$0080
 ora $5A
 bne flall
 lda $4212
 and #$0080
 beq flall
 lda #$0001
 bra fl2
flall:
 lda #$0000
fl2:
 pha
 lda $64
 cmp #$3601
 bcc fs0
 lda #$4300
 tcd
 ldy #$0001
 ldx #$3600
fl3:
 cpx $0064
 bcs fl5
 lda $7E0004,x
 sta $2116
 lda $7E0006,x
 sta $02
 lda $7E0008,x
 sta $05
 lda $7E0002,x
 sta $00
 sep #$20
.a8
 lda $7E0000,x
 sta $2115
 xba
 cmp #$39
 bcc flx2
 clc
 lda $213A
flx2:
 lda $7E0001,x
 sta $04
 sty $420B
 rep #$20
.a16
 txa
 adc #$000A
 tax
 bra fl3
fl5:
 lda #$0000
 tcd
 lda #$3600
 sta $64
 lda #$4200
 sta $66
fs0:
 lda $1F3A
 and #$03F8
 sta $1F3C
fs1:
 lda $1F38
 and #$03F8
 cmp $1F3C
 beq fsend
 tax
 lda $01,s
 beq fsgo
 lda $7E2404,x
 asl A
 xba
 and #$00FF
 sta $1F3E
 sep #$20
.a8
 lda $213F
 lda $2137
 lda $213D
 xba
 lda $213D
 and #$01
 xba
 rep #$20
.a16
 clc
 adc $1F3E
 cmp #$00E1
 bcc fsend
 cmp #$00FE
 bcs fsend
fsgo:
 lda $7E2404,x
 beq fsnx
 sta $4305
 lda $7E2400,x
 sta $2116
 lda $7E2402,x
 sta $4302
 lda #$1801
 sta $4300
 lda $7E2406,x
 sep #$20
.a8
 sta $4304
 lda #$80
 sta $2115
 lda #$01
 sta $420B
 rep #$20
.a16
fsnx:
 txa
 clc
 adc #$0008
 and #$03F8
 sta $1F38
 bra fs1
fsend:
 pla
 rtl
'''
DYN='''
.a16
.x16
dynw:
 lda $8D0000,x
 bit #$0080
 bne dynr
 cmp #$8000
 bcs dynf
 bit #$0080
dynr:
 rtl
dynf:
 pha
 and #$007F
 sta $02
 pla
 xba
 and #$007F
 sta $04
 lda $8D0004,x
 and #$00FF
 sta $00
 lda $8D0002,x
 tax
 phb
 phy
 sep #$20
.a8
 lda $00
 pha
 plb
 rep #$20
.a16
 .db $BD,$00,$00
 inx
 inx
dynl:
 pha
 .db $BC,$00,$00
 .db $BD,$02,$00
 phx
 pha
 .db $BD,$04,$00
 tax
 pla
 jsr dynq
 pla
 clc
 adc #$0006
 tax
 pla
 dec A
 bne dynl
 ply
 plb
 sep #$20
.a8
 pla
 rep #$20
.a16
 pla
 jml $80E20E
dynq:
 pha
 phx
 lda $7E1F3A
 and #$03F8
 tax
 tya
 sta $7E2400,x
 lda $01,s
 sta $7E2404,x
 lda $03,s
 sta $7E2402,x
 lda $00
 and #$00FF
 sta $7E2406,x
 txa
 clc
 adc #$0008
 and #$03F8
 cmp $7E1F38
 beq dynz
 sta $7E1F3A
 plx
 pla
 rts
dynz:
 plx
 pla
 jsl $808F68
 rts
'''
for _a in (0x853a,):
    _r=set()
    for _e in ENVS[_a]:
        _n=[(d,d+len(blk(o))//2) for d,o,L in _e if L==_a]
        _r.add(tuple(q for q in _e if q[2]==_a or not any(x<q[0]+len(blk(q[1]))//2 and q[0]<y for x,y in _n)))
    ENVS[_a]=_r
for _a in (0x8bdf,0x8bf1):   # TOP10: 바탕 그림은 8c74가 아니라 8c03이 올린다(화면에서 확인)
    ENVS[_a]={tuple(sorted({(0,0x159a14,0x8c03),(0x1000,0xc78ec,0x8c03),(0x2380,0x14b599,0x8c03),(0x1b80,0x14b18e,0x8b22),(0x1f60,0x13436d,0x80b5),(0x4000,0x148000,0x8d39),(0x4800,0x148b15,0x8d39),(0x5000,0x149569,0x8d39)}|{q for q in _e if q[2]==_a})) for _e in ENVS[_a]}
ENVS[0x8610]={tuple(sorted({q for q in _e if q[0]!=0x3000}|{(0x3000,0xaefa4,0x8610)})) for _e in ENVS[0x85ad]}   # 페넌트 엔딩 마지막 그림: 85ad 다음에 지도만 바꾼다(87:C5CE)
for _a,_es in ENVS.items():   # 드문(이전 화면 찌꺼기) 환경 버리기
    if len(_es)<5: continue
    _p=[{(d,o) for d,o,L in e if not 0x3000<=d<0x4000 and d<0x6000} for e in _es];_c=collections.Counter(x for p in _p for x in p)
    _k={x for x,n in _c.items() if n>=.75*len(_es)};_g={e for e,p in zip(_es,_p) if _k<=p}
    if _g: ENVS[_a]=_g
U2=set().union(*[pickle.load(open(f,'rb')) for f in __import__('glob').glob(OUT+'u2/*.pk')])|{(0xbaecd,2,i) for i in range(64)}|{(0xa7499,2,i) for i in range(0x285-0x208,0x28d-0x208)}   # 뒤: 히어로 화면에서 팀 이름 한 글자가 덮는 자리
HUD={0x9ab5,0x9842,0x984f,0x9923,0x9934,0x993d,0x9a8f,0x9a94,0x9a9d,0x9aa2,0x9ce9,0x9cfa,0x9dc2,*range(0x9ad1,0x9b50),*range(0x9e84,0x9f1f)}   # 경기 중 표시와 타임 메뉴
GRP=[HUD,{0xf5b0,0xf5c9,0xf5e2,0xf5ff,0xf659,0x8d69,0x8d7e,*range(0xa36a,0xa57d)},{0xc414,0xc43f,0xc46a,0xc5c2,0xc597,0xc312},{0xc210,0xc291,0xc23b,0xc2bc,0xc79b,0xc516,0xc5ed,0xc266},{0xc3be,0xc3e9,0xc618,0xc312,0xc770},{0xc2e7,0xc541,0xc56c,0xc312},{0xba87,0xbab8,0xbae9,0xbb1a,0xbb4b},{0x84a9,0x84c2,0x88be,0x8000,0x8056,0x80ac,0x8102,0x8158,0x83eb,0x83fc,0x88fb,0x8563,0x85a9,0x85e6,0x89ff,0x8a14,0xf7ca,0xf7db}]   # 한 화면에 함께 나오는 문구(기록에 없던 것)
PRAC={0xb94c,0xb95d,0xb96a}   # 연습 화면 점수판: 최고점·스코어·경험점
GRP+=[HUD|PRAC|{0x9b61,0x9b6a}]+[{p}|PRAC for p in (0x985c,0x9871,0x987e,0x988f,0x98a4,0x98b5,0x98ca,0x98e7,0x9905,0x9912)]
GRP+=[{p,0xe7db,0xe856,0xe99a,0xe821,0xe785,0xe7ec,0xe929} for p in (*range(0xa8f4,0xaa34,29),0xaa16,0xaa9b)]   # 어레인지 팀 고르기: 안내문과 팀 이름
GRP+=[{p&0xffff,0xb8a9,0xb8be,0xb8e8,0xba87,0xbab8,0xbae9,0xbb1a,0xbb4b,*range(0xb855,0xb8f0)} for p in ALLW if 0x8db4b8<=p<0x8db855]   # 석세스 능력 화면: 특수능력과 손·폼·타입
BG4={0x8360,0x8b3c,0x8650,0x8676}   # 3800 지도도 4bpp(BG2)인 화면
GRP+=[{p,0x9ab5,0x9cd8,0x9ce9,0x9842,0x984f,0x9923,0x9934,0x993d,0x9ec0,0x9ecd,0x9eda,0x9ee7,0x9f0e,*range(0x9ad1,0x9b50)} for p in (0x985c,0x9871,0x987e,0x988f,0x98a4,0x98b5,0x98ca,0x98e7,0x9905,0x9912)]   # 구종 이름과 경기 중 표시
BG2K={0x8d9350,0x8d9397}   # BG3 타일이 2000부터인 화면의 위젯(스크롤 안내)
IGN={('w',0x8d0000|a) for a in (0x97cc,0x97d5,0x97de,0x9421,0x9442,0xd0ed,0xd112,0xce04,0xc860,0xd137,0xc7c6,0xcfee,0xbdea)}   # 환경 추정이 틀린(엉뚱한 그림이 되는) 위젯: 타일 보호 대상에서 뺀다
STAFFW={0xf951,0xf67a,0xf6a3,0xf6c4,0xf6e9,0xf70a,0xf73b,0xfb55,0xf976,0xf98f,0xf9b0,0xf9d1,0xf9ea,0xfa0b,0xfa34,0xfa4d,0xfa6e,0xfa8f,0xfab0,0xfad1,0xfaf2,0xfb13,0xfb34}   # 스태프 롤: 한 화면에 흘러가며 함께 나온다
GRP.append(STAFFW);GRP.append({0xf764,0xf791,0xf7ca,0xf7db,0xf7ec,0xaa9b,*range(0xa8f4,0xaa34,29)})
rtv.digits(LS)
RAWW={('w',0x8df5b0),('w',0x8df5c9)}   # 실행 중 올리는 팀 로고 자리
UN=[([a for a in ALLW if 0x8db4b8<=a<=0x8dba12],(0x8e53,0x8e1e,0x8f5f)),   # 특수능력 이름
 ([0x8dac2a,0x8dacd8,0x8dacf5,0x8dad2f],(0x817a,0x819b,0x81bc,0x81f6)),
 ([0x8daf58,0x8daf69,0x8daf7a,0x8daf8b,0x8daf9c],(0x8b74,)),([a for a in ALLW if 0x8d9540<=a<=0x8d9594],()),([0x8d9702,0x8d970b],(0x82ce,0x81f6)),
 ([0x8d9463,0x8d9474,0x8d9485,0x8d9496,0x8d94a7,0x8d94b8],(0x8bc8,)),([a for a in ALLW if 0x8de3c4<=a<=0x8de535],(0x8574,)),
 ([0x8ddd9f,0x8dddc0,0x8ddde1,0x8dde02,0x8dde23,0x8dde44],(0x8d80,)),([0x8db011,0x8db02a,0x8db043,0x8db05c,0x8db075],(0x8ddc,)),([0x8ddff5,0x8de016],(0x853a,)),
 ([0x8d9b10,0x8d9f05],(0x8230,0x84fd,0x8574)),([0x8d9e96,0x8d9e9f,0x8d9ea8],(0x8230,0x8574))]
@lru_cache(None)
def RS(b,e): return (b,tuple(q for q in e if (0x4000<=q[0]<0x6000 if b else q[0]<0x3000)))
def FE(a):
    """위젯의 전체 화면 환경: 기록은 자기 블록뿐이므로 그때의 목록 환경에서 채운다"""
    r=set()
    for x in wenvs(a):
        b,e,l=x[:3];own={(d,o) for d,o,_ in e if (0x4000<=d<0x6000)==b};f=[g for g in ENVS.get(l,()) if own<={(d,o) for d,o,_ in g}] if own else []
        for g in (f or [e]): r.add(RS(b,g))
    return r
class Eng:
    """블록 판(o,L,bpp): 목록 L 이 실은 블록 o. 표면: ('m',지도블록,L) / ('w',위젯주소)"""
    def __init__(s):
        s.raws=[];s.rb={};s.ob={};s.fx=[];s.B={};s.O={};s.M={};s.W={};s.req=[];s.env={}
        for a in T0:
            for d,o,_,_ in LS[a][1]:
                if 0x3000<=d<0x4000 or 0x5400<=d<0x6000 and len(blk(o))>=0x800 and o not in TILE5:
                    for e in ENVS[a]: s.env.setdefault(('m',o,a),set()).add(RS(0x3800<=d<0x4000 and a not in BG4,e))
                if a in (0x8c25,0x8c4b) and d in (0x4000,0x4400):   # 팀별 개인 성적의 머리글(BG2 4bpp 지도)
                    for e in ENVS[a]: s.env.setdefault(('m',o,a),set()).add(RS(False,e))
        for a in ALLW:
            if a in UE: s.env[('w',a)]={RS(bool(b),e) for b,l in UE[a] for e in ENVS[l]}
            else:
                s.env[('w',a)]=s.fam(a)
                if 0x896c<=a&0xffff<=0x89d5: s.env[('w',a)]={e for e in s.env[('w',a)] if {z[2]&0xffff for z in e[1]}!={0x808a,0x8ae7}} or s.env[('w',a)]
            if 0x8da8f4<=a<=0x8daa6d or a in(0x8dfb8e,0x8df951): s.env[('w',a)]=set(s.env.get(('w',a),()))|{RS(True,e) for l in ((0x858b,0x8692,0x85ef) if a<=0x8daa6d else (0x858b,)) for e in ENVS[l]}   # 리그전 우승 화면, 페넌트 우승팀 명단
        k=('m',0xa7e33,0x859d);s.env[k]={(b,tuple((d,o,0x858b if o==0xbf6b3 else l) for d,o,l in e)) for b,e in s.env[k]}   # 스태프 소개 직전에 목록 85a5 가 글꼴을 다시 올린다
        st=[('w',a) for a in ALLW if 0x8da36a<=a<=0x8da57c and ('w',a) in s.env];z={e for k in st for e in s.env[k] if all(q[2]!=0x8711 for q in e[1])}   # 구장 이름: 고르기 화면과 경기 소개 화면
        for k in st: s.env[k]=set(z)
        for a in ALLW:
            if 0x8d8a6e<=a<=0x8d8b55: s.env[('w',a)]={RS(False,e) for e in ENVS[0x8b3c]}   # 대전표 팀 이름(4bpp)
        for a in (0x8d9b07,0x8d9b10,0x8d9b19): s.env[('w',a)]=set(s.env[('w',a)])|set(s.env[('w',0x8d9b22)])   # 수비 위치(투·포·1): 경기 화면에서도 쓴다
        # 능력 판(좌우타·주 위치·보조 위치): 한 판에 늘 같이 나온다
        SM=[('w',a) for a in (0x8d9b9a,0x8d9b9f,0x8d9ba4,0x8d9ba9,0x8d9bae,0x8d9bb3)];HD=[('w',a) for a in (0x8d9b73,0x8d9b80,0x8d9b8d)]
        z=set().union(*[s.env.get(k,set()) for k in SM+HD])
        for k in SM+HD:
            if k in s.env: s.env[k]=set(z)
        def un(ws,ls=(),b3=None):   # 같은 무리의 위젯은 서로의 화면을 모두 겪는다고 보고, 목록도 더한다
            ks=[('w',a) for a in ws if ('w',a) in s.env]
            if not ks: return
            z=set().union(*[s.env[k] for k in ks]);b=next(iter(z))[0]
            for l in ls:
                have={L for e in z for _,_,L in e[1]}
                if l not in have: z|={RS(b,e) for e in ENVS.get(l,())}
            def sg(a,e):   # 그 환경에서 보이는 원본 그림
                r=[]
                for c in sorted(set(wid.cells(a)[2].values())):
                    n=2 if e[0] else 4;ad=(0x4000 if e[0] else 0)+(c&0x3ff)*n*4
                    for d,o,_ in reversed(e[1]):
                        q=blk(o)
                        if d<=ad<d+len(q)//2: r.append(bytes(q[(ad-d)*2:(ad-d)*2+n*8]));break
                    else: r.append(b'')
                return tuple(r)
            for k in ks:
                have={sg(k[1],e) for e in s.env[k]};s.env[k]=s.env[k]|{e for e in z if sg(k[1],e) in have}
        for g,ls in UN:
            if os.environ.get('NOUN','').find('%x'%g[0])<0: un(g,ls)
        z=set().union(*[s.env.get(('w',a),set()) for a in (0x8d9e96,0x8d9e9f,0x8d9ea8)])   # 투구 폼 상·옆·하: 셋이 늘 같은 칸에 나온다
        for a in (0x8d9e96,0x8d9e9f,0x8d9ea8): s.env[('w',a)]=set(z)
        z=set().union(*[s.env.get(('w',a),set()) for a in STAT if a>=0x8d9c5a])   # 타석 결과 두 글자: 앞 글자도 뒤 글자와 같은 화면
        for a in STAT: s.env[('w',a)]=set(z)
        print('타석 결과 환경',len(z),[(hex(d),hex(o),hex(l)) for d,o,l in sorted(z)[0][1] if d>=0x4000] if z else '')
        for a in (0x8d9350,0x8d9397): s.env[('w',a)]={(True,((0x4c98,0x14a0a7,0x8c74),))}   # 스크롤 안내(이 화면만 BG3 타일이 2000부터)
        s.kt=set()
        for a,v in rtv.DT.items():
            for e in ENVS.get(a,()):
                for t8 in v: d=t8*8;b=d>=0x4000;s.kt.add((RS(b,e),(d-0x4000)//8 if b else d//16))
        s.rt=set()   # 게임이 실행 중 직접 올리는 타일 자리
        for a,v in rtv.A.items():
            for e in ENVS.get(a,()):
                for t8 in v:
                    d=t8*8;b=d>=0x4000;t=(d-0x4000)//8 if b else d//16;s.rt.add((RS(b,e),t))
        al={RS(b,e)[1] for es in ENVS.values() for e in es for b in(False,True)}
        for k,es in s.env.items():
            for e in es:
                if k[0]=='w' and e[1] not in al:   # 일부만 아는 환경: 그 목록들의 자리를 모두 피한다
                    for L in {L for d,o,L in e[1]}:
                        for t8 in rtv.A.get(L,()):
                            d=t8*8;b=d>=0x4000
                            if b==e[0] and not any(x<=d<x+len(blk(o))//2 for x,o,_ in e[1]): s.rt.add((e,(d-0x4000)//8 if b else d//16))
        s._r={};s.x={};g={}
        for a_,es in ENVS.items():
            for e in es:
                c=sorted((d,d+len(blk(o))//2,o,L) for d,o,L in e)
                for d,z,o,L in c:
                    hi=0x3000 if d<0x3000 else 0x5400 if a_==0x853a and d>=0x4000 else 0x5000 if 0x4000<=d<0x5000 else z
                    for d2,z2,*_ in c:
                        if d2<=z<z2: hi=z
                        elif d2>z: hi=min(hi,d2)
                    if L!=a_: continue
                    k=(o,L);g[k]=min(g.get(k,0x1000),max(0,min(hi,d+0x1000)-z))
        s.x=g
    def keep(s,k,x,y):
        """게임이 실행 중 그림을 바꿔 넣는 칸: 지도를 그대로 둔다"""
        t=s.grid(k).get((x,y),0)&0x3ff;return k[0]=='m' and all((e,t) in s.kt for e in s.env[k])
    def ln(s,o,L,bpp): return (len(blk(o))//2+bpp*4-1)//(bpp*4)*(bpp*4)+s.x.get((o,L),0)//(bpp*4)*(bpp*4)
    def fam(s,a):
        """본 환경. 못 봤거나 타일이 비었으면 이웃 위젯들의 환경"""
        ok=lambda q:any((0x4000<=d<0x5400 or d>=0x5400 and o in TILE5) if q[0] else d<0x3000 for d,o,_ in q[1])
        if a in W:
            r={k for k in FE(a) if ok(k)}
            if r: return r
        i=ALLW.index(a);r=set();n=0
        for d in range(1,60):
            for j in(i-d,i+d):
                if 0<=j<len(ALLW) and ALLW[j]>>16==a>>16 and ALLW[j] in W:
                    z={x for x in FE(ALLW[j]) if ok(x)}
                    if r: z={q for q in z if q[0]==next(iter(r))[0]}
                    if z: r|=z;n+=1
            if n>=2: break
        return r
    def bl(s,o,l,bpp):
        k=(o,l,bpp)
        if k not in s.B:
            s.B[k]=[t.copy() for t in tiles(blk(o)+bytes(-len(blk(o))%(bpp*8)),bpp)];s.B[k]+=[np.zeros_like(s.B[k][0]) for _ in range(s.ln(o,l,bpp)//(bpp*4)-len(s.B[k]))];s.O[k]=[t.copy() for t in s.B[k]]
            if (o,l)==(0xbf6b3,0x858b):   # 우승 화면: 원본은 이 블록 위에 가나 글꼴(0x160e22, a60바이트)을 다시 올려 쓴다
                for i,z in enumerate(tiles(open(ROOT+'/data/orig.sfc','rb').read()[0x160e22:0x160e22+0xa60],2)): s.B[k][i]=z.copy();s.O[k][i]=z.copy()
        return s.B[k]
    def grid(s,k):
        if k[0]=='m':
            if k not in s.M: s.M[k]=dict(mapcells(k[1]))
            return s.M[k]
        if k[1] not in s.W: s.W[k[1]]=dict(wid.cells(k[1])[2])
        return s.W[k[1]]
    def res(s,e,t):
        b3,l=e;q=(e,t&0x3ff)
        if q in s._r: return s._r[q]
        bpp=2 if b3 else 4;a=(0x4000 if b3 else 0)+(t&0x3ff)*bpp*4;r=None
        for d,o,L in reversed(l):
            if 0x3000<=d<0x4000 or 0x5400<=d<0x6000 and o not in TILE5 or d>=0x6000: continue
            if d<=a<d+s.ln(o,L,bpp): r=((o,L,bpp),(a-d)//(bpp*4));break
        s._r[q]=r;return r
    def groups(s,k):
        """모든 환경에 같은 자리로 있는 블록 → [(d,o,판들)]"""
        es=list(s.env[k]);c={(d,o) for d,o,l in es[0][1]}
        for b,l in es[1:]: c&={(d,o) for d,o,_ in l}
        return es,[(d,o,sorted({L for b,l in es for dd,oo,L in l if (dd,oo)==(d,o)})) for d,o in sorted(c)]
    def pick(s,k):
        """글자가 가장 많이 보이는 환경"""
        if not hasattr(s,'_pk'): s._pk={}
        if k in s._pk: return s._pk[k]
        es=sorted(s.env[k],key=lambda q:(-len(q[1]),q));g=s.grid(k);b=None
        for e in es[:12]:
            n=0
            for t in g.values():
                q=s.res(e,t)
                if q: s.bl(*q[0]);a=s.O[q[0]][q[1]];n+=a.min()!=a.max()
            if b is None or n>b[0]: b=(n,e)
        s._pk[k]=b[1];return b[1]
    def rast(s,k,x,y,w,h):
        g=s.grid(k);im=np.zeros((h*8,w*8),np.uint8);e=s.pick(k)
        for j in range(h):
            for i in range(w):
                t=g.get((x+i,y+j),0);q=s.res(e,t)
                if q is None: continue
                s.bl(*q[0]);a=s.O[q[0]][q[1]]
                if t&0x4000:a=a[:,::-1]
                if t&0x8000:a=a[::-1]
                im[j*8:j*8+8,i*8:i*8+8]=a
        return im
    def key(s,q):
        if q[0]=='w':
            v=q[1:];return ('w',0x8c0000|int(v[1:],16)) if v[0]=='C' else ('w',0x8d0000|int(v,16))
        l,_,o=q[1:].partition(':');l=int(l,16)
        for d,oo,_,_ in LS[l][1]:
            if (not o and 0x3000<=d<0x3400) or (o and oo==int(o,16)): return ('m',oo,l)
        raise KeyError(q)
    def add(s,q,fn,x=0,y=0,w=None,h=None,name=None):
        k=s.key(q)
        if w is None: w,h,_,_=wid.head(k[1])
        if k not in s.env: print('환경 없음',q);return
        o=s.rast(k,x,y,w,h)
        global HR
        try:
            HR=None;im=fn(o.copy())
            if x>0 or y>0:   # 안팎이 이어지던 가장자리가 덜 어긋나는 쪽을 고른다
                X,Y=max(0,x-1),max(0,y-1);F=s.rast(k,X,Y,w+1+(x>0),h+1+(y>0));a,b=(x-X)*8,(y-Y)*8;H,W=o.shape
                L=F[b:b+H,a-1] if a else None;Rr=F[b:b+H,a+W];U=F[b-1,a:a+W] if b else None;D=F[b+H,a:a+W]
                def sc(m):
                    n=0
                    for e,i in((L,np.s_[:,0]),(Rr,np.s_[:,-1]),(U,np.s_[0]),(D,np.s_[-1])):
                        if e is not None: n+=int(((o[i]==e)&(m[i]!=e)).sum())
                    return n
                if sc(im)>=1:
                    HR=[(int(L[j]) if a and L[j]==o[j,0] else None,int(Rr[j]) if Rr[j]==o[j,-1] else None) for j in range(H)]
                    i2=fn(o.copy());HR=None
                    if sc(i2)<=sc(im)-1: im=i2;s.hint=getattr(s,'hint',0)+1
        except Exception as z: print('그리기 오류',q,x,y,name,repr(z)[:200]);s.bad=1;return
        assert im.shape==o.shape;s.req.append((k,x,y,w,h,im,name or q,o))
    def raw(s,a,W,H,bpp,fn):
        """압축 안 된 롬 타일 직접 고치기 (a=SNES 주소)"""
        o=(a>>16&0x7f)*0x8000+(a&0x7fff);T=tiles(lists.rom[o:o+W*H*bpp*8],bpp);im=np.zeros((H*8,W*8),np.uint8)
        for j,t in enumerate(T): im[j//W*8:j//W*8+8,j%W*8:j%W*8+8]=t
        n=fn(im.copy());assert n.shape==im.shape
        s.raws.append((o,untile(np.array([n[j//W*8:j//W*8+8,j%W*8:j%W*8+8] for j in range(W*H)]),bpp)))
    def obj(s,o,x,y,w,h,fn,bpp=4):
        """16칸 폭으로 늘어놓은 그림 블록의 (x,y,w,h: 점) 부분 고치기"""
        if o not in s.ob:
            b=blk(o);T=tiles(b+bytes(-len(b)%(bpp*8)),bpp);im=np.zeros(((len(T)+15)//16*8,128),np.uint8)
            for j,t in enumerate(T): im[j//16*8:j//16*8+8,j%16*8:j%16*8+8]=t
            s.ob[o]=(im,len(T),bpp)
        im=s.ob[o][0];n=fn(im[y:y+h,x:x+w].copy());assert n.shape==(h,w),(n.shape,h,w);im[y:y+h,x:x+w]=n
    def fix(s,l,b3,ts,W,fn):
        """목록 l 화면에서 계산으로 찍는 타일(번호 ts, 폭 W)을 그 자리에서 고친다"""
        s.fx.append((l,b3,ts,W,fn))
    def ids(s,k):
        """표면 전체를 (타일 그림 번호) 배열로"""
        if k in s.idc: return s.idc[k]
        g=s.grid(k);W=max(x for x,y in g)+1;H=max(y for x,y in g)+1;r=s.rast(k,0,0,W,H);a=np.zeros((H,W),int)
        for y in range(H):
            for x in range(W): a[y,x]=s.tid.setdefault(r[y*8:y*8+8,x*8:x*8+8].tobytes(),len(s.tid))
        s.idc[k]=(a,r);return s.idc[k]
    def spread(s):
        """같은 그림이 있는 다른 자리에도 같은 요청을 넣는다"""
        s.idc={};s.tid={};K=list(s.env);done=set();n=0
        for k,x,y,w,h,*_ in s.req: done|={(k,x+i,y+j) for i in range(w) for j in range(h)}
        K=[k for k in K if not(k[0]=='w' and k[1] not in W and k[1] not in UE)];ST={k:set(s.ids(k)[0].ravel().tolist()) for k in K}
        for q in sorted(list(s.req),key=lambda q:-q[3]*q[4]):
            k0,x,y,w,h,im,nm,o=q;b3=next(iter(s.env[k0]))[0];p=np.array([[s.tid.setdefault(o[j*8:j*8+8,i*8:i*8+8].tobytes(),len(s.tid)) for i in range(w)] for j in range(h)])
            if (o!=im).sum()==0 or sum(o[j:j+8,i:i+8].min()!=o[j:j+8,i:i+8].max() for j in range(0,h*8,8) for i in range(0,w*8,8))<max(1,w*h*.3): continue
            ps=set(p.ravel().tolist())
            for k in K:
                if not ps<=ST[k] or k in RAWW: continue
                if k in IGN or next(iter(s.env[k]))[0]!=b3: continue
                a,_=s.ids(k);H,W_=a.shape
                if H<h or W_<w: continue
                m=np.ones((H-h+1,W_-w+1),bool)
                for j in range(h):
                    for i in range(w): m&=a[j:j+H-h+1,i:i+W_-w+1]==p[j,i]
                for yy,xx in zip(*np.where(m)):
                    c={(k,xx+i,yy+j) for i in range(w) for j in range(h)}
                    if c&done: continue
                    done|=c;s.req.append((k,int(xx),int(yy),w,h,im,'+'+nm,o));n+=1
        print('전파',n,'요청',len(s.req))
    def split(s):
        """BG3 문구 위젯 등은 그릴 때 타일을 함께 올린다"""
        s.dy={}
        for k in dict.fromkeys(q[0] for q in s.req):
            if k[0]!='w' or k[1]>>16!=0x8d or k[1] in STAT: continue
            b3=next(iter(s.env[k]))[0];g=s.grid(k);W=max(x for x,y in g)+1;H=max(y for x,y in g)+1
            if not(b3 and W*H>=DMIN or k[1] in DY4) or W*H<2: continue
            im=s.rast(k,0,0,W,H)
            for q in s.req:
                if q[0]==k: _,x,y,w,h,z,*_=q;im[y*8:(y+h)*8,x*8:(x+w)*8]=z
            s.dy[k]=(W,H,im)
        s.all=s.req;s.req=[q for q in s.req if q[0] not in s.dy]
    def dyn(s,free):
        s.dw={};st={};CT={};tc={};n=0;s.dl={};bad=[]
        kz=collections.defaultdict(set)
        for (o,L,bpp),B in s.B.items():
            for i,t in enumerate(B):
                if not t.any() and i not in free[(o,L,bpp)] and i<(len(blk(o))+bpp*8-1)//(bpp*8): kz[o,L,bpp].add(i)
        KS=sorted(s.dy);IX={k:i for i,k in enumerate(KS)}
        @lru_cache(None)
        def ecost(e):
            b3=e[0];r=np.zeros(0x400 if b3 else 0x300,int)
            for t in range(1,len(r)):
                q=s.res(e,t)
                if t>=0x200 and b3 and q is None: c=999
                elif q in s.z0: c=999
                elif q in s.nw: c=7
                elif (e,t) in s.kt: c=8
                elif (e,t) in s.rt: c=3
                elif (e,t) in s.unm: c=8
                elif q is None or q[1] in free[q[0]]: c=1 if q in s.t3 else 0
                else: c=6
                r[t]=c
            return r
        def pools(k):
            """타일 → 위험도 (0 안전 … 낮은 것부터 쓴다)"""
            c=np.max([ecost(e) for e in s.env[k]],axis=0);a=k[1]
            if cov.seen(a)>=3 and not 0xa1bf<=a&0xffff<=0xa57c:   # (구장 고르기 화면은 함께 보인 기록이 모자람) 원본에서 함께 보인 타일을 아는 문구
                b=1 if len(c)==0x400 else 0;u=cov.CO[cov.I[a],b][:len(c)];v=cov.CS[cov.I[a],b];z=np.zeros(len(c),bool)
                for e in s.env[k]: z|=np.array([any(v[t0] for t0 in s.nt.get(s.res(e,t),())) if t else False for t in range(len(c))])
                z2=np.array([any(v[t0] for t0 in s.ng.get((bool(b),t),())) for t in range(len(c))])
                c=np.where(c>=999,999,np.where(z,8,np.where(u,9,np.where(z2,5,np.where(c==7,3,np.where(c>=2,2,c))))))
                c=np.where((c<8)&np.array([any(s.res(e,t) in s.hk for e in s.env[k]) for t in range(len(c))]),8,c)   # 계산으로 찍는 숫자 등
            return {t:int(c[t]) for t in range(1,len(c)) if c[t]<999}
        PL={k:pools(k) for k in s.dy};PL.update({k:{q:0 for q in (*range(0x193,0x19a),*range(0x19b,0x1ac),*range(0x1b0,0x1bc))} for k in PL if k[1] in BG2K})
        for k in PL:   # 계산으로 찍는 숫자 글꼴(baecd 0~9 위/아래)은 절대 덮지 않는다
            for q in list(PL[k]):
                for e in s.env[k]:
                    z=s.res(e,q)
                    if z and z[0][0]==0xbaecd and z[1]<0x40: PL[k].pop(q);break
                    if z and z[0][0]==0x114fd7 and 0x140<=q-0x80<0x180: PL[k].pop(q);break
        sm={v&0x3ff for a in (0x8d9f05,*(z for z in ALLW if 0x8d9ad1<=z<=0x8d9bb3 or 0x8d9e80<=z<=0x8d9ec0)) if ('w',a) not in PL for v in (*s.W.get(a,wid.cells(a)[2]).values(),*wid.cells(a)[2].values())}
        tn_={v&0x3ff for z in range(0x8da8f4,0x8daa34,29) if ('w',z) in s.env and ('w',z) not in PL for v in s.W.get(z,wid.cells(z)[2]).values()}-{0};print('팀 이름 타일',len(tn_),'%x-%x'%(min(tn_),max(tn_)))
        for k in PL:   # 수비 위치·타석 표시: 어레인지 화면은 타일 1~180을 선수 이름에 쓴다
            if k[1] in (0x8daa50,0x8daa6d):   # 구장 이름과도 겹치지 않는 빈 칸(모든 구장을 돌며 잼)
                for q in list(PL[k]):
                    if not(0x100<=q<=0x10d if k[1]==0x8daa50 else 0x146<=q<=0x153): PL[k].pop(q)
            if 0x8dac2a<=k[1]<=0x8dad2f:   # 연습 화면 구종 고르기: 타일 1~180은 선수 이름이 쓴다
                for q in range(0x181): PL[k].pop(q,None)
            if 0x8da36a<=k[1]<0x8da57d:   # 구장 이름: 위쪽 팀 이름 칸(7x2)이 쓰는 타일은 피한다
                for q in tn_|{*range(0x100,0x10e),*range(0x146,0x154)}: PL[k].pop(q,None)   # 올센트럴·올퍼시픽(aa50·aa6d) 자리 포함
            if k[1]==0x8d9f05:   # 보조 수비 위치 작은 '외'(9b9a)의 자리를 피한다
                for q in (*range(0x222,0x228),*range(0x232,0x238)): PL[k].pop(q,None)
            if k[1] in (0x8d8d69,0x8d8d7e):   # 올센트럴·올퍼시픽: 구장 고르기 화면이 쓰는 타일은 피한다(std 상태에서 잰 빈 칸)
                for q in list(PL[k]):
                    if not(0xd0<=q<=0xfa or 0x15a<=q<=0x1b7): PL[k].pop(q)
            if k[1]&0xffff in STAFFW:   # 스태프 롤: 타일 1~7은 게임이 움직이는 그림으로 쓴다
                for q in range(8): PL[k].pop(q,None)
            if k[1]==0x8dd1db:   # 결과 화면의 우승 상자: 바탕 무늬(13436d)가 쓰는 타일은 피한다
                for q in range(0x1f6,0x238): PL[k].pop(q,None)
            if 0x8d9ad0<=k[1]<=0x8d9bb0:
                for q in sm: PL[k].pop(q,None)   # 외야수 '외'(9f05)와 보조 수비 위치 작은 글자의 자리
                for q in PL[k]:
                    if q<=0x180 and PL[k][q]<9: PL[k][q]=9
            if any(L in (0x8711,0x86e6,0x8728) for e in s.env[k] for d,o,L in e[1]) and next(iter(s.env[k]))[0]:   # 경기 화면: 판정 글자(타임·세이프…)가 타일 e0~f7에 올라간다
                for q in range(0xe0,0xf8):
                    if PL[k].get(q,99)<9: PL[k][q]=9
        hs=set()   # 경기 중 표시가 쓰는 타일은 타임 메뉴 등이 덮지 않게
        for a in ALLW:
            if a&0xffff in HUD and a<0x8d9e84 and ('w',a) not in PL: hs|={v&0x3ff for v in s.W.get(a,wid.cells(a)[2]).values()}|{v&0x3ff for v in wid.cells(a)[2].values()}
        for k in PL:
            if k[1]&0xffff in HUD and k[0]=='w':
                for q in hs:
                    if PL[k].get(q,99)<9: PL[k][q]=9
        pt={v&0x3ff for q in PRAC for v in s.W.get(0x8d0000|q,wid.cells(0x8d0000|q)[2]).values()}-{0}   # 연습 화면 점수판 글자: 구종 이름·경기 표시가 덮지 않게
        for k in PL:
            if k[0]=='w' and 0x8d9840<=k[1]<0x8d9f20:
                for q in pt: PL[k].pop(q,None)
        er={v&0x3ff for z in ALLW if (0x8d9f20<=z<=0x8d9f51 or z==0x8d9969) and ('w',z) not in PL for v in (*s.W.get(z,wid.cells(z)[2]).values(),*wid.cells(z)[2].values())}-{0}   # 실책 표시(E1~E9)
        for k in PL:
            if k[0]=='w' and 0x8d9700<=k[1]<0x8da000:
                for q in er: PL[k].pop(q,None)
        for k in PL:   # 수비 위치 글자: 이전 타석 결과 글자(139~1ab)를 피한다
            if k[0]=='w' and (0x8d9b07<=k[1]<=0x8d9b8d or k[1]==0x8d9f05):
                for q in range(0x139,0x1ac): PL[k].pop(q,None)
        for k in PL:   # 타임 메뉴 둘: 경기 화면에서 비는 자리
            if k[1] in (0x8d9cfa,0x8d9dc2):
                q=[*range(0x2c3,0x300)];s.pre[k]=set(q)   # 13d~16f 는 이전 타석 결과 글자가 쓰므로 안 된다
                for z in q: PL[k][z]=0
            elif k[0]=='w' and 0x8d9700<=k[1]<0x8da000:   # 그 자리는 경기 중 다른 표시가 못 쓰게
                for z in (*range(0x13d,0x170),*range(0x176,0x179),*range(0x2c3,0x300)): PL[k].pop(z,None)
                if k[1] not in (0x8d9842,0x8d984f):   # 회초·회말 자리
                    if k[1]==0x8d9bb3: PL[k].pop(0x17d,None);PL[k].pop(0x17e,None);PL[k].pop(0x17f,None)
                    for z in (*range(0x170,0x176),*range(0x179,0x17d)): PL[k].pop(z,None)
        if ('w',0x8d9eda) in PL: PL['w',0x8d9eda]={q:0 for q in range(0x2f9,0x2ff)}   # '외앞'은 '내앞'과 함께 뜰 수 있으므로 따로 둔다
        for k in PL:
            if k[1]==0x8d9b19: print('9b19 후보',sorted((c,'%x'%q) for q,c in PL[k].items())[:80])
        for k in PL:   # 회초/회말: 투구 이름 등 경기 중 다른 표시와 자리를 나눠 쓰지 않는다
            if k[1] in(0x8d9842,0x8d984f):
                for q in list(PL[k]):
                    if not 0x1b2<=q<=0x1bb: PL[k].pop(q)
                    else: PL[k][q]=0
            elif k[0]=='w' and 0x8d9700<=k[1]<0x8da000:
                for q in range(0x1b2,0x1bc): PL[k].pop(q,None)
        s.free=free;s.PL=PL
        for k in sorted(s.dy,key=lambda k:(-s.first.get('%x'%(k[1]&0xffff),0),sum(c<=1 for c in PL[k].values())>=250,k)):
            W,H,im=s.dy[k];es=list(s.env[k]);b3=es[0][0];bpp=2 if b3 else 4;g=s.grid(k);O=s.rast(k,0,0,W,H);n=IX[k]
            T={};M=[];cc=collections.Counter(g[x,y]&0x3c00 for x,y in g if O[y*8:y*8+8,x*8:x*8+8].any() or not O.any());mj=cc.most_common(1)[0][0] if cc else 0
            zero=0 if all((q:=s.res(e,0)) is None or q[1] in kz[q[0]] for e in es) else None
            pool=PL[k]
            for t in range(1,0x400 if b3 else 0x300):
                if zero is not None: break
                qs=[s.res(e,t) for e in es]
                if all(q and q[1] in kz[q[0]] for q in qs): zero=t
            for y in range(H):
                for x in range(W):
                    if s.keep(k,x,y): M.append(('k',g[x,y]));continue
                    a=im[y*8:y*8+8,x*8:x*8+8].astype(np.uint8);p=g[x,y]&0x3c00 if O[y*8:y*8+8,x*8:x*8+8].any() else mj
                    if zero is not None and not a.any(): M.append((None,p));continue
                    r=None
                    for f,b in((0,a),(0x4000,a[:,::-1]),(0x8000,a[::-1]),(0xc000,a[::-1,::-1])):
                        if b.tobytes() in T: r=(T[b.tobytes()],p|f);break
                    if r is None: T[a.tobytes()]=len(T);r=(len(T)-1,p)
                    M.append(r)
            N=len(T)
            if len(pool)<N: bad.append(('%x'%(k[1]&0xffff),N,len(pool)));continue
            sk={(b3,L) for e in es for d,o,L in e[1] if (0x4000<=d<0x6000)==b3 and not 0x3000<=d<0x4000};ci=cov.I.get(k[1]);kn=cov.seen(k[1])
            def pn(m,t,_c={}):
                a2=KS[m][1];j=cov.I.get(a2)
                if ci is not None and j is not None and cov.VV[ci,j]: return 95
                if any(k[1]&0xffff in g and a2&0xffff in g for g in GRP): return 95
                return max(0,14-abs(n-m))*(1 if kn>=20 and cov.seen(a2)>=20 else 4 if kn>=3 and cov.seen(a2)>=3 else 6)
            pc=lru_cache(None)(lambda m:pn(m,0));ds=lru_cache(None)(lambda t:max([pc(m) for m in {m for e in sk for m in st.get((e,t),())}] or [0]));sv=lru_cache(None)(lambda t:pool[t]*10+ds(t))
            runs=[];ps=set(pool);at={};tk=list(T)   # 같은 그림이 이미 올라 있는 자리는 함께 쓴다
            for i,b in enumerate(tk):
                q=[t for t in CT.get((b3,b),()) if t in ps and pool[t]<=2 and all(tc.get((m,t))==b or pc(m)<=0 for e in sk for m in st.get((e,t),()))]
                if q: at[i]=min(q);ps.discard(at[i])
            rest=[i for i in range(N) if i not in at];need=len(rest);pick=[]
            if s.pre.get(k) and need:
                q=[t for t in sorted(s.pre[k]) if t in ps and pool[t]<=2 and (ds(t)<=20 or k[1] in (0x8d9cfa,0x8d9dc2))]
                if len(q)>=need: pick=q[:need];need=0
            while need:
                R_=[];c=[]
                for t in sorted(ps)+[None]:
                    if c and (t is None or t!=c[-1]+1): R_.append(c);c=[]
                    if t is not None: c.append(t)
                best=None
                for c in R_:
                    m=min(len(c),need)
                    for i in range(len(c)-m+1):
                        v=(max(sv(t) for t in c[i:i+m])+(0 if m==need or m>=8 else 6),-m,c[i])
                        if best is None or v<best[0]: best=(v,c[i:i+m])
                c=best[1];pick+=c;ps-=set(c);need-=len(c)
            for i,t in zip(rest,pick): at[i]=t
            s.dl[k]=(max([sv(t) for t in pick] or [0]),max([ds(t) for t in pick] or [0]),max([pool[t] for t in pick] or [0]))
            for i,t in at.items():
                CT.setdefault((b3,tk[i]),set()).add(t);tc[n,t]=tk[i]
                for e in sk: st.setdefault((e,t),[]).append(n)
            od=sorted(at,key=lambda i:at[i])
            for i in od:
                if runs and runs[-1][0]+runs[-1][1]==at[i]: runs[-1][1]+=1
                else: runs.append([at[i],1])
            s.dw[k]=(W,H,bpp,b3,[tuple(r) for r in runs],b''.join(tk[i] for i in od),[p if a=='k' else (zero if a is None else at[a])|p for a,p in M],len(pool))
        s.dbad=bad
    def solve(s,N=None):
        import io,contextlib,pickle
        N=N or (4 if 'i' in sys.argv else 1);ff=OUT+'../data/first.pk'
        s.dt={};s.pre={};s.first=pickle.load(open(ff,'rb')) if os.path.exists(ff) else {};best=None;bi=0
        def one(i,quiet=True):
            s.M={};s.W={};s.B={};s.O={};s._r={}
            with contextlib.redirect_stdout(io.StringIO()) if quiet else contextlib.nullcontext(): s.solve1()
            c=s.confl();s.req=s.all;return c
        hist=[]
        for i in range(N):
            st=(s.dt,s.pre,dict(s.first));c=one(i);hist.append(c)
            if best is None or c[0]<best[0]: best=(c[0],st);bi=i
            if not c[0] or i==N-1: break
            for k in c[1]: s.first[k]=s.first.get(k,0)+1
            s.dt={};s.pre={k:{t+j for t,n in v[4] for j in range(n)} for k,v in s.dw.items()}
            for k,T in s.pre.items():
                if cov.seen(k[1])<3: continue
                for e in s.env[k]:
                    for t in T: s.dt.setdefault((e,t),[]).append(k[1]);s.dt.setdefault((bool(e[0]),t),set()).add(k[1])
        print('충돌 추이',hist)
        if N>1: pickle.dump(best[1][2],open(ff,'wb'))
        if bi!=len(hist)-1: s.dt,s.pre,s.first=best[1];s.cf=one(0,False)
    def confl(s):
        """동적 문구 자리가 함께 보이는 정적 칸과 겹치는 타일 수"""
        c=collections.Counter()
        for k,v in s.dw.items():
            if cov.seen(k[1])<3: continue
            u=cov.CO[cov.I[k[1]],int(v[3])];z=cov.CS[cov.I[k[1]],int(v[3])]
            for t in {t+j for t,n in v[4] for j in range(n)}:
                b=0
                for e in s.env[k]:
                    if any(z[t0] for t0 in s.nt.get(s.res(e,t),())): b=1
                if b or u[t] or any(z[t0] for t0 in s.ng.get((bool(v[3]),t),())): c['%x'%(k[1]&0xffff)]+=1
        n=sum(c.values());return n,dict(c)
    def inplace(s,free,reg):
        """원래 타일 자리에 그대로 덮어쓸 수 있는 동적 문구: 모든 환경에서 그 타일을 번역하는 곳만 쓰고 그림도 하나로 정해질 때"""
        want=collections.defaultdict(set);cell={};s.wh=collections.defaultdict(set)
        def fl(a,t):
            if t&0x4000:a=a[:,::-1]
            if t&0x8000:a=a[::-1]
            return a.astype(np.uint8).tobytes()
        for k,(W,H,im) in s.dy.items():
            for (x,y),t in s.grid(k).items():
                b=fl(im[y*8:y*8+8,x*8:x*8+8],t);cell.setdefault(k,[]).append((x,y,t,b))
                for e in s.env[k]: want[s.res(e,t)].add(b);s.wh[s.res(e,t)].add((k,x,y,b))
        for k,x,y,w,h,im,*_ in s.req:
            for i in range(w):
                for j in range(h):
                    t=s.grid(k)[x+i,y+j];b=fl(im[j*8:j*8+8,i*8:i*8+8],t)
                    for e in s.env[k]: want[s.res(e,t)].add(b);s.wh[s.res(e,t)].add((k,x+i,y+j,b))
        s.inp=[]
        for k,C in cell.items():
            Q=set();S0=set();ok=k[1] not in wid.WIDE
            if not ok: continue
            for x,y,t,b in C:
                if s.keep(k,x,y): ok=False;break
                for e in s.env[k]:
                    q=s.res(e,t)
                    if q is not None and s.O[q[0]][q[1]].astype(np.uint8).tobytes()==b and len(want[q])==1: S0.add(q);continue
                    if q is None or q in s.used or q in s.z0 or len(want[q])!=1 or q[1]>=(len(blk(q[0][0]))+q[0][2]*8-1)//(q[0][2]*8): ok=False;break
                    Q.add((q,b,t&0x3ff))
                if not ok: break
            if not ok: continue
            for q in S0: free[q[0]].discard(q[1]);reg(*q)
            for q,b,t in Q:
                s.B[q[0]][q[1]]=np.frombuffer(b,np.uint8).reshape(8,8).copy();free[q[0]].discard(q[1]);reg(*q);s.nw.add(q);s.nt.setdefault(q,set()).add(t);s.ng.setdefault((bool(next(iter(s.env[k]))[0]),t),set()).add(t)
            s.inp.append(k)
        for k in s.inp: del s.dy[k]
        print('제자리',len(s.inp),' '.join('%x'%(k[1]&0xffff) for k in s.inp))
    def solve1(s):
        s.split()
        rc={c for c in {(k,x+i,y+j) for k,x,y,w,h,*_ in s.req for i in range(w) for j in range(h)}|{(k,x,y) for k in s.dy for x,y in s.grid(k)} if not s.keep(*c)}
        print('실행 중 갱신이라 그대로 둔 칸',collections.Counter(('%x'%(k[1]&0xffffff),'%x'%k[2] if k[0]=='m' else '') for k,x,y,w,h,*_ in s.req for i in range(w) for j in range(h) if s.keep(k,x+i,y+j)),['%x'%(k[1]&0xffff) for k in s.dy if any(s.keep(k,x,y) for x,y in s.grid(k))])
        s.unm=set()
        used=set();soft=set();cand=set();mr=collections.defaultdict(set);wr=collections.defaultdict(set)
        for k,es in s.env.items():
            if k in IGN: continue
            g=s.grid(k)
            for (x,y),t in g.items():
                r=(k,x,y) in rc
                for e in es:
                    q=s.res(e,t)
                    if q is None: s.unm.add((e,t&0x3ff))
                    if q: s.bl(*q[0]);(cand if r else soft if k[0]=='w' and k[1] not in W and k[1] not in UE else used).add(q);(mr if k[0]=='m' else wr)[q[0][0],q[1]].add(q[0])
        B_=collections.defaultdict(list)
        for q0 in s.B: B_[q0[0],q0[2]].append(q0)
        nob=0   # 원본 실행 중 화면 지도에서 본 타일 번호 (숫자처럼 계산으로 찍는 것)
        sq={s.res(e,v&0x3ff) for a in STAT if ('w',a) in s.env for v in wid.cells(a)[2].values() for e in s.env[('w',a)]}-{None}   # 타석 결과 글자: 전부 번역하므로 본 적 있어도 내준다
        for (a,b3),v in rtv.U.items():
            for e0 in ENVS.get(a,()):
                e=RS(b3,e0)
                for t in v:
                    q=s.res(e,t)
                    if (e,t) in s.rt: continue
                    if q is None: s.unm.add((e,t))
                    elif q in sq and q in cand: continue
                    elif q not in used: used.add(q);nob+=1
        n2=collections.Counter();s.hk=set()   # 원본 화면 지도에서 본 (블록,타일): u2.py 기록
        PR=pickle.load(open(OUT+'zprot.pk','rb')) if os.path.exists(OUT+'zprot.pk') else set()
        for o,bp,i in U2|PR:
            for q0 in B_.get((o,bp),()):
                q=(q0,i)
                if o in (0xbaecd,0xa7499): used.add(q);s.hk.add(q);continue   # 큰 숫자 글꼴
                if (o,bp,i) in PR: used.add(q);s.hk.add(q);continue   # 번역하지 않는 위젯이 쓰는 자리(prot.py)
                if q in used or mr.get((o,i)) or wr.get((o,i)): continue
                if q in cand: n2['번역칸']+=1;continue
                used.add(q);s.hk.add(q);n2['%x/%d'%(o,bp)]+=1
        for q0 in s.B:   # 리그전 우승 뒤 스태프 소개: 가나 글꼴을 이 화면에서는 더 쓰지 않는다
            if q0[0]==0xbf6b3 and q0[1]==0x858b:
                print('가나 자리',q0,len(s.B[q0]))
                for i in range(0xa3): q=(q0,i);used.discard(q);s.hk.discard(q);cand.add(q);soft.discard(q)
        print('본 타일 추가 보호',sum(n2.values()),n2.most_common(12))
        print('화면에서 본 타일 보호',nob);s.uc=used-cand;s.hard=set(used);s.soft=soft-used;s.t3=set()
        free=collections.defaultdict(set)
        N0=lambda k:(len(blk(k[0]))+k[2]*8-1)//(k[2]*8)
        for q in cand-used:
            if q[1]<N0(q[0]): free[q[0]].add(q[1])
        s.xt=set();t2=collections.defaultdict(set)   # 다른 화면의 지도만 쓰는 타일: 이 화면 판에서는 남는 자리
        for (o,L,bpp) in list(s.B):
            for i in range(len(s.B[o,L,bpp])):
                q=((o,L,bpp),i)
                if i>=N0(q[0]):
                    if q not in used and q not in cand and not mr.get((o,i)) and not wr.get((o,i)): free[q[0]].add(i);t2[q[0]].add(i);s.xt.add(q)
                    continue
                if q not in used and q not in cand and mr.get((o,i)) and not wr.get((o,i)): free[q[0]].add(i);t2[q[0]].add(i)
        for q in s.soft:   # 화면에서 본 적 없는 위젯만 쓰는 타일도 마지막 수단
            if q[1]<N0(q[0]): free[q[0]].add(q[1]);s.t3.add(q)
        for q0,B in s.B.items():
            for i in range(min(len(B),N0(q0))):
                q=(q0,i)
                if q not in used and q not in cand and not mr.get((q0[0],i)) and not wr.get((q0[0],i)) and s.O[q0][i].any(): free[q0].add(i);s.t3.add(q)
        s.z0=set()
        for es in ENVS.values():
            for e in es:
                for b in(False,True):
                    q=s.res(RS(b,e),0)
                    if q: s.z0.add(q)
        for q in s.z0: free[q[0]].discard(q[1])
        s.unm|=s.rt
        for l,b3,ts,w_,fn in s.fx:
            h_=len(ts)//w_;es=[RS(b3,e) for e in ENVS[l]];done=set()
            for e in es:
                qs=[s.res(e,t) for t in ts]
                if any(q is None for q in qs) or tuple(qs) in done: continue
                done.add(tuple(qs));o=np.zeros((h_*8,w_*8),np.uint8)
                for i,q in enumerate(qs): s.bl(*q[0]);o[i//w_*8:i//w_*8+8,i%w_*8:i%w_*8+8]=s.O[q[0]][q[1]]
                im=fn(o.copy())
                for i,q in enumerate(qs): s.B[q[0]][q[1]]=im[i//w_*8:i//w_*8+8,i%w_*8:i%w_*8+8].astype(np.uint8);free[q[0]].discard(q[1]);used.add(q)
        s.used=used;kept=collections.defaultdict(lambda:collections.defaultdict(dict))
        def reg(o,i):
            a=s.B[o][i]
            for f,b in((0,a),(0x4000,a[:,::-1]),(0x8000,a[::-1]),(0xc000,a[::-1,::-1])): kept[o][b.tobytes()].setdefault(i,f)
        for o in list(s.B):
            for i in range(len(s.B[o])):
                if o[0]==0xa7499 and 0x7d<=i<0x85: continue   # 팀 이름 글자가 덮는 자리: 같은 그림이라도 함께 쓰지 않는다
                if i not in free[o] and i<N0(o): reg(o,i)
        s.nw=set();s.nt={};s.ng={};lack=collections.Counter();need=collections.Counter();s.ch=set();G={}
        s.inplace(free,reg)
        for q in s.req:
            if q[0] not in G: G[q[0]]=s.groups(q[0])
        for k,x,y,w,h,im,nm,o0 in sorted(s.req,key=lambda q:(q[0][1] not in STAT,-max([len(v) for d,o,v in G[q[0]][1]] or [0]),len(G[q[0]][1]))):
            es,c=G[k];g=s.grid(k);b3=next(iter(es))[0];bpp=2 if b3 else 4;base=0x4000 if b3 else 0
            spec=[(d,o,[(o,L,bpp) for L in v]) for d,o,v in c if (d>=0x4000)==b3 and not 0x3000<=d<0x4000 and d<0x6000 and all((o,L,bpp) in s.B for L in v)]
            use=collections.Counter();cc=collections.Counter()
            for j in range(h):
                for i in range(w):
                    q=s.res(es[0],g.get((x+i,y+j),0))
                    if q: use[q[0][0]]+=1
                    if o0[j*8:j*8+8,i*8:i*8+8].any(): cc[g[x+i,y+j]&0x3c00]+=1
            if k[1]==0xa7e33: spec=[p for p in spec if p[1] in (0xbf6b3,0xbeaa0)]   # 스태프 소개(리그 우승): 확실히 올라 있는 글꼴만
            if k[1] in (0x8cd6dd,0x8cd6fa,0x8cdbf5): spec=[p for p in spec if p[1]!=0x114fd7]   # 시나리오 제목 자리를 남겨 둔다
            spec.sort(key=lambda p:-use[p[1]]);maj=cc.most_common(1)[0][0] if cc else 0
            def bad(d,o,v,i,t0,_c={}):
                t=((d-base)//(bpp*4)+i);r=_c.get((id(es),t,t0))
                if r is None:
                    r=0
                    for e in es:
                        for a in s.dt.get((e,t),()):
                            if cov.CS[cov.I[a],int(b3)][t0&0x3ff]: r=1;break
                        if r: break
                    if not r and any(cov.CS[cov.I[a],int(b3)][t0&0x3ff] for a in s.dt.get((bool(b3),t),())): r=1
                    _c[id(es),t,t0]=r
                return r
            def ok(d,o,v,i):
                t=((d-base)//(bpp*4)+i);return t<0x400 and all((e,t) not in s.rt and (z:=s.res(e,t)) and z[0][0]==o and z[1]==i for e in es)
            for j in range(h):
                for i in range(w):
                    if s.keep(k,x+i,y+j): continue
                    a=im[j*8:j*8+8,i*8:i*8+8];b=a.tobytes();r=None;t0=g[x+i,y+j];p=t0&0x3c00 if o0[j*8:j*8+8,i*8:i*8+8].any() else maj
                    if (a==o0[j*8:j*8+8,i*8:i*8+8]).all():
                        qs=[s.res(e,t0) for e in es]
                        if all(q is None or q[1] not in free[q[0]] and (s.B[q[0]][q[1]]==s.O[q[0]][q[1]]).all() for q in qs): continue
                    for d,o,v in spec:
                        z=[kept[q].get(b,{}) for q in v];n=next((n for n in z[0] if all(n in q and q[n]==z[0][n] for q in z) and ok(d,o,v,n)),None)
                        if n is not None: r=((d-base)//(bpp*4)+n)|z[0][n];break
                    if r is None:
                        for d,o,v in spec:
                            f=set.intersection(*[free[q] for q in v]);n=next((n for n in sorted(f,key=lambda n:(bad(d,o,v,n,t0) if s.dt else 0,any((q,n) in s.t3 for q in v),any((q,n) in s.xt for q in v),any(n in t2[q] for q in v),n)) if ok(d,o,v,n)),None)
                            if n is not None:
                                for q in v: free[q].discard(n);s.B[q][n]=a.astype(np.uint8);reg(q,n)
                                r=(d-base)//(bpp*4)+n;break
                        else: lack['%s@%x%s'%(nm,k[1]&0xffffff,'/%x'%k[2] if k[0]=='m' else '')]+=1;need[tuple((hex(o),len(v)) for d,o,v in spec)]+=1;r=0
                    g[x+i,y+j]=r|p;s.ch.add(k)
                    for e in es:
                        q=s.res(e,r)
                        if q: s.nw.add(q);s.nt.setdefault(q,set()).add(t0&0x3ff);s.ng.setdefault((bool(b3),r&0x3ff),set()).add(t0&0x3ff)
        s.dyn(free);s.lack=lack;s.need=need;s.left={(hex(o[0]),hex(o[1])):len(f) for o,f in free.items() if f}
    def chg(s):
        """한글로 바뀌는 정적 칸: {('m',목록,블록):칸들, ('w',주소):칸들}"""
        r={}
        for k,x,y,w,h,*_ in s.all:
            if k in s.dy: continue
            c=r.setdefault(('m',k[2],k[1]) if k[0]=='m' else k,set())
            for i in range(w):
                for j in range(h):
                    if not s.keep(k,x+i,y+j): c.add((x+i,y+j))
        for k in s.dy: r[k]=None
        return r
    def write(s,R):
        put={};n=[0,0,0];Z={}
        import pickle,hashlib
        cf=OUT+'comp.pk';CC=pickle.load(open(cf,'rb')) if os.path.exists(cf) else {};C2={}
        def pt(o,L,d):
            if d!=blk(o): put.setdefault((o,d),[]).extend(q for dd,oo,q,_ in LS[L][1] if oo==o)
        def place():
            for (o,d),qs in put.items():
                h=hashlib.md5(d).digest();C2[h]=Z[o,d]=CC.get(h) or comp(d,0)
            pickle.dump(C2,open(cf,'wb'))
            ref={};done={q for v in put.values() for q in v}
            for a in LS:
                for _,o,q,_ in LS[a][1]: ref.setdefault(o,set()).add(q)
            fr=[]   # 더는 쓰이지 않는 원래 블록 자리
            for o in {o for o,_ in put}:
                v=0x800000|o>>15<<16|(o&0x7fff)|0x8000;pp={v.to_bytes(3,'little'),(v&0x7fffff).to_bytes(3,'little')};c=0
                for p in pp:
                    i=lists.rom.find(p)
                    while i>=0: c+=i not in ref[o];i=lists.rom.find(p,i+1)
                if ref[o]<=done and not c: fr.append([o,lists.size(o)])
            tot=sum(f[1] for f in fr)
            for (o,d),z in sorted(Z.items(),key=lambda q:-len(q[1])):
                b=min((f for f in fr if f[1]>=len(z)),key=lambda f:f[1],default=None)
                if b: a=b[0];R.d[a:a+len(z)]=z;b[0]+=len(z);b[1]-=len(z);n[2]+=len(z)
                else: a=R.alloc(z)
                v=snes(a);n[0]+=1;n[1]+=len(z)
                for q in put[o,d]: R.d[q:q+3]=bytes([v&255,v>>8&255,v>>16])
            print('원래 자리 재사용',n[2],'/',tot)
        for (o,L,bpp),t in s.B.items():
            c=[i for i,(x,y) in enumerate(zip(t,s.O[(o,L,bpp)])) if (x!=y).any()]
            if c: pt(o,L,untile(np.array(t),bpp)[:max(len(blk(o)),(max(c)+1)*bpp*8)])
        for o,(im,N_,bpp) in s.ob.items():
            d=untile(np.array([im[j//16*8:j//16*8+8,j%16*8:j%16*8+8] for j in range(N_)]),bpp)[:len(blk(o))]
            for L in LS:
                if any(q[1]==o for q in LS[L][1]): pt(o,L,d)
        for o,f in s.rb.items():
            assert not any(q[0]==o for q in put),hex(o);d=f(blk(o))
            for L in LS:
                if any(q[1]==o for q in LS[L][1]): pt(o,L,d)
        for k in s.ch:
            if k[0]=='m':
                b=bytearray(blk(k[1]));N=len(b)//2
                for i in range(N):
                    q=i//1024;x,y=i%32,i%1024//32
                    if N>1024: x+=32*(q&1);y+=32*(q>>1)
                    t=s.M[k][x,y];b[i*2]=t&255;b[i*2+1]=t>>8
                pt(k[1],k[2],bytes(b))
            else:
                assert k[1] not in wid.WIDE,hex(k[1]);w,h,o,_=wid.head(k[1])
                for (x,y),t in s.W[k[1]].items(): R.d[o+(y*w+x)*2:o+(y*w+x)*2+2]=bytes([t&255,t>>8])
        pickle.dump(s.chg(),open(OUT+'chg.pk','wb'))
        SP=[]   # 화면 검사용(jpc.py): 고정 문구의 새 지도 칸과 기대 그림
        for q in s.all:
            k,x,y,w,h,im,nm=q[:7]
            if k in s.dy: continue
            G=s.M.get(k) if k[0]=='m' else s.W.get(k[1])
            if not G: continue
            c=[(i,j,int(G[x+i,y+j]),im[j*8:j*8+8,i*8:i*8+8].astype(np.uint8).tobytes()) for i in range(w) for j in range(h) if (x+i,y+j) in G and not s.keep(k,x+i,y+j)]
            SP.append((str(nm)+'%s'%['%x'%z for z in k[1:]],bool(next(iter(s.env[k]))[0]),c))
        pickle.dump(SP,open(OUT+'st.pk','wb'))
        place()
        for k,(W,H,bpp,b3,runs,bt,M,_) in s.dw.items():
            mx=0x500//(bpp*8);runs=[(t+i,min(mx,n_-i)) for t,n_ in runs for i in range(0,n_,mx)];a=np.frombuffer(bt,np.uint8).reshape(-1,8,8);td=untile(a,bpp);hd=2+6*len(runs);N=hd+len(M)*2+len(td)
            if (R.p&0x7fff)+N>0x8000: R.p=(R.p|0x7fff)+1
            A=snes(R.p);p=(A&0xffff)+hd+len(M)*2;b=len(runs).to_bytes(2,'little')
            for t,n_ in runs: b+=((0x2000 if k[1] in BG2K else 0x4000 if b3 else 0)+t*bpp*4).to_bytes(2,'little')+p.to_bytes(2,'little')+(n_*bpp*8).to_bytes(2,'little');p+=n_*bpp*8
            b+=b''.join(v.to_bytes(2,'little') for v in M)+td;q=R.alloc(b);assert snes(q)==A
            o=0x68000+(k[1]&0x7fff);assert R.d[o]==W*2 or R.d[o]&0x80 or k[1] in wid.WIDE,hex(k[1]);R.d[o:o+5]=bytes([W*2,H|0x80,A&255,A>>8&255,A>>16])
        for o,b in s.raws: R.d[o:o+len(b)]=b
        import kcall;kcall.apply(R,comp)
        pickle.dump((s.dw,{k:sorted(s.env[k]) for k in s.dw},{k:[t.astype(np.uint8) for t in v] for k,v in s.B.items()}),open(OUT+'dw.pk','wb'))
        R.asm(FLUSH);R.at(0x808e9c,b'\x5c'+R.syms['flushq'].to_bytes(3,'little'),bytes.fromhex('a900435b'));R.asm(DYN);R.at(0x80e1c3,b'\x22'+R.syms['dynw'].to_bytes(3,'little')+b'\x89\x80\x00',bytes.fromhex('bf00008d898000'))
        print('바뀐 블록',n[:2],'동적 위젯',len(s.dw))
    def sheet(s,name,sc=2,W_=1560,H_=1800,sel=None):
        """전/후 비교 그림"""
        S=Image.new('RGB',(W_,H_),(40,40,40));d=ImageDraw.Draw(S);x=y=rh=0;n=0
        for k,gx,gy,w,h,im,nm,o in s.req:
            if sel and not sel(k,nm): continue
            l=k[2] if k[0]=='m' else (UE[k[1]][0][1] if k[1] in UE else wenvs(k[1])[0][2])
            pal=cgpal(l);g=s.grid(k);b3=next(iter(s.env[k]))[0];c=1<<(2 if b3 else 4)
            def rgb(a):
                r=np.zeros(a.shape+(3,),np.uint8)
                for j in range(h):
                    for i in range(w):
                        t=g.get((gx+i,gy+j),0);q=a[j*8:j*8+8,i*8:i*8+8];z=pal[q.astype(int)+(t>>10&7)*c].copy();z[q==0]=(70,0,70);r[j*8:j*8+8,i*8:i*8+8]=z
                return Image.fromarray(r).resize((w*8*sc,h*8*sc),0)
            ww=max(w*8*sc,60)+4;hh=h*8*sc*2+15
            if x+ww>W_: x=0;y+=rh+2;rh=0
            if y+hh>H_: S.save(OUT+f'{name}{n}.png');n+=1;S=Image.new('RGB',(W_,H_),(40,40,40));d=ImageDraw.Draw(S);x=y=rh=0
            d.text((x,y),('%x'%(k[1]&0xffff) if k[0]=='w' else '%x@%d,%d'%(l,gx,gy)),fill=(255,255,0));S.paste(rgb(o),(x,y+11));S.paste(rgb(im),(x,y+12+h*8*sc));x+=ww;rh=max(rh,hh)
        S.crop((0,0,W_,min(H_,y+rh))).save(OUT+f'{name}{n}.png');print(name,n+1)
if __name__=='__main__':
    import kgfxt
