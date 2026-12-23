"""random200.py out nproc mode : same model as run.py (the 567) on the 200 random day-6 columns outside the 0.5e-5 set; n = row in the 13,824-column release.
modes: corner = main scan (panel-corner cell); own = each column's own cell; near = 15-degree directions for the columns closest to growth in either band; ref = rows of the 567 already reported, as a control on this script."""
import csv,hashlib,run
from run import *
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data',''); F=H+'day6_all13824_profiles.npz'
assert hashlib.sha256(open(F,'rb').read()).hexdigest()=='8fccadc6fd55f1085a994e83b6de2b29c381f9f99eb2d6cac14eb215b36562b0'
m=sys.argv[3] if len(sys.argv)>3 else ''; MP={(int(c['j']),int(c['i'])):int(c['row']) for c in csv.DictReader(open(H+'day6_all13824_index.csv'))}
OLD=X; s=np.load(H+'day6_random200_thr05_profiles.npz',allow_pickle=False); SEL=[MP[k] for k in zip(s['j'].tolist(),s['i'].tolist())]
a=np.load(F,allow_pickle=False); run.X=X={k:a[k] for k in ('T','p','rho','N2','j','i','lat_deg','lon_deg','panel_tile','depth_thr05','depth_thr1e5','z_km')}
run.RTC=X['p'].astype(float)/X['rho'].astype(float); run.P0C=X['p'][:,0].astype(float); LG=(8.,10.,12.,16.); D4=(0,45,105,135)
PT={'corner':[(l,q) for l in LAM+LG for q in D4],'own':[(2.25,15),(2.51,15),(2.51,75),(3.99,45),(6.,45),(6.,135)]+[(l,q) for l in LG for q in(45,135)],
    'near':[(l,q) for l in(2.25,2.51,3.25,3.99,4.75,5.5,6.,8.,9.,10.,11.,12.) for q in(0,15,30,45,105,120,135)],'ref':[(l,q) for l in(2.51,6.,8.,10.,12.,16.) for q in(45,135)]}
def go3(n):
    C=run.col(n); p=run.geo(n,'own' if m=='own' else 'corner'); return dict(n=int(n),r={'%.0f'%S[1]:[[l,q]+pt(C,S,p,l,q) for l,q in PT[m]] for S in S3})
if __name__=='__main__':
    N=SEL
    if m=='near':
        R=[json.loads(l) for l in open('r200_corner.jsonl')]; k=lambda f:[x['n'] for x in sorted(R,key=lambda x:-max(e[2] for e in x['r']['1235'] if f(e[0])))[:14]]; N=sorted(set(k(lambda l:l<=6))|set(k(lambda l:l>6)))
    if m=='ref': N=[MP[int(OLD['j'][c]),int(OLD['i'][c])] for c in(341,244,364)]
    out=sys.argv[1]; done={json.loads(l)['n'] for l in open(out)} if os.path.exists(out) else set()
    with Pool(int(sys.argv[2])) as P, open(out,'a') as f:
        for o in P.imap_unordered(go3,[n for n in N if n not in done]): f.write(json.dumps(o)+'\n'); f.flush()
