from m import *
def line(r,ys=(2016,2017,2019,2021,2022,2024,2025,2026)):
    return ' '.join(f"{y}:{r[y]['cash']}" for y in ys)
# A. 매수 가능 시점: 무매수 경로에서 (현금+전세-전세대출) 추이
r=run(buy=False,sell2025=False)
print('무매수 순자산(현금+보증금-전세대출):',{y:r[y]['cash']+6000-1000 for y in Y})
print('월 D,C 2016:',r[2016]['D'],r[2016]['C'],' 2026:',r[2026]['D'],r[2026]['C'])
need=11800*0.3+200
print('필요 자기자금',need)
# B. 통계 생활비 + 2016 매수 + 보유
print('B 보유  ',line(run(sell2025=False)))
# C. 2016 매수 + 2025 매각, 전세 4800
print('C 매각  ',line(run(sell2025=True)))
# D. 소비성향 민감도 (분위 offset ±5%p)
for a in (-5,+5):
    print(f'D APC{a:+}  보유',line(run(add=a,sell2025=False)),' | 매각',line(run(add=a)))
# E. 매각가 민감도
for s in (11800,13000,15500):
    print('E 매각가',s,line(run(sale=s)))
