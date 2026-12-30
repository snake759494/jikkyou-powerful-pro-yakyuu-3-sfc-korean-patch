"""석세스 선수작성 이름 입력 → 두벌식 한글 조합 자판"""
from kname import *
JL='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ';JV='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
GRID=['ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋ','ㅌㅍㅎㄲㄸㅃㅆㅉ','ㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣㅐ','ㅒㅔㅖㅘㅙㅚㅝㅞㅟㅢ']
GY=[0,1,3,4]     # 화면 줄(16픽셀)
JT='ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'
CT={'ㄳ':'ㄱㅅ','ㄵ':'ㄴㅈ','ㄶ':'ㄴㅎ','ㄺ':'ㄹㄱ','ㄻ':'ㄹㅁ','ㄼ':'ㄹㅂ','ㄽ':'ㄹㅅ','ㄾ':'ㄹㅌ','ㄿ':'ㄹㅍ','ㅀ':'ㄹㅎ','ㅄ':'ㅂㅅ'}
CV={'ㅘ':'ㅗㅏ','ㅙ':'ㅗㅐ','ㅚ':'ㅗㅣ','ㅝ':'ㅜㅓ','ㅞ':'ㅜㅔ','ㅟ':'ㅜㅣ','ㅢ':'ㅡㅣ'}
def outline(m):
    o=np.zeros_like(m)
    for dy in(-1,0,1):
        for dx in(-1,0,1): o|=np.roll(np.roll(m,dy,0),dx,1)
    return np.where(m,1,np.where(o,2,0)).astype(np.uint8)
def text(m,s,x,base,fn,sp=1):
    for c in s:
        g,t=gl(c,fn)
        if c==' ': x+=6;continue
        y=base-int(t);m[y:y+g.shape[0],x:x+g.shape[1]]|=g;x+=g.shape[1]+sp
    return x
def panel():
    """25x18 타일 판 (타일 열 2, 줄 8 부터)"""
    m=np.zeros((144,200),bool)
    for r,row in enumerate(GRID):
        for c,k in enumerate(row):
            g,t=gl(k,'Galmuri14.ttf');h,w=g.shape;y=GY[r]*16+(16-h)//2;x=8+c*16+(16-w)//2;m[y:y+h,x:x+w]|=g
    text(m,'자음과 모음을 차례로 고르면',12,6*16+11,FN);text(m,'글자가 조합됩니다.',12,7*16+11,FN);text(m,'예) ㅎㅏㄴㄱㅡㄹ → 한글',12,8*16+11,FN)
    o=outline(m);ti={};td=[];mp=[]
    for ty in range(18):
        for tx in range(25):
            t=o[ty*8:ty*8+8,tx*8:tx*8+8];b=b''.join(bytes([sum(int(v&1)<<(7-i) for i,v in enumerate(r)),sum(int(v>>1&1)<<(7-i) for i,v in enumerate(r))]) for r in t)
            if b not in ti: ti[b]=len(td);td.append(b)
            mp.append(ti[b])
    return b''.join(td),mp
