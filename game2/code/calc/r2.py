from m2 import *
def line(r,ys=(2013,2014,2015,2016,2017,2019,2021,2022,2024,2025,2026)): return ' '.join(f"{y}:{r[y]['cash']}" for y in ys)
r=run(buy_year=None)
print('무매수: 연도 D C APC cash')
for y in Y: print(y,r[y]['D'],r[y]['C'],r[y]['apc'],r[y]['cash'],'순자산',r[y]['cash']+r[y]['jeonse']-(1000 if True else 0))
print()
for by in (2013,2014,2015,2016):
    rr=run(buy_year=by); print('매수',by,'직후 현금(음수=차입)',rr[by]['cash'],'| 2026 보유',rr[2026]['cash'],'주담대',rr[2026]['mort'])
print()
print('2016매수 보유     ',line(run()))
print('2016매수 2025매각 ',line(run(sell=2025)))
for a in (-5,+5,+10):
    print(f'APC{a:+} 보유',line(run(add=a)))
