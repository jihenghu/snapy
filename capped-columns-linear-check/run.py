"""run.py out nproc mode : linear filter/solve model on each of the 567 published profiles as given (p/rho at all 100 levels, own bottom pressure). Checkpointed."""
import sys,os,json
import fast; from cap import *
from multiprocessing import Pool
_d=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','day6_capped_profiles.npz'),allow_pickle=False); X={k:_d[k] for k in _d.files}
RTC=X['p'].astype(float)/X['rho'].astype(float); P0C=X['p'][:,0].astype(float)
S3=((1.35,1188.),(1.35,1235.),(0.,412.)); LAM=(2.,2.25,2.49,2.51,3.,3.5,3.99,4.01,4.5,5.,6.); r_=R1+150e3
def geo(n,cell_):
    if cell_=='own': j,k=int(X['i'][n])%48,int(X['j'][n])%48; return (r_*w2[k,j],r_*w3[k,j],sn[k,j],cs[k,j])
    return cell(cell_)
def col(n,path='scan'): return Col(base(RTC[n],None,P0C[n]),path=path)
def pt(C,S,p,l,q):
    a=strength(S[0]) if S[0] else 0.; w=np.linalg.eigvals(fast.fstep(C,S[1],a,p,2*np.pi/l*np.cos(np.radians(q)),2*np.pi/l*np.sin(np.radians(q)))); f=abs(np.angle(w))/S[1]
    o=f>1e-5; s=(f>1e-7)&~o; e=f<=1e-7; g=lambda m:float(100*(abs(w[m]).max()-1)) if m.any() else -99.
    i=np.where(o,abs(w),0).argmax(); return [g(o),float(2*np.pi/f[i]/3600),g(e),g(s)]     # wave, its period h, real, very slow pair
def go(j):
    n,ce,lams,dirs=j; C=col(n); p=geo(n,ce); return dict(n=n,cell=ce,r={'%.0f'%S[1]:[[l,q]+pt(C,S,p,l,q) for l in lams for q in dirs] for S in S3})
if __name__=='__main__':
    m=sys.argv[3]; L,D={'probe':((3.99,5.,6.),(45,)),'corner':(LAM,(0,45,105,135)),'own':((2.25,2.51,3.99,4.01,5.,6.),(15,45,105,135))}[m]; ce='own' if m=='own' else 'corner'
    out=sys.argv[1]; done={json.loads(l)['n'] for l in open(out)} if os.path.exists(out) else set(); J=[(n,ce,L,D) for n in range(567) if n not in done]
    with Pool(int(sys.argv[2])) as P, open(out,'a') as f:
        for o in P.imap_unordered(go,J): f.write(json.dumps(o)+'\n'); f.flush()
