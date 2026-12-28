"""Early ends on made-up inputs: exceptions of any type, attempts that throw, transients that stop early. No snapy, no model step.
usage: python early.py DIR   (DIR holds ltest.py and l6.py; prints ok or FAIL for each check and goes on after a FAIL)"""
import contextlib,importlib.util,io,json,os,sys
sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1])
import numpy as np, torch
import ltest as t, l3, l6
n=bad=0
def check(text,f):
    global n,bad; n+=1
    try: r=f(); good=bool(r)
    except Exception as e: good=False; text+=f'   [{type(e).__name__}: {e}]'
    bad+=not good; print(('ok   ' if good else 'FAIL ')+text)
W=np.ones((7,1,40)); W[1:4]=0; W[4]=1e5; W[5],W[6]=.2,.3; REAL=t.Block; t.MAY_STEP=True
ERR={'type':TypeError('wrong argument'),'key':KeyError('hydro_u'),'empty':AssertionError(),'solver':RuntimeError('solver failed\nsecond line'),'ctrl':KeyboardInterrupt(),'exit':SystemExit(3)}
# the real Block.step on a fake mesh: 1 cut per stage; what=(attempt, place): place 0-2 a stage, 'redo' check_redo
def block(attempt,place,err):
    b=object.__new__(REAL); w=np.ones((7,1,4)); w[5],w[6]=.2,.3; full=torch.from_numpy(np.pad(t.cons(w),((0,0),(0,0),(3,3)),mode='edge'))[:,None]; st=torch.zeros(4,dtype=torch.float64)
    class Mesh:
        k=0
        def set_cycle(s,c): pass
        def forward(s,state,dt,q):
            if q==0: s.k+=1; st.zero_()
            if (s.k,q)==(attempt,place): raise ERR[err]
            st[2]+=1
        def check_redo(s,state):
            if (s.k,'redo')==(attempt,place): raise ERR[err]
            return 0
    b.buf={'hydro.icorr.net_flux_stats':st,'hydro.F1':torch.zeros(7,1,1,11),**{'floor_'+k:torch.zeros(3,5) for k in('counts','sizes','amounts','cells','steps','partial')}}
    b.mesh=Mesh(); b.state=[{'hydro_u':full,'hydro_w':full.clone()}]; b.wind=None; b.nc,b.n,b.g=1,4,-10.; b.time,b.cycle=0.,0; b.sl=(slice(None),0,slice(None),slice(3,7)); b.fl=(slice(None),0,slice(None),slice(3,8)); b.count=t.CutSum(); return b
def march(*a):
    t.Block=lambda *_:block(*a)
    try: return t.march('x',None,None,1.,3)
    finally: t.Block=REAL
def passes(f,kind):
    try: f()
    except kind: return True
for e,name in (('type','TypeError'),('key','KeyError'),('empty','AssertionError'),('solver','RuntimeError')):
    check(f'march(): {name} in step 2 ends the case and is named',lambda:march(2,2,e)['ended'].startswith(f'error at step 2: {name}: '))
check('march(): the attempt that threw is counted, 2 attempts, 1 broken off, 3+2 cuts',lambda:[march(2,2,'type')[k] for k in('attempts','attempts_rejected','cuts_total')]==[2,1,5])
check('march(): an exception in check_redo counts the attempt too, once, 3+3 cuts',lambda:[march(2,'redo','solver')[k] for k in('attempts','attempts_rejected','cuts_total')]==[2,1,6])
check('march(): the record has type, message and a traceback without folders',lambda:(lambda q:q['error_type']=='TypeError' and q['error_message']=='wrong argument' and len(q['traceback'])>1 and not any('/' in x.split(' in ')[0] for x in q['traceback']) and json.dumps(q))(march(2,2,'type')))
PATH=RuntimeError('bad value at /build/someone/src/x.cpp:12\nraised from f at /build/someone/torch/y.cpp:3 (first call)\nframe #0: g + 0x1 (0x7f in /build/someone/lib/z.so)')
check('failure(): no folder is left in any line of a saved message',lambda:(lambda a,q:'someone' not in a+json.dumps(q) and q['error_message']=='bad value at x.cpp:12\nraised from f at y.cpp:3 (first call)\nframe #0: g + 0x1 (0x7f in z.so)')(*t.failure('step 1',PATH)))
def late():
    old=t.lowest; t.lowest=lambda *a:1/0
    try: q=march(9,9,'type')
    finally: t.lowest=old
    return q['ended']=='error at step 1: ZeroDivisionError: division by zero' and (q['attempts'],q['cuts_total'])==(1,3)
