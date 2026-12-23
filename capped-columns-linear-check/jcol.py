"""Jupiter columns on the A12 grid (100 x 3 km, g=22) and real C48 cells at Jupiter radius."""
import os
for _k in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ.setdefault(_k,"1")
import sys
import numpy as np, rc_base
from rc_hand import Col,RK,GAM,G1,strength,radius
from rc_face import add_rhoface
from g_col import local_step
import importlib.util
N=48; G=22.; DZ=3000.; Z=DZ*(np.arange(100)+.5); R1=69911000.; RU=8.314462618e3; MU=1.5*1.008+.15*4.0026; RD=RU/MU
f=np.linspace(-np.pi/4,np.pi/4,N+1); v=.5*(f[1:]+f[:-1])
def arc(e,a,b): e2=e*e; return np.arccos((1+e2+a*b)/(np.sqrt(1+e2+a*a)*np.sqrt(1+e2+b*b)))
x,y=np.tan(v)[None],np.tan(v)[:,None]; xf=np.tan(f)
w2=arc(y,xf[None,:-1],xf[None,1:]); w3=arc(x,xf[:-1,None],xf[1:,None]); C_,D_=np.sqrt(1+x*x),np.sqrt(1+y*y); sn=np.sqrt(1+x*x+y*y)/(C_*D_); cs=-x*y/(C_*D_)
CELLS={'centre':(24,24),'edge':(47,24),'corner':(47,47)}
def cell(n,r=R1+150e3): j,k=CELLS[n]; return (r*w2[k,j],r*w3[k,j],sn[k,j],cs[k,j])
def base(rt,ptop=None,p0=None,g=G):
    """discrete rest column for given p/rho; pressure scaled so the lowest cell is p0"""
    rho,p,psf,res=rc_base.balance(rt,g,DZ); s=(p0 or 1e7)/p[0]
    b=dict(name='jup',N=len(rt),dz=DZ,g=g,ratio=1.,dx=DZ,R=RD,T=rt/RD,z=DZ*(np.arange(len(rt))+.5),rho=rho*s,p=p*s,psf=psf*s,res=res,c=np.sqrt(GAM*rt))
    return add_rhoface(b)
def profile(kind):
    """returns rt=p/rho, lowest-cell pressure"""
    if kind.startswith('lapse'):      # T=600-f*g/cp*z floored at 110 K, dry gas
        T=np.maximum(600-float(kind[5:])*G/(3.5*RD)*Z,110.); return RD*T,1e7*(T[0]/600)**3.5
    if kind.startswith('top'):        # dry adiabat below 200 km, f x adiabat above
        fr=float(kind[3:]); L=G/(3.5*RD); T=np.where(Z<2e5,600-L*Z,600-L*2e5-fr*L*(Z-2e5)); return RD*np.maximum(T,110.),9.856e6
    d=np.load('col_%s.npz'%kind); return d['rt'],float(d['p0'])
def adjust(rt,g=G):
    """remove dry-superadiabatic layers: p/rho falls no faster than g(1-1/gamma) per metre"""
    o=rt.copy()
    for i in range(1,len(o)): o[i]=max(o[i],o[i-1]-g*(1-1/GAM)*DZ)
    return o
def bcol(kind):
    if kind=='blind': return add_rhoface(rc_base.case('jup'))                 # earlier idealized column: R 3600, g 24.79, isothermal above 249 km
    if kind=='blind95': return add_rhoface(rc_base.case('jup',lapse=.95))
    if kind.startswith('iso'):                                                # A12 gas and gravity, dry adiabat held isothermal above the given height (km)
        T=600-G/(3.5*RD)*np.minimum(Z,float(kind[3:])*1e3); return base(RD*T,None,9.856e6)
    if kind.endswith('_adj'): r=profile(kind[:-4]); return base(adjust(r[0]),None,r[1])
    return base(*[q for q in (lambda r:(r[0],None,r[1]))(profile(kind))])
if __name__=='__main__':
    for n in CELLS: q=cell(n); print(n,'widths %.0f %.0f km sin %.4f ratio %.0f %.0f'%(q[0]/1e3,q[1]/1e3,q[2],q[0]/DZ,q[1]/DZ))
    a=(R1+1500)*w2*sn; b=(R1+1500)*w3*sn; print('Rdry',RD,'cp/dz adiabat K/km',G/(3.5*RD)*1e3,'min face-normal width km',a.min()/1e3,b.min()/1e3,'=> acoustic dt at c=1792.3: cfl .45',.45*a.min()/1792.3,'1.35',1.35*a.min()/1792.3)
    for k in('lapse1.0','lapse0.95'):
        b=bcol(k); print(k,'T',b['T'][[0,-1]],'p bar',b['p'][[0,77,-1]]/1e5,'res',b['res'],'N2 top',G*np.gradient(np.log(b['T']*(1e5/b['p'])**(2/7)),b['z'])[[50,90,98]])
