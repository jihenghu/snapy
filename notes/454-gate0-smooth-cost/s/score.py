import numpy as np,os
NS=(48,96,192,384,768); Q=('rho','y','T'); FL=(1e-12,1e-12,1e-9)
import two_c as C
_S=np.load('out/states.npz')   # saved states in the scored window; the original read the full state files
def fld(d,a):
    n=a.replace(':','_'); p=n.split('_'); return _S[f'f/{d}/{n}'],_S[f"e/{p[0]}_{p[4].replace('-.1','-0.1')}_{p[5]}"]
L1=lambda d:abs(d).mean(1)
def total(pr,s,V,n,d='ord',div=1,k=''): f,e=fld(d,f'{pr}:{s}:{V}:{n}:{div}{k}'); return L1(f-e)
def space(pr,s,V,n):
    e=lambda k:fld('ord',f'{pr}:{s}:{V}:{n}:{k}')
    if V!=-40: f,x=e(1); g,_=e(4); er=L1(f-x); return [(er[i],'' if L1(f-g)[i]<=.1*er[i] or er[i]<FL[i] else 'NR') for i in range(3)]
    a,x=e(4); b,_=e(8); c,_=e(16); R=a/3-2*b+8*c/3; er=L1(R-x); df=L1(R-(2*c-b)); ct=s.split(':')[1]
    p,x=fld('ord',f'{pr}:expl:{ct}:0:-40:{n}:1'); q,_=fld('ord',f'{pr}:expl:{ct}:0:-40:{n}:2'); ee=L1(p-x); de=L1(p-q)
    return [(er[i],'') if df[i]<=.1*er[i] or er[i]<FL[i] else ((ee[i],'e') if de[i]<=.1*ee[i] or ee[i]<FL[i] else (er[i],'NR')) for i in range(3)]
G0,G1,OFF,TD='A:1:0','A:1:0.01','A:0:0','today:0:0'; bad=[]
for pr in('P1','P2'):
    for V in(-40,-.1,-.005):
        S={s:[space(pr,s,V,n) for n in NS] for s in(G0,G1,OFF)}; T={s:np.array([total(pr,s,V,n) for n in NS]) for s in(G0,G1,OFF,TD)}; T['today,key']=np.array([total(pr,TD,V,n,'ordk',1,':1') for n in NS]); T4=np.array([total(pr,TD,V,n,'ord',4) for n in NS])
        for i,q in enumerate(Q):
            print(f'\n== {pr} V {V} {q}'); o={}
            for s in(G0,G1,OFF):
                v=[S[s][j][i] for j in range(5)]; od=[('floor' if v[j+1][0]<FL[i] else round(float(np.log2(v[j][0]/v[j+1][0])),2)) for j in range(4)]; o[s]=(od,[v[j][1]+v[j+1][1] for j in range(4)])
                print(f'  space {s:9s}',' '.join('%.2e%s'%x for x in v),' order',od)
            for s in T:
                t=T[s][:,i]; print(f'  total {s:9s}',' '.join('%.2e'%x for x in t),' order',[round(float(np.log2(t[j]/t[j+1])),2) if t[j+1]>FL[i] else 'floor' for j in range(4)])
            print('  total today/4  ',' '.join('%.2e'%x for x in T4[:,i]))
            for j in(2,3):
                a,b=o[G0][0][j],o[OFF][0][j]; lab=f'{pr} {V} {q} {int(96000/NS[j])}->{int(96000/NS[j+1])}m'
                if 'NR' in o[G0][1][j]: bad.append(('S1','NOT RESOLVED',lab)); continue
                if a!='floor' and a<1.8: bad.append(('S1','miss',lab,a))
                if a=='floor': continue
                if 'NR' in o[OFF][1][j]: bad.append(('S2','NOT RESOLVED',lab)); continue
                if b=='floor' or a<b-.5: bad.append(('S2','miss',lab,a,b))
            for j,n in enumerate(NS):
                g=T[G0][j,i]
                if g<FL[i]: continue
                for nm,s in(('S3 off',OFF),('S3 today',TD),('S4',G1)):
                    if g>1.1*T[s][j,i]: bad.append((nm,'miss',f'{pr} {V} {q} {int(96000/n)}m','%.2e vs %.2e, x%.3g'%(g,T[s][j,i],g/T[s][j,i])))
print('\nPASS PASS' if not bad else '\nMISSES'); [print(*b) for b in sorted(bad)]
