import numpy as np,json,glob,os
a=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','day6_capped_thr05_profiles.npz'),allow_pickle=False); b=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','day6_capped_profiles.npz'),allow_pickle=False)
D=a['depth']; ka=list(zip(a['j'].tolist(),a['i'].tolist())); B={k:n for n,k in enumerate(zip(b['j'].tolist(),b['i'].tolist()))}
print({k:a[k].shape for k in a.files},'unique',len(set(ka)),'567 inside set',sum(k in B for k in set(ka)|set(B) if k in B and k in set(ka)))
print('depth hist',dict(zip(*[x.tolist() for x in np.unique(D,return_counts=True)])))
G=[n for n in range(len(D)) if D[n]>=14]; sel=[n for n in G if ka[n] not in B]; print('14+',len(G),'in 567',len(G)-len(sel),'selected',len(sel))
N=a['N2'].astype(float); s=N[:,::-1]>.5e-5; d2=np.where(s.all(1),100,(~s).argmax(1)); print('stored depth vs N2 mismatches',(d2!=D).sum())
z=a['z_km']*1e3; T=a['T'].astype(float); q=22/T*(np.gradient(T,z,axis=1)+22/a['cp'].astype(float)); print('N2 recompute diff e-5',abs(q-N).max()*1e5,'z same',np.array_equal(a['z_km'],b['z_km']))
c=[(n,B[ka[n]]) for n in range(len(D)) if ka[n] in B]; print('overlap rows',len(c),'identical T,p,rho',all(np.array_equal(a[v][[x for x,_ in c]],b[v][[y for _,y in c]]) for v in('T','p','rho')))
S=np.array(sel); u=np.array([N[n,99-D[n]] for n in S])*1e5; print('sel depth',dict(zip(*[x.tolist() for x in np.unique(D[S],return_counts=True)])),'N2 under',u.min(),np.median(u),u.max(),'lat',a['lat_deg'][S].min(),a['lat_deg'][S].max(),'cap mean N2',np.percentile([N[n,100-D[n]:].mean()*1e5 for n in S],[0,50,100]),'finite',all(np.isfinite(a[v]).all() for v in a.files))
for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','*thr05*index*.json')):
    I=json.load(open(f)); ix=I['index']; print({k:v for k,v in I.items() if k!='index' and 'lat' not in k}); print('index mismatches',len(ix),sum((e['j'],e['i'],e['depth_levels'])!=(ka[n][0],ka[n][1],int(D[n])) for n,e in enumerate(ix)))
np.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sel.npy'),S)
