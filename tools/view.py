"""배경판 좌표 그림: view.py 시트이름 목록:블록 ... (블록 생략=3000)"""
from pm import *
from vv import tiles
from PIL import Image,ImageDraw
import numpy as np
def cgpal(a):
    b=CG.get(a)
    if b is None and a not in T0: b=CG[0x808a]
    if b is None:
        i=T0.index(a);c=[T0[j] for j in range(i,-1,-1) if T0[j] in CG];b=CG[c[0]] if c else CG[0x808a]
    w=np.frombuffer(b,'>u2').astype(int);return np.stack([(w&31)*255//31,(w>>5&31)*255//31,(w>>10&31)*255//31],1).astype(np.uint8)
def vram(env):
    v=bytearray(0x20000)
    for d,o,*_ in env: b=blk(o);v[d*2:d*2+len(b)]=b
    return bytes(v)
def draw(cells,w,h,v,pal,bpp=4,base=0):
    im=np.zeros((h*8,w*8),int);T=tiles(v[base*2:base*2+0x400*bpp*8],bpp);tr=np.zeros((h*8,w*8),bool)
    for (x,y),t in cells.items():
        a=T[t&0x3ff]
        if t&0x4000:a=a[:,::-1]
        if t&0x8000:a=a[::-1]
        im[y*8:y*8+8,x*8:x*8+8]=a+(t>>10&7)*(1<<bpp);tr[y*8:y*8+8,x*8:x*8+8]=a==0
    r=pal[im];r[tr]=(70,0,70);return r
def grid(r,name,s=2,m=14):
    H,W=r.shape[:2];im=Image.new('RGB',(W*s+m,H*s+m+10));d=ImageDraw.Draw(im);im.paste(Image.fromarray(r).resize((W*s,H*s),0),(m,m+10))
    for x in range(0,W//8,2): d.text((m+x*8*s,10),str(x),fill=(255,255,0));d.line([(m+x*8*s,20),(m+x*8*s,24)],fill=(255,255,0))
    for y in range(0,H//8): d.text((0,m+10+y*8*s+2),str(y),fill=(0,255,255))
    d.text((0,-1),name,fill=(255,255,255));return im
def mapcells(o,W=32):
    b=blk(o);n=len(b)//2;c={}
    for i in range(n):
        q=i//1024;x,y=i%32,i%1024//32
        if n>1024: x+=32*(q&1);y+=32*(q>>1)
        c[x,y]=b[i*2]|b[i*2+1]<<8
    return c
def page(ims,out,cols=3):
    ws=[max(i.width for i in ims[k::cols]) for k in range(min(cols,len(ims)))];rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]
    S=Image.new('RGB',(sum(ws)+8*len(ws),sum(max(i.height for i in r)+6 for r in rows)),(40,40,40));y=0
    for r in rows:
        x=0
        for k,i in enumerate(r): S.paste(i,(x,y));x+=ws[k]+8
        y+=max(i.height for i in r)+6
    S.save(OUT+out+'.png');print(S.size)
def mp(a,o=None,d0=None,crop=None):
    e={d:(o_,l) for d,o_,l in sorted(ENVS[a])[0]}
    for d,oo,_,b in LS[a][1]: e[d]=(oo,a)
    for d,oo,_,b in LS[a][1]:
        if (o is None and 0x3000<=d<0x3400) or oo==o: o=oo;d0=d;break
    b3=0x3800<=d0<0x4000
    c=mapcells(o);w=max(x for x,y in c)+1;h=max(y for x,y in c)+1
    if h>28 and h<=32: c={k:v for k,v in c.items() if k[1]<28};h=28
    v=vram(sorted((d,)+x for d,x in e.items()));r=draw(c,w,h,v,cgpal(a),2 if b3 else 4,0x4000 if b3 else 0);return r,'%x %x<%05x'%(a,d0,o)
if __name__=='__main__':
    from lib import OUT
    ims=[]
    for q in sys.argv[2:]:
        a,_,o=q.partition(':');r,n=mp(int(a,16),int(o,16) if o else None);ims.append(grid(r,n))
    page(ims,sys.argv[1])
else: from lib import OUT
