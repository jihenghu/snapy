"""argv: outdir nproc jobs.. (jobs as in order.py). Same run as order.py, errors kept after every step."""
import sys
from smooth import *
from order import PR
from concurrent.futures import ProcessPoolExecutor
def fields(u): r=u[[0,5,6]]; rho=r.sum(0); return np.stack((rho,r[2]/rho,(u[4]-.5*(u[1:4]**2).sum(0)/rho)/(CV@r)))   # as score.py fld
def go(a):
    p=a.split(':'); pr,sch,ct,um,V,n,div=p[0],p[1],int(p[2]),float(p[3]),float(p[4]),int(p[5]),int(p[6]); key=int(p[7]) if len(p)>7 else 0; dz=LEN/n
    if V==-40.: T=20.; dt=.0025*dz/div
    else: T=2200.; dt=110./div
    ns=round(T/dt); s=Sm(n,sch,ct,um,V,dt,PR[pr],key); z=s.z[NG:-NG]; m=abs(z-48000)<=32000; u=s.u0.copy(); U=[]; E1=[]; Ei=[]
    for k in range(ns+1):
        if k: u=s.adv(u)
        t=T if k==ns else k*dt; e=s.exact(t)[...,NG:-NG][:,0]; x=np.stack((e[0],e[6],s.prof(z-V*t)[1]))
        d=abs(fields(u[:,0])-x)[:,m]; E1.append(d.mean(1)); Ei.append(d.max(1)); U.append(u[:,0].copy())
    np.savez(f"{sys.argv[1]}/{a.replace(':','_')}.npz",u=U[-1],U=np.array(U),L1=np.array(E1),Li=np.array(Ei),dt=dt,snapy=snapy.__file__); return a
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    with ProcessPoolExecutor(int(sys.argv[2])) as ex:
        for r in ex.map(go,sys.argv[3:]): pass
    print('done',len(sys.argv)-3)
