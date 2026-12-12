import sys; sys.path.insert(0,'/tmp/w')
from v6 import *
def f(t): return f"{t[0]}.{t[1]}" if t else "-"
print("C. 상계 방식 민감도 (소비 평균)")
for c in (0.2,0.3):
    for so in (1000,2000):
        for st,rt,lab in [((2023,7),.5,'2023.7/50%'),((2022,6),.5,'2022.6/50%'),((2023,7),.25,'2023.7/25%'),((2023,7),1.0,'2023.7/전액')]:
            r=run(shocks=squeeze(c),setoff=so,so_start=st,so_rate=rt)
            print(f"{int(c*100)}% {so:>5} {lab:<11} 고금리 {f(r['hi15']):>8} 연체 {f(r['default']):>8} 무담보 {r['unsec']:>6} 순자산 {r['nw2026']:>6} 상계끝 {f(r['so_end'])}")
print("\nD. 축소가 굳기 전 첫 12개월이 더 깊은 경우(분노기 50%, 이후 굳은 30%/20%), 소비 평균")
for c in (0.2,0.3):
    for so in (0,1000,2000):
        r=run(shocks=squeeze(c,first=0.5,first_months=12),setoff=so)
        print(f"첫해50%→{int(c*100)}% 상계{so:>5} 고금리 {f(r['hi15']):>8} 연체 {f(r['default']):>8} 무담보 {r['unsec']:>6} 순자산 {r['nw2026']:>6}")
print("\nE. 예시 원장: 축소 30% 굳음, 상계 1,500(2023.7~, 50%), 소비 평균 (연말 기준, 만원)")
r=run(shocks=squeeze(.3),setoff=1500)
for y in range(2020,2027):
    L=r['log'][y]; print(y,'12월 택배순수입',L['h'],'가구소득',L['D'],'소비',L['C'],'현금',L['cash'],'주담대',L['mort'],'상계잔액',L['so_left'])
print('고금리',f(r['hi15']),'연체',f(r['default']),'2026말 무담보',r['unsec'],'순자산',r['nw2026'])
