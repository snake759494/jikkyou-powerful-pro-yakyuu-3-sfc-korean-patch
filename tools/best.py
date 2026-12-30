"""우승 뒤 큰 글자 '일본 제일': 격자에 맞춰 그려 타일 수를 줄인다"""
import numpy as np
S=4
def rect(m,x0,y0,x1,y1): m[y0:y1,x0:x1]=1
def ring(m,x0,y0,x1,y1,t,c):
    """모서리를 비스듬히 깎은 고리"""
    H=y1-y0;W=x1-x0;Y,X=np.mgrid[0:H,0:W];X2=np.minimum(X,W-1-X);Y2=np.minimum(Y,H-1-Y)
    o=(X2+Y2>=c);i=(X2>=t)&(Y2>=t)&((X2-t)+(Y2-t)>=max(0,c-t//2));m[y0:y1,x0:x1]|=(o&~i)
def il(m,x):
    ring(m,x,0,x+32,32,10,8);rect(m,x+36,0,x+48,32)
    rect(m,x+4,36,x+48,44);rect(m,x+36,44,x+48,52);rect(m,x+4,52,x+48,60);rect(m,x+4,60,x+16,68);rect(m,x+4,68,x+48,76)
def bon(m,x):
    rect(m,x+4,0,x+14,28);rect(m,x+34,0,x+44,28);rect(m,x+4,8,x+44,16);rect(m,x+4,20,x+44,28)
    rect(m,x+18,28,x+30,36);rect(m,x,36,x+48,44)
    rect(m,x+4,52,x+16,76);rect(m,x+4,68,x+46,76)
def je(m,x):
    rect(m,x,8,x+28,16)
    for y in range(16,72):
        d=max(0,y-24)*14//44;w=5
        if y<28: m[y,x+9:x+19]=1
        else:
            d=(y-28)*12//44;m[y,max(x,x+9-d):x+18-d]=1;m[y,x+10+d:x+19+d]=1
    rect(m,x+20,32,x+30,40);rect(m,x+28,0,x+38,76);rect(m,x+42,0,x+52,76)
def art(H=88,W=232):
    m=np.zeros((H,W),bool);y=0
    il(m,0);bon(m,56);je(m,120);il(m,176)
    q=np.zeros((H,W),bool);q[2:]=m[:-2] if 0 else m[2:] if 0 else m[:-2];return m
def draw(o):
    m=art(*o.shape);im=np.zeros_like(o);s=np.zeros_like(m)
    for i in range(1,5): s[i:,i:]|=m[:-i,:-i]
    im[s&~m]=6;im[m]=4;return im
if __name__=='__main__':
    from PIL import Image
    im=draw(np.zeros((88,232),np.uint8));K={}
    for y in range(0,88,8):
        for x in range(0,232,8):
            t=im[y:y+8,x:x+8];K.setdefault(min(z.tobytes() for z in(t,t[:,::-1],t[::-1],t[::-1,::-1])),0)
    print(len(K));c=np.array([(255,230,120)]*4+[(0,110,255),(0,0,0),(0,0,130),(0,0,0)],np.uint8);Image.fromarray(c[im]).resize((928,352),0).save('../out/z.png')
