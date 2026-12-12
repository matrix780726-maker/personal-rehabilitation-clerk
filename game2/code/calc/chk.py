import sys; sys.path.insert(0,'/tmp/w')
import v5, v6
# 회귀 검증: 상계 0이면 v5와 같은 결과여야 함
for c in (0.3,0.5):
    for add in (0,5):
        a=v5.run(add=add,shocks=v6.squeeze(c),sell_rule=10**9); b=v6.run(add=add,shocks=v6.squeeze(c))
        print(c,add,a['hi15'],a['default'],a['unsec'],a['nw2026'],'|',b['hi15'],b['default'],b['unsec'],b['nw2026'])
