"""리그전 참가자 이름(4글자): 한글 조합 입력. 기록 14C0+참가*8 (음절 번호 2바이트 x4), 표시는 8x8 타일"""
from kkey import *
from ktext import SYM_IDX
LGY=[72,92,116,136];LX=36
def tiles7():
    r=[]
    for c in [chr(0xac00+i) for i in range(11172)]+list(JL)+['_']:
        g,t=gl(c,'Galmuri7.ttf');h,w=g.shape
        if c in JL: g=g[:, :7];h=g.shape[0]
        b=bytearray(7);y=max(0,min(7-t,7-h))
        for j in range(min(h,7)):
            v=sum(int(x)<<(7-i) for i,x in enumerate(g[j][:7]))
            b[y+j]=v>>(1 if w<=5 else 0)
        if c=='_': b=bytearray(7);b[6]=0xfe
        r.append(bytes(b))
    return r
def kbpic(o):
    """BG3 자판 그림 (타일 4,9 부터 25x18)"""
    H,W=o.shape;m=np.zeros((H,W),bool)
    for r,row in enumerate(GRID):
        for c,k in enumerate(row):
            g,t=gl(k,'Galmuri11.ttf');h,w=g.shape;cy=LGY[r]-72+8;cx=LX-32+4+16*c;y=cy-h//2;x=cx-w//2;m[y:y+h,x:x+w]|=g
    [text(m,t,4,y,'Galmuri11.ttf') for t,y in(('자음과 모음을 차례로 고르면',100),('글자가 조합됩니다.',115),('예) ㅎㅏㄴㄱㅡㄹ → 한글',130))]
    return outline(m)
