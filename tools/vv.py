"""상태의 배경 층을 따로 그리기: vv.py rom 상태 출력"""
from lib import *
import re,numpy as np
def st(name):
    b=open(OUT+name+'.st','rb').read() if isinstance(name,str) else name
    B={}
    for m in re.finditer(rb'([A-Z][A-Z0-9]{2}):(\d{6}):',b): B.setdefault(m.group(1).decode(),(m.end(),int(m.group(2))))
    g=lambda k:b[B[k][0]:B[k][0]+B[k][1]]
    return dict(ram=g('RAM'),vram=g('VRA'),ppu=g('PPU'),blk=B)
def tiles(d,bpp):
    a=np.frombuffer(bytes(d)[:len(d)//(bpp*8)*(bpp*8)],np.uint8).reshape(-1,bpp*8)
    r=np.zeros((len(a),8,8),np.uint8)
    for p in range(bpp):
        r|=np.unpackbits(a[:,(p//2)*16+(p&1):(p//2)*16+16:2][:,:,None],axis=2)<<p
    return r
def regs(s):
    r=s['ram'];g=lambda a:r[a]
    return dict(mode=g(0x1f6a-6+0x0) ,m05=g(0x1f64),obj=g(0x1f66),sc=[g(0x1f6c+2*i) for i in range(4)],nba=g(0x1fb8)|g(0x1fba)<<8,all={hex(a):g(a) for a in range(0x1f60,0x1fc0,2)})
def layer(s,i,bpp,sc=None,base=None,pal=None):
    R=regs(s);v=s['vram'];sc=R['sc'][i] if sc is None else sc
    base=((R['nba']>>(i*4))&15)*0x2000 if base is None else base
    T=tiles((v+v)[base:base+0x400*bpp*8],bpp);mp=(sc>>2)*0x800;W=2 if sc&1 else 1;H=2 if sc&2 else 1
    im=np.zeros((256*H,256*W),np.uint8)
    for q in range(W*H):
        o=mp+q*0x800;X=(q%W)*256;Y=(q//W)*256
        for k in range(1024):
            t=v[(o+k*2)&0xffff]|v[(o+k*2+1)&0xffff]<<8;a=T[t&0x3ff]
            if t&0x4000:a=a[:,::-1]
            if t&0x8000:a=a[::-1]
            y,x=k//32*8+Y,k%32*8+X;im[y:y+8,x:x+8]=a+(t>>10&7)*(1<<bpp)
    return im
P16=np.array([(0,0,70)]+[tuple(int(127+127*np.sin(k*1.7+c*2.1)) for c in range(3)) for k in range(1,256)],np.uint8)
def color(im,bpp):
    m=1<<bpp;o=P16[im%m if bpp==4 else im%4+0].copy()
    if bpp==2: o=np.array([(0,0,70),(255,255,255),(150,150,150),(80,200,80)],np.uint8)[im%4]
    o[im%m==0]=(0,0,70);return Image.fromarray(o)
if __name__=='__main__':
    s=st(sys.argv[2]);R=regs(s);print({k:(hex(v) if isinstance(v,int) else v) for k,v in R.items()})
    ims=[(f'BG{i+1}',color(layer(s,i,b),b)) for i,b in((0,4),(1,4),(2,2))]
    sheet([(n,i.crop((0,0,256,256))) for n,i in ims],OUT+sys.argv[3]+'.png',3,2)
