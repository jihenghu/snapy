# Counterflow key in both solves: heat and stability with the filter on

Code: `03020267e440cf296843a3660e35461813f8b988` (jihenghu/snapy, on `b495250d46ffa780a8ea830daa4243a84991971e`). Existing CPU build of that commit, reused: tracked source clean, installed library identical to the build. FP64, one thread per run, at most 4 runs at once. Nothing pushed.

Arms, all with the filter on: **(a)** key off, **(b)** key in the first solve, **(c)** key in both.

## Outcome

- **Evidence supports first solve only.** (c) has no consistent benefit. It rests on one column setup and is not proof that (c) is unsafe.
- **Heat:** (c) ends closer to the filter-off run (0.094 against 0.205 K at 10 s; 0.105 against 0.248 K at 60 s). It is not closer to a run with a 4 times smaller step: its rms error is 5 % and 8 % larger than (b)'s.
- **Stability:** the change has no fixed sign. At 110 s it does nothing at 0.80/0.05 and cuts the growth at 0.90/0.05 from 2.60 to 2.46 per step. At 200 s it raises the growth at 0.80/0.05 from 1.10 to 1.26. It stops the growth nowhere.
- **The addendum's 1.473 and 5.219 were filter-off runs**, one column, zero gravity. They cannot be repeated with the filter on.

## Why the requested stability case cannot be run

The filter refuses to run unless `grav1 < 0` (`src/hydro/acoustic_filter.cpp:344`). I tried a vanishing gravity as a stand-in. It is not equivalent:

| filter off, key on, 110 s, 1 column | 0.80/0.05 | 0.90/0.05 |
|---|---:|---:|
| g = 0 | 1.4727 | 5.2190 |
| g = 1e-10 or 1e-6 m/s2 | 1.0000 | 1.0000 |

Eight columns at g = 0 also grow (1.47 and 5.19), so gravity makes the difference, not the column count. Any non-zero `grav1` switches on the well-balanced x1 reconstruction (`src/hydro/hydro_forward.cpp:612-624`). That this switch removes the growth is a **hypothesis** from reading; I did not isolate it. By the rule, the stand-in is void as a copy of the addendum case. I then used full gravity (10 m/s2, column at rest), where the filter runs and contacts do grow.

## Heat

Joint-test column, 8 columns, CFL 1.2 (filter starts at 0.9). Largest temperature difference from the filter-off run with the same first-solve key, in K.

| step, width | arm | step 10 | step 50 | step 100 | final | peak (step) | last / previous quarter |
|---|---|---:|---:|---:|---:|---:|---:|
| 10 s, 18 km, 600 steps | a | 0.213 | 0.173 | 0.163 | 0.164 | 0.345 (12) | 1.000 |
| | b | 0.214 | 0.215 | 0.207 | 0.205 | 0.373 (12) | 0.998 |
| | c | 0.152 | 0.109 | 0.095 | 0.094 | 0.317 (12) | 0.997 |
| 60 s, 72 km, 200 steps | a | 3.216 | 2.641 | 1.945 | 0.691 | 3.601 (7) | 0.575 |
| | b | 0.187 | 0.247 | 0.250 | 0.248 | 0.252 (59) | 0.997 |
| | c | 0.080 | 0.105 | 0.106 | 0.105 | 0.179 (8) | 0.998 |

- (b) and (c) level off. (a) at 60 s is still falling, and its column is about 60 K from its start with or without the filter.
- **Leftover-pair share.** The final (b)-(c) difference is 0.121 and 0.155 K. (c) removes 92 % of that from the filter-off difference in both cases.
- **Peak.** The addendum's 0.21 K at 10 s came from selected steps. Sampled every step, the early peak is 0.37 K.

Rms error at the final time against filter-off runs with smaller steps (K):

| reference | 10 s: b | 10 s: c | c/b | 60 s: b | 60 s: c | c/b |
|---|---:|---:|---:|---:|---:|---:|
| step/4, key on (the rule) | 0.0678 | 0.0714 | 1.053 | 0.2565 | 0.2762 | 1.077 |
| step/8, key on | 0.1596 | 0.1647 | 1.032 | 0.2791 | 0.2988 | 1.071 |
| step/8, key off | 0.1929 | 0.2005 | 1.039 | 0.4058 | 0.4254 | 1.048 |

