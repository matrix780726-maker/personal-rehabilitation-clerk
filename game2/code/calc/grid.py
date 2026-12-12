import sys; sys.path.insert(0,'/tmp/w')
from v6 import *
from v5 import MINW
def f(t): return f"{t[0]}.{t[1]}" if t else "-"
print("A. 최저임금 전일제 대안(209h, 공제9%) vs 축소 후 택배 순수입(만원/월)")
for y in range(2022,2027):
    alt=round(MINW[y]*209/10000*0.91)
    print(y,'대안',alt,' 택배 원래',H[y],' 20%↓',round(H[y]*.8),' 30%↓',round(H[y]*.7),' 40%↓',round(H[y]*.6),' 50%↓',round(H[y]*.5))
print("\nB. 축소 굳음(2022.3부터 회복 없음) x 상계액. 상계: 2023.7부터 순수입의 50% 한도")
print("축소 소비 상계 | 고금리진입 연체 | 2026말무담보 순자산 | 상계끝")
for c in (0.2,0.3,0.4,0.5):
    for add in (0,5):
        for so in (0,500,1000,2000,3000):
            r=run(add=add,shocks=squeeze(c),setoff=so)
            print(f"{int(c*100)}% {add:+} {so:>5} | {f(r['hi15']):>8} {f(r['default']):>8} | {r['unsec']:>6} {r['nw2026']:>6} | {f(r['so_end'])}")
