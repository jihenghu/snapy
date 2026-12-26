import sys; exec(open('s/score.py').read().split("G0,G1")[0])
G0='A:1:0'; TD='today:0:0'; R=[]; W=[]
def linf(a,d='ord'): f,e=fld(d,a); return abs(f-e).max(1)
for pr in('P1','P2'):
  for V in(-40,-.1,-.005):
    for n in NS:
      g=total(pr,G0,V,n); lg=linf(f'{pr}:{G0}:{V}:{n}:1')
      for nm,t,l in(('key off',total(pr,TD,V,n),linf(f'{pr}:{TD}:{V}:{n}:1')),('key on',total(pr,TD,V,n,'ordk',1,':1'),linf(f'{pr}:{TD}:{V}:{n}:1:1','ordk'))):
        for i in range(3): R.append((g[i]/t[i],nm,pr,V,Q[i],96000//n,g[i],t[i])); W.append((lg[i]/l[i],nm,pr,V,Q[i],96000//n))
for nm in('key off','key on'):
  a=sorted([r for r in R if r[1]==nm],reverse=True); print(nm,'mean error: above 1:',sum(x[0]>1 for x in a),'of',len(a)); [print('  %.4f'%x[0],*x[2:6],'%.4e / %.4e'%x[6:]) for x in a[:6]]
  a=sorted([r for r in W if r[1]==nm],reverse=True); print(nm,'largest-value error: above 1:',sum(x[0]>1 for x in a),'of',len(a)); [print('  %.4f'%x[0],*x[2:]) for x in a[:4]]
R=[(total(pr,G0,V,n,div=4)[i]/total(pr,TD,V,n,div=4)[i],pr,V,Q[i],96000//n) for pr in('P1','P2') for V in(-40,-.1,-.005) for n in NS for i in range(3)]; R.sort(reverse=True); print('A and today both at a quarter of the base step, key off: above 1:',sum(x[0]>1 for x in R),'of',len(R)); [print('  %.4f'%x[0],*x[1:]) for x in R[:5]]
D=max((abs(total(pr,TD,V,n,'ordk',1,':1')[0]/total(pr,TD,V,n)[0]-1),pr,V,96000//n) for pr in('P1','P2') for V in(-40,-.1,-.005) for n in NS); print('largest key on / key off change in density error',D)
