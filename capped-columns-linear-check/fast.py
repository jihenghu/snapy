"""fast.py: same one-step matrix as g_col.local_step, with the index/block products done by slicing. Checked against the original in fcheck()."""
from cap import *
def fL(C,p,tx,ty):
    w1,w2,s,cs=p; n=C.N; L=C.Lz.astype(complex)
    S=[slice(i*n,(i+1)*n) for i in range(5)]
    for wd,(a,b),th in((w1,(s,-cs),tx),(w2,(0.,1.),ty)):
        if th==0: continue
        H=C.horiz(wd*s,th,0.)
        A=H.copy(); A[:,S[3]]=H[:,S[2]]*b; A[:,S[2]]=H[:,S[2]]*a          # H@Q (columns)
        B=A.copy(); B[S[3]]=A[S[2]]*b; B[S[2]]=A[S[2]]*a                    # P@ (rows)
        L+=B
    return L
def fstep(C,dt,a,p,tx,ty):
    w=C.scale(); r=w[None,:]/w[:,None]; L=dt*fL(C,p,tx,ty)*r
    if getattr(C,'_k',None)!=dt: C._V2=[C.vic(k[2]*dt)*r for k in RK]; C._k=dt
    F=C.filt(a,tx,ty)*r; I=np.eye(5*C.N); M=I
    Fd=np.count_nonzero(F-np.diag(np.diag(F)))==0
    for q,(w0,w1_,w2_) in enumerate(RK):
        X=(C._V2[q]@L.real)+1j*(C._V2[q]@L.imag) if not np.iscomplexobj(C._V2[q]) else C._V2[q]@L
        X=np.diag(F)[:,None]*X if Fd else F@X
        X=w2_*X; X[np.arange(5*C.N),np.arange(5*C.N)]+=w1_
        M=w0*I+(X@M if q else X)
    return M
if __name__=='__main__':
    import time; b=bc(capcol(20,2.74e-5)); C=Col(b,path='scan'); C2=Col(b,path='scan')
    for c in CELLS:
        for a,dt in((strength(1.35),1235.),(0.,412.)):
            for tx,ty in((1.1,.9),(1.5,0.),(-1.,1.2)):
                p=cell(c); A=local_step(C,dt,a,*p,tx,ty); t=time.time(); B=fstep(C2,dt,a,p,tx,ty); print(c,dt,tx,ty,'max diff %.1e'%abs(A-B).max(),'max %.1f'%abs(A).max(),'t %.3f'%(time.time()-t))
