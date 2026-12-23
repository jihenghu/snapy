"""r97.py out nproc mode : same model as the 567 run (run.py), on the selected columns of the 0.5e-5 set. mode ref10 = the 567 at 10 cells. n = row in the source file."""
import sys
import run; from run import *
m=sys.argv[3]; SEL=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sel.npy'))
if m!='ref10':
    a=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','day6_capped_thr05_profiles.npz'),allow_pickle=False); run.X=X={k:a[k] for k in a.files}
    run.RTC=X['p'].astype(float)/X['rho'].astype(float); run.P0C=X['p'][:,0].astype(float)
LG=(8.,10.,12.,16.)
P_={'corner':[(l,q) for l in LAM+LG for q in(0,45,105,135)],'own':[(2.25,15),(2.51,15),(2.51,75),(3.99,45),(6.,45),(6.,135)]+[(l,q) for l in LG for q in(45,135)],
 'near':[(l,q) for l in(2.25,2.51,3.25,3.99,4.75,5.5,6.,8.,9.,10.,11.,12.) for q in(0,15,30,45,105,120,135)],'ref10':[(10.,45),(10.,135)]}[m]
def go2(n):
    C=run.col(n); p=run.geo(n,'own' if m=='own' else 'corner'); return dict(n=int(n),r={'%.0f'%S[1]:[[l,q]+pt(C,S,p,l,q) for l,q in P_] for S in S3})
if __name__=='__main__':
    N=range(567) if m=='ref10' else SEL
    if m=='near':
        R=[json.loads(l) for l in open('corner.jsonl')]; k=lambda f:[x['n'] for x in sorted(R,key=lambda x:-max(e[2] for e in x['r']['1235'] if f(e[0])))[:14]]; N=sorted(set(k(lambda l:l<=6))|set(k(lambda l:l>6)))
    out=sys.argv[1]; done={json.loads(l)['n'] for l in open(out)} if os.path.exists(out) else set()
    with Pool(int(sys.argv[2])) as P, open(out,'a') as f:
        for o in P.imap_unordered(go2,[n for n in N if n not in done]): f.write(json.dumps(o)+'\n'); f.flush()
