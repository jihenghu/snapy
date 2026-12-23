"""Path B: nonlinear transcription of the snapy kernels on a doubly periodic
block (default FP64 total-state path), differentiated numerically.
State U: (5, ..., ny, nx, N) = rho,m1,m2,m3,E. Shares only the grid/base file with
path A; nothing here is linearised by hand."""
import numpy as np
from rc_base import GAM,W6,W6E
G1=GAM-1; NG=3
CM=np.array([-1/20,9/20,47/60,-13/60,1/30]); CPL=CM[::-1]
ROWS=np.array([[-1/6,5/6,1/3,0,0],[0,1/3,5/6,-1/6,0],[0,0,11/6,-7/6,1/3],[1,-2,1,0,0],[1,-4,3,0,0],
 [0,1,-2,1,0],[0,-1,0,1,0],[0,0,1,-2,1],[0,0,3,-4,1.]]); DW=np.array([.3,.6,.1])
def sten(q,c,ax):   # c[k]*q[i-2+k], valid for periodic/rolled axis
    return sum(c[k]*np.roll(q,2-k,ax) for k in range(5) if c[k]!=0)
def weno(q,ax,plus,kind):
    rows=ROWS[:,::-1] if plus else ROWS
    v=[sten(q,r,ax) for r in rows]
    be=[13/12*v[3+2*m]**2+.25*v[4+2*m]**2 for m in range(3)]
    if kind=='weno5': al=[DW[m]/(be[m]+1e-6)**2 for m in range(3)]
    else:
        tau=np.abs(be[0]-be[2]); al=[DW[m]*(1+(tau/(be[m]+1e-42))**2) for m in range(3)]
    return sum(a*x for a,x in zip(al,v[:3]))/sum(al)
def faces(q,ax,kind):
    """(L,R) states at the lower face of each cell"""
    if kind=='cp5': m,p=sten(q,CM,ax),sten(q,CPL,ax)
    else: m,p=weno(q,ax,False,kind),weno(q,ax,True,kind)
    return np.roll(p,1,ax),m
def hllc(L,R,iv):
    """L,R: rho,u1,u2,u3,p ; hllc_impl FP64, dry, no background"""
    tiny=1e-10; rl,rr,ul,ur,pl,pr=L[0],R[0],L[iv],R[iv],L[4],R[4]
    cl,cr=np.sqrt(GAM*pl/rl),np.sqrt(GAM*pr/rr)
    el=pl/G1+.5*rl*(L[1]**2+L[2]**2+L[3]**2); er=pr/G1+.5*rr*(R[1]**2+R[2]**2+R[3]**2)
    pm=.5*(pl+pr+(ul-ur)*.5*(rl+rr)*.5*(cl+cr))
    ql=np.where(pm<=pl,1.,np.sqrt(1+(GAM+1)/(2*GAM)*np.maximum(pm/pl-1,0)))
    qr=np.where(pm<=pr,1.,np.sqrt(1+(GAM+1)/(2*GAM)*np.maximum(pm/pr-1,0)))
    al,ar=ul-cl*ql,ur+cr*qr; bp=np.where(ar>0,ar,tiny); bm=np.where(al<0,al,-tiny)
    vl,vr=ul-al,ur-ar; tl,tr=pl+vl*rl*ul,pr+vr*rr*ur; ml,mr=rl*vl,-rr*vr
    am=(tl-tr)/(ml+mr); cp=np.maximum((ml*tr+mr*tl)/(ml+mr),0)
    vl,vr=ul-bm,ur-bp; s=am>=0
    sl=np.where(s,am/(am-bm),0); sr=np.where(s,0,-am/(bp-am)); sm=np.where(s,-bm/(am-bm),bp/(bp-am))
    F=np.empty_like(L); F[0]=sl*rl*vl+sr*rr*vr
    for v in(1,2,3):
        F[v]=sl*rl*L[v]*vl+sr*rr*R[v]*vr
    F[iv]+=sl*pl+sr*pr+sm*cp
    F[4]=sl*(el*vl+pl*ul)+sr*(er*vr+pr*ur)+sm*cp*am
    return F
