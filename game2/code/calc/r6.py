import m2
from m2 import *
def line(r,ys=(2016,2017,2019,2021,2022,2024,2025,2026)): return ' '.join(f"{y}:{r[y]['cash']}" for y in ys)
def sh(y,mo,k,frac=1.0):
    d={}
    for _ in range(k):
        d[(y,mo)]=H_stat[y]*frac; mo+=1
        if mo==13: y+=1; mo=1
    return d
for lv in (1.0,1.16):
    m2.LV=lv
    print(f'--- 2012~19 소비 수준 x{lv}')
    r=run(buy_year=None); print(' 무매수 2016 현금',r[2016]['cash'],'소비',r[2016]['C'],'APC',r[2016]['apc'])
    rb=run(buy_year=2016); print(' 2016매수 직후 현금',rb[2016]['cash'])
    for add in (0,5,10):
        print(f'  APC(2020~){add:+} 보유',line(run(add=add)), '| 매각',run(add=add,sell=2025)[2026]['cash'])
    for add in (0,5):
        print(f'  APC{add:+} 충격(소비90%유지) 파업4개월',run(keep=0.9,add=add,shocks=sh(2021,12,4))[2026]['cash'],
              '중단12개월',run(keep=0.9,add=add,shocks=sh(2025,1,12))[2026]['cash'],
              '중단24개월',run(keep=0.9,add=add,shocks=sh(2025,1,24))[2026]['cash'],
              '30%↓3년',run(keep=0.9,add=add,shocks=sh(2024,1,36,0.3))[2026]['cash'])
