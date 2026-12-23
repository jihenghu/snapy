"""run2.py out nproc mode : own = each column's own C48 cell; long = 8,12,16 cells; near = 28 columns closest to growth, 15-degree directions and finer wavelengths"""
from run import *
OWN=((2.25,15),(2.51,15),(2.51,75),(3.99,45),(6.,45),(6.,135)); LONG=tuple((l,q) for l in(8.,12.,16.) for q in(45,135)); NEAR=tuple((l,q) for l in(2.25,2.51,3.25,3.99,4.75,5.5,6.) for q in(0,15,30,45,105,120,135))
def g2(j):
    n,m=j; C=col(n); p=geo(n,'own' if m=='own' else 'corner'); L=dict(own=OWN,long=LONG,near=NEAR)[m]
    return dict(n=n,r={'%.0f'%S[1]:[[l,q]+pt(C,S,p,l,q) for l,q in L] for S in S3})
if __name__=='__main__':
    m=sys.argv[3]; N=range(567)
    if m=='near':
        R=[json.loads(l) for l in open('corner.jsonl')]; N=[x['n'] for x in sorted(R,key=lambda x:-max(e[2] for e in x['r']['1235']))[:28]]
    out=sys.argv[1]; done={json.loads(l)['n'] for l in open(out)} if os.path.exists(out) else set()
    with Pool(int(sys.argv[2])) as P, open(out,'a') as f:
        for o in P.imap_unordered(g2,[(n,m) for n in N if n not in done]): f.write(json.dumps(o)+'\n'); f.flush()
