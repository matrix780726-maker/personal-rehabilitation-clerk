import sys; sys.path.insert(0,'/tmp/w')
from v3 import *
strike={(2021,12):H[2021]*4/31,(2022,1):H[2022],(2022,2):H[2022],(2022,3):H[2022]*2/31}
def squeeze(cut,months,start=(2022,3)):
    d=dict(strike); y,m=start
    for _ in range(months):
        d[(y,m)]=d.get((y,m),0)+H[y]*cut; m+=1
        if m==13: y+=1; m=1
    return d
cases=[('물량 50%↓ 12개월',squeeze(.5,12)),('물량 50%↓ 24개월',squeeze(.5,24)),('물량 50%↓ 끝까지',squeeze(.5,58)),
       ('물량 75%↓ 12개월',squeeze(.75,12)),('물량 75%↓ 24개월',squeeze(.75,24))]
print('파업 65일 + 복귀 후 물량 축소. 2026말 순자산 / 무담보 / 매각연도 [플래그]')
for add in (0,5,10):
    print(f'== 소비성향 {add:+}%p')
    for lab,s in cases:
        r=run(add=add,shocks=s,keep=0.9)
        f=[]
        if r['nw2026']<0: f.append('순자산<0')
        if r['unsec']>r['inc26']: f.append('무담보>연소득')
        print(f'  {lab:<14} {r["nw2026"]:>6} / {r["unsec"]:>5} / {r["sold"] or "-"} {f if f else ""}')
