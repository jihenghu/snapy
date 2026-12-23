"""ratio3.py : filter/control ratio of the non-oscillating growth in the 567, the 97 and the 200 random columns.
  python ratio3.py 567=corner.jsonl,long.jsonl,ref10.jsonl 97=corner97.jsonl 200=r200_corner.jsonl   from the per-wave scan output (not committed); also writes ratio_inputs.csv
  python ratio3.py ratio_inputs.csv                                                                  from the committed per-column maxima; gives the 'max' rows only
g is the growth in % per step, dt the step. log = ln(1+g/100)/dt, the growth rate per second (the value to quote); lin = g/dt ignores compounding and favours the longer step (kept to show where 1.01 came from).
max = each column's largest rate over the band's wavelengths and directions, at each step; pt = same wavelength and direction, at the control's fastest point. Printed: min / median / max over columns, and how many exceed 1."""
import csv,json,sys,numpy as np
T=('1188','1235'); C={'real':4,'slow pairs':5}; B={'2-6':(2,6),'8-16':(8,16),'2-2.5':(2,2.5),'2.5-4':(2.5,4),'4-6':(4,6)}
F={'log':lambda g,t:np.log1p(np.asarray(g)/100)/float(t),'lin':lambda g,t:np.asarray(g)/float(t)}
def show(*k,f,G):
    o=[]
    for t in T: v=f(G[t],t)/f(G[t+'c'],'412'); o.append('%s: %.3f / %.3f / %.3f (>1: %d)'%(t,v.min(),np.median(v),v.max(),(v>1).sum()))
    print(*k,'|',*o)
def main(M,P):
    for c in C:
        for s in dict.fromkeys(k[0] for k in M):
            for b in B:
                for d in F:
                    m=M[s,c,b]; show(c,s,'columns',len(m['412']),'cells',b,d,'max',f=F[d],G={**{t:m[t] for t in T},**{t+'c':m['412'] for t in T}})
                    if P and c=='real': show(c,s,'columns',len(m['412']),'cells',b,d,'pt',f=F[d],G=P[s,b])
        print()
if __name__=='__main__':
    M,P={},{}
    if sys.argv[1].endswith('.csv'):
        for r in csv.DictReader(open(sys.argv[1])):
            for t in(*T,'412'): M.setdefault((r['set'],r['class'],r['cells']),{}).setdefault(t,[]).append(float(r['pct_per_%s_s_step'%t]))
    else:
        rows=[]
        for a in sys.argv[1:]:
            s,fs=a.split('='); R={}
            for f in fs.split(','):
                for x in map(json.loads,open(f)):
                    for t,e in x['r'].items(): R.setdefault(x['n'],{}).setdefault(t,[]).extend(e)
            for c,i in C.items():
                for b,(lo,hi) in B.items():
                    q={n:{t:{(e[0],e[1]):e[i] for e in r[t] if lo<=e[0]<=hi} for t in(*T,'412')} for n,r in sorted(R.items())}
                    M[s,c,b]={t:[max(v[t].values()) for v in q.values()] for t in(*T,'412')}; rows+=[[s,n,c,b]+['%.10g'%max(v[t].values()) for t in(*T,'412')] for n,v in q.items()]
                    if c=='real': k={n:max(v['412'],key=v['412'].get) for n,v in q.items()}; P[s,b]={**{t:[v[t][k[n]] for n,v in q.items()] for t in T},**{t+'c':[v['412'][k[n]] for n,v in q.items()] for t in T}}
        with open('ratio_inputs.csv','w',newline='') as f: w=csv.writer(f,lineterminator='\n'); w.writerow(['set','row','class','cells']+['pct_per_%s_s_step'%t for t in(*T,'412')]); w.writerows(rows)
    main(M,P)
