"""residrest.py : the column closest to growth (first in closest.json) at 6 cells, 135 degrees: residual, conditioning, w peak and 2x/3x levels (p/rho interpolated linearly, then rebalanced)"""
import sys,json; sys.argv=['x','x','1','a']
from rest5494 import *; import rc_base
def fine(rt,p0,m):
    z=DZ*(np.arange(100)+.5); h=DZ/m; r=np.interp(h*(np.arange(100*m)+.5),np.r_[z[0]-DZ,z,z[-1]+DZ],np.r_[2*rt[0]-rt[1],rt,2*rt[-1]-rt[-2]]); rho,p,psf,res=rc_base.balance(r,G,h); s=p0*np.exp(G*DZ/2*(1-1/m)/rt[0])/p[0]
    return Col(add_rhoface(dict(name='j',N=100*m,dz=h,g=G,ratio=1.,dx=h,R=RD,T=r/RD,z=h*(np.arange(100*m)+.5),rho=rho*s,p=p*s,psf=psf*s,res=res,c=np.sqrt(GAM*r))),path='scan')
n=json.load(open('closest.json'))[0]; g=[2*np.pi/6*np.cos(np.radians(135)),2*np.pi/6*np.sin(np.radians(135))]; cc=cell('corner')
for m in(1,2,3):
    C=run.col(n) if m==1 else fine(run.RTC[n],run.P0C[n],m)
    for S in S3:
        M=qstep(C,S[1],strength(S[0]) if S[0] else 0.,cc,*g); w,u,v=sl.eig(M,left=True,right=True); f=abs(np.angle(w))/S[1]; i=np.where(f>1e-5,abs(w),0).argmax(); x,y=v[:,i],u[:,i]; N=100*m; W_=abs((x*C.scale())[N:2*N]/C.b['rho'])
        print('row',n,'levels',N,S,'rate %.5f period %.1f h residual %.1e condition %.1f w peak level %d'%(100*(abs(w[i])-1),2*np.pi/f[i]/3600,np.linalg.norm(M@x-w[i]*x)/np.linalg.norm(x),np.linalg.norm(x)*np.linalg.norm(y)/abs(np.vdot(y,x)),W_.argmax()),flush=True)
