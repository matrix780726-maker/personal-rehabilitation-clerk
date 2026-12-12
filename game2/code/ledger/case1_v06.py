import csv, math
from pathlib import Path
Y={2012:(210,160,230,0),2013:(215,60,265,140),2014:(218,0,265,205),2015:(225,0,271.5,75),2016:(239,0,302,140),2017:(239,0,325,205),2018:(300,0,348,155),2019:(250,0,353,240),2020:(425,0,345,290),2021:(425,70,357,120),2022:(330,75,377,120),2023:(365,100,398,120),2024:(340,85,417,50),2025:(330,100,434,0),2026:(310,120,454,0)}
def pmt(p,r,n):return p*r/(1-(1+r)**-n)
mp=pmt(8260,.03/12,360); vp=pmt(2000,.07/12,48)
# v0.4 reference vs strict documented inputs; same underlying macro, selected idiosyncratic shocks absent
def run(name,imputed=False,noshock=False,sale=False,deposit=4800,price=14300,fee=150,repaycar=False,budgetcut=0,shockmonths=0,monthlyrent=0,lossfraction=1,shockyear=2026,purchase=11800,spouse2015=None,transfer2015=None,life2015extra=0,mortgage_rate=.03,shockstart=1,recover_year=0,recover_month=0,recover_amount=0,early_cut=0):
    mp=pmt(purchase*.7,mortgage_rate/12,360)
    rows=[]; liquid=275; rent=6000; rloan=1000; mortgage=0; house=0; vehicledebt=0
    for y,(h,w,l,s) in Y.items():
      for m in range(1,13):
        hh=h; ww=w; ll=l; support=s/12; bonus=0; setup=0; bought=0; sold=0; rent_delta=0; loan_delta=0; repay_u=0; repay_v=0; repay_m=0; sale_fee=0; loan_int=rloan*.04/12
        if y==2015:
          if spouse2015 is not None: ww=spouse2015/12
          elif imputed: ww=935/12
          if transfer2015 is not None: support=transfer2015/12
          ll+=life2015extra
        if y==2017:
          if m>=10 and not noshock: hh=140
          if m==12: bonus=600
        if y==2019 and noshock: hh=300
        if 2019<=y<=2025 and liquid<0: ll-=early_cut
        if y==2026:
          ll-=budgetcut
          if sale: ll+=monthlyrent
        if y==shockyear and shockstart<=m<shockstart+shockmonths: hh*=1-lossfraction
        if y==recover_year and m==recover_month: bonus+=recover_amount
        # mortgage/vehicle installments preceding December 2016 purchase and January 2018 vehicle acquisition
        mortgage_pay=mp if mortgage>0 else 0
        mortgage_int=mortgage*mortgage_rate/12
        mortgage-=mortgage_pay-mortgage_int
        if y==2018 and m==1:setup=400
        vehicle_pay=38.3 if 2018<=y<=2021 else (vp if y>=2024 and vehicledebt>0 else 0)
        # 2018 car debt original terms unknown; cash installment only. 2024 car old sale funds full down payment.
        if y==2024 and m==1: vehicledebt=2000; vehicle_pay=vp
        vehicle_int=vehicledebt*.07/12 if y>=2024 else 0
        if y>=2024: vehicledebt=max(0,vehicledebt-(vehicle_pay-vehicle_int))
        unsecured_int=max(0,-liquid)*.08/12
        cf=hh+ww+support+bonus-ll-loan_int-mortgage_pay-vehicle_pay-setup-unsecured_int
        start=liquid; liquid+=cf
        if y==2012 and m==12:liquid-=rloan;loan_delta=-rloan;rloan=0
        if y==2016 and m==12:
          liquid+=rent-purchase*.3-200;rent_delta=-rent;rent=0;house=purchase;mortgage=purchase*.7;bought=purchase
        if y==2025 and m==12 and sale:
          sold=price;repay_m=mortgage; mortgage=0;house=0
          # net liquid balance converts to cash when negative debt is paid by sale; don't subtract twice.
          repay_u=max(0,-liquid);sale_fee=fee
          liquid+=price-repay_m-deposit-fee;rent=deposit;rent_delta=deposit
          if repaycar:repay_v=vehicledebt;liquid-=vehicledebt;vehicledebt=0
        rows.append(dict(scenario=name,month=f'{y}-{m:02}',opening_net_liquid=start,husband=hh,spouse=ww,public_transfer=support,severance=bonus,living=ll,lease_interest=loan_int,mortgage_payment=mortgage_pay,mortgage_interest=mortgage_int,vehicle_installment=vehicle_pay,vehicle_interest_2024_plus=vehicle_int,vehicle_downpayment=setup,unsecured_interest=unsecured_int,operating_cashflow=cf,lease_loan_change=loan_delta,house_purchase=bought,house_sale=sold,lease_deposit_change=rent_delta,house_sale_cost= sale_fee,sale_mortgage_repaid=repay_m,sale_unsecured_repaid=repay_u,sale_vehicle_repaid=repay_v,closing_net_liquid=liquid,closing_cash=max(0,liquid),implied_unsecured_credit=max(0,-liquid),lease_deposit=rent,lease_loan=rloan,mortgage_balance=mortgage,vehicle_balance_2024_plus=vehicledebt))
    return rows
