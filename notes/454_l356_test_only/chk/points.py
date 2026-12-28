"""The agreed script points on made-up results and a fake solver: exit codes, duplicates, non-finite values, short windows, floors.
No snapy, no model step. usage: python points.py DIR   (DIR holds ltest.py, l3.py, l5.py, l6.py; an older DIR shows the outcome before)"""
import contextlib,io,json,os,sys,tempfile
sys.dont_write_bytecode=True; D=os.path.abspath(sys.argv[1]); sys.path.insert(0,D)
import numpy as np, torch
import ltest as t, l3, l5, l6
n=bad=0
def check(text,got,want):
    global n,bad; n+=1; good=got==want; bad+=not good; print(('ok   ' if good else 'FAIL ')+f'{text}: {got}'+('' if good else f'   [wanted {want}]'))
nan=float('nan')
def run(c,**v): return dict(dict(case=c,ended='all steps taken',rows=[[1,0,.3,1.,0.,0.,0,0,0,0]],marks=list('abcde'),floor_log=[],cuts_total=0,short_total=0,attempts=1,attempts_rejected=0,transient=1.,low=0.,factors=[1.]*50),**v)
FLOOR=dict(floor_log=[dict(step=1,counts=[[1]])])
def row(**v): return dict(rows=[[dict(dict(zip(t.ROW,[1,0,.3,1.,0.,0.,0,0,0,0])),**v)[k] for k in t.ROW]])
with tempfile.TemporaryDirectory() as W:
    k=0
    def save(m,b,first=None,cases=None,**v):       # one result set; the fields v go into case `first`
        global k; k+=1; d=f'{W}/{k}'; os.makedirs(d); C=list(m.CASES) if cases is None else cases; first=first or C[0]
        json.dump(dict(mark=t.MARK,test=m.__name__.upper(),build=b,commit=t.BUILDS[b],script_sha256={},libraries_sha256=t.LIBS[b]),open(d+'/meta.json','w'))
        open(d+'/runs.jsonl','w').write(''.join(json.dumps(run(c,**(v if c==first else {})))+'\n' for c in C)); return d
    def judge(m,*dirs):
        sys.argv=['x','--judge',*dirs]; f=io.StringIO(); code=0
        with contextlib.redirect_stdout(f):
            try: t.main(m.__name__.upper(),m.CASES,m.run_one,m.judge,'')
            except SystemExit as e: code=e.code
            except Exception as e: code=type(e).__name__
        return code,f.getvalue()
    code=lambda *a:judge(*a)[0]
    G={m:(save(m,'N'),save(m,'T')) for m in(l3,l5,l6)}; g3=G[l3]; rej=dict(ended='rejected at step 1')
    A,B='L6-one-dt110-s1','L6-transient8-dt110-start0'
    check('exit, L3 L5 L6 passed',[code(l3,*g3),code(l5,*G[l5]),code(l6,*G[l6],*g3)],[0,0,0])
    check('exit, L3 L5 L6 missed',[code(l3,save(l3,'N',**row(low_state=-1e-10)),g3[1]),code(l5,save(l5,'N',marks=list('abcdz')),G[l5][1]),code(l6,save(l6,'N',A,**rej),G[l6][1],*g3)],[1,1,1])
    check('exit, L5 L6 undecided',[code(l5,save(l5,'N',**rej),save(l5,'T',**rej)),code(l6,G[l6][0],save(l6,'T',A,**rej),*g3)],[1,1])
    d=save(l5,'N'); q=[dict(json.loads(x),cuts_total=1) for x in open(d+'/runs.jsonl')]; open(d+'/runs.jsonl','w').write(''.join(json.dumps(x)+'\n' for x in q))
    check('exit, L5 not covered',code(l5,d,G[l5][1]),1)
    check('exit, L3 L5 L6 marked',[code(l3,save(l3,'N',**FLOOR),g3[1]),code(l5,save(l5,'N',**FLOOR),G[l5][1]),code(l6,save(l6,'N',A,**FLOOR),G[l6][1],*g3)],[1,1,1])
    check('exit, one case missing in L3 L5 L6',[code(m,save(m,'N',cases=list(m.CASES)[1:]),G[m][1],*(g3 if m is l6 else ())) for m in(l3,l5,l6)],[4,4,4])
    check('exit, one arm missing in L3 L5 L6',[code(l3,g3[0]),code(l5,G[l5][0]),code(l6,G[l6][0],*g3)],[4,4,4])
    check('exit, refused (limit-off run with cuts)',code(l3,g3[0],save(l3,'T',cuts_total=1)),3)
    miss=save(l3,'N',**row(low_state=-1e-10)); d=save(l3,'N'); open(d+'/runs.jsonl','a').write(open(miss+'/runs.jsonl').readline())
    check('one case in two result sets of one build: missed then met, met then missed, twice in one file, L5, L6',[code(l3,miss,*g3),code(l3,g3[0],miss,g3[1]),code(l3,d,g3[1]),code(l5,*G[l5],G[l5][1]),code(l6,*G[l6],*g3,G[l6][0])],[3]*5)
    says=lambda m,want,*a:want in judge(m,*a)[1]
    # saved records with NaN
    for f in('low_state','low_solve','peak32','peak_all'):
        check(f'saved NaN in {f}, limit on: L3, L5, L6 exit codes',[code(l3,save(l3,'N',**row(**{f:nan})),g3[1]),code(l5,save(l5,'N',**row(**{f:nan})),G[l5][1]),code(l6,save(l6,'N',A,**row(**{f:nan})),G[l6][1],*g3)],[1,1,1])
    check('saved NaN in both arms of L5: undecided',says(l5,'L5: undecided',save(l5,'N',**row(peak32=nan)),save(l5,'T',**row(peak32=nan))),True)
    check('saved NaN in L6 contact error: limit on missed, limit off undecided',[says(l6,'contact error: missed',save(l6,'N',A,**row(peak32=nan)),G[l6][1],*g3),says(l6,'contact error: undecided',G[l6][0],save(l6,'T',A,**row(peak32=nan)),*g3)],[True,True])
    for v in(dict(transient=nan),dict(factors=[1.]*9+[nan]+[1.]*40),dict(low=nan)):
        check(f'saved NaN in L6 {list(v)[0]}: limit on missed, limit off undecided',[says(l6,'transient: missed',save(l6,'N',B,**v),G[l6][1],*g3),says(l6,'transient: undecided',G[l6][0],save(l6,'T',B,**v),*g3)],[True,True])
    # errors and non-finite values as recorded by the scripts: never a pass
    for e in('error at step 1: TypeError: x','non-finite value at step 1','non-finite value at step 1, also rejected by snapy'):
        v=dict(ended=e); o=[says(l3,'limit on: MISSED',save(l3,'N',**v),g3[1]),says(l5,'L5: missed',save(l5,'N',**v),G[l5][1]),says(l5,'L5: undecided',save(l5,'N',**v),save(l5,'T',**v)),says(l6,'contact error: missed',save(l6,'N',A,**v),G[l6][1],*g3),says(l6,'contact error: undecided',G[l6][0],save(l6,'T',A,**v),*g3),says(l6,'transient: missed',save(l6,'N',B,**v),G[l6][1],*g3),says(l6,'transient: undecided',save(l6,'N',B,**v),save(l6,'T',B,**v),*g3)]
        check(f'"{e}": L3 missed; L5 one arm missed, both undecided; L6 limit on missed, limit off or both undecided',o,[True]*7)
    # floors
    m3=save(l3,'N',**FLOOR,**row(low_state=-1e-10))
    check('floors: L3 marked; a miss with floors stays a miss; limit-off floors leave L3 met',[says(l3,'MARKED, not passed',save(l3,'N',**FLOOR),g3[1]),says(l3,'limit on: MISSED',m3,g3[1]),says(l3,'limit on: MET',g3[0],save(l3,'T',**FLOOR))],[True]*3)
    check('floors: L5 marked by either arm; a miss stays a miss',[says(l5,'L5: marked',save(l5,'N',**FLOOR),G[l5][1]),says(l5,'L5: marked',G[l5][0],save(l5,'T',**FLOOR)),says(l5,'L5: missed',save(l5,'N',**FLOOR,marks=list('abcdz')),G[l5][1])],[True]*3)
    check('floors: L6 contact error marked by either arm; a miss stays a miss',[says(l6,'contact error: marked',save(l6,'N',A,**FLOOR),G[l6][1],*g3),says(l6,'contact error: marked',G[l6][0],save(l6,'T',A,**FLOOR),*g3),says(l6,'contact error: missed',save(l6,'N',A,**FLOOR,**row(peak32=.4)),G[l6][1],*g3)],[True]*3)
    check('floors: L6 transient marked by either arm; a miss stays a miss',[says(l6,'transient: marked',save(l6,'N',B,**FLOOR),G[l6][1],*g3),says(l6,'transient: marked',G[l6][0],save(l6,'T',B,**FLOOR),*g3),says(l6,'transient: missed',save(l6,'N',B,**FLOOR,transient=1.5),G[l6][1],*g3)],[True]*3)
