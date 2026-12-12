import m2
from m2 import *
# 밴드 대조: 2017 지출부문(2016 경상소득 기준) 소득구간별 소비
bands=[(150,1.88,164.7),(250,2.27,209.2),(350,2.63,257.8),(450,3.02,305.8)]
import math
pts=[(g/math.sqrt(n),c/math.sqrt(n)) for g,n,c in bands]
print('균등화 (소득, 소비):',[(round(a,1),round(b,1)) for a,b in pts])
gross16=265+140/12  # 남편 세전 추정 + 아동지원
eq=gross16/2
for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
    if x0<=eq<=x1: c=(y0+(y1-y0)*(eq-x0)/(x1-x0))*2
print('2016 세전',round(gross16),'→ 4인 소비 추정',round(c),' 처분가능 250.7 대비',round(c/250.7*100,1),'%')
r=run(buy_year=None); print('현 모형 2016 소비',r[2016]['C'],r[2016]['apc'])
# 2016 분기조사 → 2017 연간조사 수준차
print('1인이상 소비 2016(분기조사) 2165 → 2017(연간조사) 2557:',round(2557/2165,3))
