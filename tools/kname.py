"""선수 이름: 롬 명단 312명 + 자작 선수(음절 4자) 표시와 저장"""
from ktext import *
ROS="""
이시이 야마베 브로스 요시이 오카바야시 가와사키 다카쓰 야마다 이토 미야모토 오노 체코 야마우치 곤도 기토 모치즈키 사사오카 이노우에 다카하시 가타세 사이토 구와타 마키하라 가와하라 미야모토 가와구치
니시야마 이시게 기다 미즈노 노무라 사이토 버크벡 다나베 우도 미우라 사사키 모리타 시마다 이가라시 이마나카 야마모토 후루이케 무라타 사토 노구치 궈 나카야마 가시마 오치아이 유후네 야부
야마사키 가와지리 궈리 다케우치 후루미조 구보 이노마타 나카니시 사토요 노다 하세가와 호시노 고바야시 다카하시고 히라이 노무라 스즈키 기요하라 고미야마 이라부 힐먼 소노카와 나이토 마에다 기시카와 나루모토
고모토 구로키 와타나베 오노 궈 요코타 이시이다 신타니 가토리 시오자키 다케시타 하시모토 니시자키 고노 시라이 이와모토 그로스 이마제키 가네이시 니시무라 나가토미 시마자키 구도 요시다 와카타베 후지이
우치야마 와타나베 사이토 기무라 시모야나기 요시타케 야마사키 니시무라 고다 다카무라 고이케 사카이 아카호리 이케가미 기요카와 사노 이이다 이나바 도바시 오말리 후루타 하타 이케야마 뮬렌 가나모리 아라이
조 마나카 하시가미 야마구치 오노 미야모토 노무라 쇼다 오토 에토 가네모토 오가타 야마다 니시야마 마에다 아사이 고바야카와 미후네 가와다 세토 마치다 니헤이 맥 가와이 마쓰이 오치아이
히로사와 모토키 오카자키 무라타 요시오카 하라 고토 스기야마 후쿠오 다카무라 요시무라 오가타 하루 이시이 스즈키 브래그스 로즈 고마다 신도 아키모토 사에키 하타케야마 다카하시 오쓰카 다니시게 미야자토
만에이 나가이케 다쓰나미 야마사키 다이호 파월 니무라 나카무라 다네다 시미즈 가와마타 홀 히코노 사카이 야노 도리고에 마에하라 야마구치 와다 세키카와 쿨보 글렌 이시미네 히야마 기도 구지
마유미 아유카와 호시노 가메야마 신조 나가시마 야기 하기와라 이치로 다구치 D.J 닐 오가와 나카지마 다카하시 모토니시 스구로 후지이 가자오카 후쿠라 시바하라 마쓰야마 미와 바바 모로즈미 히구치
호리 프랑코 하쓰시바 히라이 미나부치 하야시 사다즈메 이가라시 히라노 아이코 야마나카 오무라 니시무라 사토 사사키 쓰지 스즈키 기요하라 잭슨 다나베 이토 가키우치 마쓰이 나라하라 하뉴다 오쓰카
도마시노 우에다 우에다 모리 듀시 히로세 가타오카 다나카 브리토 와타나베 이데 다무라 우에다 다구치 후지시마 이가라시 야마시타 스즈키 오가와 가와나 마쓰나가 무라마쓰 아키야마 고쿠보 후지모토 요시나가
라이머 가와고에 하마나 이시게 야마구치 유가미타니 보니시 오미치 야마사키 와카이 오무라 다쿠미 후지타테 스티븐스 스즈키 오시마 나카무라 후루쿠보 오이시 나카네 이시이 미쓰야마 무라카미 요시다 미즈구치 마쓰쿠보
""".split()
assert len(ROS)==312,len(ROS)
def img(n):
    """이름 → 48x16 (1 글자 2 외곽선)"""
    m=np.zeros((18,50),bool);k=len(n);y0=3
    if n=='D.J': pos=[8,22,30];fn=FN
    elif k==1: pos=[19];fn=FN
    elif k==2: pos=[6,31];fn=FN
    elif k==3: pos=[2,18,34];fn=FN
    elif k==4: pos=[1,13,25,37];fn=FN
    elif k==5: pos=[1,10,19,28,37];fn='Galmuri9.ttf';y0=4
    else: raise Exception(n)
    for c,x in zip(n,pos):
        g,t=gl(c,fn);t=int(t);y=y0+(11 if fn==FN else 9)-t
        if c=='.': x+=0
        m[1+y:1+y+g.shape[0],1+x:1+x+g.shape[1]]|=g
    o=np.zeros_like(m)
    for dy in(-1,0,1):
        for dx in(-1,0,1): o|=np.roll(np.roll(m,dy,0),dx,1)
    r=np.where(m,1,np.where(o,2,0));assert not r[0].any() and not (r[:,0]==1).any() and not (r[:,49]==1).any(),n
    return r[1:17,1:49].astype(np.uint8)
