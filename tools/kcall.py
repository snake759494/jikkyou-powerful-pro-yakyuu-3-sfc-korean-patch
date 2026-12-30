"""경기 중 큰 판정 글자(홈런·만루·인정 2루타·체인지)와 경기 종료 화면의 팀 이름. 목록 88:89f0(램에 풀어 두고 쓰는 묶음)"""
from kgfx import *
from kgfxt import wid_,G11,GC
def art(rows,W,H,ol=True):
    """rows: [(글자,x,y,w,h)] → 3 얼굴·1 안쪽 그늘·2 테두리"""
    m=np.zeros((H,W),bool)
    for s,x,y,w,h in rows: m|=place(H,W,big(s,w,h,'H',5,1.6,.58),x,y)
    im=np.zeros((H,W),np.uint8)
    if not ol: im[outline(m,True)]=2;im[m]=1;return im
    a=m|shf(m,-1,-1)|shf(m,-1,0)|shf(m,0,-1);a|=shf(a,-1,-1)
    im[outline(a,True)]=2;im[a]=1;im[m]=3;return im
def pack(ims,base,n):
    T=[bytes(64)];M=[]
    for im in ims:
        H,W=im.shape;g={}
        for y in range(H//8):
            for x in range(W//8):
                q=im[y*8:y*8+8,x*8:x*8+8]
                if not q.any(): g[x,y]=0x2000;continue
                for f,z in((0,q),(0x4000,q[:,::-1]),(0x8000,q[::-1]),(0xc000,q[::-1,::-1])):
                    if z.tobytes() in T[1:]: g[x,y]=0x2600|f|T.index(z.tobytes())+base-1;break
                else: T.append(q.tobytes());g[x,y]=0x2600|len(T)-2+base
        M.append(g)
    T=T[1:];assert len(T)<=n,(len(T),n);return untile(np.array([np.frombuffer(t,np.uint8).reshape(8,8) for t in T]+[np.zeros((8,8),np.uint8)]*(n-len(T))),2),M
HR=[('홈런',28,34,94,27)]
SETS=[(0xb0000,120,[(0x8dc7c6,[('홈런',28,2,94,27)]),(0x8dc860,[('2',44,2,20,27),('점',74,2,28,27)]+HR),(0x8dc992,[('3',44,2,20,27),('점',74,2,28,27)]+HR),(0x8dcac4,[('만루',42,2,68,27)]+HR)]),
 (0xb0aae,110,[(0x8dce04,[('인정',36,2,76,27),('2루타',20,42,104,27)])]),(0xb1a7d,58,[(0x8dd137,[('체인지',6,2,108,27)])])]
TEAMS='야쿠르트 히로시마 요미우리 요코하마 주니치 한신 오릭스 롯데 세이부 닛폰햄 다이에 긴테쓰 센트럴 퍼시픽'.split()
def team(s):
    n=len(s);w=[0,0,40,42,46][n];return art([(s,(48-w)//2,2,w,19)],48,24,False) if 0 else tm(s)
def tm(s):
    n=len(s);w={2:42,3:44,4:46}[n];m=place(24,48,big(s,w,20,'H',{2:4,3:2,4:2}[n],1.6,.5),(48-w)//2,2);im=np.zeros((24,48),np.uint8);im[outline(m,True)]=2;im[m]=1;return im
def blocks():
    r={};W_={}
    for o,n,ws in SETS:
        ims=[art(rows,wid.head(a)[0]*8,wid.head(a)[1]*8) for a,rows in ws]
        d,M=pack(ims,0x200,n);r[o]=d;W_.update({a:g for (a,_),g in zip(ws,M)})
    r[0xb1076]=untile(np.array([im[y*8:y*8+8,x*8:x*8+8] for im in map(tm,TEAMS) for y in range(3) for x in range(6)]),2)
    return r,W_
# 석세스 선수 작성의 선택지: 7EB000에 풀어 쓰는 64×16 글자 열두 칸씩
OPT={0xdf11b:'야쿠르트 히로시마 요미우리 요코하마 주니치 한신 오릭스 롯데 세이부 닛폰햄 다이에 긴테쓰',0xdbceb:'포수 1루수 2루수 3루수 유격수 외야수',0xdbef8:'고교생 대학생 사회인',
 0xdc0a5:'나(습니다) 나(슴다) 본인 내 이_몸 지(구먼유) 지(심더) 미 나(다해) 소인 소생',0xdc3ec:'골프 드라이브 음악감상 노래방 파친코 낚시 테니스 요리 무선조종 비디오게임 분재 서바이벌',0xdc959:'우투우타 우투좌타 우투양타 좌투우타 좌투좌타 좌투양타'}
def opt(s):
    s=s.replace('_',' ');F=G11 if wid_(s,G11,1,4)<=62 else GC;w=wid_(s,F,1,4);m=line(s,w,40,F,base=26,sp=4,gap=1)[12:28]
    p=np.zeros((16,64),bool);x=(64-m.shape[1])//2;p[:,x:x+m.shape[1]]=m;im=np.zeros((16,64),np.uint8);im[outline(p,True)]=2;im[p]=1;return im
def opts(R,comp):
    for o,t in OPT.items():
        T=[im[y*8:y*8+8,x*8:x*8+8] for im in map(opt,t.split()) for y in range(2) for x in range(8)];d=untile(np.array(T),2);d+=bytes(len(blk(o))-len(d))
        v=snes(R.alloc(comp(d,0)));a=0x8000|o&0x7fff;b=o>>15;n=0
        for p in range(0x40800,0x41700):
            if rom[p]==a&255 and rom[p+1]==a>>8 and rom[p+2]&0x7f==b:
                assert bytes(R.d[p:p+3])==rom[p:p+3],('이미 바뀜',hex(o),hex(p));R.d[p:p+3]=bytes([v&255,v>>8&255,v>>16]);n+=1
        print('선택지 %x 가리킴 %d'%(o,n))
def endt(r):
    """석세스 게임 오버 도장을 ‘끝’으로: 블록 17fb73(타일 4a~)의 77~84를 제자리에서 고침"""
    from PIL import ImageFont
    d=bytearray(blk(0x17fb73));f=ImageFont.truetype('C:/Windows/Fonts/batang.ttc',104)
    I=Image.new('L',(140,140));ImageDraw.Draw(I).text((70,70),'끝',font=f,fill=255,anchor='mm',stroke_width=4,stroke_fill=255);I=I.rotate(5,Image.BICUBIC);I=I.crop(I.getbbox()).resize((23,23),Image.BOX)
    im=np.zeros((32,32),np.uint8);im[9:32,5:28][np.asarray(I)>105]=9;im[24:,24:]=0
    for y,r_ in enumerate(((0,0x77,0x78,0),(0x7a,0x7b,0x7c,0x7d),(0x7e,0x7f,0x80,0x81),(0x82,0x83,0x84,0))):
        for x,n in enumerate(r_):
            if n: q=(n-0x4a)*32;d[q:q+32]=untile(im[None,y*8:y*8+8,x*8:x*8+8],4)
    r[0x17fb73]=bytes(d)
def apply(R,comp):
    opts(R,comp)
    r,W_=blocks();endt(r)
    for o,d in r.items():
        assert len(d)==len(blk(o)),(hex(o),len(d),len(blk(o)))
        v=snes(R.alloc(comp(d,0)));n=0;a=0x8000|o&0x7fff;b=o>>15
        for p in range(0x40800,0x41700):
            if rom[p]==a&255 and rom[p+1]==a>>8 and rom[p+2]&0x7f==b: R.d[p:p+3]=bytes([v&255,v>>8&255,v>>16]);n+=1
        print('큰 글자 %x 가리킴 %d'%(o,n));assert n
    for a,g in W_.items():
        w,h,o,_=wid.head(a)
        for (x,y),t in g.items(): R.d[o+(y*w+x)*2:o+(y*w+x)*2+2]=bytes([t&255,t>>8])
    from PIL import ImageFont   # 외야 방향 표시(좌중우, 8×8 스프라이트, 압축 안 됨)
    F=ImageFont.truetype(FD+'Galmuri7.ttf' if isinstance(FD,str) else '../fonts/Galmuri7.ttf',8)
    for c,p in(('중',0x713e0),('좌',0x715c0),('우',0x715e0)):
        im=Image.new('1',(8,12));ImageDraw.Draw(im).text((0,0),c,font=F,fill=1);a=np.array(im)[1:9].astype(np.uint8);R.d[p:p+32]=untile(a[None],4)
if __name__=='__main__':
    ims=[np.pad(opt(s),2) for t in OPT.values() for s in t.split()];ims+=[ims[0]*0]*(-len(ims)%8);Image.fromarray(np.vstack([np.hstack(ims[i:i+8]) for i in range(0,len(ims),8)])*80).resize((1088,140*2),0).save(OUT+'z.png') if 'o' in sys.argv[1:] else 0
    if 'o' in sys.argv[1:]: sys.exit()
    ims=[np.pad(art(rows,wid.head(a)[0]*8,wid.head(a)[1]*8),((0,76-wid.head(a)[1]*8),(0,156-wid.head(a)[0]*8))) for o,n,ws in SETS for a,rows in ws];blocks()
    t=[np.pad(tm(s),((1,1),(1,1))) for s in TEAMS];a=np.vstack([np.hstack(ims[:3]),np.hstack(ims[3:]),np.pad(np.vstack([np.hstack(t[:7]),np.hstack(t[7:])]),((0,0),(0,468-350)))])
    Image.fromarray(a*80).resize((a.shape[1]*3,a.shape[0]*3),0).save(OUT+'z.png')
