import numpy as np
import os; G=os.environ['GATE0_OUT']+'/'; C=[l.split() for l in open('c.txt')]; Q=('density','vapour','temperature'); FL=np.array([1e-12,1e-12,1e-9])
nm=lambda c,s,k='':f'{c[0]}_{s}_{c[1]}_{c[2]}_1{k}.npz'; SA='A_1_0'; ST='today_0_0'
same=0; mx=0; B=[]; R=[]; steps=[]
for c in C:
    A,f,o,x=[np.load('out/'+p) for p in('A/'+nm(c,SA),'off/'+nm(c,ST),'on/'+nm(c,ST,'_1'),'offkey/'+nm(c,ST))]
    for n,(a,b) in enumerate(((A,'ord/'+nm(c,SA)),(f,'ord/'+nm(c,ST)),(o,'ordk/'+nm(c,ST,'_1')))):
        b=np.load(G+b)['u']; same+=np.array_equal(a['u'],b); mx=max(mx,abs(a['u']-b).max())
    B.append((np.array_equal(f['U'],x['U']),abs(f['U']-x['U']).max(),len(f['U'])-1,c)); N=len(A['L1'])-1; steps.append(N)
    for key,t in(('off',f),('on',o)):
        for kind in('L1','Li'):
            a,b=A[kind][1:],t[kind][1:]; pa,pb=a.max(0),b.max(0)
            for i in range(3): R.append(dict(key=key,kind=kind,c=c,q=Q[i],peak=pa[i]/pb[i],last=a[-1,i]/b[-1,i],same=(a[:,i]/b[:,i]).max(),ks=int((a[:,i]/b[:,i]).argmax())+1,ka=int(a[:,i].argmax())+1,kb=int(b[:,i].argmax())+1,N=N,pa=pa[i],pb=pb[i],fl=pa[i]<FL[i] and pb[i]<FL[i],la=pa[i]<FL[i]))
print('final states bitwise equal to saved:',same,'of',3*len(C),'largest difference',mx)
print('27ee739d vs bede14e9, key and closure off: whole history equal',sum(b[0] for b in B),'of',len(B),'largest diff',max(b[1] for b in B),'steps',sum(b[2] for b in B))
sh=lambda r,k:f"{r[k]:.4f} {r['c'][0]} V={r['c'][1]} dz={96000//int(r['c'][2])} {r['q']}; A peak {r['pa']:.4e} at step {r['ka']}, today {r['pb']:.4e} at {r['kb']}, of {r['N']}; last {r['last']:.4f}"
for kind in('L1','Li'):
    for key in('off','on'):
        X=[r for r in R if r['kind']==kind and r['key']==key]
        print(f"== {kind} key {key}: n={len(X)} peak>1.1: {sum(r['peak']>1.1 for r in X)} peak>1: {sum(r['peak']>1 for r in X)} last>1.1: {sum(r['last']>1.1 for r in X)} last>1: {sum(r['last']>1 for r in X)} both below floor: {sum(r['fl'] for r in X)} A peak below floor: {sum(r['la'] for r in X)} peak not last step A/today: {sum(r['ka']<r['N'] for r in X)}/{sum(r['kb']<r['N'] for r in X)}")
        for r in sorted(X,key=lambda r:-r['peak'])[:4]: print('  peak',sh(r,'peak'))
        r=max(X,key=lambda r:r['last']); print('  last',sh(r,'last'))
        for i in Q: r=max((r for r in X if r['q']==i),key=lambda r:r['peak']); print('  by',i,sh(r,'peak'))
        r=max(X,key=lambda r:r['same']); print('  same-step ratio, exploratory:',f"{r['same']:.4f} at step {r['ks']}",r['c'],r['q'],'count>1.1',sum(r['same']>1.1 for r in X)); [print('   ',f"{r['same']:.3f} step {r['ks']}/{r['N']}",r['c'],r['q']) for r in sorted(X,key=lambda r:-r['same']) if r['same']>1.1][:12]
import csv
w=csv.writer(open('out/peak.csv','w')); w.writerow('key error profile wind cells quantity peak_A step_A peak_today step_today steps peak_ratio last_ratio both_below_floor'.split())
for r in R: w.writerow([r['key'],{'L1':'mean','Li':'largest'}[r['kind']],*r['c'],r['q'],repr(float(r['pa'])),r['ka'],repr(float(r['pb'])),r['kb'],r['N'],repr(float(r['peak'])),repr(float(r['last'])),r['fl']])
