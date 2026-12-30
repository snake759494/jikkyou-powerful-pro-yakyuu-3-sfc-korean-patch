"""위젯 전수 그림. 못 본 위젯은 이웃 환경으로"""
from view import *
from mkm import chain
from llist import head
import wid
CH=chain(0x8d,0x8000);ALLW=sorted(set(CH)|set(W)|{0x8ddc4d,0x8cd6dd,0x8cd6fa,0x8cdbf5,*[0x8c0000|a for a in (0xd3f4,0xd405,0xd40e,0xd417,0xd420,0xd429,0xd43a,0xd45b,0xd46c,0xd47d,0xd49e,0xd4a7,0xd4b0,0xd4c1,0xd4d2,0xd4db,0xd4ec,0xd4fd,0xd50e,0xd52f,0xd558,0xd579,0xd5c3,0xd5dc,0xd5f5,0xd606,0xd617,0xd630,0xd639,0xd662,0xd6bc)],*range(0x8cd703,0x8cd9af,57),*range(0x8cd9af,0x8cdb44,45),*range(0x8cdb44,0x8cdbc8,33)})
def wenvs(a):
    """[(bg3,env튜플,목록,본것)]"""
    if a in W: return [(k[0],tuple(sorted(k[1])),v[1],True) for k,v in sorted(W[a].items(),key=lambda q:(q[0][0],sorted(q[0][1])))]
    i=ALLW.index(a)
    for d in range(1,900):
        for j in(i-d,i+d):
            if 0<=j<len(ALLW) and ALLW[j] in W and ALLW[j]>>16==a>>16: return [(x[0],x[1],x[2],False) for x in wenvs(ALLW[j])[:1]]
def img(a,e=None):
    e=e or wenvs(a)[0];w,h,c=wid.cells(a);v=vram(e[1]);l=e[2] if isinstance(e[2],int) else list(e[2])[0]
    return draw(c,w,h,v,cgpal(l),2 if e[0] else 4,0x4000 if e[0] else 0)
if __name__=='__main__':
    seen={};o=[]
    for a in ALLW:
        try: r=img(a)
        except Exception as x: print(hex(a),repr(x));continue
        k=(r.tobytes(),r.shape)
        if k in seen: seen[k].append(a);continue
        seen[k]=[a];o.append((a,r))
    print(len(o));pickle.dump(seen,open(OUT+'wdup.pk','wb'))
    # 흐름 배치
    P=[];S=Image.new('RGB',(1560,1500),(40,40,40));d=ImageDraw.Draw(S);x=y=rh=0;n=0
    for a,r in o:
        w,h=max(r.shape[1]*2,46)+6,r.shape[0]*2+14
        if x+w>1560: x=0;y+=rh+2;rh=0
        if y+h>1500: S.save(OUT+f'w{n}.png');n+=1;S=Image.new('RGB',(1560,1500),(40,40,40));d=ImageDraw.Draw(S);x=y=rh=0
        d.text((x,y),('' if a in W else '?')+'%x%s'%(a&0xffff,'c' if a>>16==0x8c else ''),fill=(255,255,0) if a in W else (255,150,150));S.paste(Image.fromarray(r).resize((r.shape[1]*2,r.shape[0]*2),0),(x,y+12));x+=w;rh=max(rh,h)
    S.save(OUT+f'w{n}.png');print(n+1)