# ---- the recording side: the real Block.step, march() and transient() on a fake solver
t.MAY_STEP=True; REAL=t.Block; w1=np.ones((7,1,40)); w1[1:4]=0; w1[4]=1e5; w1[5],w1[6]=.2,.3; Z=lambda x=0:{'floor_'+q:torch.full((3,5),float(x),dtype=torch.float64) for q in('counts','sizes','amounts','cells','steps','partial')}
def block(at=None,where=0,floors=0,redo=0,err=None,var=4):  # in stage `at` (0-2) of step 2: a NaN in variable var, or err
    b=object.__new__(REAL); full=torch.from_numpy(np.pad(t.cons(w1),((0,0),(0,0),(3,3)),mode='edge'))[:,None]; st=torch.zeros(4,dtype=torch.float64)
    class Mesh:
        k=0
        def set_cycle(s,c): pass
        def forward(s,state,dt,q):
            if q==0: s.k+=1; state[0]['hydro_u'].copy_(full)
            state[0]['hydro_u'].copy_(full)
            if s.k==2 and q==at:
                if err: raise err
                state[0]['hydro_u'][var,...,20]=nan
        def check_redo(s,state): return redo if s.k==2 else 0
        def initialize(s,x): return [{'hydro_u':full.clone(),'hydro_w':full.clone()}]
    b.buf={'hydro.icorr.net_flux_stats':st,'hydro.F1':torch.zeros(7,1,1,47),**Z(floors)}; b.mesh=Mesh(); b.state=[{'hydro_u':full.clone(),'hydro_w':full.clone()}]; b.wind=None; b.nc,b.n,b.g=1,40,-10.; b.time,b.cycle=0.,0
    b.sl=(slice(None),0,slice(None),slice(3,43)); b.fl=(slice(None),0,slice(None),slice(3,44)); b.count=t.CutSum(); b.load=lambda w:None; return b
