import json,numpy as np
d=np.load('data/day6_capped_profiles.npz',allow_pickle=False); D=d['depth']; U=np.array([d['N2'][n,99-D[n]] for n in range(567)])*1e5
R={x['n']:x for x in map(json.loads,open('long.jsonl'))}; print(len(R)); ns=sorted(R)
for l in(8.,12.,16.,None):
    for t in('1188','1235','412'):
        b=[max((e for e in R[n]['r'][t] if l in(None,e[0])),key=lambda e:e[2]) for n in ns]; g=np.array([e[2] for e in b]); k=g.argmax(); n=ns[k]
        print(l,t,'>0',(g>0).sum(),'>1e-5',(g>1e-5).sum(),'>1e-4',(g>1e-4).sum(),'>1e-3',(g>1e-3).sum(),'>1e-2',(g>1e-2).sum(),'pct 0/5/50/95/100',np.round(np.percentile(g,[0,5,50,95,100]),5),'fastest',b[k][:4],'col',n,'depth',D[n],'under %.2f'%U[n],'lat %.1f lon %.1f'%(d['lat_deg'][n],d['lon_deg'][n]))
for f in('near','own'):
    R=[json.loads(x) for x in open(f+'.jsonl')]
    for t in('1188','1235','412'):
        m=max(((e[2],x['n'],e[0],e[1],e[3]) for x in R for e in x['r'][t])); print(f,len(R),t,'max wave',m)
        for lo,hi in((2,2.5),(2.5,4),(4,6)): print('   band',lo,hi,'max wave %.4f'%max(e[2] for x in R for e in x['r'][t] if lo<=e[0]<=hi),'cols growing',sum(max(e[2] for e in x['r'][t] if lo<=e[0]<=hi)>1e-4 for x in R),'max real %.3f'%max(e[4] for x in R for e in x['r'][t] if lo<=e[0]<=hi))
