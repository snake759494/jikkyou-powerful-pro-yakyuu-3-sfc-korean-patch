"""bgl.py [쪽] : 원본에서 상자 바탕(가장 많은 색)이던 색이 번역 뒤 크게 줄어든 칸 → z.png (위 원본, 아래 번역)"""
import sys;A=sys.argv[1:];sys.argv=['x']
from kgfxt import *
E=Eng();E.raw(0x94d7e1,4,1,4,ARR)
for p in (part1,part2,part3,part4,part5,part6,part7): p(E)
logos(E)
from PIL import ImageDraw
R=[];seen=set()
for n,(k,x,y,w,h,im,nm,o) in enumerate(E.req):
    o=np.array(o);im=np.array(im);c=collections.Counter(o.ravel().tolist());d=collections.Counter(im.ravel().tolist())
    if o.shape!=im.shape: print('크기',nm);continue
    b=max(c,key=c.get);r=None
    for v,m in c.items():
        if v and m>=o.size*.22 and d[v]<m*.55: r=(d[v]/m,v)
    # 가장자리 둘레 색이 달라진 비율
    e=np.r_[o[0],o[-1],o[:,0],o[:,-1]];f=np.r_[im[0],im[-1],im[:,0],im[:,-1]];z=(e!=f).mean()
    key=(im.tobytes(),o.tobytes())
    if (r or z>.25) and key not in seen: seen.add(key);R.append((nm,k,o,im,r,z))
print(len(E.req),len(R))
pal=[(60,0,60)]+[tuple(int(v) for v in np.random.RandomState(i*7+3).randint(40,256,3)) for i in range(15)];pal=np.array(pal,np.uint8);pal[1]=(255,255,255);pal[2]=(0,0,0)
pg=0;S=Image.new('RGB',(1536,1100));d=ImageDraw.Draw(S);x0=y0=rh=0
for t,(nm,k,o,im,r,z) in enumerate(R):
    Z=2;ww=max(o.shape[1]*Z+6,90);hh=o.shape[0]*2*Z+18
    if x0+ww>1536: x0=0;y0+=rh;rh=0
    if y0+hh>1100: S.save(OUT+'bg%d.png'%pg);pg+=1;S=Image.new('RGB',(1536,1100));d=ImageDraw.Draw(S);x0=y0=rh=0
    for i,M in enumerate((o,im)): S.paste(Image.fromarray(pal[M]).resize((M.shape[1]*Z,M.shape[0]*Z),0),(x0,y0+12+i*(o.shape[0]*Z+2)))
    d.text((x0,y0),str(nm)[-14:].encode('ascii','ignore').decode()+' %x'%(k[1]&0xffff));x0+=ww;rh=max(rh,hh)
S.save(OUT+'bg%d.png'%pg);print('쪽',pg+1)
