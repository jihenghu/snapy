from smooth import *
from concurrent.futures import ProcessPoolExecutor
pr=bump(.05,.3,12000.,10.)
def one(a):
    n,sch,ct,wd,dt,T=a; s=Sm(n,sch,ct,0.,wd,dt,pr); return s.cons(s.run(round(T/dt))[:,None]) if 0 else s.run(round(T/dt))
def L1(s,u,T):
    q=s.prim(u[:,None]); e=s.exact(T)[...,NG:-NG][:,0]; Te=s.prof(s.z[NG:-NG]-s.V*T)[1]; m=abs(s.z[NG:-NG]-LEN/2)<32000
    return ['%.2e'%x for x in(abs(q[1][0]-e[0])[m].mean(),abs(q[0][2,0]/q[1][0]-e[6])[m].mean(),abs(q[3][0]-Te)[m].mean())]+['vmax at cell %d'%abs(q[2][0,0]-s.V).argmax()]
for wd,d0,T in((-40.,5.,50.),(-.1,110.,1100.),(-.005,110.,1100.)):
    for n in(48,96,192):
        for sch,ct in(('A',1),('A',0),('today',0)):
            dt=d0*48/n if wd==-40 else d0
            with ProcessPoolExecutor(5) as ex: us=list(ex.map(one,[(n,sch,ct,wd,dt/q,T) for q in(1,2,4,8)]))
            s=Sm(n,sch,ct,0.,wd,dt,pr); R3=us[0]/3-2*us[1]+8/3*us[2]; R3b=us[1]/3-2*us[2]+8/3*us[3]
            print(wd,n,sch,ct,'dt',L1(s,us[0],T),'dt/8',L1(s,us[3],T)[:3],'R',L1(s,R3,T)[:3],'Rfiner',L1(s,R3b,T)[:3],flush=True)
        if wd==-40.:
            dt=.3125*500/ (LEN/n) if 0 else .3*LEN/n/1200; ns=int(np.ceil(T/dt)); u=one((n,'expl',1,wd,T/ns,T)); print('  explicit on ',L1(s,u,T)[:3]); u=one((n,'expl',0,wd,T/ns,T)); print('  explicit off',L1(s,u,T)[:3])
