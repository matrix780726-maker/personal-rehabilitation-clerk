from m2 import *
def sh(start_y,start_m,k,amt=None):
    d={}; y,mo=start_y,start_m
    for _ in range(k):
        d[(y,mo)]=amt if amt is not None else H_stat[y]
        mo+=1
        if mo==13: y+=1; mo=1
    return d
print('남편 소득 중단 k개월(2025.1~) → 2026말 현금(음수=무담보채무), 주택 보유')
for add in (0,5,10):
    print(' APC',f'{add:+}',[ (k,run(add=add,shocks=sh(2025,1,k))[2026]['cash']) for k in (3,6,12,18,24)])
print('파업 2021.12~2022.3(4개월 전액 상실)', run(shocks=sh(2021,12,4))[2026]['cash'], ' APC+10:',run(add=10,shocks=sh(2021,12,4))[2026]['cash'])
print('파업 4개월 + 2025~26 소득 30% 감소(APC+10)', run(add=10,shocks={**sh(2021,12,4),**sh(2025,1,24,amt=0)} )[2026]['cash'])
# 소득 30% 감소 24개월
d={}
for y in (2025,2026):
    for mo in range(1,13): d[(y,mo)]=H_stat[y]*0.3
for add in (0,5,10): print('2025~26 남편 소득 30% 감소, APC',add, run(add=add,shocks=d)[2026]['cash'])
