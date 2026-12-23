"""anarest.py [a.jsonl b.jsonl] : counts per band and step, closest rates, filter/control ratios, per-column table (percolumn_rest.csv)"""
import json,os,sys,csv,numpy as np
a=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','')+'day6_capped_thr05_profiles.npz',allow_pickle=False); D=a['depth']; N2=a['N2']; T=('1188','1235','412'); B=(('2-2.5',2,2.5),('2.5-4',2.5,4),('4-6',4,6),('2-6',2,6)); R={}
for f in sys.argv[1:]:
    for x in map(json.loads,open(f)):
        for t in T: R.setdefault(x['n'],{q:[] for q in T})[t]+=x['r'][t]
np_=max(len(r['412']) for r in R.values()); ns=sorted(n for n in R if len(R[n]['412'])==np_); E={t:np.array([[e for e in sorted(R[n][t],key=lambda e:(e[0],e[1]))] for n in ns]) for t in T}   # col, point, (l,q,wave,P,real,slow)
print('columns',len(ns),'points',np_,'finite',all(np.isfinite(v).all() for v in E.values())); L=E['412'][0,:,0]; nm={2:'wave',4:'real',5:'slow'}
where=lambda k:'row %d j,i %d,%d D%d N2 under %.3f lat %.2f lon %.2f'%(ns[k],a['j'][ns[k]],a['i'][ns[k]],D[ns[k]],N2[ns[k],99-D[ns[k]]]*1e5,a['lat_deg'][ns[k]],a['lon_deg'][ns[k]])
M={}
for c in nm:
    for b,lo,hi in B:
        s=np.where((L>=lo)&(L<=hi))[0]
        for t in T:
            v=E[t][:,s,c]; g=v.max(1); M[c,b,t]=g; k=int(g.argmax()); e=E[t][k,s[v[k].argmax()]]
            print('%-4s %-5s %4s grow %d (>0: %d) | min/5/50/95/max'%(nm[c],b,t,(g>1e-4).sum(),(g>0).sum()),*['%.5f'%x for x in np.percentile(g,[0,5,50,95,100])],'| max at l%g d%d%s'%(e[0],e[1],' P%.1f h'%e[3] if c==2 else ''),where(k))
        x=[np.log1p(M[c,b,t]/100)/float(t) for t in T]; ok=x[2]>0; print('    filter-only growing',[int(((M[c,b,t]>1e-4)&(M[c,b,'412']<=1e-4)).sum()) for t in T[:2]],'per-second filter/control over',int(ok.sum()),*['%s: %.4f %.4f %.4f'%(t,*np.percentile((y/x[2])[ok],[0,50,100])) for t,y in zip(T,x[:2])] if c!=2 else '')
k=np.argsort(-M[2,'2-6','1235'])[:12]
for i in k: print('closest %.5f (1188 %.5f, 412 %.5f)'%tuple(M[2,'2-6',t][i] for t in('1235','1188','412')),where(i))
json.dump([int(ns[i]) for i in k],open('closest.json','w'))
for d in range(7,14): q=D[ns]==d; print('depth',d,'n',q.sum(),'closest 1235 %.5f'%M[2,'2-6','1235'][q].max() if q.any() else '')
with open('percolumn_rest.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['row','j','i','lat_deg','lon_deg','depth_thr05','N2_under_cap_1e-5']+['%s_%s_%s_pct_per_step'%(nm[c],b,t) for c in nm for b,_,_ in B[:3] for t in T])
    for i,n in enumerate(ns): w.writerow([n,a['j'][n],a['i'][n],'%.4f'%a['lat_deg'][n],'%.4f'%a['lon_deg'][n],D[n],'%.4f'%(N2[n,99-D[n]]*1e5)]+['%.6f'%M[c,b,t][i] for c in nm for b,_,_ in B[:3] for t in T])