(c) is slightly worse in every row, but the reference has not converged. At 10 s the step/4 and step/8 runs differ by 0.094 K, more than the errors being compared. Read this as "no sign that (c) is more accurate". The filter-off run at the full step is worse than both (0.075 and 0.290 K against step/4), so (b)'s small lead may be cancelling errors [hypothesis].

**Conservation**, largest relative drift over the run:

| case | arm | total mass | dry / He / H2O | energy + potential |
|---|---|---:|---|---:|
| 10 s | a | 1.6e-15 | 3.3e-16 / 5.3e-15 / 1.6e-15 | 6.7e-16 |
| | b | 1.6e-15 | 4.4e-16 / 5.3e-15 / 1.6e-15 | 1.1e-15 |
| | c | 1.6e-15 | 3.3e-16 / 4.9e-15 / 1.6e-15 | 8.9e-16 |
| 60 s | a | 6.7e-16 | 2.2e-16 / 1.6e-15 / 4.4e-16 | 2.2e-16 |
| | b | 6.7e-16 | 2.2e-16 / 2.0e-15 / 6.7e-16 | 2.2e-16 |
| | c | 8.9e-16 | 2.2e-16 / 1.8e-15 / 6.7e-16 | 4.4e-16 |

No step was rejected and no density went negative.

## Stability, filter on

Growth per step of a small rescaled perturbation about the contact at rest; 48 layers of 500 m, 8 columns, width 1.2 km per second of step. Three starting patterns where a range is given, otherwise one.

| gravity | contact | step | filter off, key on | a | b | c |
|---|---|---:|---:|---:|---:|---:|
| 10 | 0.80/0.05 | 75 s | 1.000 | - | 1.000 | 1.000 |
| 10 | 0.80/0.05 | 110 s | 1.005-1.007 | 645 | 1.006 | 1.005 |
| 10 | 0.80/0.05 | 200 s | 1.33 | - | 1.09-1.12 | 1.24-1.27 |
| 10 | 0.90/0.05 | 43 s | 1.001 | - | 1.000 | 1.001 |
| 10 | 0.90/0.05 | 60 s | 1.02 | - | 1.03 | 1.03 |
| 10 | 0.90/0.05 | 75 s | 2.33 | - | 2.25 | 2.25 |
| 10 | 0.90/0.05 | 90 s | 2.07 | - | 2.29 | 1.84 |
| 10 | 0.90/0.05 | 110 s | 2.50-2.52 | 1774 | 2.57-2.61 | 2.46-2.47 |
| 1e-10 | 0.80/0.05 | 110 s | 1.000-1.001 | 723 | 1.000-1.001 | 1.000-1.001 |
| 1e-10 | 0.90/0.05 | 110 s | 1.001 | 2515 | 1.001 | 1.000-1.001 |

- At 0.80/0.05 and at 60 s for 0.90/0.05 the rate swings from step to step (200 s: 0.4 to 5), so only long means are given.
- I also ran 400 and 800 s for (b), (c) and filter off. All three grow there, by up to 7e4 per step, so those steps are unusable with either choice.
- At 0.90/0.05 and 200 s all columns became identical (3.40 in b and c). The filter then has nothing to act on, so that point is not evidence.
- **New for the note:** with full gravity and the key on, 0.90/0.05 at 110 s still grows 2.5 per step, with or without the filter.

## Is the test active?

| case | filter changes the state (relative) | second-solve key changes the water flux (relative to its maximum) |
|---|---|---|
| heat, 10 s: steps 1 / 10 / 60 | 9.5e-2 / 3.7e-2 / 1.3e-2 | 5.8e-2 / 2.9e-5 / 9.5e-4 |
| heat, 60 s: steps 1 / 10 / 60 | 1.8e-2 / 1.4e-2 / 9.9e-3 | 1.4e-2 / 9.5e-3 / 7.1e-3 |
| contact, g = 10, 0.90/0.05, 110 s | about 1e-2 (water flux) | about 5e-3 |

All are above the rule's 1e-6. For the contact rows the state at rest moves by less than 1e-5 of the perturbation per step.

## The rule against the results

