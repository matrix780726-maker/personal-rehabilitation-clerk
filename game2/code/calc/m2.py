import m, math
from m import Y,H_stat,H_old,W,BEN
# 균등화 처분가능소득(천원) 대 평균소비성향 곡선 (가계동향 소득5분위)
C16=[(774,105.6),(1423,80.3),(1826,75.0),(2331,70.4)]   # 2016 연간, 2인이상
C24=[(892,133.6),(1903,79.9),(2338,78.5),(3034,68.5)]   # 2024 4/4, 1인이상
INC={2012:4077,2013:4162,2014:4302,2015:4373,2016:4399,2017:4400*1.017,2018:4400*1.04,2019:4400*1.07,
     2020:4366*1.0,2021:4510,2022:4840,2023:4976,2024:5138,2025:5138*1.03,2026:5138*1.06}
ALL={2012:74.1,2013:73.4,2014:72.9,2015:71.9,2016:71.1,2017:71.5,2018:71.9,2019:72.2,2020:68.4,2021:69.2,2022:68.0,2023:70.4,2024:70.8,2025:70.8,2026:70.8}
def interp(c,x):
    if x<=c[0][0]: return c[0][1]
    for (x0,y0),(x1,y1) in zip(c,c[1:]):
        if x<=x1: return y0+(y1-y0)*(x-x0)/(x1-x0)
    return c[-1][1]
LV=1.0
def apc(y,D,n=4):
    eq=D*10/math.sqrt(n)   # 천원
    if y<=2019:
        s=INC[y]/4399; base=C16; b=71.1
    else:
        s=INC[y]/5138; base=C24; b=70.8
    v=interp([(x*s,v) for x,v in base],eq)+(ALL[y]-b)
    return v*LV if y<=2019 else v
def run(H=H_stat,keep=None,add=0.0,buy_year=2016,price=None,ltv=None,sell=None,sale=14300,deposit=4800,shocks=None,start_cash=275,start_jeonse=6000,jloan0=1000,carbuy=True):
    shocks=shocks or {}
    price=price or {2013:11500,2014:11700,2015:11500,2016:11800,2017:12000,2018:13000,2019:13800}
    cash=start_cash; jeonse=start_jeonse; jloan=jloan0; mort=0; pay=0; house=0; out_rows={}
    n_by_year={y:(2 if y<2013 else 3 if y<2016 else 4) for y in Y}
    for y in Y:
        for mo in range(1,13):
            h=(239 if mo<=9 else 140) if y==2017 else H[y]
            D0=h+W[y]+BEN[y]/12
            h-=shocks.get((y,mo),0)
            D=h+W[y]+BEN[y]/12
            C=(apc(y,D,n_by_year[y])+add)/100*D
            if keep is not None and (y,mo) in shocks:
                C=max(C,(apc(y,D0,n_by_year[y])+add)/100*D0*keep)
            out=C+jloan*0.035/12
            if mort>0:
                r=0.03/12; mort=mort*(1+r)-pay; out+=pay
            if carbuy:
                if y==2018 and mo==1: out+=400
                if 2018<=y<=2021: out+=38.3-7.3
                if y>=2024: out+=47.9-7.3
            if y==2017 and mo==12: cash+=600
            cash+=D-out
            if cash<0: cash*=1+0.08/12
            if buy_year and y==buy_year and mo==12:
                P=price[y]; L=(ltv or (0.5 if y<2014 else 0.7))
                cash+=jeonse-jloan; jeonse=0; jloan=0
                cash-=P*(1-L)+P*0.017; mort=P*L; house=P
                r=0.03/12; pay=mort*r/(1-(1+r)**-360)
            if sell and y==sell and mo==12 and house:
                cash+=sale-sale*0.005-mort; mort=0; house=0
                cash-=deposit+100; jeonse=deposit
        out_rows[y]=dict(cash=round(cash),mort=round(mort),jeonse=jeonse,house=house,D=round(D),C=round(C),apc=round(apc(y,D,n_by_year[y]),1))
    return out_rows
