import json,numpy as np
d=np.load('data/day6_capped_profiles.npz',allow_pickle=False); D=d['depth']; U=np.array([d['N2'][n,99-D[n]] for n in range(567)])*1e5
C={x['n']:x for x in map(json.loads,open('corner.jsonl'))}; L={x['n']:x for x in map(json.loads,open('long.jsonl'))}; T=('1188','1235','412')
B=(('2-2.5',2,2.5),('2.5-4',2.5,4),('4-6',4,6)); mx=lambda n,t,c,lo=0,hi=9:max((e for e in C[n]['r'][t] if lo<=e[0]<=hi),key=lambda e:e[c])
S=dict(wave=2,real=4,slow=5); rows={}
for k,c in S.items():
    r=[]
    for b,lo,hi in B:
        for t in T:
            e=[mx(n,t,c,lo,hi) for n in range(567)]; g=np.array([x[c] for x in e]); i=int(g.argmax()); r.append('| %s | %s s | %d of 567 | %.4f | %.2f | %d levels, %.2f, %.1f, %.1f |'%(b,t,(g>1e-4).sum(),g[i],e[i][0],D[i],U[i],d['lat_deg'][i],d['lon_deg'][i]))
    rows[k]='\n'.join(r)
def pct(c): 
    o=[]
    for t in T: g=np.array([mx(n,t,c)[c] for n in range(567)]); o.append('| %s s | '%t+' | '.join('%.4f'%v for v in np.percentile(g,[0,5,25,50,75,95,100]))+' |')
    return '\n'.join(o)
def ratio(c):
    o=[]; up=0
    for b,lo,hi in B:
        a={t:np.log1p(np.array([mx(n,t,c,lo,hi)[c] for n in range(567)])/100)/float(t) for t in T}
        o.append('| %s | '%b+' | '.join('%.3f / %.3f / %.3f'%tuple(np.percentile(a[t]/a['412'],[0,50,100])) for t in T[:2])+' |'); 
        print(c,b,'ratio>1 at 1188/1235:',[(a[t]>a['412']).sum() for t in T[:2]],'max excess per s',max((a[t]-a['412']).max() for t in T[:2]))
    return '\n'.join(o)
h=np.array([mx(n,'1235',4)[4] for n in range(567)]); hb=[0,.1,.5,1,2,3,4,5,6,8]; hh=np.histogram(h,hb)[0]; h8=np.histogram([mx(n,'1188',4)[4] for n in range(567)],hb)[0]
lw={t:[max(L[n]['r'][t],key=lambda e:e[2]) for n in range(567)] for t in T}
lr=[]
for l in(8.,12.,16.):
    for t in T: g=np.array([max(e[2] for e in L[n]['r'][t] if e[0]==l) for n in range(567)]); lr.append('| %g | %s s | %d of 567 | %.5f |'%(l,t,(g>1e-4).sum(),g.max()))
