import time; from smooth import *
if HAS454: pass
print('check sparse vs two.py',check(),flush=True)
pr=bump(.05,.3,12000.,0.)
for wd,dt0,T in((-40.,5.,50.),(-.005,110.,1100.)):
    for n in(48,96,192):
        for sch,ct,um in(('A',1,0.),('A',1,.01),('A',0,0.),('today',0,0.)):
            t=time.time(); dt=dt0*48/n if wd==-40. else dt0; s=Sm(n,sch,ct,um,wd,dt,pr); ns=round(T/dt); u=s.run(ns); q=s.prim(u[:,None]); e=s.exact(T)[...,NG:-NG][:,0]
            print(wd,n,sch,ct,um,'L1 rho %.3e T %.3e v %.2e p %.2e'%(abs(q[1][0]-e[0]).mean(),abs(q[3][0]-348).mean(),abs(q[2][0,0]-wd).max(),abs(q[4][0]-1e5).max()),s.stat,'%.1fs'%(time.time()-t),flush=True)