| rule | result |
|---|---|
| H1 heat: (c) at most 0.8 of (b), peak and final, both cases | **Not met.** Final 0.46 and 0.42 and the 60 s peak 0.71 pass; the 10 s peak 0.85 fails |
| H2 saturates | (b), (c) yes |
| H3 removes the leftover share | yes, 92 % |
| H4 closer to a refined step | **no: 5 % and 8 % worse**, reference not converged |
| H5 conservation at most 1e-12 | met |
| S1-S3 on the addendum's contact | **cannot be answered**, stand-in void |
| S1 at full gravity, 110 s | **mixed**: no change at 0.80; excess growth 9 % smaller at 0.90, short of the 20 % needed |
| S1 at 200 s, 0.80/0.05 | **harm**: excess growth 2.7 times larger |
| S2 cures | no |
| S3 below the addendum's onset, 75 and 43 s | no harm: differences below 0.001, within the scatter |
| Overall | "harms in either" is met by the 200 s point, so **first only** |

## Limits

- The heat rule was written knowing the addendum's plateau values. The refined-step test and all filter-on stability runs were new.
- The full-gravity, larger-step and longer runs were added after the stand-in failed, with amendments written before each batch. The overall verdict rests on one of those points.
- One heat setup and one start; contacts at rest only; H2O only; HLLC, WENO5, CPU, FP64. No moving contact with the filter on.
- The 60, 75 and 90 s points at 0.90/0.05 have one starting pattern each.
- Why (c) helps at some steps and hurts at others is not known.

## Commands

`PYTHONPATH` points at the installed build and `TESTS` at the repository's `tests`. Scripts are below.

```
python heat.py {R0,R1,a,b,c} 10 18000 600 1 OUT      # and 60 72000 200 1
python heat.py R1 10 18000 600 {4,8} OUT             # refined; also 60 72000 200; R0 with 8
python active.py
python cmp.py ; python ref.py
python dbg.py {1,3,8} {0,1e-10,1e-6} {0,1} {0.8,0.9} 110     # gravity or columns
LAST=200 python grow.py {R1,b,c} {0.8,0.9} 110 {1e-10,10} 300 0 {12,13,14}   # a: seed 12
LAST=200 python grow.py {R1,b,c} {0.8,0.9} {200,400,800} {1e-10,10} 300 0 12
LAST=200 python grow.py {R1,b,c} 0.8 75 {1e-10,10} 300 0 12  # 0.9 43 likewise
LAST=800 python grow.py {b,c} 0.8 110 10 900 0 {12,13,14}
LAST=400 python grow.py {b,c} 0.8 200 10 500 0 {12,13,14}
LAST=200 python grow.py {R1,b,c} 0.9 {60,75,90} 10 300 0 12
```

R0 and R1 are filter off with the key off and on.

## The rule as written, with both amendments

