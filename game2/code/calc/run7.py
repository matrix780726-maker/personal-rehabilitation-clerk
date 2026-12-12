import sys; sys.path.insert(0,'/tmp/w')
import v4
from v4 import *
print('연도별 사교육 추가(만원/월):',{y:round(edu(y)) for y in range(2019,2027)})
strike={(2021,12):H[2021]*4/31,(2022,1):H[2022],(2022,2):H[2022],(2022,3):H[2022]*2/31}
def squeeze(cut,months,start=(2022,3)):
    d=dict(strike); y,m=start
    for _ in range(months):
        d[(y,m)]=d.get((y,m),0)+H[y]*cut; m+=1
        if m==13: y+=1; m=1
    return d
cases=[('불운 없음',{}),('파업 65일',strike),('파업+물량50%↓12개월',squeeze(.5,12)),('파업+물량50%↓24개월',squeeze(.5,24)),('파업+물량50%↓끝까지',squeeze(.5,58))]
for flag in (False,True):
    v4.EDU=flag
    print('\n### 사교육 명시', '반영' if flag else '미반영(기존)')
    for add in (0,5):
        print(f' 소비성향 {add:+}%p')
        for lab,sx in cases:
            r=run(add=add,shocks=sx)
            f=[]
            if r['nw2026']<0: f.append('순자산<0')
            if r['unsec']>r['inc26']: f.append('무담보>연소득')
            print(f'   {lab:<18} 순자산{r["nw2026"]:>6} 무담보{r["unsec"]:>5} 매각{r["sold"] or "-"} {" ".join(f)}')
v4.EDU=True
r=run()
print('\n사교육 반영 기준경로 연말현금:',{y:r['log'][y]['cash'] for y in range(2019,2027)})
