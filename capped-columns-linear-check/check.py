import json, numpy as np
P='data/'; d=np.load(P+'day6_capped_profiles.npz',allow_pickle=False); I=json.load(open(P+'day6_capped_index.json')); M=json.load(open(P+'day6_start.json'))
z=d['z_km']*1e3; print('dz unique m',np.unique(np.diff(z).round(3)),'mean',np.diff(z).mean(),'z equals mean col',np.allclose(d['z_km'],M['z_km']),'finite',all(np.isfinite(d[k]).all() for k in d.files))
T,p,rho,cp=[d[k].astype(float) for k in('T','p','rho','cp')]
N=22/T*(np.gradient(T,z,axis=1)+22/cp); print('N2 recompute max diff e-5',1e5*abs(N-d['N2']).max())
def dep(N): 
    s=N[:,::-1]>1e-5; return np.where(s.all(1),100,(~s).argmax(1))
D=d['depth']; print('depth recomputed mismatches',(dep(N)!=D).sum(),'stored N2',(dep(d['N2'].astype(float))!=D).sum())
Ne=22/T*(np.gradient(T,3000.,axis=1)+22/cp); De=dep(Ne); print('depth with exact 3000 m spacing: changed',(De!=D).sum(),dict(zip(*np.unique(De,return_counts=True))),'stored',dict(zip(*np.unique(D,return_counts=True))))
ix=I['index']; print('index mismatch',sum((e['j'],e['i'],e['depth_levels'])!=(int(a),int(b),int(c)) for e,a,b,c in zip(ix,d['j'],d['i'],D)),'under-cap N2 diff',max(abs(e['N2_under_cap']-d['N2'][k,99-D[k]]) for k,e in enumerate(ix)))
for k in(0,100,300,500,566): print('spot',k,ix[k]['depth_levels'],'levels from top N2e-5',np.round(d['N2'][k,::-1][:14]*1e5,2),'lat',ix[k]['lat_deg'],d['lat_deg'][k])
rt=p/rho; r0=np.array(M['p_Pa'])/np.array(M['rho']); q=rt/r0-1; print('p/rho vs mean col: min %.4f max %.4f; at levels'%(q.min(),q.max()),[(l,round(float(q[:,l].min()),4),round(float(q[:,l].max()),4)) for l in(0,30,60,70,80,90,99)])
print('T99 range',T[:,99].min(),T[:,99].max()); f=np.polyfit(z[93:]/1e3,T[:,93:].T,1)[0]; n=22/T[:,93:].mean(1)*(f*1e-3+22/cp[:,96]); print('fit N2 93-99 e-5',n.min()*1e5,np.median(n)*1e5,n.max()*1e5)
hb=(p[:,1:]-p[:,:-1])/3000+22*.5*(rho[:,1:]+rho[:,:-1]); print('hydrostatic residual / g rho: max',abs(hb/(11*(rho[:,1:]+rho[:,:-1]))).max())
print('N2 by level median e-5',[(l,round(float(np.median(N[:,l])*1e5),2)) for l in range(80,100)]); print('max single-level N2 e-5',N.max()*1e5,np.unravel_index(N.argmax(),N.shape))
print('levels 0-90: N2 pct5/50/95 of column mean over 80-90',np.percentile(N[:,80:91].mean(1)*1e5,[5,50,95]),'min layer',N.min()*1e5)
print('level with largest N2 count >3e-5',[(int(l),int((N[:,l]>3e-5).sum())) for l in range(100) if (N[:,l]>3e-5).any()])
