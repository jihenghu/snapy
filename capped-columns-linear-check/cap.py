"""cap.py: constructed stable caps on the published day-6 mean column (A12 grid, 100 x 3 km, g=22), and growth split into oscillating / non-oscillating by frequency."""
import sys,json
from jcol import *; import scipy.linalg as sl
D6=json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'data','day6_start.json'))); RT0=np.array(D6['p_Pa'])/np.array(D6['rho']); P0=D6['p_Pa'][0]; KG=G*2/7
def n2(rt): return G*(np.gradient(rt,DZ)+KG)/rt
def below(kind):
    if kind=='mean': return RT0.copy()
    if kind=='adj': return adjust(RT0)                                      # superadiabatic layers relaxed
    r=RT0.copy(); f=float(kind[2:])*1e-6                                    # 'n2X': at least N2 = X e-6 in every layer
    for i in range(1,100): r[i]=max(r[i],r[i-1]*(1+DZ*f/G/2)/(1-DZ*f/G/2)-KG*DZ/(1-DZ*f/G/2))
    return r
def capcol(depth,N2,bel='mean',shape='flat'):
    r=below(bel)
    for i in range(100-depth,100) if depth else ():
        f=N2 if shape=='flat' else N2*2*(i-(100-depth)+.5)/depth            # 'ramp': N2 rises linearly to twice the mean at the top
        r[i]=(r[i-1]*(1+DZ*f/G/2)-KG*DZ)/(1-DZ*f/G/2)
    return r
def bc(r): return base(r,None,P0)
LAMS=(2.,2.25,2.49,2.51,3.,3.5,3.99,4.01,4.5,5.,6.); BD={'2-2.5':(2,2.5),'2.5-4':(2.5,4),'4-6':(4,6)}
def rates(r,cf,dt,cellname,lams=LAMS,dirs=None,path=None):
    b=bc(r); C=Col(b,path='scan'); a=strength(cf) if cf else 0.; p=cell(cellname); dirs=dirs or {'edge':(0,15,30,45,60,90),'corner':(0,30,45,60,90,135),'centre':(0,15,30,45)}[cellname]; T={}
    for l in lams:
        for q in dirs:
            w=sl.eigvals(local_step(C,dt,a,*p,2*np.pi/l*np.cos(np.radians(q)),2*np.pi/l*np.sin(np.radians(q))),check_finite=False); f=abs(np.angle(w))/dt; o=f>1e-5; s=(f>1e-7)&~o; e=f<=1e-7
            i=np.where(o,abs(w),0).argmax(); mx=lambda m:100*(abs(w[m]).max()-1) if m.any() else -99.
            T[l,q]=(100*(abs(w[i])-1),2*np.pi/f[i]/3600,mx(e),mx(s))   # wave: period < 175 h; s: very slow pairs; e: real
    out={}
    for n,(lo,hi) in BD.items():
        S=[k for k in T if lo<=k[0]<=hi]
        if S: k=max(S,key=lambda k:T[k][0]); m=max(S,key=lambda k:T[k][2]); out[n]=dict(osc=T[k][0],lam=k[0],dir=k[1],per=T[k][1],non=T[m][2],nlam=m[0],slow=max(T[k][3] for k in S))
    return out
