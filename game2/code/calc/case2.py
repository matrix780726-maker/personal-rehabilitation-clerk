import sys; sys.path.insert(0,'/tmp/w')
from v5 import *
strike={(2021,12):H[2021]*4/31,(2022,1):H[2022],(2022,2):H[2022],(2022,3):H[2022]*2/31}
def squeeze(cut,months,start=(2022,3)):
    d=dict(strike); y,m=start
    for _ in range(months):
        d[(y,m)]=d.get((y,m),0)+H[y]*cut; m+=1
        if m==13: y+=1; m=1
    return d
cases=[('불운 없음',{}),('파업 65일',strike),('파업+물량30%↓끝까지',squeeze(.3,58)),('파업+물량50%↓24개월',squeeze(.5,24)),('파업+물량50%↓끝까지',squeeze(.5,58))]
print('매각 없음. 고금리(17%+) 진입 시점 / 한도 소진(연체) 시점 / 2026말 무담보 / 순자산')
for add in (0,5):
    print(f'== 소비 {add:+}%p (학원 반영)')
    for lab,sx in cases:
        r=run(add=add,shocks=sx,sell_rule=10**9)
        print(f'  {lab:<18} 고금리 {r["hi15"] or "-"}  연체 {r["default"] or "-"}  무담보 {r["unsec"]:>6}  순자산 {r["nw2026"]:>6}')