```text
Rule written before any run of this job. Code: 03020267e440cf296843a3660e35461813f8b988.
Known beforehand: the addendum's largest filter differences, (b) 0.21/0.25 K and (c) 0.094/0.105 K at 10 s/60 s. So the heat
rule is a repeat check, not a blind test. The refined-step error (H4) and all stability results with the filter on are new.

Arms: (a) key off, (b) key in first solve, (c) key in both; filter on. Reference R: same step, filter off, same first-solve key.

VALID only if: CFL 1.2 > start 0.9, 8 columns; filter on/off changes the state; from the same state the second-solve key
changes the x1 H2O flux by > 1e-6 of the largest x1 H2O flux. Otherwise the run is no evidence.

HEAT  D = max over cells of |T_arm - T_R|, sampled every step; D* = max over all steps.
H1 c helps: D*_c <= 0.8 D*_b AND final D_c <= 0.8 D_b in both cases (10 s, 60 s). Harms: >= 1.25 in either case. Else no material change.
H2 saturates: max D in the last quarter <= 1.05 x max D in the quarter before it.
H3 removes the leftover-pair share: final (D_b - D_c) >= 0.8 x final max|T_b - T_c|.
H4 (is c more accurate, not only closer to R?) error against filter off, key on, step/4, same physical time (final time):
   better/worse only if rms error of c is >= 5 % below/above b; else no difference. If worse, H1 "helps" is reported as
   "closer to filter-off only".
H5 conservation: relative drift of total mass, each species, E+PE <= 1e-12.

STABILITY  growth g per step of a small perturbation, rescaled each step (geometric mean over last 20 steps). Unstable: g > 1.001.
The filter requires grav1 < 0, so the no-gravity contact cannot run with it. Stand-in, to be stated openly: grav1 = -1e-10 m/s2,
   checked against -1e-6; the filter-off run must return 1.473 and 5.219 within 0.005 or the stand-in is void.
S1 c helps: g_c-1 <= 0.8 (g_b-1) at both contrasts. Harms: g_c-1 >= 1.25 (g_b-1) at either, or c unstable where b is stable.
   No change: |g_c-g_b| <= 0.02 at both. Else mixed.
S2 c cures: g_c <= 1.001 at both contrasts at 110 s.
S3 below onset (75 s for 0.80, 43 s for 0.90): harm if c > 1.001 where b is not.
If the growing pattern is the same in all columns the filter has nothing to act on; then also measure with the
   column-mean part removed each step, and name that separately.

OVERALL: both = helps in one of heat/stability and harms in neither. First only = harms in either. Neither/undecided otherwise.
Fri Dec 25 14:00:04 EST 2026

AMENDMENT, written after the first stability runs and before the runs below.
Seen: the stand-in is VOID as a copy of the addendum case: filter off, key on gives 1.473/5.219 at g=0 but 1.000 at any g != 0.
So S1-S3 cannot be answered for the addendum's growth. New question: in setups where the filter CAN run, does (c) differ from (b)?
A1 g=1e-10 and g=10, 110 s, 0.80 and 0.90, seeds 12,13,14; 300 steps, mean over last 200. Same limits as S1/S2 (1.001; 0.02).
   Valid only if the rest state alone moves < 1 % of the perturbation per step.
A2 larger steps 200, 400, 800 s (columns widened with the step) to look for a place where (b) grows; S1 rule applied there.
A3 below-onset steps 75 s (0.80), 43 s (0.90): S3 rule.
"b and c both <= 1.001" is reported as "no growth to compare", not as proof that the key is safe.
Fri Dec 25 14:03:09 EST 2026

AMENDMENT 2, before the runs below. 0.80/0.05 at g=10 fluctuates (110 s: 0.9-1.15 per step; 200 s: 0.3-7), so a 200-step mean cannot be judged.
Longer: 110 s 900 steps, mean of last 800; 200 s 500 steps, mean of last 400; seeds 12,13,14. b and c differ only if their seed ranges do
not overlap and |difference of means| > 0.02. Onset at 0.90/0.05, g=10: 60, 75, 90 s, 300/200 steps, seed 12; same 0.02 limit.
Fri Dec 25 14:05:42 EST 2026
```

## Scripts

`common.py`

```python
import os, sys, yaml, torch, numpy as np
sys.path.insert(0, os.environ['TESTS'])
import snapy
from test_vic_counterflow import CASE, contact, initialize
torch.set_num_threads(1); torch.set_grad_enabled(False)
R3=[0,5,6]; RU=8.314462618
MW=torch.tensor([.85*.002016+.15*.004002602,.004002602,.018015],dtype=torch.float64)
ARMS={'R0':(False,False,0),'R1':(False,True,0),'a':(True,False,0),'b':(True,True,0),'c':(True,True,1)}
def make(arm,dx,g,cfl=1.2):
    active,key,sec=ARMS[arm]; c=yaml.safe_load(CASE); c['integration']['cfl']=cfl; c['dynamics']['acoustic-filter']=active
    c['forcing']['const-gravity']['grav1']=-g; c['geometry']['bounds']['x2max']=8*dx
    m,b,sl,w=contact('cpu',c,enabled=key); return m,b,sl,w,sec
def temp(b,sl,u):
    e=b.module('hydro.eos'); return e.compute('W->T',(e.compute('U->W',(u,)),))[sl[1:]].clone()
def step(m,s,sec,dt,n):
    os.environ['SNAP_DIAG_SECOND']=str(sec); m.set_cycle(n)
    for st in range(3): m.forward(s,dt,st)
```

`heat.py`

