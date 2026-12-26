"""Inputs of bench5: one column of 48 layers, closure off and at gate 0 on the same state; reference answers from two.py."""
import os, sys; P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../454_net_flux_solve'); sys.path.insert(0,P)
from two import *
import two
mk0=two.make_mesh
def mk(c): c['integration'].pop(KEY,0); return mk0(c)
two.make_mesh=mk
class C(two.Mesh2):
    def explicit(s,u):
        s.st=s.load(u); s.m.set_cycle(1); s.m.forward(s.st,s.dt,0); b=dict(s.b.named_buffers()); _,k,j,i=s.sl; f=b['hydro.rec_face'] if 'hydro.rec_face' in b else None
        s.face=f[:,:,k,j,i.start:i.stop+1][:,:,0,0].numpy().copy(); return b['hydro.rec_du'][s.sl][:,0].numpy().copy(),b['hydro.rec_f1'][:,k,j,i.start:i.stop+1][:,0].numpy().copy()*s.dt
for lab,kw,amp in (('rest',dict(yl=.8,g=-10.,dt=200.),1e-2),('move',dict(yl=.65,g=0.,dt=1.25,v=-40.),1e-2),('drift',dict(yl=.8,g=-10.,dt=110.,v=-.1),1e-3)):
    o=[]
    for ct in(0,1):
        def ed(c):
            for d in('vertical','horizontal'):
                if ct: c['dynamics']['reconstruct'][d].update({'consistent-temperature':True,'consistent-temperature-umin':0.})
        s=C(filt=False,nc=1,scheme=0,key=0,edit=ed,**kw); u=s.u0+s.noise(1,amp)
        if lab!='rest':      # let the contact smear so that the closure has work to do
            sch='A'
            for _ in range(5): u=s.step(u,sch) if ct==0 else u
            u=o[0] if ct else u
        if not ct: o.append(u)
        L,F=s.explicit(u); s.stat={}; X=s.solve(u,L,F,s.dt,'C',0); Y=s.solve(u,L,F,s.dt,'A',1); r,rho,v,T,p=s.prim(u); w=np.concatenate((rho[None],v,p[None],r[1:]/rho))[:,0]
        wg=s.eos.compute('U->W',(s.load(u)[0]['hydro_u'].clone(),)); _,k,j,i=s.sl; wg=wg[:,k,j][:,0,0].numpy(); 
        o.append((w,L[:,0],F[:,0],X[:,0],Y[:,0],wg,s.face)); print('RES',lab,ct,s.stat,'max face-density change from the closure',0 if not ct else float(abs(s.face[:,0]/o[1][6][:,0]-1).max()),'faces changed',0 if not ct else int((s.face[:,0]!=o[1][6][:,0]).any(0).sum()))
    with open('out/bench_%s.bin'%lab,'wb') as f:
        f.write(np.int32(N).tobytes()+np.int32(wg.shape[-1]).tobytes()); f.write(np.array([s.dt,s.g,DZ]).tobytes())
        for q in o[1:]: [f.write(np.ascontiguousarray(a).tobytes()) for a in q]
