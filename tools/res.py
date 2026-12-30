"""res.py [min] : 번역 칸 가장자리의 찌꺼기·바탕 얼룩 검출. 원본에서는 안팎 색이 같았는데 번역 뒤 달라진 자리 수"""
import sys;A=sys.argv[1:];sys.argv=['x']
from kgfxt import *
E=Eng();E.raw(0x94d7e1,4,1,4,ARR)
for p in (part1,part2,part3,part4,part5,part6,part7): p(E)
logos(E)
new={};G={}
for k,x,y,w,h,im,nm,o in E.req:
    for j in range(h):
        for i in range(w): new.setdefault(k,{})[(x+i,y+j)]=im[j*8:j*8+8,i*8:i*8+8]
R=[]
for n,(k,x,y,w,h,im,nm,o) in enumerate(E.req):
    X,Y=max(0,x-1),max(0,y-1);F=E.rast(k,X,Y,w+2,h+2);N=F.copy()
    for j in range(h+2):
        for i in range(w+2):
            q=new[k].get((X+i,Y+j))
            if q is not None: N[j*8:j*8+8,i*8:i*8+8]=q
    a,b=(x-X)*8,(y-Y)*8;W,H=w*8,h*8;s=0;pts=[]
    def chk(P,Q):
        global s
        r=[]
        for (py,px),(qy,qx) in zip(P,Q):
            r.append(0<=qy<F.shape[0] and 0<=qx<F.shape[1] and F[qy,qx]==N[qy,qx] and F[py,px]==F[qy,qx] and N[py,px]!=N[qy,qx] )
        return sum(r)
    s=[chk([(b+j,a) for j in range(H)],[(b+j,a-1) for j in range(H)]) if a else 0,chk([(b+j,a+W-1) for j in range(H)],[(b+j,a+W) for j in range(H)]),
       chk([(b,a+i) for i in range(W)],[(b-1,a+i) for i in range(W)]) if b else 0,chk([(b+H-1,a+i) for i in range(W)],[(b+H,a+i) for i in range(W)])]
    # 안쪽 얼룩: 원본에서 바탕이던 점이 글자(잉크·외곽선)도 원래 색도 아닌 색으로 바뀐 수
    c=collections.Counter(o.ravel().tolist());ch=(o!=im);cc=collections.Counter(im[ch].tolist());
    if sum(s)>=int(A[0] if A else 3): R.append((sum(s),n,s,F,N))
R.sort(key=lambda q:-q[0]);print(len(R))
import pickle
pal=[(60,0,60)]+[tuple(int(v) for v in np.random.RandomState(i*7+3).randint(40,256,3)) for i in range(15)];pal=np.array(pal,np.uint8);pal[1]=(255,255,255);pal[2]=(0,0,0)
from PIL import ImageDraw
Z=3
SEL=[int(v) for v in A[1].split(',')] if len(A)>1 and ',' in A[1] else range(int(A[1]) if len(A)>1 else 0,len(R))
S=Image.new('RGB',(1536,1500));d=ImageDraw.Draw(S);x0=y0=rh=0
for i in SEL:
    t,n,s,F,N=R[i];q=E.req[n];ww=max(F.shape[1]*Z+6,100);hh=F.shape[0]*2*Z+18
    if hh>500: print('큼',i,q[6],s);continue
    if x0+ww>1536: x0=0;y0+=rh;rh=0
    if y0+hh>1500: print('잘림',i);break
    B=lambda M:Image.fromarray(pal[M]).resize((M.shape[1]*Z,M.shape[0]*Z),0)
    S.paste(B(F),(x0,y0+12));S.paste(B(N),(x0,y0+14+F.shape[0]*Z));d.text((x0,y0),'%d %s'%(i,str(q[6])[-14:].encode('ascii','ignore').decode()))
    x0+=ww;rh=max(rh,hh)
S.save(OUT+'z.png')