```python
"""heat.py arm dt dx nsteps sub out : joint-test column; step dt/sub; T saved at every multiple of dt"""
from common import *
arm,dt,dx,ns,sub,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
m,b,sl,w,sec=make(arm,dx,10.); w=snapy.balance_column(w,w.new_full((48,),500.),10.)[0]
w[1]=.1; w[2,...,::4,:24]=.5; w[2,...,2::4,:24]=-.5; s=initialize(m,w); z=(torch.arange(48,dtype=torch.float64)+.5)*500.
def totals(u):
    r=u[R3].sum(0); q=torch.empty_like(r); q[...,1:-1]=(r[...,2:]-r[...,:-2])/1000.; q[...,0]=(-3*r[...,0]+4*r[...,1]-r[...,2])/1000.; q[...,-1]=(3*r[...,-1]-4*r[...,-2]+r[...,-3])/1000.
    return torch.stack([r.sum(),*u[R3].sum((1,2,3)),(u[4]+10.*(z*r+500.**2/12*q)).sum()])
u=lambda:s[0]['hydro_u'][sl]
t0=totals(u()); dr=0*t0; bound=float(m.max_time_step(s)); T=[temp(b,sl,s[0]['hydro_u'])]; Y=[]; F=[]; mn=1.; cl=0.
_,k,j,i=sl
for n in range(1,ns*sub+1):
    step(m,s,sec,dt/sub,n)
    if m.check_redo(s) or not torch.isfinite(u()).all(): print('RES DEAD',arm,n); break
    dr=torch.maximum(dr,(totals(u())/t0-1).abs()); mn=min(mn,float(u()[R3].min())); cl=max(cl,float(dict(b.named_buffers())['hydro.icorr.clamp_residual'].max()))
    if n%sub==0: T.append(temp(b,sl,s[0]['hydro_u'])); Y.append((u()[6]/u()[R3].sum(0)).clone())
torch.save(dict(T=torch.stack(T),Y=torch.stack(Y)),out)
print(f'RES {arm} dt {dt/sub:g} steps {n} limit {bound:.2f} drift total,dry,He,H2O,E+PE',['%.1e'%x for x in dr],f'min dens {mn:.2e} clamp {cl:.1e}')
```

`active.py`

```python
"""activity: same start state, first stage and, for b/c, states along b's own run"""
from common import *
for dt,dx,ns in ((10.,18000.,60),(60.,72000.,60)):
    M={}
    for a in ('R1','b','c'):
        m,b,sl,w,sec=make(a,dx,10.); w=snapy.balance_column(w,w.new_full((48,),500.),10.)[0]
        w[1]=.1; w[2,...,::4,:24]=.5; w[2,...,2::4,:24]=-.5; M[a]=[m,b,sl,initialize(m,w),sec]
    _,k,j,i=sl
    for n in range(1,ns+1):
        base=M['b'][3][0]['hydro_u'].clone(); 
        if n in (1,10,ns):
            r={}
            for a in M:
                m,b,_,_,sec=M[a]; ww=b.module('hydro.eos').compute('U->W',(base,))[sl].clone(); s=initialize(m,ww); os.environ['SNAP_DIAG_SECOND']=str(sec); m.set_cycle(n); m.forward(s,dt,0)
                r[a]=(b.buffer('hydro.F1')[[0,5,6],k,j,i.start+1:i.stop].clone(),s[0]['hydro_u'][sl].clone())
            d=(r['c'][0]-r['b'][0])[2].abs(); print(f"RES dt {dt:g} step {n}: max|F_H2O| {float(r['b'][0][2].abs().max()):.3e}, second key changes F_H2O by {float(d.max()):.3e} (contact {float(d[...,23].max()):.3e}); filter changes state rel {float(((r['b'][1]-r['R1'][1]).abs().amax((1,2,3))/r['b'][1].abs().amax((1,2,3)).clamp_min(1e-30)).max()):.1e}")
            m,b,_,_,_=M['b']; M['b'][3]=initialize(m,b.module('hydro.eos').compute('U->W',(base,))[sl].clone())
        step(M['b'][0],M['b'][3],0,dt,n)
```

`grow.py`