def go(f,**v):
    t.Block=l6.Block=lambda *a:block(**v)
    try: return f()
    except Exception as e: return dict(ended='RAISES '+type(e).__name__,attempts_rejected=None)
    finally: t.Block=l6.Block=REAL
M=lambda **v:go(lambda:t.march('x',None,None,1.,3),**v)
def T(**v): return go(lambda:l6.transient('x',None,w1,1.,0),**v)   # step 1 of the fake is the undisturbed step, step 2 the first factor
for at in(0,1,2):
    for var in(4,6): check(f'NaN after stage {at+1} only, variable {var}: march and transient; rejected attempts',[(lambda q:(q['ended'],q['attempts_rejected']))(q) for q in(M(at=at,var=var),T(at=at,var=var))],[('non-finite value at step 2',1),('non-finite value at step 1',1)])
check('lowest() keeps a NaN of stage 1',np.isnan(t.lowest(t.cons(w1),[t.cons(w1)*nan,t.cons(w1),t.cons(w1)])).tolist(),[True,True])
q=[M(at=0,err=RuntimeError(f'failed in /{d}/build/solver.cpp line 7')) for d in('one','two')]; check('the same error with another folder name: same label in both arms, traceback in its own field',(q[0]['ended']==q[1]['ended'],q[0]['ended'].startswith('error at step 2: RuntimeError'),'traceback' in q[0] and 'Traceback' not in q[0]['ended']),(True,True,True))
check('floors in accepted steps are saved, march and transient; those of a rejected step are not',[len(x.get('floor_log',())) for x in(M(floors=1),M(floors=1,redo=1),T(floors=1,redo=1))],[3,1,1])
check('totals: the start and each accepted step, by step number; a rejected attempt adds none',[[x[0] for x in q['totals']] for q in(M(),M(redo=1),M(at=0))],[[0,1,2,3],[0,1],[0,1]])
def sums():   # against sums written out by hand, with 1e30 in every ghost cell
    b=block(); w=w1.copy(); w[0]=np.linspace(2,1,40)**2; w[1:4]=np.array([1.,2.,3.])[:,None,None]; u=t.cons(w); q=b.state[0]['hydro_u']; q.fill_(1e30); q[b.sl]=torch.from_numpy(u)
    r,H=w[0,0],500.; g=[-1.5*r[0]+2*r[1]-.5*r[2],*[(r[i+1]-r[i-1])/2 for i in range(1,39)],1.5*r[39]-2*r[38]+.5*r[37]]
    want=[7,.5*r.sum()*H,.2*r.sum()*H,.3*r.sum()*H,r.sum()*H,r.sum()*H,2*r.sum()*H,3*r.sum()*H,u[4].sum()*H,sum(10*r[i]*(i+.5)*H for i in range(40))*H,sum(10*H*H/12*x/H for x in g)*H]
    got=t.totals(b,b.u(),7); return len(got)==len(t.TOTALS) and np.allclose(got,want,rtol=1e-13,atol=0)
