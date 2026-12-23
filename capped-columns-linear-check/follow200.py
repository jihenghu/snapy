"""follow200.py : own-cell (own) and 15-degree-direction (near) follow-ups against the main scan on the same columns; share of growers by threshold."""
import json,numpy as np
A={x['n']:x for x in map(json.loads,open('r200_corner.jsonl'))}
for f in('own','near'):
    R=[json.loads(l) for l in open('r200_%s.jsonl'%f)]
    for t in('1188','1235','412'):
        for b,lo,hi in(('2-6',2,6),('8-16',8,16)):
            B=[max((e for e in x['r'][t] if lo<=e[0]<=hi),key=lambda e:e[2])+[x['n']] for x in R]; g=np.array([e[2] for e in B]); k=g.argmax(); c=np.array([max(e[2] for e in A[x['n']]['r'][t] if lo<=e[0]<=hi) for x in R])
            print(f,len(R),t,b,'growing',(g>1e-4).sum(),'max %.5f cells %g dir %g period %.0f h row %d'%(g[k],B[k][0],B[k][1],B[k][3],B[k][-1]),'| main scan, same columns: growing',(c>1e-4).sum(),'max %.5f'%c.max())
for th in(5e-5,1e-4,2e-4,5e-4,1e-3): print('8-16 cells, growing above',th,{t:sum(max(e[2] for e in x['r'][t] if e[0]>=8)>th for x in A.values()) for t in('1188','1235','412')})
