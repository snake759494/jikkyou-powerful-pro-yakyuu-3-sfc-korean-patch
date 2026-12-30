"""석세스 대사 엔진 한글화: 글꼴(1bpp 전 음절), 번역문 삽입, 코드 패치"""
from kcore import *
import re
import pas
SYMS=' \u2009!(),-.“”:·~0123456789?ABCDEFGHIJKLMNOPQRSTUVWXYZ/=%&+ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
NSY=11172
SYM_IDX={c:NSY+i for i,c in enumerate(SYMS)}
FN='Galmuri11.ttf'
def g11(c):
    if c=="\u2009": c=" "
    """12행 1bpp → 24바이트(16비트, bit15=왼쪽). 왼쪽 1픽셀은 외곽선 자리"""
    g,t=gl(c,FN);t=int(t);m=np.zeros((12,16),bool)
    if g.size: y=max(0,11-t);g=g[:12-y];m[y:y+len(g),1:1+g.shape[1]]=g
    return np.packbits(m,axis=1)[:,::-1].tobytes()
def adv(c):
    if '가'<=c<='힣': return 12
    if c==' ': return 5
    if c=='\u2009': return 2
    return gl(c,FN)[0].shape[1]+(2 if c in '!.,:·' else 1)
def idx(c): return ord(c)-0xac00 if '가'<=c<='힣' else SYM_IDX[c]
# 말투: 주인공 호칭에 따라 말끝을 바꾼다
W={
'A':['습니다','다','슴다','다해','답니다','심더','데이','당께','구먼유','노라','소이다','지 말입니다'],
'P':['습니다','습니다','슴다','습니다해','사옵니다','심더','심더','습니당께','구먼유','사옵니다','소이다','습니다'],
'B':['입니다','이다','임다','이다해','이랍니다','입니더','이데이','이랑께','이구먼유','이로다','이오이다','이지 말입니다'],
'I':['저','나','나','나','미','지','내','이 몸','지','소생','소인','본인'],
'Ie':['저는','나는','나는','나는','미는','지는','내는','이 몸은','지는','소생은','소인은','본인은'],
'Ig':['제가','내가','내가','내가','미가','지가','내가','이 몸이','지가','소생이','소인이','본인이'],
'Iu':['저의','나의','나의','나의','미의','지의','나의','이 몸의','지의','소생의','소인의','본인의'],
'M':['어머님','엄마','어머니','어머니','마이 마더','어무이','어무이','엄니','엄니','어머님','어머님','어머니'],
}
WK=list(W)
JOSA=[('은','는'),('이','가'),('을','를'),('과','와'),('아','야'),('이',''),('으','')]   # 받침 있음/없음
JX={'은':0,'이':1,'을':2,'와':3,'아':4,'(이)':5,'으':6}
SPC=0xeffe;SPC2=0xeffb;NL=0xeffd;SUB=0xeffc;RET=0xefff
w=lambda v:bytes([v>>8&255,v&255])
class T:
    def __init__(s): s.need=set()
    def enc(s,t):
        t=t.replace('이{B}','{B}');t=re.sub(r'\{이(야|라고|라니|라도|던가|라)\}',r'{(이)}\1',t)
        t=re.sub(r' */ *','/',t);t=re.sub(r'\{c0\}((?:\{(?:은|이|을|와|으|아)\}|[가-힣])+)',r'\1{c0}',t);t=re.sub(r' (\{c\d\})','\u2009\\1',t);t=t.replace('{c0} ','{c0}\u2009');o=b'';i=0
        while i<len(t):
            c=t[i]
            if c=='{':
                j=t.index('}',i);k=t[i+1:j];i=j+1
                if k in W: o+=w(0xee00|WK.index(k))
                elif k in JX: o+=w(0xed00|JX[k])
                elif re.fullmatch(r'c\d',k): o+=bytes([0x0a,int(k[1])])
                elif k in INV: o+=bytes([INV[k]])
                elif re.fullmatch(r'[0-9a-f]{2,}',k): o+=bytes.fromhex(k)
                else: raise Exception(('토큰',k,t))
                continue
            i+=1
            if c==' ': o+=w(SPC)
            elif c=='\u2009': o+=w(SPC2)
            elif c=='/': o+=w(NL)
            elif c=='.' and t[i:i+2]=='..': o+=w(0x8000|idx('.'))
            else: s.need.add(c);o+=w(0x8000|idx(c))
        return o
