import numpy as np
for l in('rest','move','drift'):
    d={}
    for x in open(f'out/times_{l}.txt'): r,k,t=x.split(); d.setdefault(k,[]).append(float(t)) if 0 else d.setdefault(k,{}).__setitem__(int(r),float(t))
    v={k:np.array([d[k][i] for i in range(len(d[k]))]) for k in d}; v['A_on+closure']=v['A_on']+v['closure']; q=lambda x:'%.2f [%.2f, %.2f]'%tuple(np.percentile(x,[50,25,75]))
    print(l,len(v['A']),{k:q(x) for k,x in v.items()}); print('   ratios of paired rounds: (A_on+closure)/A',q(v['A_on+closure']/v['A']),' (A_on+closure)/today',q(v['A_on+closure']/v['today']),' A/today',q(v['A']/v['today']))
