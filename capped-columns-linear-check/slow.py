"""periods of every growing non-real mode (no cut-off), and where the real growing mode sits, for selected columns"""
from run import *
D=X['depth']; Nn=X['N2']*1e5
def h(j):
    n,l,q=j; o=[]
    C=col(n); p=cell('corner'); k=(2*np.pi/l*np.cos(np.radians(q)),2*np.pi/l*np.sin(np.radians(q)))
    for S in S3:
        w,v=sl.eig(fast.fstep(C,S[1],strength(S[0]) if S[0] else 0.,p,*k)); f=abs(np.angle(w))/S[1]; m=(abs(w)>1+1e-6)&(f>1e-7); i=abs(w).argmax(); W=abs(v[100:200,i])
        o.append('%.0f s: growing pairs n=%d shortest period %.0f h fastest %.4f%% (P %.0f h); top real %.3f%%, w peak level %d (N2 there %.2f)'%(S[1],m.sum(),(2*np.pi/f[m]/3600).min() if m.any() else 0,100*(abs(w[m]).max()-1) if m.any() else 0,2*np.pi/f[m][abs(w[m]).argmax()]/3600 if m.any() else 0,100*(abs(w[i])-1),W.argmax(),Nn[n,W.argmax()]))
    return n,l,q,o
if __name__=='__main__':
    J=[(n,l,q) for n in(544,192,244,62) for l,q in((6.,45),(3.,105))]
    with Pool(4) as P:
        for r in P.imap(h,J): print(r[0],'depth',D[r[0]],r[1],r[2],*r[3],sep='\n   ',flush=True)
    R={x['n']:x for x in map(json.loads,open('corner.jsonl'))}; g=np.array([max(e[4] for e in R[n]['r']['1235']) for n in range(567)]); m=Nn[:,1:98].min(1)
    print('corr rank growth vs min N2',np.corrcoef(np.argsort(np.argsort(g)),np.argsort(np.argsort(m)))[0,1],'columns with a layer N2<0:',(m<0).sum(),'min N2 range',m.min(),m.max())
