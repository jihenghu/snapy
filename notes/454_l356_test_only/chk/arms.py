"""Compares the effective settings of N and T, deck by deck, from the --settings files."""
import json,sys
def flat(o,p=''):
    if isinstance(o,(dict,list)):
        for k,v in (o.items() if isinstance(o,dict) else enumerate(o)): yield from flat(v,f'{p}/{k}')
    else: yield p,o
bad=0
for t in('l3','l5','l6'):
    n,q=(json.load(open(f'{sys.argv[1]}/{t}.{b}.json')) for b in 'NT'); d=set(); tot=0; lim=set(); fil=set()
    assert n['cases'].keys()==q['cases'].keys()
    for c in n['cases']:
        a,b=dict(flat(n['cases'][c])),dict(flat(q['cases'][c])); assert a.keys()==b.keys(); tot+=len(a)
        d|={k for k in a if a[k]!=b[k]}; e=n['cases'][c]; lim.add(e['limiter']); fil.add((c.split('-')[0]+('-'+c.split('-')[1] if t=='l6' else ''),e['deck']['geometry']['cells']['nx2'],e['options']['hydro']['acoustic_filter']))
    d-={'/options/block/basename'}; bad+=len(d)   # the name of the temporary deck file
    print(t.upper(),len(n['cases']),'cases,',tot,'settings compared, different:',sorted(d) or 'none','| limiter',lim,'| (case, columns, filter)',sorted(fil))
sys.exit(bool(bad))