CK='''
.a16
.x16
kb_init:
 jsl $808E98
 lda #TPLEN
 sta $1EF6
 lda #TPAN
 sta $1EF8
 lda #$4C00
 sta $1EFA
ki1:
 lda #TPANB
 sta $00
 lda $1EF8
 ldy $1EFA
 ldx #$0400
 jsl $808F68
 jsl $808E98
 lda $1EF8
 clc
 adc #$0400
 sta $1EF8
 lda $1EFA
 clc
 adc #$0200
 sta $1EFA
 lda $1EF6
 sec
 sbc #$0400
 sta $1EF6
 beq ki2
 bcs ki1
ki2:
 lda #TPANB
 sta $00
 lda #TMAP
 ldy #$3D00
 ldx #$0480
 jsl $808F68
 jsl $808E98
 lda $1440
 cmp #$FFFF
 bne ki3
 stz $1440
ki3:
 ldx #$0006
ki4:
 lda $1440,x
 cmp #$2BA5
 bcc ki5
 stz $1440,x
ki5:
 dex
 dex
 bpl ki4
 stz $1448
 stz $144A
 jsr redraw
 rtl
redraw:
 lda #$0001
 sta $1EF0
 jsl nm_buf
 stz $1EF0
 jsl $88E6D4
 rts
; 글자 수 → Y (바이트 단위)
count:
 ldy #$0000
co1:
 lda $1440,y
 beq co2
 iny
 iny
 cpy #$0008
 bcc co1
co2:
 rts
; ---- 매 프레임. 반환 0 없음 1 완료 2 취소 3 경고음
kb:
 jsr count
 tya
 sta $1EF2
 ldx #$0460
 stz $00,x
 cmp #$0008
 bcs kf1
 lda $56
 bit #$0008
 bne kf1
 lda #$59C8
 sta $00,x
kf1:
 lda #$3030
 sta $04,x
 stz $06,x
 stz $0A,x
 lda $1EF2
 asl A
 sta $20
 asl A
 clc
 adc $20
 adc #$0036
 sta $08,x
 lda #$0028
 sta $0C,x
 ldx #$0400
 jsr place
 phx
 jsl $81A7D5
 plx
 lda $0046
 bit #$1000
 bne kdone
 bit #$8080
 bne kpress
 bit #$4040
 bne kback
 and #$0F00
 bne kmv
 lda $0040
 and #$0F00
 bne kheld
 lda #$000A
 sta $44,x
 bra kz
kheld:
 pha
 lda $44,x
 beq kh2
 dec A
 sta $44,x
 pla
kz:
 lda #$0000
 rtl
kh2:
 lda #$0004
 sta $44,x
 pla
 bra kmv2
kmv:
 pha
 lda #$000E
 sta $44,x
 pla
kmv2:
 sta $1EF4
 jsl $80E42F
 ldx #$0400
 lda $1EF4
 jsr move
 jsr place
 bra kz
kdone:
 jsr count
 cpy #$0000
 beq kwarn
kd1:
 dey
 dey
 bmi kd2
 lda $1440,y
 cmp #$2BA5
 bcc kd1
kwarn:
 lda #$0003
 rtl
kd2:
 jsl nm_buf
 jsl $88E6D4
 lda #$0001
 rtl
kback:
 jsr count
 cpy #$0000
 bne kb1
 lda #$0002
 rtl
kb1:
 jsr bksp
 jsr redraw
 jsl $80E42F
 bra kz
kpress:
 lda $4A,x
 cmp #$0014
 bne kp1
 lda $4E,x
 beq kdone
 cmp #$0001
 beq kback1
 ldx #$000A
kp0:
 stz $1440,x
 dex
 dex
 bpl kp0
 jsr redraw
 jsl $80E42F
 brl kz
kback1:
 jsr count
 cpy #$0000
 beq kwarn
 bra kb1
kp1:
 jsr key
 cmp #$00FF
 beq kwarn
 jsr input
 bcs kwarn
 jsr redraw
 jsl $80E42A
 brl kz
; 현재 칸의 자모 코드
key:
 lda $4C,x
 asl A
 asl A
 asl A
 asl A
 clc
 adc $4A,x
 phx
 tax
 lda KGRID,x
 and #$00FF
 plx
 rts
place:
 lda #$3030
 sta $04,x
 lda $4A,x
 cmp #$0014
 beq pl1
 asl A
 asl A
 asl A
 asl A
 clc
 adc #$0018
 adc #PXO
 sta $08,x
 ldy $4C,x
 phx
 tyx
 lda KGY,x
 and #$00FF
 plx
 sta $0C,x
 lda #$59D8
 sta $00,x
 rts
pl1:
 lda #$00D8
 sta $08,x
 ldy $4E,x
 phx
 tyx
 lda $8AF8C1,x
 and #$00FF
 plx
 sta $0C,x
 lda #$63F6
 sta $00,x
 rts
move:
 ldy $4A,x
 cpy #$0014
 beq mvb
 bit #$0800
 bne mu
 bit #$0400
 bne md
 bit #$0200
 bne ml
 inc $4A,x
 jsr key
 cmp #$00FF
 bne mv9
mbtn:
 lda #$0014
 sta $4A,x
 lda $4C,x
 lsr A
 sta $4E,x
mv9:
 rts
ml:
 dec $4A,x
 bpl mv9
 bra mbtn
mu:
 lda $4C,x
 dec A
 and #$0003
 bra mc
md:
 lda $4C,x
 inc A
 and #$0003
mc:
 sta $4C,x
mc1:
 jsr key
 cmp #$00FF
 bne mv9
 dec $4A,x
 bra mc1
mvb:
 bit #$0800
 bne mbu
 bit #$0400
 bne mbd
 pha
 lda $4E,x
 asl A
 cmp #$0004
 bcc mb1
 lda #$0003
mb1:
 sta $4C,x
 pla
 bit #$0200
 bne mbl
 stz $4A,x
 rts
mbl:
 lda #$000A
 sta $4A,x
 bra mc1
mbu:
 lda $4E,x
 dec A
 bpl mb2
 lda #$0002
mb2:
 sta $4E,x
 rts
mbd:
 lda $4E,x
 inc A
 cmp #$0003
 bcc mb2
 lda #$0000
 bra mb2
; ---- 분해: A=값(인덱스+1) → 20=초 22=중 24=종
split:
 dec A
 stz $20
sp1:
 cmp #$024C
 bcc sp2
 sbc #$024C
 inc $20
 bra sp1
sp2:
 stz $22
sp3:
 cmp #$001C
 bcc sp4
 sbc #$001C
 inc $22
 bra sp3
sp4:
 sta $24
 rts
; 합성 → A=값
combine:
 lda $20
 asl A
 asl A
 sta $26
 asl A
 asl A
 clc
 adc $26
 adc $20
 clc
 adc $22
 sta $26
 asl A
 asl A
 asl A
 sec
 sbc $26
 asl A
 asl A
 clc
 adc $24
 inc A
 rts
; 입력. A=코드(초성 0~18, 모음 40+). 실패 C=1
input:
 sta $28
 jsr count
 cpy #$0000
 beq inew
 lda $143E,y
 cmp #$2BA5
 bcs ijamo
 jsr split
 lda $28
 cmp #$0040
 bcs ivow
; 자음: 받침 붙이기
 ldx $28
 lda $24
 bne icomp
 lda KL2T,x
 and #$00FF
 beq inew
 sta $24
 jsr combine
 sta $143E,y
 clc
 rts
icomp:
 lda $24
 xba
 ora $28
 sta $26
 ldx #$0000
ic1:
 lda KCT,x
 cmp #$FFFF
 beq inew
 cmp $26
 beq ic2
 inx
 inx
 inx
 inx
 bra ic1
ic2:
 lda KCT2,x
 sta $24
 jsr combine
 sta $143E,y
 clc
 rts
inew:
 lda $28
 cmp #$0040
 bcs ifail
 cpy #$0008
 bcs ifail
 adc #JBASE
 sta $1440,y
 clc
 rts
ifail:
 sec
 rts
ijamo:
 lda $28
 cmp #$0040
 bcc inew
 sbc #$0040
 sta $22
 lda $143E,y
 sec
 sbc #JBASE
 sta $20
 stz $24
 jsr combine
 sta $143E,y
 clc
 rts
ivow:
 lda $24
 bne isplit
; 모음 합치기
 lda $22
 xba
 ora $28
 and #$FF3F
 sta $26
 ldx #$0000
iv1:
 lda KCV,x
 cmp #$FFFF
 beq ifail
 cmp $26
 beq iv2
 inx
 inx
 inx
 inx
 bra iv1
iv2:
 lda KCV2,x
 sta $22
 jsr combine
 sta $143E,y
 clc
 rts
isplit:
 cpy #$0008
 bcs ifail
; 받침을 다음 글자 초성으로
 lda $24
 asl A
 asl A
 tax
 lda KT1,x
 sta $24
 lda KT2,x
 pha
 jsr combine
 sta $143E,y
 pla
 sta $20
 lda $28
 and #$003F
 sta $22
 stz $24
 jsr combine
 sta $1440,y
 clc
 rts
; 한 자모 지우기. Y=글자수*2
bksp:
 lda $143E,y
 cmp #$2BA5
 bcc bk1
bk0:
 lda #$0000
 sta $143E,y
 rts
bk1:
 jsr split
 lda $24
 beq bk2
 asl A
 asl A
 tax
 lda KT1,x
 sta $24
 jsr combine
 sta $143E,y
 rts
bk2:
 lda $22
 asl A
 tax
 lda KV1,x
 bmi bk3
 sta $22
 jsr combine
 sta $143E,y
 rts
bk3:
 lda $20
 clc
 adc #JBASE
 sta $143E,y
 rts
'''
def install_keys(R):
    w16=lambda L:b''.join((v&0xffff).to_bytes(2,'little') for v in L)
    A=lambda b:snes(R.alloc(b))
    td,mp=panel();n=len(td);td+=bytes(-len(td)%0x400);assert len(td)<=0x2000,len(td)
    print('자판 타일',n//16)
    full=[0]*(9*2*32)
    m=[]
    for y in range(18):
        row=[mp[0]]*32;row[2:27]=mp[y*25:y*25+25];m+=[(0x2800 if y>=12 else 0x2000)|0x180+v for v in row]
    if (R.p&0x7fff)+len(td)+0x500>0x8000: R.p=(R.p|0x7fff)+1
    pt=A(td);pm=A(w16(m))
    code=lambda k:JL.index(k) if k in JL else 0x40+JV.index(k)
    g=b''.join(bytes([code(k) for k in r]).ljust(16,b'\xff') for r in GRID)
    T=lambda c:JT.index(c)+1 if c else 0
    kct=b''.join(w16([T(v[0])<<8|JL.index(v[1]),T(k)]) for k,v in CT.items())+b'\xff'*4
    kcv=b''.join(w16([JV.index(v[0])<<8|JV.index(v[1]),JV.index(k)]) for k,v in CV.items())+b'\xff'*4
    kt=w16([0,0])
    for c in JT:
        if c in CT: kt+=w16([T(CT[c][0]),JL.index(CT[c][1])])
        else: kt+=w16([0,JL.index(c)])
    kv=w16([JV.index(CV[c][0]) if c in CV else 0xffff for c in JV])
    ct=A(kct);cv=A(kcv);t=A(kt)
    R.syms.update(TPLEN=len(td),TPAN=pt&0xffff,TPANB=pt>>16,TMAP=pm&0xffff,KGRID=A(g),KGY=A(bytes(0x40+v*16-1+PYO for v in GY)),PXO=PXOFF,
        KL2T=A(bytes(T(c) if c in JT else 0 for c in JL)+b'\0'),KCT=ct,KCT2=ct+2,KCV=cv,KCV2=cv+2,KT1=t,KT2=t+2,KV1=A(kv),JBASE=SYM_IDX['ㄱ']+1)
    assert pt>>16==pm>>16
    R.asm(CK);S=R.syms
    R.at(0x88e56e,b'\x22'+S['kb_init'].to_bytes(3,'little')+b'\xea\xea\xea',bytes.fromhex('22988e80208ff2'))
    R.at(0x88e5ce,bytes.fromhex('a90000'),bytes.fromhex('a91400'))
    R.asm(f'''
.a16
.x16
 stz $04C0
 stz $0520
 jsr $F125
 jsl ${S['kb']:06X}
 asl A
 tax
 .db $7C,$C8,$E7
 .dw $E823,$F01F,kcan,$EE2A
kcan:
 ldx #$0400
 jmp $F06B
''',at=0x88e7b6)
    assert R.d[0x40000+0x67c5:0x40000+0x67c8]==b'\x7c\xc8\xe7',R.d[0x467b6:0x467d8].hex()
PXOFF=0;PYO=0
def build():
    R=Rom();install(R);install_names(R);install_keys(R);return R
if __name__=='__main__':
    R=build();R.save(ROOT+'/out/kor.sfc');print(hex(R.p),hex(R.cp))
