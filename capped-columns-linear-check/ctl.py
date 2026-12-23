"""positive/negative controls through the same column path used for the real profiles, storage-path check, and rebalancing difference"""
from run import *
def C_(rt,p0,path='scan'): return Col(base(rt,None,p0),path=path)
for D,l,ref in((0,6.,-.0293),(14,6.,.0177),(20,4.5,.1464),(30,4.01,.684)):
    q=135 if D==0 else 45; C=C_(capcol(D,2.74e-5),P0); print('constructed layers',D,'lam',l,*['%.0f s: %.4f'%(S[1],pt(C,S,cell('corner'),l,q)[0]) for S in S3],'earlier 1235 s value',ref,flush=True)
e=[]
for n in range(0,567,40):
    b=base(RTC[n],None,P0C[n]); e.append(max(abs(b['p']/X['p'][n]-1).max(),abs(b['rho']/X['rho'][n]-1).max()))
print('rebalanced p,rho vs published, max rel diff',max(e))
for n in(244,62): print('col',n,*['%s %.4f %.4f'%(P,pt(col(n,P),S3[1],cell('corner'),6.,45)[0],pt(col(n,P),S3[0],cell('corner'),6.,45)[0]) for P in('scan','static')],flush=True)
