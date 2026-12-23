"""cmp200.py file567 : the 200 and the 567 on the same points (8, 12, 16 cells at 45 and 135 degrees), and what goes with growth in the 200."""
import json,sys,numpy as np
from math import comb
L=lambda f:{x['n']:x for x in map(json.loads,open(f))}; A,B=L('r200_corner.jsonl'),L(sys.argv[1]); ok=lambda e:e[0] in(8,12,16) and e[1] in(45,135)
for t in('1188','1235','412'):
    for nm,R in(('200',A),('567',B)):
        g=np.array([max(e[2] for e in x['r'][t] if ok(e)) for x in R.values()]); print(t,nm,'n',len(g),'growing',(g>1e-4).sum(),'%.1f%%'%(100*(g>1e-4).mean()),'>1e-3',(g>1e-3).sum(),'median/95/max',np.round(np.percentile(g,[50,95,100]),5))
n=len(A)
for t in('1188','1235'):
    k=sum(max(e[2] for e in x['r'][t] if e[0]>=8)>1e-4 for x in A.values()); p=k/n; z=1.96; c=(p+z*z/2/n)/(1+z*z/n); h=z*np.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n); print(t,'share growing 8-16 cells %d/%d, 95%% Wilson range %.3f-%.3f'%(k,n,c-h,c+h))
print('0 of %d: 95%% upper limit on the share %.4f'%(n,1-.05**(1/n)))
for l in(8.,10.,12.,16.): print('cells',l,{t:(sum(v>1e-4 for v in g),round(max(g),5)) for t in('1188','1235','412') for g in[[max(e[2] for e in x['r'][t] if e[0]==l) for x in A.values()]]})