check('totals: the sums equal those written out by hand; ghost cells are left out',sums(),True)
# a window cut short, the real transient() with a constant factor; EPS 10 K is more than 2 % of the density at 348 K
class Flat:
    def __init__(s,cfg,w): s.base=t.cons(w); s.count=t.CutSum()
    def load(s,w): s.w=w
    def step(s,dt): s.count.add([0]*4,False); return s.base,[t.cons(s.w)]*3,[],None,0,dict(counts=np.zeros((3,5)))
def cut(iters):
    old=l6.EPS,l6.ITER; l6.EPS,l6.ITER,l6.Block=10.,iters,Flat
    try: return l6.transient('x',None,w1,1.,6)
    finally: (l6.EPS,l6.ITER),l6.Block=old,REAL
c=cut(50); check('2 % passed at step 1: label',c['ended'].startswith('window cut short at step 1'),True); check('2 % passed at the last step of the window: complete',cut(1)['ended'],'all steps taken')
def J(N=None,T=None):
    got={b:{c:run(c) for c in[*l6.CASES,*l3.CASES]} for b in'NT'}
    for b,v in(('N',N),('T',T)): got[b][B].update(v or {})
    f=io.StringIO()
    with contextlib.redirect_stdout(f): l6.judge(got)
    return next(x.split(';')[0] for x in f.getvalue().splitlines() if x.startswith('L6, transient'))