def reference(rho,p,g,dz):
    """hydro_ref_x1_impl.h on the ghosted column (last axis N+6)"""
    n=rho.shape[-1]; il,iu=NG,n-1-NG
    top=p[...,iu]*np.exp(-g*.5*dz*rho[...,iu]/p[...,iu]); d=g*rho*dz
    lo=np.empty_like(rho); hi=np.empty_like(rho); f=top
    for i in range(iu,-1,-1): hi[...,i]=f; f=f+d[...,i]; lo[...,i]=f
    f=top
    for i in range(iu+1,n): lo[...,i]=f; f=f-d[...,i]; hi[...,i]=np.maximum(f,1e-300)
    lo=np.maximum(lo,1e-300)
    face=lambda j: lo[...,j] if j<n else hi[...,n-1]
    pref=.5*(lo+hi)
    for i in range(n):
        if i==il or i==il+1: st,w=il,W6E[i-il]
        elif i==iu or i==iu-1: st=iu-4; w=W6E[4-(i-st)][::-1]
        elif 2<=i<n-2: st,w=i-2,W6
        else: continue
        v=sum(w[m]*face(st+m) for m in range(6))
        a,b=np.minimum(lo[...,i],hi[...,i]),np.maximum(lo[...,i],hi[...,i])
        pref[...,i]=np.where((v>=a)&(v<=b),v,pref[...,i])
    rop=rho/p
    def wall(r0,r1,k): return np.where(r1>r0,r0*(r0/r1)**k,np.where(r0+k*(r0-r1)>0,r0+k*(r0-r1),r0))
    def rj(j):
        if j<il: return wall(rop[...,il],rop[...,il+1],il-j)
        if j>iu: return wall(rop[...,iu],rop[...,iu-1],j-iu)
        return rop[...,j]
    rs=np.stack([ (rj(i-2)+4*rj(i-1)+6*rj(i)+4*rj(i+1)+rj(i+2))/16 if (i-2<il or i+2>iu) else rop[...,i] for i in range(n)],-1)
    rf=rs.copy(); rf[...,1:]=.5*(rs[...,1:]+rs[...,:-1])
    dref=pref*rs; dsf=lo*rf
    L,R=faces(dref,-1,'cp5'); out=[]
    dl=np.roll(dref,1,-1); mn,mx=np.minimum(dl,dref),np.maximum(dl,dref)
    for F in(L,R):
        o=dsf.copy(); j=slice(NG,n-NG+1); ok=(F>=mn)&(F<=mx)
        o[...,j]=np.where(ok,F,dsf)[...,j]; out.append(o)
    for i in(il,iu+1):
        m=.5*(out[0][...,i]+out[1][...,i]); out[0][...,i]=m; out[1][...,i]=m
    return lo,pref,dref,out