LK='''
.a16
.x16
lk_up:
 pha
 ldx $24
 phx
 ldx $2A
 phx
 ldx $2C
 phx
 ldx $2E
 phx
 ldx $30
 phx
 ldx $32
 phx
 ldx $34
 phx
 ldx $36
 phx
 ldx $38
 phx
 lda $13,s
 sta $20
 asl A
 tax
 lda #$0004
 sta $24
lu1:
 lda $14C0,x
 phx
 jsr lk_one
 plx
 inx
 inx
 inc $20
 dec $24
 bne lu1
 plx
 stx $38
 plx
 stx $36
 plx
 stx $34
 plx
 stx $32
 plx
 stx $30
 plx
 stx $2E
 plx
 stx $2C
 plx
 stx $2A
 plx
 stx $24
 pla
 rtl
lk_one:
 stz $2A
 cmp #$0000
 beq lo0
 cmp #$2BA5
 bcc lo1
 cmp #JBASE
 bcc lo0
 sbc #JBASE
 cmp #20
 bcs lo0
 ldx #1176
 cmp #19
 bcc lo5
 lda #$0000
 ldx #1178
lo5:
 stx $2E
 sta $2C
 bra lo3
lo0:
 inc $2A
 bra lo3
lo1:
 dec A
 stz $2C
lo2:
 cmp #588
 bcc lo6
 sbc #588
 inc $2C
 bra lo2
lo6:
 asl A
 sta $2E
lo3:
 lda $20
 asl A
 asl A
 asl A
 asl A
 tax
 phx
 stz $30
 ldy #$0000
 jsr lrow
lo4:
 lda $34
 pha
 lda $32
 pha
 iny
 jsr lrow
 lda $01,s
 ora $30
 ora $32
 sta $36
 pla
 sta $30
 pla
 sta $38
 eor #$FFFF
 and $36
 xba
 and #$FF00
 ora $38
 sta $7E3400,x
 inx
 inx
 cpy #$0008
 bcc lo4
 lda $20
 asl A
 asl A
 asl A
 clc
 adc #$5B00
 tay
 pla
 clc
 adc #$3400
 ldx #$007E
 stx $00
 ldx #$0010
 jsl $808F68
 rts
lrow:
 cpy #$0007
 bcs lr0
 lda $2A
 bne lr0
 phx
 ldx $2E
 lda LGI,x
 clc
 adc $2C
 tax
 lda LGV,x
 plx
 and #$00FF
 sta $34
 lda $2E
 clc
 adc #1180
 sta $2E
 lda $34
 asl A
 ora $34
 sta $32
 lda $34
 lsr A
 ora $32
 and #$00FF
 sta $32
 rts
lr0:
 stz $34
 stz $32
 rts
; 이름 ↔ 1440 (원래 내용은 7E3590 에 대피)
lent:
 lda $155A
 and #$00FF
 asl A
 asl A
 asl A
 clc
 adc #$14C0
 tay
 rts
lk_in:
 phx
 ldx #$0006
li1:
 lda $1440,x
 sta $7E3590,x
 dex
 dex
 bpl li1
 jsr lent
 ldx #$0000
li2:
 lda $0000,y
 sta $1440,x
 iny
 iny
 inx
 inx
 cpx #$0008
 bcc li2
 plx
 rts
lk_out:
 phx
 jsr lent
 ldx #$0000
lj1:
 lda $1440,x
 sta $0000,y
 lda $7E3590,x
 sta $1440,x
 iny
 iny
 inx
 inx
 cpx #$0008
 bcc lj1
 plx
 rts
lk_init:
 ldx #$0400
 stz $4A,x
 stz $4C,x
 stz $4E,x
lplace:
 ldx #$0400
 lda #$3030
 sta $04,x
 stz $06,x
 stz $0A,x
 lda $4A,x
 cmp #$0014
 beq lp1
 asl A
 asl A
 asl A
 asl A
 clc
 adc #LGX
 sta $08,x
 ldy $4C,x
 phx
 tyx
 lda LGKY,x
 and #$00FF
 plx
 sta $0C,x
 lda #$6C47
 sta $00,x
 rtl
lp1:
 lda #BTX
 sta $08,x
 lda #$00C8
 sta $0C,x
 lda #$640C
 sta $00,x
 rtl
lk_frame:
 ldx #$0400
 lda $1C
 bit #$1000
 bne ldone
 bit #$8080
 bne lpress
 bit #$4040
 bne lback
 lda $18
 and #$0F00
 beq lfe
 jsr move
 ldx #$0400
 lda $4A,x
 cmp #$0014
 bne lf1
 stz $4E,x
lf1:
 jsl $80E42F
lfe:
 jsl lplace
; 깜빡이는 밑줄
 inc $1558
 lda $1558
 and #$000F
 bne lfx
 jsr lk_in
 jsr count
 jsr lk_out2
 cpy #$0008
 bcs lfx
 tya
 lsr A
 sta $20
 lda $155A
 and #$00FF
 asl A
 asl A
 clc
 adc $20
 sta $20
 lda $1558
 and #$0010
 beq lf2
 lda #JBASE+19
lf2:
 jsr lk_one
lfx:
 rtl
lk_out2:
 phy
 jsr lk_out
 ply
 rts
ldone:
 jsr lk_in
 ldy #$0000
ld1:
 lda $1440,y
 cmp #$2BA5
 bcs ld2
 iny
 iny
 cpy #$0008
 bcc ld1
 jsr lk_out
 jsl lplace
 lda $155A
 and #$00FF
 pha
 asl A
 asl A
 jsl lk_up
 pla
 ora #$8000
 sta $155A
 inc $1552
 jsl $809C26
 jsl $80E42A
 rtl
ld2:
 jsr lk_out
lwarn:
 jsl $80E434
 bra lfe
lpress:
 lda $4A,x
 cmp #$0014
 beq ldone
 jsr key
 cmp #$00FF
 beq lwarn
 pha
 jsr lk_in
 pla
 jsr input
 php
 jsr lk_out
 plp
 bcs lwarn
 jsl $80E42A
lshow:
 lda $155A
 and #$00FF
 asl A
 asl A
 jsl lk_up
 brl lfe
lback:
 jsr lk_in
 jsr count
 cpy #$0000
 beq ld2
 jsr bksp
 jsr lk_out
 jsl $80E42F
 bra lshow
'''
def install_league(R):
    T=np.array([list(b) for b in tiles7()],np.uint8);S_=T[:11172].reshape(19,588,7);V={};ix=[]
    for y in range(7):
        for v in [S_[:,q,y] for q in range(588)]+[T[11172:11191,y],np.repeat(T[11191,y],19)]: ix.append(V.setdefault(v.tobytes(),len(V))*19)
    vv=b''.join(V);assert len(vv)<0x7fff;print('작은 글꼴',len(vv),len(ix)*2)
    LV=snes(R.alloc(vv+b'\0'));LI=snes(R.alloc(b''.join(v.to_bytes(2,'little') for v in ix)))
    R.syms.update(LGV=LV,LGI=LI,LGX=LX,BTX=0xC0,LGKY=snes(R.alloc(bytes(LGY))))
    R.asm(LK);S=R.syms;l=lambda n:S[n].to_bytes(3,'little')
    R.at(0x86f0a2,b'\x22'+l('lk_up')+b'\x80\x12',bytes.fromhex('a8a904008520'))
    R.at(0x86f374,b'\x5c'+l('lk_frame'),bytes.fromhex('20cef4a2'));R.at(0x86f364,b'\x22'+l('lk_init'),bytes.fromhex('2277f386'))
    # 타석 결과 짝 표: 볼넷·사구·삼낫·고의·희야·희실·삼진, 2·3은 한 벌만
    for i,v in {0x13:5,0x15:5,0x17:5,0x19:6,0x1b:6,0x1d:6,0x26:19,0x27:7,0x29:14,0x2a:30,0x2b:23,0x2c:13,0x2d:15,0x2e:22,0xce:22,0xb8:30,0xb9:16}.items(): R.d[0x45c4+i]=v
    R.at(0x87b9fb,bytes.fromhex('8010'),bytes.fromhex('a2ac'))   # 우승 화면: 가나 글꼴 직접 전송을 건너뛴다(목록 858b 의 한글 글자를 그대로 쓴다)
    R.at(0x86ee5e,bytes.fromhex('a90000'),bytes.fromhex('a9a3a3'));R.at(0x86ee66,bytes.fromhex('e03000'),bytes.fromhex('e01800'))
    R.at(0x86f1bd,bytes.fromhex('8a0a0a0aaabdc014d011800d'),bytes.fromhex('8a0a0aaaa9040085'))
