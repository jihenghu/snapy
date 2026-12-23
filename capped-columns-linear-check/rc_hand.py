"""Hand-assembled one-step matrix of the linearised snapy stage (path A).
Unknowns per wavenumber: delta(rho,m1,m2,m3,E) on N levels, m1 vertical.
Every operator is written from the analytic first variation of the kernels."""
import numpy as np, scipy.linalg as sl
from rc_base import GAM,CP5P,CP5M,pref_rows,scan
G1=GAM-1
RK=((0.,1.,1.),(.75,.25,.25),(1/3,2/3,2/3))      # pyharp rk3 (wght0,wght1,wght2)
MU=9/64

def strength(cfl,c0=.7):
    return 0. if cfl<=c0 else (1-(c0/cfl)**2)/(1-(c0/1.8)**2)

FACE={'cp5':CP5P,'cp3':np.array([0,-1/6,5/6,1/3,0])[[0,1,2,3,4]],'dc':np.array([0,0,1.,0,0])}

class Col:
    """vertical operators. opts: path scan|static, wall mirror|zerograd,
    work full|face|cell, vic full|nowork, cov bool, vrec/hrec cp5|cp3|dc"""
    def __init__(s,b,path='scan',cov=True,work='full',vicwork=True,vicgrav=True,vrec='cp5',hrec='cp5',
                 periodic=False,g_dyn=None):
        s.b=b; N=s.N=b['N']; dz=s.dz=b['dz']; g=s.g=b['g']; s.hrec=hrec; s.periodic=periodic
        rho,p,psf,c=b['rho'],b['p'],b['psf'],b['c']
        ng=3; M=N+6
        up=FACE[vrec]; lo=up[::-1]
        PL=np.zeros((N+1,M)); PR=np.zeros((N+1,M))   # face j between cells j-1 and j
        for j in range(N+1):
            i=j-1+ng; PL[j,i-2:i+3]=up
            i=j+ng;   PR[j,i-2:i+3]=lo
        Ee=np.zeros((M,N)); Eo=np.zeros((M,N)); 
        for i in range(M):
            k=i-ng
            if periodic: Ee[i,k%N]=Eo[i,k%N]=1; continue
            if k<0: Ee[i,-k-1]=1; Eo[i,-k-1]=-1
            elif k>=N: Ee[i,2*N-1-k]=1; Eo[i,2*N-1-k]=-1
            else: Ee[i,k]=Eo[i,k]=1
        I=np.eye(N)
        # face pressure of the reference and the reconstructed departure q
        if path=='scan' and g>0:
            x=g*dz*rho[-1]/(2*p[-1]); ex=np.exp(-x)
            Fr=np.zeros((N+1,N)); Fp=np.zeros((N+1,N))
            Fp[:,-1]=ex*(1+x); Fr[:,-1]=-ex*g*dz/2
            for j in range(N): Fr[j,j:]+=g*dz
            A=pref_rows(N)
            Qp=Ee@(I-A@Fp); Qr=Ee@(-A@Fr); grav_net=False   # scan cancels g*rho exactly
        else:
            Fr=Fp=np.zeros((N+1,N)); Qp=Ee.copy(); Qr=np.zeros((M,N)); grav_net=True
            if path=='static' and g>0:
                Rg=np.zeros((M,N)); Rg[ng:ng+N]=I
                Qp=np.zeros((M,N)); Qp[ng:ng+N]=I
                for f in(0,1):
                    sg=1 if f else -1; b0=ng+N-1 if f else ng; b1=b0-sg
                    for k in range(1,ng+1): Rg[b0+sg*k]=Rg[b0]+k*(Rg[b0]-Rg[b1])
                    for k in range(1,ng+1):
                        gk,gp=b0+sg*k,b0+sg*(k-1)
                        Qp[gk]=Qp[gp]; Qr[gk]=Qr[gp]-g*.5*sg*(Rg[gk]+Rg[gp])*dz
        # face impedance, density
        rl=rr=np.r_[rho[0],.5*(rho[1:]+rho[:-1]),rho[-1]] if not periodic else np.full(N+1,rho[0])
        if 'rhoface' in b and path=='scan': rl,rr=b['rhoface']
        ZL=np.sqrt(GAM*psf*rl); ZR=np.sqrt(GAM*psf*rr); Zs=ZL+ZR
        rf=.5*(rl+rr); hf=GAM/G1*psf
        Vr=np.zeros((N+1,N)); 
        U=Eo/rho
        aP=(PL-PR)/Zs[:,None]; aU=(ZL[:,None]*PL+ZR[:,None]*PR)/Zs[:,None]
        cP=(ZL[:,None]*PR+ZR[:,None]*PL)/Zs[:,None]; cU=(ZL*ZR/Zs)[:,None]*(PL-PR)
        s.am=dict(p=aP@Qp,r=aP@Qr,m=aU@U); s.cp=dict(p=cP@Qp,r=cP@Qr,m=cU@U)
        if not periodic:
            for d in s.am.values(): d[0]=0; d[-1]=0        # register walls: only momentum rows free
        D=(np.eye(N+1)[1:]-np.eye(N+1)[:-1])/dz            # face difference
        Av=.5*(np.eye(N+1)[1:]+np.eye(N+1)[:-1])
        # corrected-PE slope (centroid_slope_stencil)
        S=np.zeros((N,N))
        for i in range(N):
            if periodic: S[i,(i+1)%N]+=.5/dz; S[i,(i-1)%N]-=.5/dz
            elif i==0: S[0,:3]=np.array([-1.5,2,-.5])/dz
            elif i==N-1: S[i,-3:]=np.array([.5,-2,1.5])/dz
            else: S[i,i+1]=.5/dz; S[i,i-1]=-.5/dz
        s.K=-g*dz*dz/12*S if work=='full' else 0*S
        s.Kv=s.K if vicwork else 0*S
        L=np.zeros((5,5),object)
        col={'r':0,'m':1,'p':4}; s.Lz=np.zeros((5*N,5*N))
        def put(rw,cl,X): s.Lz[rw*N:(rw+1)*N,cl*N:(cl+1)*N]+=X
        for k,cl in col.items():
            f=(G1 if k=='p' else 1.)
            Fm=rf[:,None]*s.am[k]*f
            put(0,cl,-D@Fm); put(1,cl,-D@(s.cp[k]*f))
            put(4,cl,-D@(hf[:,None]*s.am[k]*f))
            if work!='cell': put(4,cl,-g*(Av@Fm)+s.K@(-D@Fm))
        if work=='cell': put(4,1,-g*I)
        if grav_net: put(1,0,-g*I)
        # horizontal pieces
        s.cov=np.zeros((N,N))
        if cov and path!='static' and g>=0:
            h=GAM/G1*p/rho
            d1=np.zeros((N,N))
            for i in range(N):
                a=(i-1)%N if periodic else max(i-1,0); e=(i+1)%N if periodic else min(i+1,N-1)
                d1[i,e]+=.5/dz; d1[i,a]-=.5/dz
            s.cov=np.diag(dz*dz/12*rho*(d1@h))@d1
        s._vicJ(vicgrav,work)
    def _vicJ(s,vicgrav,work):
        """J of vic_assemble_impl.h at rest on (rho,m1,E); 1/dt terms separate"""
        b=s.b;N=s.N;dz=s.dz;grav=-s.g if vicgrav else 0.
        rho,p=b['rho'],b['p']
        def jac(i): 
            A=np.zeros((3,3)); A[0,1]=1; A[1,2]=G1; A[2,1]=GAM/G1*p[i]/rho[i]; return A
        def absA(i,j):   # Roe face between i and j
            sl_,sr=np.sqrt(rho[i]),np.sqrt(rho[j])
            hp=GAM/G1*(p[i]/sl_+p[j]/sr)/(sl_+sr); cs=np.sqrt(G1*hp)
            A=np.zeros((3,3)); A[0,2]=cs/hp; A[1,1]=cs; A[2,2]=cs; return A
        J=np.zeros((3*N,3*N)); per=s.periodic
        ix=lambda i:np.array([i,N+i,2*N+i]); Bnd=np.diag([1.,-1,1])
        Phi=np.zeros((3,3)); Phi[1,0]=grav; Phi[2,1]=grav
        wk=grav if work!='cell' else 0.
        for i in range(N):
            im=(i-1)%N if per else max(i-1,0); ip=(i+1)%N if per else min(i+1,N-1)
            Am,Ap=absA(im,i),absA(i,ip); h=.5/dz
            a=(Am+Ap)*h-Phi; bb=-(Am+jac(im))*h; cc=-(Ap-jac(ip))*h
            if work!='cell':
                a[2]-=wk*.25*(Ap[0]-Am[0]); bb[2]-=wk*.25*Am[0]; cc[2]+=wk*.25*Ap[0]
                a[2,1]+=wk*.5; bb[2,1]-=wk*.25; cc[2,1]-=wk*.25
            if not per and i==0: a=a+bb@Bnd; bb=None
            if not per and i==N-1: a=a+cc@Bnd; cc=None
            J[np.ix_(ix(i),ix(i))]+=a
            if bb is not None: J[np.ix_(ix(i),ix(im))]+=bb
            if cc is not None: J[np.ix_(ix(i),ix(ip))]+=cc
        s.J=J
        T=np.eye(3*N); T[2*N:,:N]-=s.Kv       # (E - K rho)/dt on both sides
        s.T=T
    def vic(s,bdt):
        """map explicit increment -> solved increment, 5N"""
        N=s.N; X=np.linalg.solve(s.T/bdt+s.J,s.T/bdt)
        V=np.eye(5*N); k=np.r_[0:2*N,4*N:5*N]; V[np.ix_(k,k)]=X
        return V
    def horiz(s,dx,tx,ty):
        N=s.N;b=s.b;rho,p,c=b['rho'],b['p'],b['c']; Z=rho*c; I=np.eye(N)
        H=np.zeros((5*N,5*N),complex); up=FACE[s.hrec]; k=np.arange(-2,3)
        for v,th in((2,tx),(3,ty)):
            l=np.sum(up*np.exp(1j*k*th)); r=np.sum(up[::-1]*np.exp(1j*(k+1)*th))
            d=(1-np.exp(-1j*th))/dx
            if th==0: continue
            aP,aU=(l-r)/(2*Z),(l+r)/2/rho; cP,cU=(l+r)/2,Z/2*(l-r)/rho
            hs=GAM/G1*p
            def put(rw,cl,X): H[rw*N:(rw+1)*N,cl*N:(cl+1)*N]-=d*X
            put(0,4,np.diag(rho*aP*G1)); put(0,v,np.diag(rho*aU))
            put(4,4,np.diag(hs*aP*G1)); put(4,v,np.diag(hs*aU)+s.cov@np.diag((l+r)/2/rho))
            put(v,4,cP*G1*I); put(v,v,np.diag(cU))
        return H
    def filt(s,a,tx,ty,mode='h',dv=None):
        """horizontal (VIC) or full 3D filter. mode 'h': 1+a(T-1) on dE."""
        N=s.N;b=s.b; F=np.eye(5*N,dtype=complex)
        if a==0: return F
        q=1-4*MU*(np.sin(tx/2)**2+np.sin(ty/2)**2)
        H=GAM/G1*b['p']/b['rho']
        if mode=='h':
            S=a*.9*(q**4-1); F[4*N:,4*N:]+=S*np.eye(N); F[:N,4*N:]+=np.diag(S/H)
            return F
        # 3D: Q includes the wall-mirrored vertical neighbours
        N=s.N; Lap=np.zeros((N,N)); pairs=[]
        for i in range(N):
            for e in(-1,1):
                j=i+e
                if s.periodic: j%=N
                elif j<0 or j>=N: continue        # mirrored partner = itself, zero difference
                Lap[i,j]+=1; Lap[i,i]-=1; pairs.append((i,j,e))
        Q=q*np.eye(N)+MU*Lap; g3=np.linalg.inv(np.eye(N)) ; g_=np.eye(N)
        for _ in range(3): g_=np.eye(N)+Q@g_
        R=np.diag(1/H)            # r from dE
        gr=g_@R; w=.9*MU*a
        dm=(q-1)/MU*w*gr; dE=np.diag(H)@dm; dM=dm.copy(); 
        for i,j,e in pairs:
            f=w*(gr[j]-gr[i]); dM[i]+=f; dE[i]+=f*(.5*(H[i]+H[j])+.5*s.g*e*s.dz)
        dE=dE+s.K@dM
        F[4*N:,4*N:]+=dE; F[:N,4*N:]+=dM
        return F
    def scale(s):
        b=s.b; r=np.sqrt(b['rho']); return np.r_[r/b['c'],r,r,r,r*b['c']]
    def step(s,cfl,tx,ty,filt=None,vic=True,scfl=None,poly=False):
        """one full RK3 step. filt: strength a (None: ramp from cfl)."""
        b=s.b; dx=b['dx']; dt=(scfl or cfl)*dx/b['c'].max()
        a=strength(cfl) if filt is None else filt
        w=s.scale(); L=dt*(s.Lz+s.horiz(dx,tx,ty)); L=L*w[None,:]/w[:,None]
        key=dt
        if vic and getattr(s,'_vk',None)!=key:
            s._V=[s.vic(k[2]*dt)*w[None,:]/w[:,None] for k in RK]; s._vk=key
        F=s.filt(a,tx,ty,'h' if vic else '3')*w[None,:]/w[:,None]
        I=np.eye(5*s.N); M=I
        for q,(w0,w1,w2) in enumerate(RK):
            Dq=F@(s._V[q]@L if vic else L)
            M=w0*I+(w1*I+w2*Dq)@M
        return M
def radius(M): return np.abs(sl.eigvals(M,overwrite_a=False,check_finite=False)).max()
