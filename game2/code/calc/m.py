import math
Y=range(2012,2027)
# husband net monthly (만원)
H_old={2012:210,2013:215,2014:218,2015:225,2016:239,2017:None,2018:300,2019:250,2020:425,2021:425,2022:330,2023:365,2024:340,2025:330,2026:310}
# statistical driver path: KOTI 총수입 x 0.763(2022 순/총) x 0.92(세금·보험)
H_stat=dict(H_old); H_stat.update({2018:237,2019:237,2020:304,2021:303,2022:320,2023:335,2024:345,2025:347,2026:308})
W={2012:160,2013:60,2014:0,2015:0,2016:0,2017:0,2018:0,2019:0,2020:0,2021:70,2022:75,2023:100,2024:85,2025:100,2026:120}
BEN={2012:0,2013:140,2014:205,2015:75,2016:140,2017:205,2018:155,2019:240,2020:290,2021:120,2022:120,2023:120,2024:50,2025:0,2026:0}
LIV_old={2012:230,2013:265,2014:265,2015:271.5,2016:302,2017:325,2018:348,2019:353,2020:345,2021:357,2022:377,2023:398,2024:417,2025:434,2026:454}
# overall APC 2인이상(비농림어가): 2012-16 연간 보도, 2017-18 보간, 2019-24 분기평균, 2025-26 2024값 유지
APC_all={2012:74.1,2013:73.4,2014:72.9,2015:71.9,2016:71.1,2017:71.5,2018:71.9,2019:72.2,2020:68.4,2021:69.2,2022:68.0,2023:70.4,2024:70.8,2025:70.8,2026:70.8}
Q2OFF=80.3-71.1; Q3OFF=75.0-71.1
def run(H=H_stat,mode='apc',add=0.0,sell2025=True,sale=14300,shocks=None,deposit=4800,buy=True,price16=11800,verbose=False):
    shocks=shocks or {}
    cash=275.0  # after wedding, 전세 6,000, 전세대출 1,000
    jeonse=6000; jloan=1000; mort=0; house=0; car_loan=0; car_pay=0
    rec={}
    for y in Y:
        for m in range(1,13):
            if y==2017:
                h=239 if m<=9 else 140
            else: h=H[y]
            h-=shocks.get((y,m),0)
            w=W[y]; ben=BEN[y]/12
            D=h+w+ben
            if mode=='apc':
                off=Q3OFF if (y==2012) else Q2OFF
                C=(APC_all[y]+off+add)/100*D
            else:
                C=LIV_old[y]
            out=C
            # 전세대출 이자 3.5%
            out+=jloan*0.035/12
            if mort>0:
                r=0.03/12; pay=8260*r/(1-(1+r)**-360)
                mort=mort*(1+r)-pay; out+=pay
            # vehicle: 2018 계약금400, 38.3x48 from 2018-01; 2024 47.9x48 from 2024-01; KOTI 순수입에 평균할부 7.3 이미 공제 -> 차액만
            if y==2018 and m==1: out+=400
            if (2018<=y<=2021): out+=38.3-(7.3 if mode=='apc' else 0)
            if y>=2024: out+=47.9-(7.3 if mode=='apc' else 0)
            if y==2017 and m==12: cash+=600  # 퇴직금
            cash+=D-out
            if cash<0: cash*=1+0.08/12  # 무담보 차입 8%
            # 2016-12 매수
            if buy and y==2016 and m==12:
                cash+=jeonse-jloan; jeonse=0; jloan=0
                cash-=price16*0.3+200; mort=price16*0.7; house=price16
            if sell2025 and buy and y==2025 and m==12:
                cash+=sale-60-mort; mort=0; house=0
                cash-=deposit+100; jeonse=deposit
        rec[y]=dict(cash=round(cash),mort=round(mort),jeonse=jeonse,house=house,D=round(D,1),C=round(C,1))
    return rec
def show(r,label):
    print(label)
    for y in Y: print(y, r[y])
if __name__=='__main__':
    show(run(mode='old',H=H_old,sell2025=False),'v0.4 재현(구 생활비, 구 소득, 보유)')
