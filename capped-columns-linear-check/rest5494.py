"""rest5494.py out nproc stage : columns of the 0.5e-5 set (553c6777) that are not in the 567 and not among the 97 at 14+ levels. Panel-corner cell, run.LAM x (0,45,105,135) degrees, S3.
stage a = the points that held a band maximum in the earlier 664 columns; b = all remaining points; ref = every point on 6 of the 97 already run; near = 15-degree directions, and own = the column's own cell shape, for the columns closest to growth (closest.json, written by anarest.py). One line per column, finished columns are skipped."""
import sys; from quick import *; import run
from collections import Counter
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data',''); out,m=sys.argv[1],sys.argv[3]
a_=np.load(W+'day6_capped_thr05_profiles.npz',allow_pickle=False); b_=np.load(W+'day6_capped_profiles.npz',allow_pickle=False)
K=set(zip(b_['j'].tolist(),b_['i'].tolist())); KJ=list(zip(a_['j'].tolist(),a_['i'].tolist())); S97={n for n,k in enumerate(KJ) if a_['depth'][n]>=14 and k not in K}; ALL=[n for n,k in enumerate(zip(a_['j'].tolist(),a_['i'].tolist())) if k not in K and n not in S97]
run.X=X={k:a_[k] for k in a_.files}; run.RTC=X['p'].astype(float)/X['rho'].astype(float); run.P0C=X['p'][:,0].astype(float)
BANDS=((2,2.5),(2.5,4),(4,6)); FULL=[(l,q) for l in LAM for q in(0,45,105,135)]
A=[(2.,105),(2.25,105),(2.49,45),(2.49,105),(2.51,105),(3.,105),(3.5,45),(3.5,105),(3.99,45),(3.99,105),(3.99,135),(4.01,45),(4.01,105),(4.5,45),(5.,45),(6.,45),(6.,135)]     # points that held a band maximum in the 567 and the 97
PT={'a':A,'b':[k for k in FULL if k not in A],'ref':FULL,'near':[(l,q) for l in(2.25,2.51,3.25,3.99,4.75,5.5,6.) for q in(0,15,30,45,60,75,90,105,120,135,150,165)],'own':FULL}[m]
run.fast.fstep=qstep
def one(n):
    C=run.col(n); p=run.geo(n,'own' if m=='own' else 'corner'); return dict(n=int(n),r={'%.0f'%S[1]:[[l,q]+run.pt(C,S,p,l,q) for l,q in PT] for S in S3})
if __name__=='__main__':
    print('columns',len(ALL),'of',len(a_['depth']),'| in 567:',sum(k in K for k in zip(a_['j'].tolist(),a_['i'].tolist())),'| the 97:',len(S97),'| depths',dict(sorted(Counter(a_['depth'][ALL].tolist()).items())),'| stage',m,len(PT),'points',PT if m=='a' else '',flush=True)
    N=sorted(S97)[::17] if m=='ref' else json.load(open('closest.json')) if m in('near','own') else np.random.default_rng(1).permutation(ALL).tolist(); done={json.loads(l)['n'] for l in open(out)} if os.path.exists(out) else set()
    with Pool(int(sys.argv[2])) as P, open(out,'a') as f:
        for o in P.imap_unordered(one,[n for n in N if n not in done]): f.write(json.dumps(o)+'\n'); f.flush()
    print('DONE',m,flush=True)
