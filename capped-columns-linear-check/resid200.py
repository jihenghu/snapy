"""resid200.py : eigenvalue residual, conditioning and finer-grid rate (2x levels, linear in p/rho) for the fastest 8-16 cell column of the 200, 1235 s and 1188 s and the control."""
import sys,json; sys.argv=['x','x','1','corner']
from random200 import *; import rc_base
def fine(rt,p0,m=2):
    z=DZ*(np.arange(100)+.5); h=DZ/m; r=np.interp(h*(np.arange(100*m)+.5),np.r_[z[0]-DZ,z,z[-1]+DZ],np.r_[2*rt[0]-rt[1],rt,2*rt[-1]-rt[-2]]); rho,p,psf,res=rc_base.balance(r,G,h); s=p0*np.exp(G*DZ/2*(1-1/m)/rt[0])/p[0]
    return Col(add_rhoface(dict(name='j',N=100*m,dz=h,g=G,ratio=1.,dx=h,R=RD,T=r/RD,z=h*(np.arange(100*m)+.5),rho=rho*s,p=p*s,psf=psf*s,res=res,c=np.sqrt(GAM*r))),path='scan')
R=[json.loads(l) for l in open('r200_corner.jsonl')]; x,e=max(((x,e) for x in R for e in x['r']['1235'] if e[0]>=8),key=lambda v:v[1][2]); n,l,q=x['n'],e[0],e[1]; C=run.col(n); C2=fine(run.RTC[n],run.P0C[n]); p=cell('corner'); k=2*np.pi/l; c,s_=np.cos(np.radians(q)),np.sin(np.radians(q))
for S in S3:
    M=fast.fstep(C,S[1],strength(S[0]) if S[0] else 0.,p,k*c,k*s_); w,u,v=sl.eig(M,left=True,right=True); f=abs(np.angle(w))/S[1]; i=np.where(f>1e-5,abs(w),0).argmax(); a,b=v[:,i],u[:,i]
    r=np.linalg.norm(M@a-w[i]*a)/np.linalg.norm(a); cd=np.linalg.norm(a)*np.linalg.norm(b)/abs(np.vdot(b,a)); W=abs((a*C.scale())[100:200]/C.b['rho'])
    print('row',n,'cells',l,'dir',q,S,'rate %.6f residual %.1e cond %.1f bound %.1e %%/step period %.1f h, w peak level %d'%(100*(abs(w[i])-1),r,cd,100*r*cd,2*np.pi/f[i]/3600,W.argmax()))
    w=np.linalg.eigvals(fast.fstep(C2,S[1],strength(S[0]) if S[0] else 0.,p,k*c,k*s_)); f=abs(np.angle(w))/S[1]; print('   2x levels: rate %.6f'%(100*(abs(w[f>1e-5]).max()-1)),flush=True)
