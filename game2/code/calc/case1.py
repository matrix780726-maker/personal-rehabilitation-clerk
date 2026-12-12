import sys; sys.path.insert(0,'/tmp/w')
import v4
from v4 import *
strike={(2021,12):H[2021]*4/31,(2022,1):H[2022],(2022,2):H[2022],(2022,3):H[2022]*2/31}
def squeeze(cut,months,start=(2022,3),base=strike):
    d=dict(base); y,m=start
    for _ in range(months):
        d[(y,m)]=d.get((y,m),0)+H[y]*cut; m+=1
        if m==13: y+=1; m=1
    return d
# 차량채무 잔액(2024.1 원금 2000, 연7%, 48개월)
def carbal(y,m):
    r=0.07/12; n=(y-2024)*12+m
    if n<=0: return 0
    p=2000*r/(1-(1+r)**-48); b=2000
    for _ in range(min(n,48)): b=b*(1+r)-p
    return round(max(b,0))
for lab,cut,mon in [('물량50%↓ 24개월',.5,24),('물량50%↓ 끝까지',.5,58),('물량30%↓ 끝까지',.3,58)]:
    for add in (0,5):
        r=run(add=add,shocks=squeeze(cut,mon),sell_rule=10**9)
        L=r['log']
        print(f'\n[{lab}, 소비{add:+}] 매수{r["bought"]} 매각없음')
        for y in range(2021,2027): print('  ',y,'현금',L[y]['cash'],'주담대',L[y]['mort'],'월소득',L[y]['D'],'월소비',L[y]['C'])
        print('   2026말 차량채무',carbal(2026,12),' 무담보',max(0,-L[2026]['cash']),' 연소득',r['inc26'])
