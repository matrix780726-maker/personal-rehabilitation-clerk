# Independent reproduction of Claude's v0.5b basic scenario and sensitivity checks.
# Run locally from this directory: python3 audit.py
import inspect
import case4 as c
import v5 as v
def fmt(r):
    return (r['bought'],r['hi15'],r['default'],r['unsec'],r['nw2026'])
print('Columns: purchase year, high-interest entry, assumed credit cap breach, cumulative deficit, model net worth (10k KRW)')
s,_=c.path()
print('Basic:',fmt(v.run(shocks=s,sell_rule=10**9)))
print('No 2021-22 strike/squeeze (2017 gap retained):',fmt(v.run(sell_rule=10**9)))
for cut in (0,.2,.3,.4,.5):
    sx,_=c.path(va=1-cut)
    for k in (.9,.8,.7,.6):
        print('cut',cut,'consumption floor',k,fmt(v.run(shocks=sx,keep=k,sell_rule=10**9)))
# Copy the function in memory, minimally change purchase year and sale trigger.
# All remaining assumptions, including assumed same sale price 14300, remain unchanged.
src=inspect.getsource(v.run).replace('def run(', 'def audit_run(').replace('buy=True):','buy=True, buy_year=None, sale_year=None):').replace('and y<=2021:', 'and y<=2021 and (buy_year is None or y==buy_year):').replace('and cash< -sell_rule:', 'and (y==sale_year or cash< -sell_rule):')
exec(src,v.__dict__)
for by in (None,2016):
    for sy in (None,2023,2024,2025):
        for keep in (.9,.8):
            print('purchase',by,'sale',sy,'keep',keep,fmt(v.audit_run(shocks=s,keep=keep,buy_year=by,sale_year=sy,sell_rule=10**9)))
original=v.wife
try:
    v.wife=lambda y,m: round(v.MINW[y]*209/10000*.91) if (y,m)>=(2023,3) else original(y,m)
    print('2023 sale plus wife full-time March 2023:',fmt(v.audit_run(shocks=s,keep=.9,sale_year=2023,sell_rule=10**9)))
finally:
    v.wife=original