def enc2(m):
    """타일 순서: 윗줄 6개, 아랫줄 6개"""
    b=b''
    for ty in range(0,16,8):
        for tx in range(0,48,8):
            for y in range(8):
                r=m[ty+y,tx:tx+8];b+=bytes([sum(int(v&1)<<(7-i) for i,v in enumerate(r)),sum(int(v>>1&1)<<(7-i) for i,v in enumerate(r))])
    return b
CN='''
.a16
.x16
; 롬/자작 이름 → 7F0000(위 60), 7F0100(아래 60). X=기록주소(원본 규칙)
nm_any:
 cpx #$2000
 bcs na1
 txa
 sec
 sbc #$1C00
 tax
 bra na2
na1:
 cpx #$D807
 bcc nrom
 txa
 sec
 sbc #$D807
 ldy #$0018
 jsl $808CF2
 asl A
 asl A
 asl A
 asl A
 asl A
 tax
na2:
 lda $001C00,x
 and #$3FFF
 cmp #$2BA5
 bcc na3
 lda #$0000
na3:
 sta $001F30
 lda $001C02,x
 sta $001F32
 lda $001C18,x
 sta $001F34
 lda $001C1A,x
 sta $001F36
 jmp nmake
nrom:
 txa
 sec
 sbc #$BAC7
 ldy #$0018
 jsl $808CF2
 ldx #NIMG0
 cmp #170
 bcc nr1
 sbc #170
 ldx #NIMG1
nr1:
 stx $2E
 asl A
 asl A
 asl A
 asl A
 asl A
 asl A
 sta $2C
 asl A
 clc
 adc $2C
 ora #$8000
 sta $2C
 ldy #$0000
nr2:
 lda [$2C],y
 tyx
 sta $7F0000,x
 iny
 iny
 cpy #$0060
 bcc nr2
nr3:
 lda [$2C],y
 tyx
 sta $7F00A0,x
 iny
 iny
 cpy #$00C0
 bcc nr3
 rtl
; 1440 버퍼 → 7F0000 연속 C0바이트
nm_buf:
 ldx #$0006
nb1:
 lda $1440,x
 cmp #NLIM
 bcc nb2
 lda #$0000
nb2:
 sta $1F30,x
 dex
 dex
 bpl nb1
 jsl nmake
 ldx #$005E
nb3:
 lda $7F0100,x
 sta $7F0060,x
 dex
 dex
 bpl nb3
 rtl
; 1690.. 음절 4개 → 그림
nmake:
 phb
 pea $7F7F
 plb
 plb
 ldx #$008E
 lda #$0000
nk1:
 sta $0200,x
 dex
 dex
 bpl nk1
 ldy #$0000
 ldx #$0000
nk2:
 lda $001F30,x
 beq nk3
 cmp #NLIM
 bcs nk3
 iny
 inx
 inx
 cpx #$0008
 bcc nk2
nk3:
 tya
 beq nk9
 sta $30
 dec A
 asl A
 asl A
 asl A
 sta $32
 lda $001EF0
 beq nk35
 lda #$0018
 sta $32
nk35:
 stz $34
nk4:
 lda $34
 asl A
 tax
 lda $001F30,x
 dec A
 ldx #$00E0
nk5:
 cmp #$0555
 bcc nk6
 sbc #$0555
 inx
 bra nk5
nk6:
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
 lda $34
 asl A
 clc
 adc $32
 tax
 lda NPOS,x
 pha
 and #$000F
 sta $36
 pla
 lsr A
 lsr A
 lsr A
 and #$000E
 clc
 adc #$0212
 tax
 ldy #$0000
nk7:
 lda [$2C],y
 stz $20
 phy
 ldy $36
 beq nk8
nk71:
 lsr A
 ror $20
 dey
 bne nk71
nk8:
 ora $0000,x
 sta $0000,x
 lda $20
 ora $0002,x
 sta $0002,x
 ply
 txa
 clc
 adc #$0006
 tax
 iny
 iny
 cpy #$0018
 bcc nk7
 inc $34
 lda $34
 cmp $30
 bcc nk4
nk9:
; 외곽선: 가로 확장 0260.. , 세로 합치기. 행 y = 0200+y*6 (y=0..15), 가로확장 = 0300+2+..
 ldx #$0000
nl1:
 lda $0200,x
 lsr A
 ora $0200,x
 sta $20
 lda $0202,x
 asl A
 lda $0200,x
 rol A
 ora $20
 sta $0306,x
 lda $0200,x
 lsr A
 lda $0202,x
 ror A
 ora $0202,x
 sta $20
 lda $0204,x
 asl A
 lda $0202,x
 rol A
 ora $20
 sta $0308,x
 lda $0202,x
 lsr A
 lda $0204,x
 ror A
 ora $0204,x
 sta $20
 lda $0204,x
 asl A
 ora $20
 sta $030A,x
 txa
 clc
 adc #$0006
 tax
 cpx #$0060
 bcc nl1
 stz $0300
 stz $0302
 stz $0304
 stz $0366
 stz $0368
 stz $036A
 ldx #$0000
 ldy #$0000
nl2:
 lda #$0003
 sta $24
nl3:
 lda $0300,x
 ora $0306,x
 ora $030C,x
 sta $20
 lda $0200,x
 eor #$FFFF
 and $20
 sta $20
 lda $0200,x
 xba
 and #$00FF
 sta $22
 lda $20
 and #$FF00
 ora $22
 sta $0000,y
 lda $0200,x
 and #$00FF
 sta $22
 lda $20
 xba
 and #$FF00
 ora $22
 sta $0010,y
 inx
 inx
 tya
 clc
 adc #$0020
 tay
 dec $24
 bne nl3
 tya
 sec
 sbc #$005E
 tay
 cpx #$0030
 bne nl4
 ldy #$0100
nl4:
 cpx #$0060
 bcc nl2
 plb
 rtl
; 1440 → 기록 (X=7E 기록 주소)
nm_put:
 ldy #$0000
 lda $1440
 jsr nfix
 ora #$4000
 sta $0000,x
 lda $1442
 jsr nfix
 sta $0002,x
 lda $1444
 jsr nfix
 sta $0018,x
 lda $1446
 jsr nfix
 sta $001A,x
 stz $001C,x
 stz $001E,x
 rtl
nfix:
 cmp #$2BA5
 bcc nf1
 lda #$0000
nf1:
 rts
nm_get:
 lda $0000,x
 and #$3FFF
 sta $1440
 lda $0002,x
 sta $1442
 lda $0018,x
 sta $1444
 lda $001A,x
 sta $1446
 stz $1448
 stz $144A
 rtl
'''
def install_names(R):
    im=[enc2(img(n)) for n in ROS]
    a=R.alloc(b''.join(im[:170]));b=R.alloc(b''.join(im[170:]))
    if a&0x7fff or b&0x7fff:
        R.p=(max(a,b)|0x7fff)+1;a=R.alloc(b''.join(im[:170]));b=R.alloc(b''.join(im[170:]));
        if b&0x7fff: R.p=(b|0x7fff)+1;b=R.alloc(b''.join(im[170:]))
    assert not a&0x7fff and not b&0x7fff
    pos=[[18,0,0,0],[5,30,0,0],[1,17,33,0],[0,12,24,36]]
    np_=snes(R.alloc(b''.join(v.to_bytes(2,'little') for r in pos for v in r)))
    R.syms.update(NIMG0=0x80|a>>15,NIMG1=0x80|b>>15,NPOS=np_,NLIM=NSY+len(SYMS)+1)
    R.asm(CN)
    S=R.syms
    R.asm(f'''
.a16
.x16
 phy
 jsl ${S['nm_any']:06X}
 ply
 phy
 ldx #$0000
 jsr nc1
 ldx #$0020
 jsr nc1
 ldx #$0040
 jsr nc1
 pla
 clc
 adc #$00C0
 tay
 rtl
nc1:
 lda #$0020
 bit $2A
 pha
 lda $2A
 beq nc2
 pla
 asl A
 pha
nc2:
 pla
 sta $2C
 phx
 phy
 jmp $8392
''',at=0x8182a4)
    j=lambda n:b'\x22'+S[n].to_bytes(3,'little')+b'\x6b'
    R.at(0x80e6a3,j('nm_put'),bytes.fromhex('8622a9ffff'));R.at(0x80e715,j('nm_get'),bytes.fromhex('8628a00000'))
    R.at(0x88f24d,j('nm_buf'),bytes.fromhex('a900008d00'))
if __name__=='__main__':
    from PIL import Image
    im=np.zeros((26*18,12*52),np.uint8)
    for i,n in enumerate(ROS): im[(i%26)*18:(i%26)*18+16,(i//26)*52:(i//26)*52+48]=img(n)
    Image.fromarray(np.array([[70,90,140],[255,255,255],[0,0,0]],np.uint8)[im]).resize((12*104,26*36),0).save(OUT+'ros2.png')
    R=Rom();install(R);install_names(R);R.save(ROOT+'/out/kor.sfc');print(hex(R.p),hex(R.cp))
