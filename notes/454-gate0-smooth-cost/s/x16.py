import sys; sys.argv=['x']; exec(open('s/score.py').read().split("G0,G1")[0])
for pr,s,ns in(('P1','A:1:0',(192,384,768)),('P2','A:1:0',(384,768)),('P2','A:0:0',(384,768))):
    for d in(1,4,16):
        t=[total(pr,s,'-.1' if d==16 else -.1,n,div=d) for n in ns]; print(pr,s,'step',110/d,'\n   rho',['%.3e'%x[0] for x in t],'T',['%.3e'%x[2] for x in t],'last order rho %.2f T %.2f'%tuple(np.log2(t[-2][i]/t[-1][i]) for i in(0,2)))