```python
"""grow.py arm ylow dt g [nsteps] [demean] [seed] [ncol dx]: growth per step of a rescaled perturbation about the contact at rest"""
from common import *
import math; LAST=int(os.environ.get("LAST","20"))
arm,yl,dt,g=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); ns=int(sys.argv[5]) if len(sys.argv)>5 else 80
dem=len(sys.argv)>6 and sys.argv[6]=='1'; seed=int(sys.argv[7]) if len(sys.argv)>7 else 12
dx=1200.*dt; amp=1e-3; W=None
def start(a):
    m,b,sl,w,sec=make(a,dx,g); y=w[6].clone(); y[...,:24]=yl; w[6]=y; w[5]=(1-y)*(.15*.004002602/MW[0]); w[0]=1.
    e=b.module('hydro.eos'); w[0]=e.compute('W->T',(w,))/348.
    if g>1e-9: w=snapy.balance_column(w,w.new_full((48,),500.),g)[0]
    return [m,b,sl,w,sec]
A=start(arm); m,b,sl,w0,sec=A; eos=b.module('hydro.eos'); s=initialize(m,w0); lim=float(m.max_time_step(s)); u0=s[0]['hydro_u'][sl].clone(); full=s[0]['hydro_u'].clone(); T0=temp(b,sl,full); p0=w0[4].clone()
def prim(u): f=full.clone(); f[sl]=u; return eos.compute('U->W',(f,))[sl].clone(),temp(b,sl,f)
def norm(u):
    w,T=prim(u); return max(float((T-T0).abs().max()),float((w[4]/p0-1).abs().max())*348,float(w[1:4].abs().max())*.348)
def load(M,u): return initialize(M,prim(u)[0])
rest=load(m,u0); step(m,rest,sec,dt,1); drift=norm(rest[0]['hydro_u'][sl])
d=torch.zeros_like(u0); gen=torch.Generator().manual_seed(seed); d[1:3]=5e-5*torch.randn(d[1:3].shape,dtype=d.dtype,generator=gen)*u0[R3].sum(0)
def dm(d): return d-d.mean(2,keepdim=True) if dem else d
d=dm(d); d*=amp/norm(u0+d); G=[]
for n in range(ns):
    s=load(m,u0+d); step(m,s,sec,dt,n+1); d=dm(s[0]['hydro_u'][sl]-u0); x=norm(u0+d); G.append(x/amp); d*=amp/x
    if not math.isfinite(x): break
l=np.log(G[-LAST:]); T=prim(u0+d)[1]-T0; hv=float((T-T.mean(1,keepdim=True)).abs().max()/T.abs().max())
# same growing state: effect of the filter and of the second-solve key in one stage
r={}
for a in ('R1','b','c'):
    M,B,S,_,q=start(a); os.environ['SNAP_DIAG_SECOND']=str(q); st=load(M,u0+d); M.set_cycle(1); M.forward(st,dt,0); _,k,j,i=S
    r[a]=(B.buffer('hydro.F1')[[0,5,6],k,j,i.start+1:i.stop].clone(),st[0]['hydro_u'][S].clone())
F=float(r['b'][0][2].abs().max()); 
print(f"RES {arm} {yl}/0.05 dt {dt:g} g {g:g} demean {int(dem)} seed {seed} limit {lim:.1f}: growth {math.exp(l.mean()):.4f} [{math.exp(l.min()):.4f},{math.exp(l.max()):.4f}] rest-drift/amp {drift/amp:.1e} T column-variation {hv:.2e} | max F {F:.2e} filter dF/F {float((r['b'][0]-r['R1'][0])[2].abs().max())/F:.1e} key2 dF/F {float((r['c'][0]-r['b'][0])[2].abs().max())/F:.1e}",flush=True)
```

`dbg.py`

