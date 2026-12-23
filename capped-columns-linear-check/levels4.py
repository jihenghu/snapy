"""levels4.py : the four sampled columns of slow.py: peak level of the raw eigenvector entry (what slow.py used) and of the vertical wind itself, for the fastest non-oscillating mode"""
from run import *
def h(j):
    n,l,q=j; C=col(n); o=[]; N2=X['N2'][n]*1e5
    for S in S3:
        k=2*np.pi/l; w,v=sl.eig(fast.fstep(C,S[1],strength(S[0]) if S[0] else 0.,cell('corner'),k*np.cos(np.radians(q)),k*np.sin(np.radians(q)))); i=abs(w).argmax(); x=v[:,i]*C.scale(); rw=abs(v[100:200,i]); W=abs(x[100:200]/C.b['rho'])
        o.append((int(S[1]),'%.3f%%'%(100*(abs(w[i])-1)),'freq %.0e'%(abs(np.angle(w[i]))/S[1]),'raw peak',int(rw.argmax()),'w peak',int(W.argmax()),'height km',1.5+3*int(W.argmax()),'N2 there %.2f'%N2[W.argmax()],'second w max',[int(m) for m in np.argsort(-W)[:4]],'w(raw peak)/wmax %.2f'%(W[rw.argmax()]/W.max())))
    return n,l,q,o,int(X['depth'][n]),int(N2[1:98].argmin()+1),float(N2[1:98].min()),np.where(N2[1:98]<0)[0].size
if __name__=='__main__':
    C=col(544); w=C.scale()[100:200]; print('w-block scale vs sqrt(rho): ratio spread',np.ptp(w/np.sqrt(C.b['rho']))/np.mean(w/np.sqrt(C.b['rho'])))
    with Pool(8) as P:
        for r in P.map(h,[(n,l,q) for n in(544,192,244,62) for l,q in((6.,45),(3.,105))],chunksize=1): print('col',r[0],'depth',r[4],'cap base level',100-r[4],'cells',r[1],'dir',r[2],'| most unstable level',r[5],'N2 %.2f'%r[6],*r[3],sep='\n   ')
