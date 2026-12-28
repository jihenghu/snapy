"""Checks of the scripts without snapy and without a model step: the cut sum against a fake solver, and --judge on made-up results."""
import io,json,os,sys,contextlib,tempfile
sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True
import numpy as np, torch
import ltest as t, l3, l5, l6
n=0
def ok(text,c):
    global n; n+=1; print(('ok   ' if c else 'FAIL ')+text); assert c
# ---- 1. the sum, with the real Block.step on a fake mesh that behaves like the source: zero at stage 0, then add in each stage
PLAN=[((3,4,5),0),((1,0,2),1),((0,0,0),0),((7,0,0),2),((2,2,None),0)]   # cuts per stage; answer of check_redo; None = the stage throws
class Mesh:
    def __init__(s,buf,plan): s.buf,s.plan,s.k,s.reads=buf,plan,-1,0
    def set_cycle(s,c): pass
    def forward(s,state,dt,stage):
        b=s.buf['hydro.icorr.net_flux_stats']
        if stage==0: b.zero_(); s.k+=1
        c=s.plan[s.k][0][stage]
        if c is None: raise RuntimeError('fake failure in the last stage')
        b[2]+=c; b[3]+=10*c
        if len(s.plan[s.k])>2 and stage==2: state[0]['hydro_u'][4,...,5]=float('nan')
    def check_redo(s,state): return s.plan[s.k][1]
REAL=t.Block
def block(plan):
    b=object.__new__(REAL); w=np.ones((7,1,4)); w[5],w[6]=.2,.3
    full=torch.from_numpy(np.pad(t.cons(w),((0,0),(0,0),(3,3)),mode='edge'))[:,None]
    b.buf={'hydro.icorr.net_flux_stats':torch.full((4,),99.,dtype=torch.float64),'hydro.F1':torch.zeros(7,1,1,11)}
    b.buf.update({'floor_'+k:torch.zeros(3,5) for k in('counts','sizes','amounts','cells','steps','partial')})
    b.mesh=Mesh(b.buf,plan); b.state=[{'hydro_u':full,'hydro_w':full.clone()}]; b.wind=None; b.nc,b.n,b.g=1,4,-10.; b.time,b.cycle=0.,0
    b.sl=(slice(None),0,slice(None),slice(3,7)); b.fl=(slice(None),0,slice(None),slice(3,8)); b.count=t.CutSum(); return b
b=block(PLAN)
try: b.step(1.); ok('a step without permission is refused',False)
except RuntimeError as e: ok('a step without permission is refused: '+str(e),b.mesh.k==-1)
t.MAY_STEP=True; got=[]
for _ in PLAN:
    try: got.append(b.step(1.)[3][2])
    except RuntimeError: got.append('threw')
r=b.count.report(); print('     fake attempts (cuts per stage, redo answer):',PLAN,'\n     read per attempt:',got,'\n     sum:',r)
ok('total 12+3+0+7+4 = 26, short 260, 5 attempts, 3 rejected or broken off',r==dict(cuts_total=26.,short_total=260.,attempts=5,attempts_rejected=3))
ok('the left-over 99 of the buffer is not counted; the last value alone (4) would be wrong',float(b.buf['hydro.icorr.net_flux_stats'][2])==4)
ok('time and cycle move only with accepted attempts',(b.cycle,b.time)==(2,2.))
for plan,want,end in (([((1,1,1),0)]*3,9,'all steps taken'),([((1,1,1),0),((5,0,0),1)],8,'rejected at step 2'),([((1,0,0),0),((2,None,0),0)],3,'error at step 2: RuntimeError: fake failure'),([((1,1,1),0),((2,0,0),0,1)],5,'non-finite value at step 2'),([((1,1,1),0),((2,0,0),1,1)],5,'non-finite value at step 2, also rejected by snapy')):
    t.Block=lambda cfg,w0,wind=None:block(plan); q=t.march('x',None,None,1.,3 if want==9 else 2)
    ok(f'march(): total {want}, "{end}"',q['cuts_total']==want and q['ended'].startswith(end) and ('reject' in end)==('reject' in q['ended']))
t.Block=REAL
class Flat:   # stands in for Block in l6.transient(): each call returns the state halved towards the base, or fails as told
    def __init__(s,cfg,w): s.base=t.cons(w); s.k=0; s.count=t.CutSum()
    def load(s,w): s.w=w
    def step(s,dt):
        s.k+=1; how=HOW.get(s.k); u=t.cons(s.w); s.count.add([0]*4,how not in(None,'nan'))
        if how=='throw': raise RuntimeError('fake failure')
        if how and 'nan' in how: u=u*np.nan
        return s.base,[u]*3,[],None,int(how in('redo','nan redo')),dict(counts=np.zeros((3,5)))
