"""ratio_rest.py : the same compounded filter/control ratio for the 4,830 remaining columns, 2-6 cells: ln(1+g/100)/dt of the largest real growth per column and step.
  python ratio_rest.py a.jsonl b.jsonl      scan output of rest5494.py (branch capped-columns-rest-5494)
  python ratio_rest.py percolumn_rest.csv   the per-column table committed on that branch (rates rounded to 1e-6 % per step)"""
import csv,json,sys,numpy as np
R={}
if sys.argv[1].endswith('.csv'):
    for r in csv.DictReader(open(sys.argv[1])):
        for t in('1188','1235','412'): R[int(r['row']),t]=[float(r['real_%s_%s_pct_per_step'%(b,t)]) for b in('2-2.5','2.5-4','4-6')]
else:
    for f in sys.argv[1:]:
        for x in map(json.loads,open(f)):
            for t in x['r']: R.setdefault((x['n'],t),[]).append(max(e[4] for e in x['r'][t]))
ns=sorted({n for n,_ in R}); g={t:np.array([max(R[n,t]) for n in ns]) for t in('1188','1235','412')}
for t in('1188','1235'):
    r=np.log1p(g[t]/100)/float(t)/(np.log1p(g['412']/100)/412); print('real, %d columns, 2-6 cells, %s s: %.3f / %.3f / %.3f (>1: %d)'%(len(ns),t,r.min(),np.median(r),r.max(),(r>1).sum()))
