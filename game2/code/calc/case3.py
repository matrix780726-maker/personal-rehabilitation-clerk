import sys; sys.path.insert(0,'/tmp/w')
from v5 import *
FIX,VAR=100,50          # 가정: 고정비 100, 변동비 50(정상 물량 기준), 만원/월
def net(y,v): return v*(H[y]+FIX)-FIX      # v=물량비율
def path(setoff=True,start=(2022,7),dmg=1820,share=0.5,v_after=0.5):
    sh={}; left=dmg
    for y in range(2021,2027):
        for m in range(1,13):
            if (y,m)<(2021,12): continue
            if (y,m)==(2021,12): v=27/31
            elif (y,m) in ((2022,1),(2022,2)): v=0
            elif (y,m)==(2022,3): v=v_after*29/31
            else: v=v_after
            n=net(y,v); so=0
            if setoff and (y,m)>=start and left>0:
                so=min(left,share*v*(H[y]+FIX+VAR)); left-=so
            sh[(y,m)]=H[y]-n+so
    return sh
for lab,s in [('고정비만(상계 없음)',path(False)),('고정비+절반 상계',path(True))]:
    r=run(add=0,shocks=s,sell_rule=10**9)
    print(lab,'고금리',r['hi15'],'연체',r['default'],'2026무담보',r['unsec'],'순자산',r['nw2026'])
    print('  연말현금',{y:r['log'][y]['cash'] for y in range(2021,2027)})
s=path(True); 
print('2022 기사순수입',round(sum(H[2022]-s[(2022,m)] for m in range(1,13))))
left=1820; 
for k in sorted(s):
    pass
