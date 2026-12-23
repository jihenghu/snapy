"""ana200.py file [csv] : counts and fastest rates for random200.py output. wave = oscillating, period < 175 h; real = non-oscillating; slow = pairs with period above 175 h. Growing: > 1e-4 % per step."""
import json,sys,csv,numpy as np
d=np.load('data/day6_all13824_profiles.npz',allow_pickle=False); X={k:d[k] for k in('N2','j','i','lat_deg','lon_deg','panel_tile')}
R={x['n']:x for x in map(json.loads,open(sys.argv[1]))}; ns=sorted(R); print(sys.argv[1],'columns',len(ns))
def dep(n,t): x=X['N2'][n][::-1]>t; return 100 if x.all() else int((~x).argmax())
def nb(n): k=dep(n,.5e-5); return X['N2'][n,99-k]*1e5, X['N2'][n,95:].mean()*1e5
def pos(n): j,i=int(X['j'][n])%48,int(X['i'][n])%48; return 'row %d j,i %d,%d tile %d cell(%d,%d) corner-dist %d,%d lat %.2f lon %.2f depth .5e-5/1e-5 %d/%d N2 under %.2f N2 top5 mean %.2f'%(n,X['j'][n],X['i'][n],X['panel_tile'][n],j,i,min(j,47-j),min(i,47-i),X['lat_deg'][n],X['lon_deg'][n],dep(n,.5e-5),dep(n,1e-5),*nb(n))
B={'2-2.5':(2,2.5),'2.5-4':(2.5,4),'4-6':(4,6),'2-6':(2,6),'8-16':(8,16)}; EPS=1e-4; M={}
for nm,c in(('wave',2),('real',4),('slow',5)):
    for b,(lo,hi) in B.items():
        for t in('1188','1235','412'):
            bst=[max((e for e in R[n]['r'][t] if lo<=e[0]<=hi),key=lambda e:e[c],default=None) for n in ns]
            if bst[0] is None: continue
            g=np.array([e[c] for e in bst]); M[nm,b,t]=g,bst; k=int(g.argmax()); e=bst[k]
            print('%-4s %-5s %4s growing %3d (>1e-3: %d)'%(nm,b,t,(g>EPS).sum(),(g>1e-3).sum()),'min/25/50/75/95/max',*['%.5f'%v for v in np.percentile(g,[0,25,50,75,95,100])],'| l%g d%d'%(e[0],e[1]),'P%.1fh'%e[3] if nm=='wave' else '',pos(ns[k]))
for b in('2-6','8-16'):
    for t in('1188','1235'):
        if ('wave',b,t) in M: print('filter-only waves',b,t,int(((M['wave',b,t][0]>EPS)&~(M['wave',b,'412'][0]>EPS)).sum()))
        for nm in('real','slow'):
            if (nm,b,t) in M:
                x,y=M[nm,b,t][0],M[nm,b,'412'][0]; k=(x>EPS)|(y>EPS); q=(x>EPS)&(y>EPS); r=np.log1p(x[q]/100)/float(t)/(np.log1p(y[q]/100)/412)
                print(nm,b,t,'any',k.sum(),'filter-only',((x>EPS)&(y<=EPS)).sum(),'control-only',((y>EPS)&(x<=EPS)).sum(),'per-second filter/control min/med/max',np.round(np.percentile(r,[0,50,100]),4) if q.any() else '')
if ('wave','8-16','1235') in M:
    g,bs=M['wave','8-16','1235']; print('best wavelength among growers',dict(zip(*[v.tolist() for v in np.unique([e[0] for e,q in zip(bs,g) if q>EPS],return_counts=True)])))
    D=np.array([dep(n,.5e-5) for n in ns])
    for q in np.unique(D): print('depth',q,'n',(D==q).sum(),'growing',(g[D==q]>EPS).sum(),'max %.5f'%g[D==q].max())
    for k in np.argsort(-g)[:6]: print('top %.5f (1188: %.5f, 412: %.5f) l%g P%.1f'%(g[k],M['wave','8-16','1188'][0][k],M['wave','8-16','412'][0][k],bs[k][0],bs[k][3]),pos(ns[k]))
g,bs=M['wave','2-6','1235'];
for k in np.argsort(-g)[:4]: print('closest 2-6 %.5f (1188 %.5f) l%g d%d P%.1f'%(g[k],M['wave','2-6','1188'][0][k],bs[k][0],bs[k][1],bs[k][3]),pos(ns[k]))
if len(sys.argv)>2:
    w=csv.writer(open(sys.argv[2],'w')); K=[(nm,b,t) for nm in('wave','real','slow') for b in('2-2.5','2.5-4','4-6','8-16') for t in('1188','1235','412')]
    w.writerow(['release_row','j','i','panel_tile','lat_deg','lon_deg','depth_N2_gt_0.5e-5','depth_N2_gt_1e-5','N2_under_cap_1e-5','N2_top5_mean_1e-5']+['%s_%s_%s_%s'%(nm,b,t,v) for nm,b,t in K for v in('pct_per_step','cells')])
    for k,n in enumerate(ns): w.writerow([n,X['j'][n],X['i'][n],X['panel_tile'][n],'%.3f'%X['lat_deg'][n],'%.3f'%X['lon_deg'][n],dep(n,.5e-5),dep(n,1e-5),'%.3f'%nb(n)[0],'%.3f'%nb(n)[1]]+[v for q in K for v in('%.6f'%M[q][0][k],M[q][1][k][0])])