check('march(): an error in the evaluation after a step keeps the counts',late)
for e,k in(('ctrl',KeyboardInterrupt),('exit',SystemExit)): check(f'march(): {k.__name__} passes through',lambda:passes(lambda:march(1,0,e),k))
class Flat:   # stands in for Block in l6.transient(): the disturbance times FACTOR in each call, or an exception in call AT
    def __init__(s,cfg,w): s.base=t.cons(w); s.k=0; s.count=t.CutSum()
    def load(s,w): s.w=w
    def step(s,dt):
        s.k+=1; s.count.add([0]*4,s.k==AT)
        if s.k==AT: raise ERR[E]
        return s.base,[s.base+FACTOR*(t.cons(s.w)-s.base)]*3,[],None,0,dict(counts=np.zeros((3,5)))
def tr(factor=1.,at=0,e='type',start=0):
    global FACTOR,AT,E; FACTOR,AT,E=factor,at,e; l6.Block=Flat
    try: return l6.transient('x',None,W,1.,start)
    finally: l6.Block=REAL
for at,where in((1,'the undisturbed step'),(3,'step 2')):
    check(f'transient(): TypeError at {where} ends the case and is named',lambda:tr(1.,at)['ended']==f'error at {where}: TypeError: wrong argument')
    check(f'transient(): the attempt that threw at {where} is counted',lambda:(lambda q:(q['attempts'],q['attempts_rejected'])==(at,1) and len(q['traceback'])>1)(tr(1.,at)))
    check(f'transient(): KeyboardInterrupt at {where} passes through',lambda:passes(lambda:tr(1.,at,'ctrl'),KeyboardInterrupt))
check('transient(): 50 factors read "all steps taken"',lambda:(lambda q:q['ended']=='all steps taken' and len(q['factors'])==50)(tr(.9)))
check('transient(): a disturbance that dies out reads "ended early", with its count',lambda:(lambda q:0<len(q['factors'])<50 and q['ended']==f"ended early after {len(q['factors'])} of 50 factors: the disturbance died out")(tr(.5)))
check('transient(): dying out exactly at factor 50 reads "all steps taken"',lambda:(lambda q:len(q['factors'])==50 and q['ended']=='all steps taken')(tr(1.001e-9**(1/49.))))
def big():
    e0=l6.EPS; l6.EPS=10.   # a disturbance of 10 K is more than 2 % of the density at 348 K
    try: q=tr(1.,start=6)
    finally: l6.EPS=e0
    return 0<len(q['factors'])<50 and q['ended']==f"window cut short at step {len(q['factors'])}: a gas departs by more than 2 % of the density"
check('transient(): a disturbance above 2 % of the density reads "window cut short"',big)
row=[[1,0,.3,1.,0.,0.,0,0,0,0]]
def judged(**v):
    got={b:{c:dict(case=c,ended='all steps taken',rows=row,cuts_total=0,attempts=1,attempts_rejected=0,transient=1.,factors=[1.]*50,floor_log=[]) for c in[*l6.CASES,*l3.CASES]} for b in'NT'}
    got['N']['L6-transient8-dt110-start0'].update(v); f=io.StringIO()
    with contextlib.redirect_stdout(f): l6.judge(got)
    return f.getvalue()
check('judge: 50 factors: no factor count printed',lambda:'factors' not in judged())
real=lambda **v:{k:x for k,x in tr(**v).items() if k in('ended','factors','transient')}
def died():
    q=real(factor=.5); o=judged(**q); return f"factors on {len(q['factors'])}, off 50, of 50" in o and 'transient: passed; pass 4' in o
check('judge: a transient that died out prints its count; the verdict is still "passed"',died)
check('judge: a script error is named by type and is a miss as before',lambda:(lambda o:'TypeError' in o and 'factors on 1, off 50, of 50' in o and 'transient: missed' in o)(judged(**real(at=3))))
def boom(name,spec): raise ValueError('bad deck')
check('--run: an exception while a case is set up becomes a record',lambda:(lambda q:q['ended']=='error at the set-up or the evaluation: ValueError: bad deck' and q['attempts']==0 and q['rows']==[])(t.safely(boom,'x',dict(dt=1.))))
def ctrl(name,spec): raise KeyboardInterrupt
check('--run: KeyboardInterrupt still passes through',lambda:passes(lambda:t.safely(ctrl,'x',dict(dt=1.)),KeyboardInterrupt))
print(f'{n-bad} of {n} checks pass; no model step'); sys.exit(bool(bad))
