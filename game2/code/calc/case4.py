# 2026-12-11 기본 경로: 파업 + 물량 50% 지속 + 고정비 30 + 손해배상 1/3(607) 월 50 상계(2022.7~)
import sys; sys.path.insert(0,'/tmp/w')
from v5 import *
def path(dmg=607,cap=50,FIX=30,start=(2022,7),va=0.5,full=False):
    sh={}; left=dmg; end=None
    for y in range(2021,2027):
        for m in range(1,13):
            if (y,m)<(2021,12): continue
            v={(2021,12):27/31,(2022,1):0,(2022,2):0,(2022,3):va*29/31}.get((y,m),va)
            G=(H[y]+FIX)/0.75            # 수수료 총액. 변동비(대리점수수료·유류·세금)=총액의 25% 가정
            n=v*G*0.75-FIX; so=0
            if (y,m)>=start and left>0:
                so=min(left, v*G if full else cap); left-=so
                if left<=0: end=(y,m)
            sh[(y,m)]=H[y]-n+so
    return sh,end
if __name__=='__main__':
    s,end=path(); r=run(add=0,shocks=s,sell_rule=10**9)
    print('상계끝',end,'고금리',r['hi15'],'연체',r['default'],'무담보',r['unsec'],'순자산',r['nw2026'])
    for y in range(2021,2027):
        inc=round(sum(H[y]-s.get((y,m),0) for m in range(1,13)))
        print(y,'기사순수입',inc,'연말현금',r['log'][y]['cash'],'주담대',r['log'][y]['mort'])
