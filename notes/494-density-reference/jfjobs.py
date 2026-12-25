import itertools as it
J={k:[] for k in 'abcdefg'}; S=(41,42,43)
def add(k,base,wbs=(0,5),seeds=S,cts=(0,1)):
    for s,wb,c in it.product(seeds,wbs,cts): J[k].append(f"SNAP_DIAG_WB={wb} case={k} seed={s} ct={c} {base}")
P=(('250','348'),('348','250'))
for (l,h),y,g in it.product(P,('.05','.65'),('0','-0.001','-10')): add('a',f"Tl={l} Th={h} yl={y} yh={y} g={g}")
for g in ('0','-10'):
    for l,h in (('300','320'),('320','300')): add('b',f"Tl={l} Th={h} g={g}")
    for l,h in P: add('b',f"Tl={l} Th={h} g={g} V=40"); add('e',f"Tl={l} Th={h} yl=.65 yh=.05 g={g}")
for y,V in it.product(('.80','.90'),('0','-0.1')): add('c',f"Tl=348 Th=348 yl={y} yh=.05 V={V} steps=7040")
for l in ('348','grad'): add('d',f"Tl={l} Th=348 yl=.05 yh=.05 V=0 steps=7040",seeds=(0,)+S,cts=(0,))
add('d',"Tl=grad Th=348 yl=.05 yh=.05 V=-40",cts=(0,))
for t,y,g in it.product(('250','348'),('.05','.65'),('0','-0.001','-10')): add('f',f"Tl={t} Th={t} yl={y} yh={y} g={g}",cts=(0,))
G="Tl=348 Th=348 yh=.05 n=48 scheme=1 key454=1 dt=110"
for y in ('.80','.90'): add('g',f"{G} yl={y} V=0 steps=40",cts=(0,))
add('g',f"{G} yl=.80 V=-0.1 steps=20",cts=(0,))
for k,v in J.items(): open(f'jf/{k}.jobs','w').write('\n'.join(v)+'\n'); print(k,len(v))