c={k:c[k] for k in('ended','factors','transient')}
check('window cut short on, off, both; on rejected and off cut short; on rejected and off complete',[x.split(': ')[1] for x in(J(c),J(None,c),J(c,c),J(rej,c),J(rej))],['undecided']*4+['missed'])
# ---- the four sentences marked NEW in CRITERIA.md, on made-up results
def out(m,names,N=None,T=None):   # judge() on complete results; N, T: {case: fields}
    got={b:{c:run(c) for c in names} for b in'NT'}
    for b,v in(('N',N),('T',T)):
        for c,q in(v or {}).items(): got[b][c].update(q)
    f=io.StringIO()
    with contextlib.redirect_stdout(f): code=m.judge(got)
    return code,f.getvalue().splitlines()
six=[*l6.CASES,*l3.CASES]; B2='L6-transient8-dt110-start5'; C5=next(iter(l5.CASES)); STEPS=lambda k:dict(floor_log=FLOOR['floor_log']*k)
group=lambda o:(o[0],next(x.split(': ')[-1] for x in o[1] if x.startswith('8 columns, 110 s, largest')),next(x.split(';')[0] for x in o[1] if x.startswith('L6, transient')))
check('new 1: one undecided start, largest values equal or limit on larger; an undecided start and a miss',[group(out(l6,six,*a)) for a in((None,{B:rej}),({B2:dict(transient=9.)},{B:rej}),({B2:rej},{B:rej}))],[(1,'undecided','L6, transient: undecided')]*2+[(1,'miss','L6, transient: missed')])
cutpair=lambda **v:out(l5,l5.CASES,{C5:dict(dict(cuts_total=2,marks=list('abcdz')),**v)},{C5:{q:x for q,x in v.items()}})
o=[cutpair(),cutpair(**STEPS(3))]; line=[next(x for x in q[1] if x.startswith(C5+': ')) for q in o]
check('new 2: a pair with a cut: not covered, L5 passed, exit 0, without and with a floor',[(q[0],'not covered; net-flux cuts 2' in x,any(y.startswith('L5: passed; planned pairs 189: pass 188, miss 0, undecided 0, not covered 1, marked 0') for y in q[1])) for q,x in zip(o,line)],[(0,True,True)]*2)
check('new 2: the floor is listed beside the pair, and only then',[x.split('; ')[-1] for x in line],['N all steps taken, T all steps taken','floors in accepted steps: N 3, T 3'])
K=l6.CASES; L=list(l3.CASES)[0]
check('new 3: a floor in the limit-off arm of an L3 run: L3 met, exit 0; L6 contact error marked, exit 1',[(lambda q,w:(q[0],any(x.startswith(w) for x in q[1])))(out(l3,l3.CASES,None,{L:STEPS(1)}),'L3, limit on: MET'),(lambda q,w:(q[0],any(x.startswith(w) for x in q[1])))(out(l6,six,None,{L:STEPS(1)}),'L6, contact error: marked')],[(0,True),(1,True)])
o=out(l6,six,{B:STEPS(2),B2:STEPS(1)},{B2:STEPS(4)}); print('     '+'\n     '.join(x for x in o[1] if x.startswith(('8 columns, 110','  runs with a floor'))))
check('new 4: every transient run with a floor is named under its group; the group is marked',([x for x in o[1] if x.startswith('  runs with a floor')],group(o)),([f'  runs with a floor in accepted steps: {B} limit on (2 steps), {B2} limit on (1 step), {B2} limit off (4 steps)'],(1,'marked','L6, transient: marked')))
o=out(l6,six,{B:dict(rej,**STEPS(2))}); check('new 4: also named when the group is a miss',([x for x in o[1] if x.startswith('  runs with a floor')],group(o)[1]),([f'  runs with a floor in accepted steps: {B} limit on (2 steps)'],'miss'))
c=[*l3.CASES][0]; o=out(l6,six,{c:STEPS(2)}); check("floors on L6's contact-error lines: on that run's line only",[x.split('; ')[-1] for x in o[1] if 'floors in accepted steps' in x],['floors in accepted steps: on 2, off 0'])
print(f'{n-bad} of {n} checks as wanted; no model step'); sys.exit(bool(bad))
