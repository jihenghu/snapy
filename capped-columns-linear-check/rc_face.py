import numpy as np
from rc_kernel import *
def add_rhoface(b,kind='weno5'):
    """base face densities (dsf + reconstructed departure) for path A, from the transcription"""
    if b['g']<=0: return b
    N=b['N']; K=Kern(b); U=np.zeros((5,1,1,1,N)); U[0]=b['rho']; U[4]=b['p']/G1
    W=K.prim(K.ghosts(U)); lo,pr,dr,ds=reference(W[0],W[4],b['g'],b['dz']); q=W[0]-dr
    q[...,:3]=q[...,3:6][...,::-1]; q[...,-3:]=q[...,-6:-3][...,::-1]
    l,r=faces(q,-1,kind); j=slice(3,N+4); b['rhoface']=((ds[0]+l)[0,0,0,j],(ds[1]+r)[0,0,0,j]); return b
from rc_base import case
def mk(*a,**k): return add_rhoface(case(*a,**k))
