import json,sys,csv,numpy as np
from math import log,exp
R={}
for l in open(sys.argv[1]): x=json.loads(l); R[x['n']]=x
d=np.load('data/day6_capped_profiles.npz',allow_pickle=False); D=d['depth']; U=np.array([d['N2'][n,99-D[n]] for n in range(567)])*1e5; U5=np.array([d['N2'][n,95-D[n]:100-D[n]].mean() for n in range(567)])*1e5
B={'2-2.5':(2,2.5),'2.5-4':(2.5,4),'4-6':(4,6),'all':(0,9)}; EPS=1e-4; ns=sorted(R); print('columns',len(ns)); ps=lambda g,t:np.log1p(np.array(g)/100)/t*1e6
M={}
for t in('1188','1235','412'):
    for b,(lo,hi) in B.items():
        for c,name in((2,'wave'),(4,'real'),(5,'slow')):
            bst=[max((e for e in R[n]['r'][t] if lo<=e[0]<=hi),key=lambda e:e[c]) for n in ns]; g=np.array([e[c] for e in bst]); M[t,b,name]=(g,bst); k=int(g.argmax()); e=bst[k]; n=ns[k]
            print('%4s %-5s %-4s growing %3d (>0.01%%: %3d)'%(t,b,name,(g>EPS).sum(),(g>.01).sum()),'min/5/25/50/75/95/max',*['%.4f'%v for v in np.percentile(g,[0,5,25,50,75,95,100])],'| fastest l%.2f d%d'%(e[0],e[1]),'P%.1fh'%e[3] if name=='wave' else '','col %d depth %d under %.2f lat %.1f lon %.1f'%(n,D[n],U[n],d['lat_deg'][n],d['lon_deg'][n]))
for t in('1188','1235'):
    print('filter-only waves',t,sum((M[t,'all','wave'][0]>EPS)&~(M['412','all','wave'][0]>EPS)))
    for nm in('real','slow'):
        for b in('2-2.5','2.5-4','4-6'):
            a,c=M[t,b,nm][0],M['412',b,nm][0]; k=(a>EPS)|(c>EPS); A,C=ps(a[k],float(t)),ps(c[k],412.)
            print(t,b,nm,'n',k.sum(),'filter-only',((a>EPS)&~(c>EPS)).sum(),'control-only',((c>EPS)&~(a>EPS)).sum(), 'per-s ratio f/c min/med/max %.3f %.3f %.3f'%tuple(np.percentile(A/C,[0,50,100])) if k.any() else '','max f-c 1e-6/s %.4f'%(A-C).max() if k.any() else '','day ratio range %.3f %.3f'%(np.exp((A-C)*.0864).min(),np.exp((A-C)*.0864).max()) if k.any() else '')
for t in('1188','1235'):
    g,b=M[t,'all','wave']; g4,b4=M[t,'4-6','wave']; o=np.argsort(-g4)[:8]; print('closest to growth',t,[(ns[k],int(D[ns[k]]),round(U[ns[k]],2),round(U5[ns[k]],2),round(float(d['lat_deg'][ns[k]]),1),round(float(d['lon_deg'][ns[k]]),1),round(g4[k],4),b4[k][0],b4[k][1],round(b4[k][3],1)) for k in o])
g=M['1235','4-6','wave'][0]; print('by depth, 4-6 wave 1235',[(int(q),int((D[ns]==q).sum()),round(float(g[D[ns]==q].max()),4),round(float(g[D[ns]==q].mean()),4)) for q in np.unique(D)])
print('hist 1235 4-6 wave',np.histogram(g,bins=[-.12,-.1,-.08,-.06,-.05,-.04,-.03,-.02,-.01,0,1])); rr=M['1235','all','real'][0]; print('hist 1235 real all bands',np.histogram(rr,bins=[0,1,1.5,2,2.5,3,4,5,6,8,10,20])); r2=M['1188','all','real'][0]; print('hist 1188 real',np.histogram(r2,bins=[0,1,1.5,2,2.5,3,4,5,6,8,10,20]))
if len(sys.argv)>2:
    with open(sys.argv[2],'w') as f:
        w=csv.writer(f); w.writerow(['column','j','i','lat_deg','lon_deg','depth_levels','N2_under_cap_1e-5','N2_mean5_under_1e-5']+['%s_%s_%s_%s'%(nm,b,t,v) for nm in('wave','real','slowpair') for t in('1188','1235','412') for b in('2-2.5','2.5-4','4-6') for v in('pct','lam')])
        for k,n in enumerate(ns): w.writerow([n,d['j'][n],d['i'][n],round(float(d['lat_deg'][n]),2),round(float(d['lon_deg'][n]),2),D[n],round(U[n],3),round(U5[n],3)]+[v for nm in('wave','real','slow') for t in('1188','1235','412') for b in('2-2.5','2.5-4','4-6') for v in('%.4f'%M[t,b,nm][0][k],M[t,b,nm][1][k][0])])
