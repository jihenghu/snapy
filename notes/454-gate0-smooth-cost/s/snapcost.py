"""(ii) snapy's own explicit stage with the closure at gate 0 minus without it: 48 layers, explicit deck, one RK stage, 1/64/1024 columns. argv: rounds"""
import sys,time,random,numpy as np
from smooth import two,torch
def ed(ct,nx2):
    def f(c):
        c['geometry']['cells']['nx2']=nx2
        for d in('vertical','horizontal'):
            if ct: c['dynamics']['reconstruct'][d].update({'consistent-temperature':True,'consistent-temperature-umin':0.})
    return f
rnd=random.Random(5); R=int(sys.argv[1])
for nx2 in(1,64,1024):
    S={}
    for ct in(0,1):
        s=two.Mesh2(yl=.65,g=-10.,dt=.3125,v=-.1,filt=False,nc=nx2,scheme=0,key=0,edit=ed(ct,nx2)); S[ct]=(s,s.load(s.u0)); s.m.set_cycle(1)
    rep={1:20,64:4,1024:1}[nx2]; T={0:[],1:[]}
    for r in range(-5,R):
        o=[0,1]; rnd.shuffle(o)
        for ct in o:
            s,st=S[ct]; t=time.perf_counter()
            for _ in range(rep): s.m.forward(st,1e-6,0)
            if r>=0: T[ct].append((time.perf_counter()-t)/rep*1e6)
    a,b=np.array(T[0]),np.array(T[1]); d=b-a; q=lambda x:'%.4g [%.4g, %.4g]'%tuple(np.percentile(x,[50,25,75])); print('RES columns',nx2,'explicit stage us: off',q(a),'gate 0',q(b),'| paired difference',q(d),'| per column %.3g us, %+.1f %%'%(np.median(d)/nx2,100*np.median(b)/np.median(a)-100),'rounds',R,flush=True)
