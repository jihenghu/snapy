"""Grids, temperature profiles and the discrete hydrostatic rest column.
Transcribes src/hydro/hydro_ref_x1_impl.h (uniform grid) and the fixed point of
src/hydro/balance_column.cpp. Column arrays run over the owned cells only."""
import numpy as np
GAM=1.4
W6=np.array([11/1440,-31/480,401/720,401/720,-31/480,11/1440])
W6E=np.array([[95/288,1427/1440,-133/240,241/720,-173/1440,3/160],
              [-3/160,637/1440,511/720,-43/240,77/1440,-11/1440]])
CP5P=np.array([1/30,-13/60,47/60,9/20,-1/20])   # upper face of a cell
CP5M=CP5P[::-1]                                  # lower face

def pref_rows(N):
    """cell pressure reference from the N+1 face pressures"""
    A=np.zeros((N,N+1))
    for i in range(N):
        if i<2: A[i,0:6]=W6E[i]
        elif i>N-3:
            s=N-5; A[i,s:s+6]=W6E[4-(i-s)][::-1]
        else: A[i,i-2:i+4]=W6
    return A

def scan(rho,p,g,dz):
    """psf (N+1 faces), hydro_ref_x1_scan_impl"""
    N=rho.shape[-1]
    top=p[...,-1]*np.exp(-g*.5*dz*rho[...,-1]/p[...,-1])
    f=np.zeros(rho.shape[:-1]+(N+1,)); f[...,N]=top
    f[...,:N]=top[...,None]+np.cumsum((g*rho*dz)[...,::-1],-1)[...,::-1]
    return f

def balance(rt,g,dz,pbot=1e5,tol=1e-15,itmax=400):
    """p=pref(rho) with rt=p/rho fixed; returns rho,p,psf,residual"""
    N=len(rt)
    lp=np.zeros(N)
    for i in range(1,N): lp[i]=lp[i-1]-g*dz*.5*(1/rt[i]+1/rt[i-1])
    p=pbot*np.exp(lp); rho=p/rt
    if g==0: return rho,p,np.full(N+1,pbot),0.
    A=pref_rows(N); best=np.inf
    for it in range(itmax):
        f=scan(rho,p,g,dz); pp=p-A@f; c=pp[-1]
        err=np.max(np.abs(pp-c)/(rho*g*dz))
        if err<tol: break
        p=A@f+c; rho=p/rt
    f=scan(rho,p,g,dz)
    c=(p-A@f)[-1]             # uniform gauge left by balance_column; face pressure = scan + c
    return rho,p,f+c,np.max(np.abs(p-A@f-c)/(rho*g*dz))

# ---- cases ---------------------------------------------------------------
JW=dict(T0=288.,LAPSE=.005,DT=4.8e5,ET=.2,G=9.80616,RD=287.)
def jw_T(z):
    """horizontal-mean JW06 T(z) (examples/jw06.py with the latitude terms off)"""
    q=JW; ex=q['RD']*q['LAPSE']/q['G']
    def gz(e):
        x=np.minimum(e/q['ET'],1.)
        I=np.log(x)+137/60-5*x+5*x**2-10/3*x**3+5/4*x**4-x**5/5
        return q['T0']*q['G']/q['LAPSE']*(1-e**ex)-q['RD']*q['DT']*q['ET']**5*I
    lo=np.full(z.shape,1e-8); hi=np.ones(z.shape)
    for _ in range(70):
        m=.5*(lo+hi); up=gz(m)>q['G']*z
        lo=np.where(up,m,lo); hi=np.where(up,hi,m)
    e=.5*(lo+hi)
    return q['T0']*e**ex+q['DT']*np.maximum(q['ET']-e,0)**5
def jw_bottom():
    """examples/jw06.py bottom_height(): highest analytic surface, rounded up"""
    A,OM,U0=6371229.,7.29212e-5,35.; a=10/63; b=(8/5*(2/3)-np.pi/4)*A*OM
    jet=U0*np.cos((1-.252)*np.pi/2)**1.5
    return int(np.ceil(jet*(a*jet+b)/JW['G']))

def case(name,N=None,ratio=None,g=None,T=None,lapse=1.):
    if name in('jw06','iso','grav1'):
        zb=jw_bottom(); N=N or 26; H=30000.-zb; dz=H/N; z=zb+dz*(np.arange(N)+.5)
        R=287.; g=JW['G'] if g is None else g
        Tz=jw_T(z) if name!='iso' else np.full(N,T or 250.)
        ratio=ratio or (1. if name=='grav1' else 150.)
    elif name=='jup':
        N=N or 100; dz=300e3/N; R=3600.; g=24.79 if g is None else g; ratio=ratio or 800.
        z=dz*(np.arange(N)+.5); Tz=np.maximum(600.-lapse*g/(GAM*R/(GAM-1))*z,110.)
    elif name=='uniform':
        N=N or 26; dz=1149.5; R=287.; g=0.; Tz=np.full(N,250.); z=dz*(np.arange(N)+.5); ratio=ratio or 150.
    rt=R*Tz
    rho,p,f,res=balance(rt,g,dz)
    c=np.sqrt(GAM*rt)
    return dict(name=name,N=N,dz=dz,g=g,ratio=ratio,dx=ratio*dz,R=R,T=Tz,z=z,rho=rho,p=p,psf=f,res=res,c=c)
if __name__=='__main__':
    print('jw bottom',jw_bottom())
    for n in('jw06','iso','jup','uniform'):
        b=case(n); th=b['T']*(b['p'][0]/b['p'])**(2/7)
        N2=b['g']*np.gradient(np.log(th),b['z']) if b['g'] else np.zeros(b['N'])
        print(n,'N',b['N'],'dz',round(b['dz'],2),'T',b['T'][[0,-1]].round(2),'Tmin',b['T'].min().round(2),'ptop/pbot',b['p'][-1]/b['p'][0],'res',b['res'],'N2 range',N2.min(),N2.max())