class Kern:
    def __init__(s,b,recon='weno5',cov=True,static=False):
        s.b=b; s.recon=recon; s.cov=cov
    def ghosts(s,U):
        n=U.shape[-1]; W=np.empty(U.shape[:-1]+(n+6,)); W[...,NG:NG+n]=U
        W[...,:NG]=U[...,:NG][...,::-1]; W[...,NG+n:]=U[...,-NG:][...,::-1]
        W[1][...,:NG]*=-1; W[1][...,NG+n:]*=-1; return W
    def prim(s,U):
        W=np.empty_like(U); W[0]=U[0]; W[1:4]=U[1:4]/U[0]
        W[4]=G1*(U[4]-.5*(U[1]**2+U[2]**2+U[3]**2)/U[0]); return W
    def explicit(s,U,dt):
        b=s.b; g,dz,dx=b['g'],b['dz'],b['dx']; W=s.prim(s.ghosts(U)); n=W.shape[-1]; il,ie=NG,n-NG
        # x1: WellBalancedX1::forward
        if g>0:
            lo,pref,dref,dsf=reference(W[0],W[4],g,dz)
            q=W.copy(); q[0]-=dref; q[4]-=pref
            for c in(0,4):
                q[c][...,:il]=q[c][...,il:2*il][...,::-1]; q[c][...,ie:]=q[c][...,ie-3:ie][...,::-1]
        else: q,lo,dsf=W.copy(),0.,(0.,0.)
        L=np.empty_like(q);R=np.empty_like(q)
        for v in range(5): L[v],R[v]=faces(q[v],-1,s.recon if v==0 else 'cp5')
        L[4]+=lo;R[4]+=lo;L[0]+=dsf[0];R[0]+=dsf[1]
        j=slice(il,ie+1); F=hllc(L[...,j],R[...,j],1)
        F[0][...,[0,-1]]=0; F[4][...,[0,-1]]=0
        dU=-dt*(F[...,1:]-F[...,:-1])/dz
        # x2,x3
        for iv,ax in((2,-2),(3,-3)):
            L=np.empty_like(W);R=np.empty_like(W)
            for v in range(5): L[v],R[v]=faces(W[v],ax,s.recon if v==0 else 'cp5')
            G=hllc(L,R,iv)
            if s.cov:
                wb=.5*(L+R); h=GAM/G1*wb[4]/wb[0]; u=wb[iv]
                d1=lambda a:(a[...,2:]-a[...,:-2])/(2*dz)
                G[4][...,1:-1]+=dz*dz/12*wb[0][...,1:-1]*d1(h)*d1(u)
            G=G[...,il:ie]
            dU-=dt*(np.roll(G,-1,ax)-G)/dx
        Wi=W[...,il:ie]
        dU[1]+=-g*dt*Wi[0]; dU[4]+=-g*dt*Wi[0]*Wi[1]
        work=dt*(-g)*.5*(F[0][...,1:]+F[0][...,:-1])
        work+=s.pe(-dt*(F[0][...,1:]-F[0][...,:-1])/dz)
        dU[4]+=work-dt*Wi[0]*Wi[1]*(-g)
        return dU,Wi
    def pe(s,q):
        dz=s.b['dz']; S=np.empty_like(q); S[...,1:-1]=(q[...,2:]-q[...,:-2])/(2*dz)
        S[...,0]=(-1.5*q[...,0]+2*q[...,1]-.5*q[...,2])/dz; S[...,-1]=(1.5*q[...,-1]-2*q[...,-2]+.5*q[...,-3])/dz
        return -s.b['g']*dz*dz/12*S
    # ---- vertical implicit, 5x5 (scheme 9) with Woodbury wall third points
    def roe(s,l,r):
        sl,sr=np.sqrt(l[0]),np.sqrt(r[0]); i=1/(sl+sr); u=[(sl*l[k]+sr*r[k])*i for k in(1,2,3)]
        e=lambda w:w[4]/G1+.5*w[0]*(w[1]**2+w[2]**2+w[3]**2)
        h=((e(l)+l[4])/sl+(e(r)+r[4])/sr)*i; ke=.5*(u[0]**2+u[1]**2+u[2]**2)
        rho=sl*sr; p=(h-ke)*G1/GAM*rho; cs=np.sqrt(p*GAM/rho); hp=GAM/G1*p/rho; H=hp+ke
        a,v,w=u; o=np.ones_like(a); z=0*a
        Rm=np.array([[o,o,o,z,z],[a-cs,a,a+cs,z,z],[v,v,v,o,z],[w,w,w,z,o],[H-a*cs,ke,H+a*cs,v,w]])
        Ri=np.array([[(cs*ke+a*hp)/(2*cs*hp),(-hp-cs*a)/(2*cs*hp),-v/(2*hp),-w/(2*hp),1/(2*hp)],
            [(hp-ke)/hp,a/hp,v/hp,w/hp,-1/hp],
            [(cs*ke-a*hp)/(2*cs*hp),(hp-cs*a)/(2*cs*hp),-v/(2*hp),-w/(2*hp),1/(2*hp)],
            [-v,z,o,z,z],[-w,z,z,o,z]])
        lam=np.array([abs(a-cs),abs(a),abs(a+cs),abs(a),abs(a)])
        return np.einsum('ij...,j...,jk...->...ik',Rm,lam,Ri)
    def fjac(s,w):
        a,v,x=w[1],w[2],w[3]; s2=a*a+v*v+x*x; z=0*a;o=z+1; f=GAM/G1*w[4]/w[0]
        return np.moveaxis(np.array([[z,o,z,z,z],[G1*s2/2-a*a,(2-G1)*a,-G1*v,-G1*x,G1+z],[-a*v,v,a,z,z],[-a*x,x,z,a,z],
            [((G1-1)*s2/2-f)*a,f+s2/2-G1*a*a,-G1*v*a,-G1*x*a,GAM*a]]),(0,1),(-2,-1))
    def vic(s,dU,Wi,bdt):
        b=s.b; dz=b['dz'];gr=-b['g']; N=Wi.shape[-1]; We=np.concatenate([Wi[...,:1],Wi,Wi[...,-1:]],-1)
        We[1][...,0]*=-1; We[1][...,-1]*=-1
        A=s.roe(We[...,:-1],We[...,1:]); Jf=s.fjac(We); h=.5/dz; Bn=np.array([1.,-1,1,1,1])
        Am,Ap=A[...,:-1,:,:],A[...,1:,:,:]; Phi=np.zeros((5,5)); Phi[1,0]=Phi[4,1]=gr
        a=(Am+Ap)*h-Phi+np.eye(5)/bdt; bb=-(Am+Jf[...,:-2,:,:])*h; c=-(Ap-Jf[...,2:,:,:])*h
        lo=hi=.25
        a[...,4,:]-=gr*(hi*Ap[...,0,:]-lo*Am[...,0,:]); bb[...,4,:]-=gr*lo*Am[...,0,:]; c[...,4,:]+=gr*hi*Ap[...,0,:]
        a[...,4,1]+=gr*(1-lo-hi); bb[...,4,1]-=gr*lo; c[...,4,1]-=gr*hi
        a[...,0,:,:]+=bb[...,0,:,:]*Bn; a[...,-1,:,:]+=c[...,-1,:,:]*Bn
        gv=gr*dz*dz/12; mid=np.zeros(N); lw=np.zeros(N); up=np.zeros(N)
        mid[0]=-1.5*gv/dz; mid[-1]=1.5*gv/dz; up[:-1]=.5*gv/dz; lw[1:]=-.5*gv/dz; up[0]=2*gv/dz; lw[-1]=-2*gv/dz
        t0,t1=-.5*gv/dz,.5*gv/dz
        a[...,4,0]-=mid/bdt; bb[...,4,0]-=lw/bdt; c[...,4,0]-=up/bdt
        def rows(q):
            r=mid*q; r[...,1:]+=lw[1:]*q[...,:-1]; r[...,:-1]+=up[:-1]*q[...,1:]; r[...,0]+=t0*q[...,2]; r[...,-1]+=t1*q[...,-3]; return r
        d=dU.copy(); d[4]-=rows(dU[0]); rhs=np.moveaxis(d,0,-1)/bdt
        Rh=np.zeros(rhs.shape+(3,)); Rh[...,0]=rhs; Rh[...,0,4,1]=1; Rh[...,-1,4,2]=1
        X=np.empty_like(Rh); C=np.empty_like(c)
        for i in range(N):
            m=a[...,i,:,:].copy(); r=Rh[...,i,:,:]
            if i: m-=bb[...,i,:,:]@C[...,i-1,:,:]; r=r-bb[...,i,:,:]@X[...,i-1,:,:]
            so=np.linalg.solve(m,np.concatenate([c[...,i,:,:],r],-1)); C[...,i,:,:]=so[...,:5]; X[...,i,:,:]=so[...,5:]
        for i in range(N-2,-1,-1): X[...,i,:,:]-=C[...,i,:,:]@X[...,i+1,:,:]
        y,z0,z1=X[...,0],X[...,1],X[...,2]; k0,k1=-t0/bdt,-t1/bdt; i0,i1=2,N-3
        m00=1+k0*z0[...,i0,0]; m01=k0*z1[...,i0,0]; m10=k1*z0[...,i1,0]; m11=1+k1*z1[...,i1,0]
        r0,r1=k0*y[...,i0,0],k1*y[...,i1,0]; det=m00*m11-m01*m10
        y=y-z0*((m11*r0-m01*r1)/det)[...,None,None]-z1*((m00*r1-m10*r0)/det)[...,None,None]
        out=np.moveaxis(y,-1,0).copy()
        # redistribution: projected mass, donor clamps
        raw=out[0].copy(); ph=(raw-dU[0]); m=Wi[0]; Rm=ph.sum(-1,keepdims=True); pp=ph-Rm*m/m.sum(-1,keepdims=True)
        out[0]=dU[0]+pp; M=-np.cumsum(pp,-1)
        s.clamped=bool(np.any(np.abs(M[...,:-1])>np.minimum(m+dU[0],np.roll(m+dU[0],-1,-1))[...,:-1]))
        zc=dz*(np.arange(N)+.5); out[4]+=-gr*zc*(ph-pp)+s.pe(out[0]-dU[0])-rows(raw-dU[0])
        return out
    def filt(s,dU,Wi,a,full=False):
        if a==0: return dU
        b=s.b;T=Wi[4]/Wi[0]; K=.5*(Wi[1]**2+Wi[2]**2+Wi[3]**2); h=GAM/G1*T
        r=(dU[4]-(Wi[1:4]*dU[1:4]).sum(0)+K*dU[0]-0*T+T*(1/G1*dU[0]-1/G1*dU[0]))/h
        av=np.maximum(np.minimum(Wi[0],Wi[0]+dU[0]),0); mu=9/64
        def nb(q,ax,sg):
            if ax==-1:
                return np.concatenate([q[...,1:],q[...,-1:]],-1) if sg>0 else np.concatenate([q[...,:1],q[...,:-1]],-1)
            return np.roll(q,-sg,ax)
        axs=[(ax,sg) for ax in((-1,-2,-3) if full else(-2,-3)) for sg in(-1,1)]
        f=r
        for _ in range(3): f=r+f+mu*sum(nb(f,ax,sg)-f for ax,sg in axs)
        ch=np.zeros_like(dU); H=h+K; s.clipped=False
        for ax,sg in axs:
            dl=nb(f,ax,sg)-f; d2=np.maximum(np.minimum(dl,nb(av,ax,sg)),-av); s.clipped|=bool(np.any(d2!=dl))
            x=a*.9*mu*d2; ch[0]+=x
            for v in(1,2,3): ch[v]+=.5*x*(Wi[v]+nb(Wi[v],ax,sg))
            dphi=b['g']*b['dz']*sg if ax==-1 else 0.
            ch[4]+=x*(.5*(H+nb(H,ax,sg))+.5*dphi)
        if full: ch[4]+=s.pe(ch[0])
        return dU+ch
    def stage(s,U,dt,bs,a,vic=True):
        """list of completed increments for stage weights bs, sharing the explicit part"""
        dU,Wi=s.explicit(U,dt)
        return [s.filt(s.vic(dU,Wi,k*dt) if vic else dU,Wi,a,full=not vic) for k in bs]
    def advance(s,U,dt,a,vic=True):
        V=U.copy()
        for w0,w1,w2 in((0.,1.,1.),(.75,.25,.25),(1/3,2/3,2/3)):
            V=w0*U+w1*V+w2*s.stage(V,dt,[w2],a,vic)[0]
        return V
    def jac(s,dt,a,thetas,eps=1e-6,B=15,vic=True,cells=None,scale=None,batch=10,sides=2):
        """symbols of the three stage increments by finite differences of impulses"""
        b=s.b;N=b['N']; U0=np.zeros((5,1,B,B,N)); U0[0]=b['rho']; U0[4]=b['p']/G1
        rc=b['rho']*b['c']; amp=np.array([b['rho'],rc,rc,rc,b['rho']*b['c']**2])*eps
        out={t:np.zeros((3,5*N,5*N),complex) for t in thetas}; o=np.arange(B)-B//2
        idx=[(v,k) for v in range(5) for k in range(N)]; bs=[1.,.25,2/3]
        for q in range(0,len(idx),batch):
            ch=idx[q:q+batch]; res=0
            for sg in(1,-1):
                U=np.repeat(U0,len(ch),1)
                for e,(v,k) in enumerate(ch): U[v,e,B//2,B//2,k]+=sg*amp[v,k]
                res=res+sg*np.array(s.stage(U,dt,bs,a,vic))
            for e,(v,k) in enumerate(ch):
                r=res[:,:,e]/(2*amp[v,k])
                for t in thetas:
                    ph=np.exp(-1j*(t[1]*o[:,None]+t[0]*o[None,:]))
                    out[t][:,:,v*N+k]=np.einsum('svyxk,yx->svk',r,ph).reshape(3,-1)
        return out
def step_from(D):
    n=D.shape[-1]; I=np.eye(n); M=I
    for q,(w0,w1,w2) in enumerate(((0.,1.,1.),(.75,.25,.25),(1/3,2/3,2/3))): M=w0*I+(w1*I+w2*D[q])@M
    return M
