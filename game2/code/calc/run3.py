from v3 import *
print('남편 섬유 임금(세후 추정, 만원/월):',{y:H[y] for y in range(2012,2018)})
print('아내 월소득:',{y:wife(y,12) for y in (2012,2021,2023,2026)})
r=run()
print('\n[기준경로] 매수연도',r['bought'],'매각',r['sold'],'| 2026 순자산',r['nw2026'],'무담보',r['unsec'])
for y in Y:
    L=r['log'][y]; print(y,'소득',L['D'],'소비',L['C'],f"({L['apc']}%)",'현금',L['cash'],'주담대',L['mort'],'집' if L['house'] else '')