if __name__=='__main__':
 import pandas as pd,itertools
 z=pd.read_csv('2016_2025_매칭_동층.csv')
 z=z[z.p16.between(10620,12980)].sort_values(['p16','p25']).reset_index(drop=True)
 rows=[]; summary=[]
 # 3 separate 2015 work assumptions (net after estimated deductions, additional expense sensitivity)
 # zero income (documented), 935 net imputed historical, 6 months x 6h/day minimum wage net ~480 before incremental expense
 for idx,r in z.iterrows():
  for spouse,noshock,lease,repaycar,budgetcut,shock in itertools.product(['0','935','480'],[False,True],[(1000,40),(500,30)],[False,True],[0,50],[0,2]):
   name=f'{idx+1}_S{spouse}_N{int(noshock)}_D{lease[0]}_R{lease[1]}_V{int(repaycar)}_C{budgetcut}_Q{shock}'
   rr=run(name=name,purchase=r.p16,sale=True,price=r.p25,spouse2015=int(spouse),noshock=noshock,deposit=lease[0],monthlyrent=lease[1],repaycar=repaycar,budgetcut=budgetcut,shockmonths=shock)
   rows+=rr
   y25=rr[167];y26=rr[-1]; 
   summary.append(dict(scenario=name,pair=idx+1,building=r['건물명'],purchase=r.p16,sale_price=r.p25,spouse2015=int(spouse),selected_shocks_removed=noshock,deposit=lease[0],monthly_rent=lease[1],repay_car=repaycar,expense_cut_2026=budgetcut,loss_months_2026=shock,net_liquid_2025=y25['closing_net_liquid'],net_liquid_2026=y26['closing_net_liquid'],first_2026_gap=next((a['month'] for a in rr[-12:] if a['closing_net_liquid']<0),''),mortgage_repay_2025=y25['sale_mortgage_repaid'],unsecured_repay_2025=y25['sale_unsecured_repaid'],car_debt_2026=y26['vehicle_balance_2024_plus'],feasible_sale_funding=y25['closing_net_liquid']>=0))
 # baseline full monthly rows
 df=pd.DataFrame(summary);df.to_csv('사건1_실거래연결_민감도_v0.6.csv',encoding='utf-8-sig',index=False,float_format='%.4f')
 pd.DataFrame(rows).to_csv('사건1_실거래연결_월별원장_v0.6.csv',encoding='utf-8-sig',index=False,float_format='%.4f')
 print('scenarios',len(df),'rows',len(rows))
 f=df[(df.selected_shocks_removed==False)&(df.deposit==500)&(df.repay_car==True)&(df.expense_cut_2026==0)&(df.loss_months_2026==0)]
 print(f[['pair','purchase','sale_price','spouse2015','net_liquid_2025','net_liquid_2026','first_2026_gap']].to_string(index=False))
 print('shock/no shock comparison at conservative spouse 0; cheapest rent; repaycar yes; cut0')
 f=df[(df.spouse2015==0)&(df.deposit==500)&(df.repay_car==True)&(df.expense_cut_2026==0)]
 print(f[['pair','purchase','sale_price','selected_shocks_removed','loss_months_2026','net_liquid_2025','net_liquid_2026','first_2026_gap']].to_string(index=False))
 print('cash preserved if retain car')
 f=df[(df.spouse2015==0)&(df.deposit==500)&(df.expense_cut_2026==0)&(df.loss_months_2026==0)&(~df.selected_shocks_removed)]
 print(f[['pair','repay_car','net_liquid_2025','net_liquid_2026','car_debt_2026']].to_string(index=False))
