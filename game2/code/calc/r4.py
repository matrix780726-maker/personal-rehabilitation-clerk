from m2 import *
def sh(y,mo,k,frac=1.0):
    d={}
    for _ in range(k):
        d[(y,mo)]=H_stat[y]*frac; mo+=1
        if mo==13: y+=1; mo=1
    return d
print('소비를 충격 전의 90%로 유지할 때, 2026말 현금(음수=무담보채무). 주택 보유')
for add in (0,5,10):
    print(' APC',f'{add:+}','| 남편 소득중단 k개월(2025.1~):',[(k,run(keep=0.9,add=add,shocks=sh(2025,1,k))[2026]['cash']) for k in (3,6,12,24)])
for add in (0,5,10):
    print(' APC',f'{add:+}','| 2021.12 파업 4개월:',run(keep=0.9,add=add,shocks=sh(2021,12,4))[2026]['cash'],
          '| 2024.1~ 소득 30%감소 36개월:',run(keep=0.9,add=add,shocks=sh(2024,1,36,0.3))[2026]['cash'])
print('매각경로(2025말 매각, 전세4800), APC+10, 2025.1~ 소득중단 12개월:',run(keep=0.9,add=10,sell=2025,shocks=sh(2025,1,12))[2026])
print('보유, APC+10, 소득중단 24개월 상세:',run(keep=0.9,add=10,shocks=sh(2025,1,24))[2026])
