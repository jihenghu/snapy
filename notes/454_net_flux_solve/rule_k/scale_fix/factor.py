"""C1: coefficients the solve uses, against snapy's explicit transfer differentiated numerically, times w2."""
from clos import *
import two,inspect,sys
# the unchanged source of solve, with one added line that hands out the two terms
src=inspect.getsource(two.Mesh2.solve); a="ir=(1/rho)[:,None,:]"; assert src.count(a)==1
src=src.replace(a,"s.c_=(Br.copy(),(Mv-h*Pv-n3(vd)*Bv).copy(),dn.copy()); "+a); import textwrap; exec(textwrap.dedent(src),vars(two)); two.Mesh2.solve=vars(two)["solve"]
for wd,dt in((-40.,1.25),(-.1,110.),(40.,1.25)):
    s=Mesh3(.05,.05,g=0.,dt=dt,ct=1,umin=0.,wind=wd,n=96); u=s.u0.copy(); f=48
    def Aof(sr,dv):       # explicit mass transfer over the full dt at mid-column with density*(1+sr) at the same p, speed + dv
        r,rho,v,T,p=s.prim(s.u0); w=np.concatenate(((rho*(1+sr))[None],v,p[None],r[1:]/rho)); w[1]+=dv; L,F=s.explicit(s.cons(w)); return F[S3].sum(0)[0,f],F[1][0,f]
    e=1e-4; rho=s.b0[1][0,f]; dA=(Aof(e,0)[0]-Aof(-e,0)[0])/(2*e*rho); d=abs(wd)*e
    # momentum transfer P=v A + p dt: dP/dv at fixed density = A + v dA/dv ; A dv_d is what is left after v dA/dv
    P=(Aof(0,d)[1]-Aof(0,-d)[1])/(2*d); Av=(Aof(0,d)[0]-Aof(0,-d)[0])/(2*d); AA=P-wd*Av
    for k,(w0,w1,w2) in enumerate(RK):
        L,F=s.explicit(u); s.solve(u,L,F,w2*dt,'A',1); Br,M,dn=s.c_; print(os.environ['SVER'],'wind %g dt %g stage %d w2 %.4f: density term used/required %.4f, speed term used/required %.4f'%(wd,dt,k+1,w2,Br[0,f-1].sum()/(w2*dA),M[0,f-1].sum()/(w2*AA)))
