import pandas as p
from case1_v06 import run
pairs=[(10800,10000),(11900,11000),(12500,12800),(12500,16200),(12800,18000)]
out=[]
for i,(buy,sale) in enumerate(pairs,1):
 for early in [False,True]:
  for loss in [0,2]:
   for recovery in ([0,330,660] if loss else [0]):
    for sp in [420,480]:
     s=run(name=f'{i}_{early}_{loss}_{recovery}_{sp}',purchase=buy,sale=True,price=sale,spouse2015=sp,noshock=early,deposit=500,monthlyrent=30,repaycar=False,budgetcut=50,shockmonths=loss,shockyear=2025,shockstart=8,recover_year=2026,recover_month=3,recover_amount=recovery)
     r25=s[167];r26=s[-1]
     out.append(dict(pair=i,buy=buy,sale=sale,spouse2015_netcontribution=sp,early_shocks_removed=early,months_cash_loss_2025=loss,recovery_march_2026=recovery,net_liquid_2025=r25['closing_net_liquid'],net_liquid_2026=r26['closing_net_liquid'],first_2026_gap=next((r['month'] for r in s[-12:] if r['closing_net_liquid']<0),''),feasible_at_sale=r25['closing_net_liquid']>=0))
p.DataFrame(out).to_csv('사건1_2025체불시점_민감도_v0.6.csv',index=False,encoding='utf-8-sig')
rs=[]
for i,(buy,sale) in enumerate(pairs,1):
 for cut in [0,10,20,50]:
  for sp in [0,420,480,935]:
   for shock in [0,2]:
    for n in [False,True]:
     r=run(name='adaptive',purchase=buy,price=sale,sale=True,deposit=500,monthlyrent=30,repaycar=False,budgetcut=50,early_cut=cut,spouse2015=sp,noshock=n,shockyear=2025,shockstart=8,shockmonths=shock)
     rs.append({'pair':i,'spouse2015':sp,'cut_when_in_debt_2019_25':cut,'early_shocks_removed':n,'cash_loss_months_2025':shock,'net_liquid_2025':r[167]['closing_net_liquid'],'net_liquid_2026':r[-1]['closing_net_liquid'],'first_2026_gap':next((x['month'] for x in r[-12:] if x['closing_net_liquid']<0),'')})
p.DataFrame(rs).to_csv('사건1_조기지출조정_민감도_v0.6.csv',index=False,encoding='utf-8-sig')
