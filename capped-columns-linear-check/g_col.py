"""Columns taken from the published day-9 state, and the local one-step matrix on a gnomonic cell.
Cell: widths w1,w2 along the panel axes, sine s of the angle between them, face normals n1,n2 (Cartesian).
Flat rhombus finite volume: divergence factor 1/(w_d s), pressure pushes along n_d."""
import os
for _k in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ.setdefault(_k,"1")
import sys
import numpy as np, rc_base
from rc_hand import Col,RK,GAM,G1,strength,radius,FACE,MU
from rc_face import mk
R0=6371342.+15000.; N=48; DA=np.pi/2/N
lat_=None
def lats():
    c=np.load('../dl/x_filt/filt_1.5/coords.npz'); return np.array([np.degrees(c[f'b{b}_lat'][3:-3,3:-3]) for b in range(6)])
def column(lo=0,hi=90,**k):
    """horizontal-mean T of the day-9 state between latitudes; rebalanced discretely at rest"""
    C=np.load('q_ctl.npy',mmap_mode='r'); la=np.abs(lats()); m=(la>=lo)&(la<=hi); _,_,A,_,_,_=geom(grid=True); w=np.broadcast_to(A,la.shape)[m]
    Tm=(np.asarray(C[0,4])[m]*w[:,None]).sum(0)/w.sum(); old=rc_base.jw_T; rc_base.jw_T=lambda z:Tm
    try: b=mk('jw06',**k)
    finally: rc_base.jw_T=old
    if os.environ.get('PFIX')=='1':   # added in the real-cell follow-up: rescale to the day-9 mean pressure (the balance puts 1000 hPa at the lowest cell)
        P=(np.asarray(C[0,3])[m]*w[:,None]).sum(0)/w.sum(); f=(P/b['p']).mean()
        for k_ in('rho','p','psf'): b[k_]=b[k_]*f
        b['rhoface']=tuple(x*f for x in b['rhoface'])
    return b
def geom(a=0.,b=0.,grid=False,rad=6371342.+15000.):
    """w1,w2,area,sin,n1,n2 at panel angles a (x2), b (x3); n in an orthonormal tangent frame with e1 along x2"""
    if grid:
        g=(np.arange(N)+.5)*DA-np.pi/4; a,b=g[None,:],g[:,None]
    X,Y=np.tan(a),np.tan(b); d=1+X*X+Y*Y; C,D=np.sqrt(1+X*X),np.sqrt(1+Y*Y)
    w1=rad*DA*C*C*D/d; w2=rad*DA*D*D*C/d; cs=-X*Y/(C*D); s=np.sqrt(d)/(C*D)
    return w1,w2,w1*w2*s,s,cs,None
def local_L(C,w1,w2,s,cs,tx,ty,Lz=True):
    """L such that dU/dt=L U on (rho,m1,m_e1,m_e2,E); e1 along x2, e2 orthogonal. face normals n1=(s,-cs), n2=(0,1)"""
    N_=C.N; b=C.b; Z=0.; L=C.Lz.astype(complex).copy() if Lz else np.zeros((5*N_,5*N_),complex)
    for wd,n,th in((w1,(s,-cs),tx),(w2,(0.,1.),ty)):
        if th==0: continue
        H=C.horiz(wd*s,th,0.)            # orthogonal operator acting on normal momentum in slot 2
        Q=np.zeros((5*N_,5*N_)); k=np.arange(N_)
        for r in(0,1,4): Q[r*N_+k,r*N_+k]=1
        Q[2*N_+k,2*N_+k]=n[0]; Q[2*N_+k,3*N_+k]=n[1]       # normal momentum from (e1,e2)
        P=np.zeros_like(Q)
        for r in(0,1,4): P[r*N_+k,r*N_+k]=1
        P[2*N_+k,2*N_+k]=n[0]; P[3*N_+k,2*N_+k]=n[1]       # back along the normal
        L+=P@H@Q
    return L
def local_step(C,dt,a,w1,w2,s,cs,tx,ty,vic=True):
    w=C.scale(); L=dt*local_L(C,w1,w2,s,cs,tx,ty); L=L*w[None,:]/w[:,None]
    if getattr(C,'_k',None)!=dt: C._V2=[C.vic(k[2]*dt)*w[None,:]/w[:,None] for k in RK]; C._k=dt
    F=C.filt(a,tx,ty)*w[None,:]/w[:,None]; I=np.eye(5*C.N); M=I
    for q,(w0,w1_,w2_) in enumerate(RK): M=w0*I+(w1_*I+w2_*(F@(C._V2[q]@L if vic else L)))@M
    return M
