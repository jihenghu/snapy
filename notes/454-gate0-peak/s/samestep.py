"""Same-step ratios, exploratory: every step at which the mean error of A is above 1.1 times that of today's solve. Reads the per-step errors saved by peak.py."""
import numpy as np
C=[l.split() for l in open('c.txt')]; Q=('density','vapour','temperature')
for key,d,k in(('off','off',''),('on','on','_1')):
    n=0; hit=[]
    for p,V,c in C:
        a=np.load(f'out/A/{p}_A_1_0_{V}_{c}_1.npz')['L1'][1:]; b=np.load(f'out/{d}/{p}_today_0_0_{V}_{c}_1{k}.npz')['L1'][1:]
        for i,q in enumerate(Q):
            n+=1; r=a[:,i]/b[:,i]; s=np.flatnonzero(r>1.1)+1
            if len(s): hit.append((p,V,96000//int(c),q,r.max(),int(r.argmax())+1,s,len(r),a[:,i].max()/b[:,i].max()))
    print(f"== key {key}: {len(hit)} of {n} series above 1.1 at some step; largest {max(h[4] for h in hit):.4f}; winds {sorted({h[1] for h in hit})}; layers {sorted({h[2] for h in hit})} m; quantities {sorted({h[3] for h in hit})}; largest peak ratio of these series {max(h[8] for h in hit):.4f}")
    l=max(hit,key=lambda h:h[6][-1]/h[7]); print(f"   latest as a fraction of the run: step {l[6][-1]} of {l[7]}; latest step number: {max(h[6][-1] for h in hit)}")
    for h in hit: print(f"  {h[0]} V={h[1]} dz={h[2]} {h[3]}: largest {h[4]:.4f} at step {h[5]}; above 1.1 at steps {','.join(map(str,h[6]))} of {h[7]}; peak ratio {h[8]:.4f}")
