import pickle,sys,glob,os
A={};U={};DT={}
PAT=sys.argv[1] if __name__=='__main__' and len(sys.argv)>1 else '*'
for f in glob.glob('../out/mk/%s.pk'%PAT):
    z=pickle.load(open(f,'rb'))
    if len(z)>3:
        for k,v in z[3].items(): A.setdefault(k,set()).update(v)
    if len(z)>4:
        for l,y,x,b in z[4]: DT.setdefault(l,set()).update(range(y//8,(y+x//2+7)//8))
    if len(z)>6 and int(os.path.basename(f)[:-3])>980:
        for k,v in z[6].items(): U.setdefault(k,set()).update(v)
# 손으로 확인한 타일 번호(기록에 안 잡힌 화면): 구장 고르기 숫자
U.setdefault((0x8100,True),set()).update([*range(0,0xb),*range(0x10,0x1b)])
for _d in(DT,A): _d[0x83b6]={t for t in _d.get(0x83b6,()) if not 0x220<=t<0x232}   # 시나리오 고르기 ‘클리어’ 도장 자리: 다음 화면의 전송이 잘못 적힌 것
for _d in(DT,): _d[0x8100]={t for t in _d.get(0x8100,()) if t>=0x1600//8}   # 다음 화면의 전송이 잘못 적힌 것
def runs(v):
    r=[]
    for t in sorted(v):
        if r and r[-1][1]==t: r[-1][1]=t+1
        else: r.append([t,t+1])
    return ' '.join('%x-%x'%(a*8,b*8) for a,b in r)
if __name__=='__main__':
    for k,v in sorted(A.items()): print('%x'%k,len(v),runs(v)[:230])
for _a in (0x8c25,0x8c4b): DT[_a]=set(DT.get(_a,()))|set(range(0x80,0x98))   # 팀별 개인 성적: 팀 로고를 타일 40~4b에 올린다
U[(0x8ec8,True)]={t for t in U.get((0x8ec8,True),()) if t>=0x100}   # 성장 타입 화면: 목록 자체의 적재가 실행 중 전송으로 잘못 적힌 것
for _a in (0x8dee,0x8dc5,0x8d9f): A[_a]=set(A.get(_a,()))|set(range(0xb60,0xb78));DT[_a]=set(DT.get(_a,()))|set(range(0xb60,0xb78))   # 리그전 화면: 참가자 이름 글자를 BG3 타일 360~377 에 올린다
def digits(LS):
    """숫자(표 8925: 타일 0~a, 10~1a)를 계산으로 찍는 화면: beaa0 글꼴을 4000에 올린 모든 목록"""
    import wid;D={v&0x3ff for a in [0x9714+5*i for i in range(10)]+[0x9746+9*i for i in range(10)] for v in wid.cells(0x8d0000|a)[2].values()}
    for L in LS:
        if L!=0x858b and any(q[0]==0x4000 and q[1]==0xbeaa0 for q in LS[L][1]): U.setdefault((L,True),set()).update(D)
