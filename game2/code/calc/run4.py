import sys; sys.path.insert(0,'/tmp/w')
from v3 import *
def sh(y,mo,k,frac=1.0):
    d={}
    for _ in range(k):
        d[(y,mo)]=H[y]*frac; mo+=1
        if mo==13: y+=1; mo=1
    return d
cases=[('불운 없음',{}),('파업 4개월(21.12~)',sh(2021,12,4)),('소득중단 6개월(25.1~)',sh(2025,1,6)),
       ('소득중단 12개월(25.1~)',sh(2025,1,12)),('소득중단 24개월(25.1~)',sh(2025,1,24)),
       ('소득 30%↓ 3년(24~26)',sh(2024,1,36,0.3)),('파업4+중단12',{**sh(2021,12,4),**sh(2025,1,12)})]
def fmt(r):
    s=f"순자산{r['nw2026']:>6} 무담보{r['unsec']:>5}"
    if r['sold']: s+=f" 매각{r['sold']}"
    flag=[]
    if r['nw2026']<0: flag.append('순자산<0')
    if r['unsec']>r['inc26']: flag.append('무담보>연소득')
    return s+(' ['+','.join(flag)+']' if flag else '')
for add in (0,5,10):
    print(f'\n=== 소비성향 {add:+}%p  (매수연도 {run(add=add)["bought"]})')
    for lab,s in cases: print(f' {lab:<20}',fmt(run(add=add,shocks=s)))
print('\n--- 2026 집값 11,800(10년 무상승) 가정, 소비 +5')
for lab,s in cases: print(f' {lab:<20}',fmt(run(add=5,shocks=s,v2026=11800)))
print('\n2026 연소득(부부):',run()['inc26'])