l6.Block=Flat; W=np.ones((7,1,40)); W[1:4]=0; W[4]=1e5; W[5],W[6]=.2,.3
for HOW,end in (({},'all steps taken'),({1:'throw'},'error at the undisturbed step: RuntimeError: fake failure'),({1:'redo'},'rejected at the undisturbed step'),({1:'nan'},'non-finite value at the undisturbed step'),({3:'throw'},'error at step 2: RuntimeError: fake failure'),({3:'redo'},'rejected at step 2'),({3:'nan'},'non-finite value at step 2'),({3:'nan redo'},'non-finite value at step 2, also rejected by snapy')):
    q=l6.transient('x',None,W,1.,0); ok(f'transient(): "{end}"',q['ended']==end)
l6.Block=REAL
for e in('error at step 3: x','non-finite value at step 3'): ok(f'L6: "{e}" counts as a rejected step',l6.pair(dict(ended=e),dict(ended='all steps taken'))=='miss' and l6.pair(dict(ended=e),dict(ended=e))=='undecided')
# ---- 2. --judge on made-up results
def row(k,**v): return [dict(dict(step=k,redo=0,peak32=.3,peak_all=1.,low_state=0.,low_solve=0.,cuts=0,short=0,unsettled=0,floors_all=0),**v)[x] for x in t.ROW]
def run(c,steps=40,cuts=0,ended='all steps taken',marks='abcdefgh',**v): return dict(case=c,ended=ended,rows=[row(k+1,**v) for k in range(steps)],marks=list(marks),floor_log=[],cuts_total=cuts,short_total=0,attempts=steps,attempts_rejected=0)
def save(d,test,b,runs,scr=None,libs=None):
    os.makedirs(d); json.dump(dict(mark=t.MARK,test=test,build=b,commit=t.BUILDS[b],script_sha256={'l':str(scr)},libraries_sha256=libs or t.LIBS[b]),open(d+'/meta.json','w'))
    open(d+'/runs.jsonl','w').write(''.join(json.dumps(r)+'\n' for r in runs)); return d
def judge(mod,name,*dirs):
    sys.argv=['x','--judge',*dirs]; f=io.StringIO(); code=0
    with contextlib.redirect_stdout(f):
        try: t.main(name,mod.CASES,mod.run_one,mod.judge,'')
        except SystemExit as e: code=e.code
    return f.getvalue(),code
