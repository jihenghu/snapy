"""long waves: finer wavelengths, both storage paths, mean column, own cell; the 1188 s wave followed into the control by eigenvector overlap"""
from run import *
m=sys.argv[1]; D=X['depth']
if m=='fine':
    L=(6.5,7.,7.5,8.,9.,10.,11.,12.,14.,20.,30.)
    def h(j):
        n,pa,l=j; C=col(n,pa) if n>=0 else Col(base(RT0,None,P0),path=pa); return j,[pt(C,S,cell('corner'),l,45)[:2] for S in S3]
    with Pool(14) as P: O=P.map(h,[(n,pa,l) for n in(341,244,364,-1) for pa in('scan','static') for l in L],chunksize=1)
    for t,k in(('1188',0),('1235',1),('412',2)):
        for n in(341,244,364,-1):
            for pa in('scan','static'): print(t,'mean col' if n<0 else n,pa,*['%g:%.5f'%(j[2],r[k][0]) for j,r in O if j[0]==n and j[1]==pa])
    C=col(341); p=cell('corner'); k=2*np.pi/12*np.sqrt(.5); ref=None
    for S in S3:
        w,v=sl.eig(fast.fstep(C,S[1],strength(S[0]) if S[0] else 0.,p,k,k)); f=abs(np.angle(w))/S[1]
        if ref is None: i=np.where(f>1e-5,abs(w),0).argmax(); ref=v[:,i]
        q=abs(ref.conj()@v); i=q.argmax(); W=abs(v[100:200,i]); print('track 341',S,'rate %.5f%% per s %.3e period %.1f h overlap %.4f w peak level %d'%(100*(abs(w[i])-1),np.log(abs(w[i]))/S[1],2*np.pi/f[i]/3600,q[i],W.argmax()))
else:
    def h(n): C=col(n); p=geo(n,'own'); return dict(n=n,r={'%.0f'%S[1]:[[l,q]+pt(C,S,p,l,q) for l in(12.,16.) for q in(45,135)] for S in S3})
    with Pool(16) as P: R=P.map(h,range(567),chunksize=4)
    json.dump(R,open('ownlong.json','w'))
    for t in('1188','1235','412'): g=np.array([max(e[2] for e in x['r'][t]) for x in R]); print('own cell 12/16 cells',t,'>1e-4',(g>1e-4).sum(),'>1e-3',(g>1e-3).sum(),'max %.5f col %d'%(g.max(),g.argmax()))
