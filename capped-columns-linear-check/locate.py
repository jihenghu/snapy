"""locate.py : cube panel, cell indices and distance to the panel edge and corner for each published column (row j, column i of the 96 x 144 dump), checked against its lat/lon.
Writes locate.json and the ranked table of the fastest 8/12/16-cell waves. Needs data/day6_capped_profiles.npz, long.jsonl and ownlong.json."""
import json,itertools,numpy as np
NAMES=('+X','+Y','-X','+Z','-Y','-Z')            # CS_FACE_NAMES, snapy src/layout/cubed_sphere_layout.cpp:246; panel number = 3*(j//48) + i//48
d=np.load('data/day6_capped_profiles.npz',allow_pickle=False); j,i=d['j'].astype(int),d['i'].astype(int); la,lo=np.radians(d['lat_deg'].astype(float)),np.radians(d['lon_deg'].astype(float))
V=np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]; t=lambda k:np.tan((k%48+.5)*np.pi/96-np.pi/4); L=np.c_[np.ones(len(i)),t(i),t(j)]; L/=np.linalg.norm(L,axis=1)[:,None]
F=3*(j//48)+i//48
for f in range(6):                               # try all 48 axis orientations; the panel centre is the first row of the best one
    m=F==f; fit=[]
    for p in itertools.permutations(range(3)):
        for s in itertools.product((1,-1),repeat=3):
            R=np.zeros((3,3)); R[range(3),p]=s; fit.append((np.degrees(2*np.arcsin(np.linalg.norm(L[m]@R-V[m],axis=1)/2)).max(),R.astype(int).tolist()))
    fit.sort(key=lambda x:x[0]); c=fit[0][1][0]; k=int(np.abs(c).argmax()); name=('+' if c[k]>0 else '-')+'XYZ'[k]
    assert name==NAMES[f] and fit[0][0]<1e-3; print('panel',f,name,'columns',m.sum(),'max position error %.1e deg, next best orientation %.0f deg'%(fit[0][0],fit[1][0]))
a,b=i%48,j%48; da,db=np.minimum(a,47-a),np.minimum(b,47-b); edge,dc=np.minimum(da,db),np.hypot(da,db)
g={x['n']:{k:max(x['r'][k],key=lambda e:e[2]) for k in x['r']} for x in map(json.loads,open('long.jsonl'))}; own={x['n']:max(e[2] for e in x['r']['1235']) for x in json.load(open('ownlong.json'))}
top=sorted(g,key=lambda n:-g[n]['1235'][2])[:10]
print('| Rank | Column | Lat, lon | Panel | i, j in panel | i, j in dump | Cells to nearest edge | Cells to nearest corner (i, j; straight line) | 1188 s | 1235 s | 1235 s, own cell shape |\n|---:|---:|---|---|---|---|---:|---|---:|---:|---:|')
for r,n in enumerate(top,1): print('| %d | %d | %.1f, %.1f | %d (%s) | %d, %d | %d, %d | %d | %d, %d; %.1f | %.5f | %.5f | %.5f |'%(r,n,d['lat_deg'][n],d['lon_deg'][n],F[n],NAMES[F[n]],a[n],b[n],i[n],j[n],edge[n],da[n],db[n],dc[n],g[n]['1188'][2],g[n]['1235'][2],own[n]))
G=[n for n in g if g[n]['1235'][2]>1e-4]; q=lambda x:'%.0f / %.0f / %.0f'%tuple(np.percentile(x,[25,50,75])); print('edge distance quartiles: growing',q(edge[G]),'all',q(edge),'; corner straight line: growing',q(dc[G]),'all',q(dc),'; growing',len(G))
json.dump([dict(column=n,panel=int(F[n]),name=NAMES[F[n]],i=int(a[n]),j=int(b[n]),edge=int(edge[n]),corner_i=int(da[n]),corner_j=int(db[n])) for n in range(len(i))],open('locate.json','w'))
