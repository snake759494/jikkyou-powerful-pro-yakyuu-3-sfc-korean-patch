"""한글판 무작위 플레이로 서로 다른 화면 모으기: gl.py 모드 시드 초 → out/g/모드_시드.pk ; gl.py sheet 이름 파일패턴 → out/g_이름N.png"""
import sys,glob,os,pickle,random,time
import numpy as np
A=sys.argv[1:];sys.argv=['x']
MD={'대전':'a w120','캠프':'down a w100','석세스':'down down a w200','신인':'down down down a w100','사운드':'down down down down a w100','페넌트':'right a w120','리그':'right down a w120','시나리오':'right down down a w120','어레인지':'right down down down a w100','옵션':'right down down down down a w100'}
def sig(im): return np.asarray(im.convert('L').resize((64,56)),np.int16)
if A[0]!='sheet':
    from ses import *
    m,sd,T=A[0],int(A[1]),float(A[2]);random.seed(sd*977+len(m));e=Emu(ROOT+'/out/kor.sfc');e.run(2)
    if m[0]=='@': e.load(open(OUT+m[1:]+'.st','rb').read())
    else: e.load(open(OUT+'km.st','rb').read());do(e,MD[m],[])
    b0=e.save();L=[];t0=time.time();st=0;K=(['a']*14+['down','up','left','left','right'] if m.startswith('@s') else ['a']*9+['down','up','left','right']*2+['b','start','x','l','r','select']);MM=sig(Image.open(OUT+'mm.png')) if m.startswith('@s') else None;pool=[(b0,[])];P=[]
    while time.time()-t0<T:
        kk=(random.choice(K),random.choice((10,25,60,140)));P=P+[kk];e.press(kk[0],3,kk[1]);im=e.image();s=sig(im)
        if s.max()<60: continue
        if MM is not None and (np.abs(s-MM)>40).mean()<.15: z=random.choice(pool);e.load(z[0]);P=z[1];st=0;continue
        if all((np.abs(s-q)>24).mean()>.045 for q,*_ in L):
            L.append((s,im.tobytes(),im.size,P,m,f'{m.strip(chr(64))}_{sd}:{len(L)}'));st=0
            if random.random()<.4: pool.append((e.save(),P))
        else: st+=1
        if st>70: z=random.choice(pool);e.load(z[0]);P=z[1];st=0
        if len(L)>400: break
    os.makedirs(OUT+'g',exist_ok=True) if 'OUT' in globals() else 0
    pickle.dump(L,open(OUT+f'g/{m.strip("@")}_{sd}.pk','wb'));print(m,sd,len(L))
else:
    from PIL import Image,ImageDraw
    from lib import OUT
    G=[];th=float(A[3]) if len(A)>3 else .08
    for f in sorted(glob.glob(OUT+'g/'+A[2]+'.pk')):
        try: LL=pickle.load(open(f,'rb'))
        except EOFError: print('빈 파일',f);continue
        for s,b,z,_,_,nm in LL:
            if 'NF' in os.environ:   # 타구를 쫓는 화면은 빼기: 아래쪽 작은 다이아몬드(흰 점 네 개)와 위쪽 아웃 표시가 있는 화면
                a_=np.asarray(Image.frombytes('RGB',z,b)).astype(int);R=a_[:,:,0];G_=a_[:,:,1];gr=((G_>R+25)&(G_>a_[:,:,2]+40)).mean()
                w_=(a_.min(2)>235);r_=w_[22:36,14:48].sum()
                if gr>.25 and 20<r_<170 and not w_[175:,60:140].sum()>900: continue
            if all((np.abs(s-q)>24).mean()>th for q,*_ in G): G.append((s,b,z,nm))
    n=0
    for i in range(0,len(G),24):
        S=Image.new('RGB',(6*256,4*236));d=ImageDraw.Draw(S)
        for j,(s,b,z,nm) in enumerate(G[i:i+24]):
            S.paste(Image.frombytes('RGB',z,b),(j%6*256,j//6*236+12));d.text((j%6*256+2,j//6*236),nm.split('_')[-1],fill=(255,255,0))
        S.save(OUT+'g_%s%d.png'%(A[1],n));n+=1
    print(len(G),'장',n)
