"""대화식 조작: ses.py rom(-/k) 입력상태 출력상태 시트이름 '명령...'  명령: a up*3 w60 s(촬영) L:이름 상태불러오기"""
from lib import *
import re
def do(e,s,o):
    for c in s.split():
        k,_,m=c.partition('*')
        for _ in range(int(m or 1)):
            if re.fullmatch(r'w\d+',k): e.run(int(k[1:]))
            elif k=='s': o.append((f'{len(o)}',e.image()))
            elif k[0]=='=': a,b=k[1:].split(':');e.wram[int(a,16)]=int(b,16)
            elif k.startswith('hold:'): _,kk,n=k.split(':');e.run(int(n),kk.split('+'))
            else: e.press(k,3,9)
def go(rom,i,out,cmd,name,cols=4,scale=1):
    e=Emu(ROOT+{'-':'/data/orig.sfc','k':'/out/kor.sfc'}[rom]);e.run(2)
    if i!='-': e.load(open(OUT+i+'.st','rb').read())
    o=[];do(e,cmd,o)
    if out!='-': open(OUT+out+'.st','wb').write(e.save())
    if o and name!='-': sheet(o,OUT+name+'.png',cols,scale)
    return e
if __name__=='__main__':
    a=sys.argv;go(a[1],a[2],a[3],a[5],a[4],int(a[6]) if len(a)>6 else 4,int(a[7]) if len(a)>7 else 1)