```python
"""which change removes the growth: ncol, gravity, start pattern. filter off, key on. dbg.py ncol g uniform y dt"""
from common import *
import math, copy
from test_vic_counterflow import make_mesh, KEY
nc,g,uni,yl,dt=int(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5])
c=yaml.safe_load(CASE); c['geometry']['cells']['nx2']=nc; c['geometry']['bounds']['x2max']=nc*1200.*dt; c['integration'][KEY]=True; c['forcing']['const-gravity']['grav1']=-g
m=make_mesh(c); b=m.blocks[0]; b.to(torch.device('cpu')); sl=tuple(b.part((0,0,0),False)); eos=b.module('hydro.eos')
w=torch.zeros_like(dict(b.named_buffers())['hydro.D'])[sl].contiguous(); w[6]=.05; w[6,...,:24]=yl; w[5]=(1-w[6])*(.15*.004002602/MW[0]); w[4]=1e5; w[0]=1.; w[0]=eos.compute('W->T',(w,))/348.
pad=(3,3)+((3,3) if nc>1 else (0,0))+(0,0)
init=lambda w:m.initialize([{'hydro_w':torch.nn.functional.pad(w,pad,mode='replicate')}])[0]
s=init(w); full=s[0]['hydro_u'].clone(); u0=full[sl].clone()
def prim(u): f=full.clone(); f[sl]=u; return eos.compute('U->W',(f,))[sl].clone(),temp(b,sl,f)
def norm(u): w,T=prim(u); return max(float((T-348).abs().max()),float((w[4]/1e5-1).abs().max())*348,float(w[1:4].abs().max())*.348)
d=torch.zeros_like(u0); gen=torch.Generator().manual_seed(12); r=torch.randn(1,1 if uni else nc,48,dtype=d.dtype,generator=gen).expand(1,nc,48)
d[1]=5e-5*r*u0[R3].sum(0); d*=1e-3/norm(u0+d); G=[]
for n in range(70):
    s=init(prim(u0+d)[0]); step(m,s,0,dt,n+1); d=s[0]['hydro_u'][sl]-u0; x=norm(u0+d); G.append(x/1e-3); d*=1e-3/x
l=np.log(G[-20:]); v=prim(u0+d)[0]; 
print(f"\nRES ncol {nc} g {g:g} uniform {uni} y {yl}: growth {math.exp(l.mean()):.4f} [{math.exp(l.min()):.4f},{math.exp(l.max()):.4f}] dT {float((prim(u0+d)[1]-348).abs().max()):.1e} |v1| {float(v[1].abs().max()):.1e} |v2| {float(v[2].abs().max()):.1e}",flush=True)
```

`cmp.py`

```python
import torch
for h,dt in (('h10',10),('h60',60)):
    X={k:torch.load(f'out/{h}_{k}.pt') for k in ('R0','R1','a','b','c','ref')}; T={k:v['T'] for k,v in X.items()}; Y={k:v['Y'] for k,v in X.items()}
    mx=lambda d:d.abs().amax((1,2,3)); rms=lambda d:d.square().mean((1,2,3)).sqrt()
    n=len(T['b'])-1; q=n//4
    for k,r in (('a','R0'),('b','R1'),('c','R1')):
        D=mx(T[k]-T[r]); E=rms(T[k]-T[r]); y=mx(Y[k]-Y[r]); print(f'RES {dt}s {k}: D* {D.max():.4f} at step {int(D.argmax())}, D(10) {D[10]:.4f} D(50) {D[50]:.4f} D(100) {D[100]:.4f} final {D[-1]:.4f}, rms final {E[-1]:.4f}, y final {y[-1]:.2e}; sat last/prev quarter {D[-q:].max()/D[-2*q:-q].max():.4f}; argmax cell {int((T[k]-T[r])[-1].abs().argmax())%48}')
    D=mx(T['b']-T['c']); print(f'RES {dt}s |b-c| max {D.max():.4f} final {D[-1]:.4f}')
    for k in ('R0','R1','a','b','c'):
        d=T[k]-T['ref']; print(f'RES {dt}s vs refined(dt/4, filter off, key on) {k}: final max {mx(d)[-1]:.4f} rms {rms(d)[-1]:.5f}; run-max {mx(d).max():.3f}; mean over run rms {rms(d).mean():.5f}')
```

`ref.py`

```python
import torch
L=lambda f:torch.load(f'out/{f}.pt')['T']
rms=lambda d:d.square().mean((1,2,3)).sqrt()
for h in ('h10','h60'):
    X={k:L(f'{h}_{k}') for k in ('R1','b','c')}; A={k:L(f'{h}_{k}') for k in ('ref','ref8','off8')}; A['rich']=2*A['ref8']-A['ref']
    print('RES',h,'refs apart (final rms): dt/4-dt/8 %.4f, key on-off at dt/8 %.4f'%(rms(A['ref']-A['ref8'])[-1],rms(A['ref8']-A['off8'])[-1]))
    for r in A: e={k:float(rms(X[k]-A[r])[-1]) for k in X}; print('RES',h,'against',r,{k:round(v,5) for k,v in e.items()},'c/b %.4f'%(e['c']/e['b']))
```
