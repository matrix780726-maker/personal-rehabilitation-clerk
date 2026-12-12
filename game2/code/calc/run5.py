import sys; sys.path.insert(0,'/tmp/w')
from v3 import *
def sh(y,mo,k,frac=1.0,d=None):
    d=dict(d or {})
    for _ in range(k):
        d[(y,mo)]=d.get((y,mo),0)+H[y]*frac; mo+=1
        if mo==13: y+=1; mo=1
    return d
strike={(2021,12):H[2021]*4/31,(2022,1):H[2022],(2022,2):H[2022],(2022,3):H[2022]*2/31}
s_pick=dict(strike); s_pick[(2022,3)]+=H[2022]*0.5           # 복귀 후 2주 집화중단
s_term6=sh(2022,3,6,1.0,strike)                                  # 해지→가처분·소송으로 6개월 뒤 복귀
s_term_other=sh(2022,3,6,1.0,strike)                             # 해지 6개월 후 다른 일(순소득 70%)로
for y in range(2022,2027):
    for m in range(1,13):
        if (y,m)>(2022,8): s_term_other[(y,m)]=s_term_other.get((y,m),0)+H[y]*0.3
s_term12=sh(2022,3,12,1.0,strike)
cases=[('파업 65일',strike),('+집화중단 2주',s_pick),('+해지 6개월 후 복귀',s_term6),
       ('+해지 12개월 후 복귀',s_term12),('+해지 후 다른 일(70%)',s_term_other)]
print('2026말 순자산(만원) / 무담보 / 매각연도   (소비 90% 유지, 빚 생기면 5% 절감)')
for add in (0,5,10):
    print(f'== 소비성향 {add:+}%p')
    for lab,s in cases:
        r=run(add=add,shocks=s)
        print(f'  {lab:<16} {r["nw2026"]:>6} / {r["unsec"]:>5} / {r["sold"] or "-"}')