INV={v[1:-1]:k for k,v in pas.SYM.items() if v[0]=='{'}
def width(o):
    """부호열 → 픽셀 폭(줄 하나)"""
    n=0;i=0
    while i<len(o):
        if o[i]<0x80: i+=1+pas.ARG.get(o[i],0);continue
        v=o[i]<<8|o[i+1];i+=2
        n+=5 if v==SPC else 2 if v==SPC2 else 12 if v<0x8000+NSY or v>=0xed00 else adv(SYMS[v-0x8000-NSY])
    return n
def load():
    tr={}
    for i in(1,2,3):
        for l in open(ROOT+f'/ko/t{i}.txt',encoding='utf-8'):
            l=l.rstrip('\n')
            if l: a,_,t=l.partition(' ');tr[int(a,16)]=t
    return tr
def fonts(R):
    """E0~E8: 12행 글꼴. 뱅크당 1365자"""
    f=[g11(chr(0xac00+i)) for i in range(NSY)]+[g11(c) for c in SYMS];p=0x300000
    for k in range(0,len(f),1365):
        q=b''.join(f[k:k+1365]);R.d[p:p+len(q)]=q;p+=0x8000
    R.p=p-0x8000+len(q);return p
CODE='''
.a16
.x16
xrd:
 lda $15B6
 and #$00E0
 cmp #$00E0
 beq xr2
 txa
 bpl xr3
 lda $15B6
 bne xr1
 lda $890000,x
 rtl
xr1:
 lda $AF0000,x
 rtl
xr3:
 lda $AF8000,x
 rtl
xr2:
 stx $2C
 lda $15B6
 sta $2E
 lda [$2C]
 rtl
; ---- 글자 처리. A=부호, 1582=다음 위치. 반환 A=처리 번호
xch:
 cmp #$F000
 bcc xc1
 and #$0FFF
 sta $2C
 asl A
 adc $2C
 tax
 ldy $1582
 lda PTAB,x
 sta $1582
 lda $15B6
 and #$0001
 cpy #$8000
 bcs xc0
 ora #$0002
xc0:
 xba
 sta $2C
 lda PTAB2,x
 and #$00FF
 ora $2C
 sta $15B6
 lda $1586
 cmp $158A
 beq xc2
 lda $1ED2
 cmp #$2BA4
 beq xc3
 cmp #$2BA5
 bne xc2
xc3:
 jsr look
 bcc xc2
 lda #$0002
 rtl
xc2:
 lda #$0001
 rtl
xc1:
 cmp #$EF00
 bcs xctl
 cmp #$EE00
 bcs xwo1
 cmp #$ED00
 bcc xglyph
 brl xjosa
xglyph:
 and #$7FFF
 brl glyph
xwo1:
 brl xword
xctl:
 cmp #$EFFE
 beq xspc
 cmp #$EFFB
 beq xsp3
 cmp #$EFFD
 beq xnl
 cmp #$EFFC
 beq xsub
 ldx $1582
 jsr rdx
 sta $1582
 lda $15B6
 bit #$0200
 beq xrt
 lda $1582
 and #$7FFF
 sta $1582
 lda $15B6
xrt:
 xba
 and #$0001
 sta $15B6
 lda #$0001
 rtl
xnl:
 lda $1586
 cmp $158A
 beq one
 lda #$0002
 rtl
one:
 lda #$0001
 rtl
xsub:
 lda $1ED4
 sta $1582
 bra one
xspc:
 lda $1586
 cmp $158A
 beq one
 jsr look
 bcs xsp2
 lda #$2BA4
 brl glyph
xsp2:
 lda #$0002
 rtl
xsp3:
 lda $1586
 cmp $158A
 beq one
 jsr look
 bcs xsp2
 lda #$2BA5
 brl glyph
; 말투 단어: EE00|종류
xword:
 and #$00FF
 sta $2C
 asl A
 adc $2C
 asl A
 asl A
 sta $2C
 jsr pers
 clc
 adc $2C
 asl A
 tax
 lda $1582
 sta $1ED4
 lda $15B6
 and #$00FF
 cmp #TBANKA
 beq xw1
 lda WTABB,x
 bra xw2
xw1:
 lda WTABA,x
xw2:
 sta $1582
 bra one
pers:
 lda $1451
 and #$000F
 cmp #$000F
 bne pe1
 lda $88
 and #$000F
 cmp #$000C
 bcc pe1
 lda $1402
 dec A
 beq pe2
 cmp #$000C
 bcc pe1
pe2:
 lda #$0002
pe1:
 rts
rdx:
 stx $2C
 lda $15B6
 sta $2E
 lda [$2C]
 rts
; 조사: ED00|종류
xjosa:
 and #$00FF
 sta $2A
 lda $1ED2
 cmp #$2BA4
 bcs xj5
xj1:
 cmp #$0700
 bcc xj2
 sbc #$0700
 bra xj1
xj2:
 cmp #$001C
 bcc xj3
 sbc #$001C
 bra xj2
xj3:
 cmp #$0000
 beq xj4
 cmp #$0008
 bne xj6
 lda $2A
 cmp #$0006
 beq xj4
xj6:
 lda $2A
 asl A
 bra xj7
xj5:
 sec
 sbc #$2BA4
 tax
 lda SYMB,x
 and #$00FF
 bra xj3
xj4:
 lda $2A
 asl A
 inc A
xj7:
 asl A
 tax
 lda JTAB,x
 cmp #$FFFF
 beq xj8
 brl glyph
xj8:
 lda #$0001
 rtl
; ---- 이름 글자 (1440 워드). 반환 4=끝
xname:
 cpx #$144C
 bcs xn9
 lda $0000,x
 cmp #$FFFF
 beq xn9
 inx
 inx
 stx $1582
 and #$3FFF
 bne xn1
 lda #$0000
 rtl
xn1:
 dec A
 brl glyph
xn9:
 lda #$0004
 rtl
; ---- 글리프 A 를 현재 픽셀 위치에 찍는다. 0=완료, 자리 없으면 줄바꿈(2)
; 상태: 16E6=열 16E8=행 16EA=색 16EC=열 안 픽셀 16F2=타일 / 7F0800 앞열:현재열 채움 16행
advof:
 cmp #$2BA4
 bcc ad1
 phx
 sbc #$2BA4
 tax
 lda ATAB,x
 and #$00FF
 plx
 rts
ad1:
 lda #$000C
 rts
valid:
 lda $1ED6
 cmp $1586
 bne va1
 lda $1ED8
 cmp $1588
 bne va1
 lda $1EDA
 cmp $15AA
 bne va1
 clc
 rts
va1:
 sec
 rts
curpx:
 jsr valid
 bcs cu1
 lda $1586
 dec A
 asl A
 asl A
 asl A
 clc
 adc $1EDC
 rts
cu1:
 lda $1586
 asl A
 asl A
 asl A
 rts
limit:
 lda $158C
 inc A
 inc A
 asl A
 asl A
 asl A
 rts
glyph:
 pha
 jsr advof
 sta $24
 jsr limit
 sta $22
 jsr curpx
 clc
 adc $24
 cmp $22
 bcc gl1
 lda $1586
 cmp $158A
 beq gl1
 pla
 lda $1582
 dec A
 dec A
 sta $1582
 lda #$0002
 rtl
gl1:
 jsr valid
 bcc gl3
 ldx #$001E
 lda #$0000
gl2:
 sta $7F0800,x
 dex
 dex
 bpl gl2
 stz $1EDC
 jsr newtile
 sta $1EE2
 lda $1586
 inc A
 sta $1ED6
 lda $1588
 sta $1ED8
 lda $15AA
 sta $1EDA
gl3:
 pla
 sta $1ED2
 ldx #$00E0
gl5:
 cmp #$0555
 bcc gl6
 sbc #$0555
 inx
 bra gl5
gl6:
 stx $2E
 asl A
 asl A
 asl A
 sta $2C
 asl A
 clc
 adc $2C
 ora #$8000
 sta $2C
; 1단계: 채움 합치기. 7F0840=위 여백 포함 HI(+4..), 7F0880=LO
 ldx #$0000
 txa
gm0:
 sta $7F0840,x
 sta $7F0880,x
 inx
 inx
 cpx #$0028
 bcc gm0
 ldx #$0000
gm1:
 lda $7F0800,x
 sta $26
 stz $28
 cpx #$0004
 bcc gm4
 cpx #$001C
 bcs gm4
 txa
 sec
 sbc #$0004
 tay
 lda [$2C],y
 beq gm4
 xba
 pha
 and #$FF00
 sta $28
 pla
 and #$00FF
 sta $2A
 ldy $1EDC
 beq gm3
gm2:
 lsr $2A
 ror $28
 dey
 bne gm2
gm3:
 lda $26
 ora $2A
 sta $26
gm4:
 lda $26
 sta $7F0842,x
 lda $28
 sta $7F0882,x
 inx
 inx
 cpx #$0020
 bcc gm1
; 2단계: 외곽선과 타일 출력. $20=버퍼
 lda $1EE4
 clc
 adc #$0060
 and #$01FF
 cmp #$0180
 bcc gt0
 lda #$0000
gt0:
 sta $1EE4
 clc
 adc #$0900
 sta $20
 ldx #$0000
gt1:
 lda $7F0882,x
 asl A
 sta $28
 lda $7F0842,x
 rol A
 sta $26
 lda $7F0842,x
 lsr A
 ora $26
 sta $26
 lda $7F0882,x
 ror A
 ora $28
 ora $7F0880,x
 ora $7F0884,x
 sta $28
 lda $7F0842,x
 eor #$FFFF
 pha
 lda $26
 ora $7F0840,x
 ora $7F0844,x
 and $01,s
 sta $26
 pla
 lda $7F0882,x
 eor #$FFFF
 and $28
 sta $28
; 열0 = HI 아래바이트, 열1 = LO 위, 열2 = LO 아래
 phx
 lda $7F0842,x
 and #$00FF
 sta $2A
 lda $26
 xba
 and #$FF00
 ora $2A
 pha
 lda $7F0882,x
 xba
 and #$00FF
 sta $2A
 lda $28
 and #$FF00
 ora $2A
 pha
 lda $7F0882,x
 and #$00FF
 sta $2A
 lda $28
 xba
 and #$FF00
 ora $2A
 pha
 ldx $20
 pla
 sta $7F0040,x
 pla
 sta $7F0020,x
 pla
 sta $7F0000,x
 inx
 inx
 stx $20
 plx
 inx
 inx
 cpx #$0020
 bcs gt2
 brl gt1
gt2:
 lda $20
 sec
 sbc #$0020
 sta $20
; 열 출력. $24=폭 → $22=끝 픽셀
 lda $1EDC
 clc
 adc $24
 sta $22
 stz $28
 lda $1EE2
 sta $2A
 lda $1ED6
 dec A
 sta $26
go1:
 jsr putcol
 lda $28
 clc
 adc #$0008
 sta $28
 cmp $22
 beq go2
 bcs go4
go2:
 lda $20
 clc
 adc #$0020
 sta $20
 inc $26
 lda $158C
 inc A
 cmp $26
 bcc go4
 jsr newtile
 sta $2A
 bra go1
go4:
; 상태 갱신: 밀어낼 열 수 = $22>>3
 lda $22
 lsr A
 lsr A
 lsr A
 tay
 clc
 adc $1ED6
 sta $1ED6
 sta $1586
 lda $2A
 sta $1EE2
 lda $22
 and #$0007
 sta $1EDC
 ldx #$0000
gs1:
 cpy #$0001
 beq gs2
 bcs gs3
 lda $7F0842,x
 bra gs4
gs2:
 lda $7F0842,x
 xba
 and #$FF00
 sta $26
 lda $7F0882,x
 xba
 and #$00FF
 ora $26
 bra gs4
gs3:
 lda $7F0882,x
gs4:
 sta $7F0800,x
 inx
 inx
 cpx #$0020
 bcc gs1
 lda #$0000
 rtl
; 타일 2개(위아래) 배정. 1584 는 0~1FE
newtile:
 lda $1584
 pha
 inc A
 inc A
 and #$01FF
 sta $1584
 pla
 rts
; 열 하나: $20=그림(7F) $2A=타일 $26=열
putcol:
 lda $2A
 asl A
 asl A
 asl A
 clc
 adc #$4C00
 tay
 lda #$007F
 sta $00
 lda $20
 ldx #$0020
 jsl $808F68
 lda $1588
 asl A
 asl A
 asl A
 clc
 adc $150E
 asl A
 asl A
 pha
 and #$03E0
 clc
 adc $26
 adc $15A2
 tay
 jsl $808F19
 lda $2A
 clc
 adc #$2180
 ora $15AA
 jsl $808F48
 jsl $808F53
 pla
 clc
 adc #$0020
 and #$03E0
 clc
 adc $26
 adc $15A2
 tay
 jsl $808F19
 lda $2A
 clc
 adc #$2181
 ora $15AA
 jsl $808F48
 jsl $808F53
 rts
; ---- 다음 낱말이 줄에 들어가는지: 넘치면 C=1
look:
 jsr limit
 sta $26
 jsr curpx
 clc
 adc #$0006
 sta $28
 ldx $1582
lo1:
 jsr rdx
 xba
 cmp #$8000
 bcc lo5
 cmp #$F000
 bcs lox
 cmp #$EF00
 bcs lox
 inx
 inx
 cmp #$EE00
 bcs lo4
 cmp #$ED00
 bcs lo2
 and #$7FFF
 jsr advof
 clc
 adc $28
 sta $28
 bra lo1
lox:
 brl lo9
lo4:
 lda #$0018
 bra lo3
lo2:
 lda #$000C
lo3:
 clc
 adc $28
 sta $28
 bra lo1
lo5:
 and #$7F00
 xba
 inx
 cmp #$000A
 beq lo6
 cmp #$001C
 beq lo8
 cmp #$0014
 beq lo8
 cmp #$0031
 beq lo8
 cmp #$003C
 beq lo8
 cmp #$0013
 bne lo9
 ldy #$0000
lo7:
 lda $1440,y
 beq lo12
 cmp #$FFFF
 beq lo12
 lda $28
 clc
 adc #$000C
 sta $28
 iny
 iny
 cpy #$0008
 bcc lo7
lo12:
 brl lo1
lo6:
 inx
 brl lo1
lo8:
 cmp #$001C
 bne lo11
 inx
 inx
lo11:
 lda $28
 clc
 adc #$0026
 sta $28
 brl lo1
lo9:
 lda $26
 cmp $28
 bcs lo10
 sec
 rts
lo10:
 clc
 rts
'''
NOSP={0x8d4c,0xd4c5,0x999d,0x99a7,0x99af,0xa230,0xa236,0xbb30,0xbb36,0xbf4e,0xbf54,0xbf5c,0xf36c,0xf47e,0xf5ec,0xfa08,0x9c7d}
def join(P,TK,get):
    """이음새에서 띄어쓰기가 필요한 구간 주소"""
    st={p[0]:p for p in P};ix={t[0]:i for i,t in enumerate(TK)};r=set()
    for a,b,c in P:
        if b not in ix or a in NOSP: continue
        for x,k,v in TK[ix[b]:ix[b]+6]:
            if x in st:
                n=get(st[x]) or '';
                if n and not re.match(r'[.,!?)/]|로 |\{이\}|\{은\}|\{을\}',n): r.add(a)
                break
            if k in(0x31,0x3c,0x13,0x14,0x1c) or k==0x08 and v!=b'\xc6\xc6': r.add(a);break
            if k not in {0x0d,0x0b,0x0c,0x0e,0x3f,0x11,0x12,0x35,0x2b,0x28,*range(0x20,0x28)}: break
    return r
