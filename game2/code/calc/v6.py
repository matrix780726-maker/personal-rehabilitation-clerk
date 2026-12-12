# v6: v5 + (1) 물량 축소가 굳는 경로(회복 없음) + (2) 점주 손해배상채권의 수수료 상계
# v5 원장 로직은 그대로 두고, 상계만 '현금 유출'로 얹는다(소득 D는 그대로: 상계는 채무 변제이지 소득 감소가 아님).
# 단 소비는 상계 후 실수령을 기준으로 정한다(가계는 손에 들어온 돈으로 소비를 정한다는 가정).
import math
from v5 import H,wife,BEN,PRICE,ltv,apc,nmem,edu,Y,TIERS
EDU=True
def run(add=0.0,shocks=None,keep=0.9,LV=1.16,v2026=14300,cut=True,buy=True,
        setoff=0,so_start=(2023,7),so_rate=0.5,so_cons=True):
    """setoff: 점주 손해배상 인정액(만원). so_start: 상계 시작 월. so_rate: 매월 순수입 중 상계 비율 상한.
       so_cons: True면 소비를 상계 후 실수령 기준으로 산정."""
    shocks=shocks or {}
    hi15=None; default=None; so_left=setoff; so_end=None; so_paid=0
    cash=275.0; jeonse=6000; jloan=1000; mort=0; pay=0; house=0; bought=None; log={}
    for y in Y:
        for m in range(1,13):
            h0=H[y]
            if y==2017: h0=H[2017] if m<=9 else 140
            h=h0-shocks.get((y,m),0)
            so=0
            if so_left>0 and (y,m)>=so_start:
                so=min(so_left,h*so_rate); so_left-=so; so_paid+=so
                if so_left<=1e-9 and so_end is None: so_end=(y,m)
            D0=h0+wife(y,m)+BEN[y]/12; D=h+wife(y,m)+BEN[y]/12
            Dc=D-so if so_cons else D
            C=(apc(y,Dc,nmem(y),LV)+add)/100*Dc
            if (y,m) in shocks or so>0: C=max(C,(apc(y,D0,nmem(y),LV)+add)/100*D0*keep)
            if cut and cash<0: C*=0.95
            if EDU: C+=max(0,edu(y)-0.04*C)
            out=C+jloan*0.035/12+so
            if mort>0: mort=mort*(1+0.03/12)-pay; out+=pay
            if y==2018 and m==1: out+=400
            if 2018<=y<=2021: out+=38.3-7.3
            if y>=2024: out+=47.9-7.3
            if y==2017 and m==12: cash+=round(300/0.9*2.5)
            cash+=D-out
            if cash<0:
                debt=-cash; t1,t2,t3=TIERS
                i=min(debt,t1)*0.07+min(max(debt-t1,0),t2)*0.17+max(debt-t1-t2,0)*0.195
                cash-=i/12
                if debt>t1 and hi15 is None: hi15=(y,m)
                if debt>t1+t2+t3 and default is None: default=(y,m)
            if buy and not bought and m==12 and y<=2021:
                P=PRICE[y]; L=ltv(y,m); need=P*(1-L)+P*0.017+3*C
                r=0.03/12; p=P*L*r/(1-(1+r)**-360)
                if cash+jeonse-jloan>=need and p*12<=0.5*h*12/0.9:
                    cash+=jeonse-jloan-P*(1-L)-P*0.017; jeonse=0; jloan=0; mort=P*L; pay=p; house=P; bought=y
        log[y]=dict(cash=round(cash),mort=round(mort),D=round(D),C=round(C),h=round(h),so_left=round(so_left))
    nw=log[2026]['cash']+(v2026 if house else 0)-log[2026]['mort']
    return dict(hi15=hi15,default=default,log=log,bought=bought,nw2026=round(nw),unsec=max(0,-log[2026]['cash']),
                so_end=so_end,so_paid=round(so_paid),so_left=round(so_left))
STRIKE={(2021,12):H[2021]*4/31,(2022,1):H[2022],(2022,2):H[2022],(2022,3):H[2022]*2/31}
def squeeze(c,start=(2022,3),end=(2026,12),first=None,first_months=0):
    """c: 굳은 축소율(회복 없음). first: 첫 first_months개월의 축소율(굳기 전, 없으면 c)."""
    d=dict(STRIKE); y,m=start; k=0
    while (y,m)<=end:
        r=first if (first is not None and k<first_months) else c
        d[(y,m)]=d.get((y,m),0)+H[y]*r; k+=1; m+=1
        if m==13: y+=1; m=1
    return d
