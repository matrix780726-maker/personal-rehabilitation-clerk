
import math
Y=list(range(2012,2027))
F=lambda y:1.03**(y-2017)                      # 명목임금 연 3% 가정
AGEW=[(27,200),(32,250),(37,280),(42,325)]      # 노동패널 2017: 중소제조 남성 월임금 중앙값(세후 추정)
def agew(a):
    for (a0,w0),(a1,w1) in zip(AGEW,AGEW[1:]):
        if a<=a1: return w0+(w1-w0)*(a-a0)/(a1-a0)
    return AGEW[-1][1]
H={y:round(agew(y-1980)*F(y)) for y in range(2012,2018)}
H.update({2018:237,2019:237,2020:304,2021:303,2022:320,2023:335,2024:345,2025:347,2026:308})  # 택배 순수입(교통연 기반; 2023~26 추정)
MINW={2021:8720,2022:9160,2023:9620,2024:9860,2025:10030,2026:10320}
def wife(y,m):
    if y==2012: return 160
    if y==2013: return 60 if m<=6 else 0  # 2013 출산 전후 퇴직(연 60 평균에 근사)
    if y>=2021 and (y>2021 or m>=7): return round(MINW[y]*30*4.345/10000*0.91)  # 주25h+주휴, 공제 9%
    return 0
BEN={2012:0,2013:140,2014:205,2015:75,2016:140,2017:205,2018:155,2019:240,2020:290,2021:120,2022:120,2023:120,2024:50,2025:0,2026:0}
PRICE={2012:11500,2013:11500,2014:11700,2015:11500,2016:11800,2017:12000,2018:13000,2019:13800,2020:15000,2021:16100}
def ltv(y,m):
    if (y,m)<(2014,8): return 0.5
    if (y,m)<(2020,7): return 0.7
    return 0.6   # 조정대상지역(서민실수요 우대 가정)
C16=[(774,105.6),(1423,80.3),(1826,75.0),(2331,70.4)]
C24=[(892,133.6),(1903,79.9),(2338,78.5),(3034,68.5)]
INC={2012:4077,2013:4162,2014:4302,2015:4373,2016:4399,2017:4475,2018:4575,2019:4710,2020:4366,2021:4510,2022:4840,2023:4976,2024:5138,2025:5292,2026:5451}
ALL={2012:74.1,2013:73.4,2014:72.9,2015:71.9,2016:71.1,2017:71.5,2018:71.9,2019:72.2,2020:68.4,2021:69.2,2022:68.0,2023:70.4,2024:70.8,2025:70.8,2026:70.8}
def interp(c,x):
    if x<=c[0][0]: return c[0][1]
    for (x0,y0),(x1,y1) in zip(c,c[1:]):
        if x<=x1: return y0+(y1-y0)*(x-x0)/(x1-x0)
    return c[-1][1]
def apc(y,D,n,LV=1.16):
    eq=D*10/math.sqrt(n)
    if y<=2018: s=INC[y]/4399; v=interp([(a*s,b) for a,b in C16],eq)+(ALL[y]-71.1); return v*LV
    s=INC[y]/5138; return interp([(a*s,b) for a,b in C24],eq)+(ALL[y]-70.8)
def nmem(y): return 2 if y<2013 else 3 if y<2016 else 4
def edu(y):
    f=1.025**(y-2025); e=0
    for by in (2013,2016):
        a=y-by
        if 7<=a<=12: e+=18*f
        elif 13<=a<=15: e+=55*f
    return e
EDU=True
TIERS=(1500,1500,1000)
def run(add=0.0,shocks=None,keep=0.9,LV=1.16,sell_rule=3000,sale2025=None,v2026=14300,cut=True,verbose=False,buy=True):
    shocks=shocks or {}
    hi15=None; default=None
    cash=275.0; jeonse=6000; jloan=1000; mort=0; pay=0; house=0; bought=None; sold=None; log={}
    for y in Y:
        for m in range(1,13):
            h0=H[y]
            if y==2017: h0=H[2017] if m<=9 else 140
            h=h0-shocks.get((y,m),0)
            D0=h0+wife(y,m)+BEN[y]/12; D=h+wife(y,m)+BEN[y]/12
            C=(apc(y,D,nmem(y),LV)+add)/100*D
            if (y,m) in shocks: C=max(C,(apc(y,D0,nmem(y),LV)+add)/100*D0*keep)
            if cut and cash<0: C*=0.95      # 합리적 대응: 빚이 생기면 소비 5% 절감
            if EDU: C+=max(0,edu(y)-0.04*C)
            out=C+jloan*0.035/12
            if mort>0: mort=mort*(1+0.03/12)-pay; out+=pay
            if y==2018 and m==1: out+=400
            if 2018<=y<=2021: out+=38.3-7.3
            if y>=2024: out+=47.9-7.3
            if y==2017 and m==12: cash+=round(300/0.9*2.5)   # 퇴직금(근속 2.5년)
            cash+=D-out
            if cash<0:
                debt=-cash; t1,t2,t3=TIERS
                i=min(debt,t1)*0.07+min(max(debt-t1,0),t2)*0.17+max(debt-t1-t2,0)*0.195
                cash-=i/12
                if debt>t1 and hi15 is None: hi15=(y,m)
                if debt>t1+t2+t3 and default is None: default=(y,m)
            # 매수: 매년 12월, 자기자금+3개월 생활비 여유 충족 & DTI≤50% 시 첫 해
            if buy and not bought and m==12 and y<=2021:
                P=PRICE[y]; L=ltv(y,m); need=P*(1-L)+P*0.017+3*C
                r=0.03/12; p=P*L*r/(1-(1+r)**-360)
                if cash+jeonse-jloan>=need and p*12<=0.5*h*12/0.9:
                    cash+=jeonse-jloan-P*(1-L)-P*0.017; jeonse=0; jloan=0; mort=P*L; pay=p; house=P; bought=y
            # 위기 대응: 무담보채무가 기준 초과 시 연말 매각·전세 4,800
            if house and m==12 and y>=2022 and cash< -sell_rule:
                sp=v2026 if sale2025 is None else sale2025
                cash+=sp*0.995-mort-4800-100; mort=0; house=0; jeonse=4800; sold=y
        log[y]=dict(cash=round(cash),mort=round(mort),house=house,jeonse=jeonse,D=round(D),C=round(C),apc=round(apc(y,D,nmem(y),LV),1))
    nw=log[2026]['cash']+log[2026]['jeonse']+(v2026 if log[2026]['house'] else 0)-log[2026]['mort']
    inc26=(H[2026]+wife(2026,6))*12
    return dict(hi15=hi15,default=default,log=log,bought=bought,sold=sold,nw2026=round(nw),unsec=max(0,-log[2026]['cash']),inc26=inc26)