def install(R):
    fonts(R);t=T();tr=load();P,TK,tg=pas.passages();jp={}
    for a,b,c in P:
        if a in tr: jp.setdefault(pas.s(c),tr[a])
    # 말투 단어는 두 텍스트 뱅크에 모두 둔다
    words=b'';wo=[]
    for k in WK:
        for x in W[k]: wo.append(len(words));words+=t.enc(x)+w(SUB)
    banks=[bytearray(words),bytearray(words)];ents=[];seen={};warn=[]
    ix={x[0]:i for i,x in enumerate(TK)}
    sp=join(P,TK,lambda p:tr.get(p[0],jp.get(pas.s(p[2]))))
    for a,b,c in P:
        sj=pas.s(c);k=tr.get(a,jp.get(sj))
        if k is None or k=='=' : continue
        if a in(0x84cd,0x8484,0x84d3) and '{은}' in k: k=k.rstrip()+' '
        i=ix[a]
        if TK[i-1][1]==0x0a and TK[i-2][1]==0x08 and TK[i-3][1]==0x0a:   # 색 다른 낱말 뒤 조사는 낱말 색으로
            k=re.sub(r'^(\{(?:이|을|와)\}|에) ?',lambda m:'{c%d}'%TK[i-3][2][0]+m[1]+' {c%d}'%TK[i-1][2][0],k)
        if a in sp and not re.search(r'[/ ]$',k): k+=' '
        o=t.enc(k)
        if 0x71a<=a<0xa40 or 0x1448<=a<0x15f0:
            if width(o)>28*8: warn.append((hex(a),width(o),k))
        cur=b if a<0x8000 else b           # 복귀 주소
        ad=a if a>=0x8000 else a
        # AF 뱅크: 실행 주소가 8000 이상 방식(플래그1)일 수도, 8000 미만 방식일 수도 있다 → 복귀는 플래그로 구분
        ents.append((a,b,o))
    B0=R.p>>15;B0=B0 if R.p&0x7fff==0 else B0+1
    out=[]
    for a,b,o in ents:
        ret=b if a>=0x8000 else b|0x8000
        body=o+w(RET)+bytes([ret&255,ret>>8])
        key=(body);
        if key not in seen:
            q=0 if len(banks[0])+len(body)<=0x8000 else 1
            seen[key]=len(out);out.append((q,len(banks[q])|0x8000));banks[q]+=body
        n=seen[key];R.d[pas.off(a):pas.off(a)+2]=w(0xf000|n)
    assert len(out)<0x1000
    for q in(0,1): R.d[(B0+q)*0x8000:(B0+q)*0x8000+len(banks[q])]=banks[q]
    R.p=(B0+1)*0x8000+len(banks[1])
    tb=0x80|B0
    ptab=b''.join(bytes([p&255,p>>8,(0x80|(B0+q))]) for q,p in out)
    pt=snes(R.alloc(ptab+b'\0'))
    wt=b''.join((v|0x8000).to_bytes(2,'little') for v in wo);wa=snes(R.alloc(wt))
    jt=b''.join((idx(x) if x else 0xffff).to_bytes(2,'little') for p in JOSA for x in p);ja=snes(R.alloc(jt))
    sb=[0]*(len(SYMS)+1)
    for c,v in {'0':1,'1':8,'3':1,'6':1,'7':8,'8':8,'L':8,'M':1,'N':1,'R':8}.items(): sb[SYM_IDX[c]-NSY]=v
    sa=snes(R.alloc(bytes(sb)))
    R.syms.update(PTAB=pt,PTAB2=pt+2,WTABA=wa,WTABB=wa,JTAB=ja,SYMB=sa,TBANKA=tb&255,ATAB=snes(R.alloc(bytes(adv(c) for c in SYMS))))
    R.asm(CODE)
    # 뱅크88 접속부
    R.at(0x88cf69,b'\x22'+(R.syms['xrd']).to_bytes(3,'little')+b'\x60',bytes.fromhex('8a100fadb6'))
    src='''
.a16
.x16
hchar:
 inx
 stx $1582
 jsl L_xch
disp:
 asl A
 tax
 lda L_htab,x
 sta $00
 jmp (0)
htab:
 .dw $D17A,h1,$D17B,$D17A,$CF2B
h1:
 ldx $1582
 jmp $CFF7
'''.replace('jmp (0)','.db $6C,$00,$00')
    R.syms['L_xch']=R.syms['xch'];R.syms['L_htab']=0
    A=assemble
    b,S=A(src,0x88debf,{'L_xch':R.syms['xch'],'L_htab':0x880000});R.syms['L_htab']=0x880000|(S['htab']&0xffff)
    b,S=A(src,0x88debf,{'L_xch':R.syms['xch'],'L_htab':R.syms['L_htab']});assert len(b)<=0x75,len(b)
    R.at(0x88debf,b,bytes.fromhex('e88e8215'))
    b,_=A('''
.a16
.x16
 ldx $1582
 jsl L_xname
 jmp D
''',0x88cee5,{'L_xname':R.syms['xname'],'D':S['disp']&0xffff});R.at(0x88cee5,b,bytes.fromhex('ae8215'))
    print('대사',len(ents),'고유',len(out),'글자',len(t.need),'뱅크',hex(tb),[len(x) for x in banks],'남은 위치',hex(R.p));
    for x in warn: print('폭 초과',x)
    return t
if __name__=='__main__':
    R=Rom();install(R);R.save(ROOT+'/out/kor.sfc')