tab='\n'.join('| %d | %d | %.2f | %.1f | %.1f | %.4f | %.3f | %.3f | %.3f | %.4f | %.5f @%g | %.5f @%g |'%(n,D[n],U[n],d['lat_deg'][n],d['lon_deg'][n],mx(n,'1235',2)[2],mx(n,'1188',4)[4],mx(n,'1235',4)[4],mx(n,'412',4)[4],mx(n,'1235',5)[5],lw['1188'][n][2],lw['1188'][n][0],lw['1235'][n][2],lw['1235'][n][0]) for n in range(567))
open('capped-columns-real-profiles-base.md','w').write(f'''# Linear check on the 567 real capped Jupiter columns, day 6

Offline linear algebra only. No snapy run and no GitHub write.

## Answer

- **At 2 to 6 cells, none of the 567 columns has a growing oscillating wave** at 1188 s, 1235 s or 412 s. With the filter, the closest is -0.013% per step at both steps, at 6 cells.
- **At 8 to 16 cells, outside the three bands asked for, yes.** A slow oscillating wave grows with the filter and decays in the 412 s control: 315 columns at 1188 s and 324 at 1235 s. The fastest found is 0.0025% per 1188 s step and 0.0029% per 1235 s step, near 10 cells.
- **So columns do grow at 1188 and 1235 s but not at 412 s. By Xi's rule that reopens the Jupiter row.** It is not the fast growth seen on JW06. At 0.0029% per step, the wave takes about 490 days to grow by a factor e.
- **Every column also has non-oscillating growth, in the control too,** at nearly the same rate per second. The filter does not cause it.

**Coverage: these 567 columns only,** picked for seven or more levels at N2 > 1e-5 s^-2, from one dump. The 5,494 columns at 0.5e-5 s^-2 are not covered.

## 1. Inputs and checks

cshsgy/snapy at `602434cd41a4a49b5de353f226953b026d2afe63`, `figs/advlim/column/day6_capped_profiles.npz`, sha256 `d82076d2c6f90d304e410c3e4780025ed840f620b20af398769aeedba41dd64c`.

- **Index:** depth and position match for all 567 columns. Depths recomputed from the stored N2 all match: 7 levels (3 columns), 8 (253), 9 (298), 10 (8), 11 (2), 12 (3).
- **Grid:** 100 levels, same heights as the day-6 mean column. The spacing alternates between 2.992 and 3.008 km because the radius is stored in single precision. The mean is 3.000 km, which is my grid. With exactly 3 km spacing, three columns change depth; one of them drops to no cap, because its top level sits at the threshold.
- **Against the mean column:** p/rho is within -1.3% to +3.1% at every level.

## 2. Method

Each profile is used as given at all 100 levels, through its own p/rho and bottom pressure. Nothing is filled from the mean. The model rebalances the column at rest, which changes p and rho by at most 7.6e-5 (15 columns sampled).

- **Settings:** A12 deck, 100 x 3 km, g = 22 m/s2. Filter at cfl 1.35 strength at 1188 and 1235 s; no filter at 412 s.
- **Main scan:** C48 corner cell, 11 wavelengths from 2 to 6 cells, directions 0, 45, 105 and 135 degrees.
- **"Growing"** means more than 0.0001% per step.
- **Classes, as in my earlier report:** *oscillating wave* (period under 175 h); *real* growth (no oscillation); *very slow pairs* (period over 175 h). I group the last two as non-oscillating. In four sampled columns, every growing slow pair had a period above 3,000 h, so the cut-off does not decide the result.
- **Controls:** the same code reproduces four earlier constructed-column rates, including growth of 0.146% and 0.684% per 1235 s step.

## 3. Oscillating waves, 2 to 6 cells

Rates in % per step. Negative means decay. The last column gives depth, N2 just under the cap (1e-5 s^-2), latitude and longitude of the fastest column.

| Band (cells) | Step | Growing | Fastest | Wavelength | Column |
|---|---|---:|---:|---:|---|
{rows['wave']}

Largest rate per column over all three bands:

| Step | Min | 5% | 25% | Median | 75% | 95% | Max |
|---|---:|---:|---:|---:|---:|---:|---:|
{pct(2)}

Two follow-ups agree, with no growing wave:
- **Each column's own cell shape** (all 567; six wavelength and direction pairs): closest -0.020% per step.
- **Finer directions** (the 28 columns closest to growth; every 15 degrees, seven wavelengths): closest -0.013%.

## 4. Oscillating waves, 8 to 16 cells

This was a side check. These waves are outside the requested bands.

| Wavelength (cells) | Step | Growing | Fastest, % per step |
|---:|---|---:|---:|
{chr(10).join(lr)}

- **Fastest column:** 8 levels, N2 under the cap 0.96e-5 s^-2, 30.8 S, 276.6 E. A finer scan of three columns puts the peak near 10 cells: 0.0025% at 1188 s and 0.0029% at 1235 s.
- **Same wave in the control:** at 12 cells it grows 0.0019% per 1188 s step and decays 0.0007% per 412 s step, with the same period (54.8 h) and structure.
- **It is not a cap wave by position.** In that column its vertical wind peaks at level 67, more than 20 levels below the cap.
- **Depth does not select it:** 199 of 253 columns at 8 levels grow, 120 of 298 at 9, and 5 of the other 16. Median N2 under the cap is 0.79e-5 s^-2 in the growing columns and 0.71e-5 in the others.
- **Own cell shape** (12 and 16 cells): 270 columns grow at 1188 s and 289 at 1235 s, at most 0.0013%. None grows at 412 s.
- **Other storage path** (static reference; three columns): same sign near the peak, and faster, up to 0.0042% at 1235 s.
- **The day-6 mean column behaves similarly but more weakly:** at most 0.00006% per step on the main path and 0.0004% on the static one. This growth is therefore not special to capped columns.
- **Size:** over one day the fastest wave would grow by about 0.2%. The one-day pair could not show it.
- **Not modelled:** wind, rotation, moisture and damping by the real flow. At rates this small they could easily decide the sign. That is a judgement, not a tested result.

## 5. Non-oscillating growth

**Real growth**

| Band (cells) | Step | Growing | Fastest, % per step | Wavelength | Column |
|---|---|---:|---:|---:|---|
{rows['real']}

Largest rate per column over the three bands:

| Step | Min | 5% | 25% | Median | 75% | 95% | Max |
|---|---:|---:|---:|---:|---:|---:|---:|
{pct(4)}

| Largest real growth, % per step | {' | '.join('%g-%g'%(a,b) for a,b in zip(hb,hb[1:]))} |
|---|{'---:|'*len(hh)}
| Columns at 1188 s | {' | '.join(map(str,h8))} |
| Columns at 1235 s | {' | '.join(map(str,hh))} |

Filter over control, rate per second (min / median / max over columns):

| Band (cells) | 1188 s | 1235 s |
|---|---:|---:|
{ratio(4)}

The filter runs grow slightly slower per second than the control in every column. All 567 columns contain at least one slightly unstable layer (N2 < 0), and growth is faster where that layer is more unstable (rank correlation -0.96). In four sampled columns it peaks at levels 43 to 83, below the cap. This looks like dry convection in a model with no moist physics; I have not tested that further.

**Very slow pairs**

| Band (cells) | Step | Growing | Fastest, % per step | Wavelength | Column |
|---|---|---:|---:|---:|---|
{rows['slow']}

Filter over control, rate per second (min / median / max):

| Band (cells) | 1188 s | 1235 s |
|---|---:|---:|
{ratio(5)}

In the 2-2.5 and 2.5-4 cell bands, one column runs up to 4% faster per second with the filter, an excess of at most 1.1e-8 per second. It also grows in the control. All other columns are slower with the filter.

## 6. Limits

- One capped column is repeated horizontally. Real neighbours differ, so these are not rates for the planet.
- Left out: moisture and latent heat, wind and shear, rotation, horizontal temperature gradients, panel seams, single-precision rounding, sedimentation and nonlinear effects.
- The long-wave check covers 8, 12 and 16 cells at 45 and 135 degrees for all columns. The count of growing columns is therefore a lower bound.
- The filter and the longer step change together between the two arms.
- These numbers have not been checked by anyone else.

## 7. All 567 columns

Every column has real (non-oscillating) growth at every step, so all are listed. Rates are % per step. "Wave" is the largest oscillating rate at 2-6 cells. "Long wave" is the largest at 8, 12 or 16 cells, with its wavelength after @; above 0.0001 counts as growing. N2 is just under the cap, in 1e-5 s^-2. "Column" is the row in the published file, from 0.

| Column | Depth | N2 | Lat | Lon | Wave 1235 s | Real 1188 s | Real 1235 s | Real 412 s | Slow pair 1235 s | Long wave 1188 s | Long wave 1235 s |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
{tab}
''')
