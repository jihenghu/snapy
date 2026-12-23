"""quick.py : fast.fstep with the zero blocks skipped (same operations, same matrix); test compares both builds and their eigenvalues"""
from run import *; import scipy.sparse as sp, scipy.linalg as sl
from scipy.linalg.blas import zgemm,dgemm
def qstep(C,dt,a,p,tx,ty):
    n5=5*C.N; w=C.scale(); r=w[None,:]/w[:,None]; L=sp.csc_matrix(dt*fast.fL(C,p,tx,ty)*r)
    if getattr(C,'_k',None)!=dt: C._V2=[C.vic(k[2]*dt)*r for k in fast.RK]; C._VT=[np.asfortranarray(v.T) for v in C._V2]; C._k=dt
    F=C.filt(a,tx,ty)*r; d=np.arange(n5); Fd=np.count_nonzero(F-np.diag(np.diag(F)))==0; Fs=None if Fd else sp.csr_matrix(F); M=None
    for q,(w0,w1_,w2_) in enumerate(fast.RK):
        X=(L.T@C._VT[q]).T                       # V2 @ L with L sparse
        X=np.diag(F)[:,None]*X if Fd else Fs@X
        X=w2_*X; X[d,d]+=w1_
        if q: X=zgemm(1.,X,M)
        X[d,d]+=w0; M=X
    return M
if __name__=='__main__':
    import time
    for n in(341,20):
        C,D=col(n),col(n)
        for S in S3:
            for l,q in((2.,0),(6.,45),(3.5,105)):
                a=strength(S[0]) if S[0] else 0.; g=(2*np.pi/l*np.cos(np.radians(q)),2*np.pi/l*np.sin(np.radians(q))); p=geo(n,'corner')
                A=fast.fstep(C,S[1],a,p,*g); qstep(D,S[1],a,p,*g); t=time.time(); B=qstep(D,S[1],a,p,*g); t=time.time()-t
                u=np.sort_complex(np.linalg.eigvals(A)); v=np.linalg.eigvals(B); print(n,S[1],l,q,'max diff %.1e of %.1f, spectrum distance %.1e, build %.3f s'%(abs(A-B).max(),abs(A).max(),max(abs(v-x).min() for x in u),t),'L nnz',np.count_nonzero(B))