with tempfile.TemporaryDirectory() as D:
    k=[0]
    def pair(test,N,T,cn=None,ct=None):
        k[0]+=1; return save(f'{D}/{k[0]}N',test,'N',N,cn),save(f'{D}/{k[0]}T',test,'T',T,cn if ct is None else ct)
    C=list(l3.CASES); good=pair('L3',[run(c,cuts=5) for c in C],[run(c,low_solve=-1e-11) for c in C])
    o,_=judge(l3,'L3',*good); ok('L3 met, limit-off runs go below','limit on: MET' in o and '4 of 4 runs go below' in o)
    o,_=judge(l3,'L3',*pair('L3',[run(c,low_state=-2e-14 if c==C[2] else 0.) for c in C],[run(c) for c in C])); ok('L3 missed by the saved state in one run; never acted; test blind','limit on: MISSED' in o and 'NEVER ACTED' in o and 'DOES NOT SHOW' in o)
    o,_=judge(l3,'L3',*pair('L3',[run(c,ended='rejected at step 7',steps=7) if c==C[0] else run(c) for c in C],[run(c) for c in C])); ok('L3 missed by a rejected step','limit on: MISSED' in o)
    o,_=judge(l3,'L3',*pair('L3',[run(c) for c in C[1:]],[run(c) for c in C])); ok('L3 incomplete: no result','INCOMPLETE' in o and 'MET' not in o)
    o,c=judge(l3,'L3',*pair('L3',[run(c) for c in C],[run(c,cuts=1) for c in C])); ok('a limit-off run with cuts is refused',c==3)
    C=list(l5.CASES); T=[run(c,3) for c in C]
    o,_=judge(l5,'L5',*pair('L5',T,T)); ok('L5 passed, 189 planned pairs all counted','L5: passed; planned pairs 189: pass 189, miss 0, undecided 0, not covered 0' in o)
    def one(**v): N=[run(c,3) for c in C]; [N[0].update({k:x}) for k,x in v.items()]; return N
    z=list('abcdefgh'); z[5]='z'
    o,_=judge(l5,'L5',*pair('L5',one(cuts_total=2,marks=z),T)); ok('L5: a pair with a cut is not covered and stays in the total','not covered; net-flux cuts 2; first difference in step 2, stage 1' in o and 'planned pairs 189: pass 188, miss 0, undecided 0, not covered 1' in o and 'T1: passed' in o)
    o,_=judge(l5,'L5',*pair('L5',one(cuts_total=2,ended='rejected at step 2'),T)); ok('L5: a pair with a cut and a rejection is not covered','not covered 1' in o and 'miss 0' in o)
    z=list('abcdefgh'); z[4]='z'
    o,_=judge(l5,'L5',*pair('L5',one(marks=z),T)); ok('L5: one digest differs without a cut: miss','L5: missed' in o and 'step 1, its end' in o)
    o,_=judge(l5,'L5',*pair('L5',one(ended='rejected at step 2'),T)); ok('L5: only one arm rejects, no cut: miss','L5: missed' in o and 'miss 1' in o)
    o,_=judge(l5,'L5',*pair('L5',one(ended='rejected at step 2'),one(ended='rejected at step 2'))); ok('L5: both reject alike, no cut: undecided','T1: undecided' in o and 'L5: undecided' in o)
    for e in('error at step 2: x','non-finite value at step 2'):
        o,_=judge(l5,'L5',*pair('L5',one(ended=e),one(ended=e))); ok(f'L5: "{e}" in both, no cut: undecided','T1: undecided' in o)
        o,_=judge(l5,'L5',*pair('L5',one(ended=e),T)); ok(f'L5: "{e}" in one arm, no cut: miss','miss 1' in o)
        o,_=judge(l3,'L3',*pair('L3',[run(c,ended=e) if c==list(l3.CASES)[0] else run(c) for c in l3.CASES],[run(c) for c in l3.CASES])); ok(f'L3: "{e}" with the limit on: missed','limit on: MISSED' in o)
    N=[run(c,3,cuts=1 if c.startswith('T3') else 0) for c in C]
    o,_=judge(l5,'L5',*pair('L5',N,T)); ok('L5: a test without a covered pair is not covered, not passed','T3: not covered; planned pairs 3' in o and 'L5: not covered' in o)
    o,c=judge(l5,'L5',*pair('L5',T,T,1,2)); ok('results made with different scripts are refused',c==3)
    def tr(c,v): return dict(case=c,ended='all steps taken',transient=v,factors=[1.0]*50,floor_log=[],cuts_total=0)
    six=lambda p,v:[run(c,20,peak32=p) if q['kind']=='one' else tr(c,v) for c,q in l6.CASES.items()]
    K=list(l6.CASES); base=six(.3,1.); at=lambda c,**v:[dict(r,**v) if r['case']==c else r for r in base]
    def L6(N,T): return judge(l6,'L6',*pair('L6',N,T),*good)[0]
    o=L6(six(.302,1.009),base); ok('L6 passed at +0.67 % and +0.9 %; 4 groups; 9 distinct','contact error: passed; pass 20' in o and 'transient: passed; pass 4' in o and o.count('(9 distinct)')==2 and o.count('the same start as')==6)
    o=L6(six(.31,1.02),base); ok('L6 both missed at +3.3 % and +2 %','contact error: missed; pass 8, miss 12' in o and 'transient: missed; pass 0, miss 4' in o)
    N=at('L6-transient1-dt110-start3',transient=.9); T1=at('L6-transient1-dt110-start3',transient=.8)
    o=L6(N,T1); ok('L6: a single start at 1.125 below the largest: named, not a miss','above 1.01: L6-transient1-dt110-start3;' in o and 'transient: passed' in o)
    o=L6(at('L6-transient8-dt250-start1',transient=1.5),base); ok('L6: only the group with a larger maximum misses','transient: missed; pass 3, miss 1' in o)
    R=dict(ended='rejected at step 3')
    for c,kind,m in ((K[0],'contact error',2),('L6-transient8-dt110-start0','transient',1)):
        ok(f'L6 {kind}: only limit-on rejected: miss',f'{kind}: missed' in L6(at(c,**R),base) and f'miss {m}' in L6(at(c,**R),base))
        ok(f'L6 {kind}: only limit-off rejected: undecided',f'{kind}: undecided' in L6(base,at(c,**R)))
        ok(f'L6 {kind}: both rejected: undecided',f'{kind}: undecided' in L6(at(c,**R),at(c,**R)))
    for bad in (None,'true',1):
        try: t.config(48,bad); ok('unreachable',False)
        except ValueError: pass
    ok('a deck without a stated limiter is refused',all(t.config(48,x)['dynamics']['equation-of-state']['limiter'] is x for x in(True,False)))
print(n,'checks passed; no model step')
