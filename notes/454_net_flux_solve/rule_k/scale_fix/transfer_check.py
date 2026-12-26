from smooth import *
two.CASE=two.CASE.replace('type: weno5','type: dc'); n=192
for dT in(.01,1.):
    s=Sm(n,'A',0,.01,-40.,1.25,bump(.05,0.,8000.,dT)); s.dg=None; u=s.u0.copy(); o=np.s_[12:-12]; assert 'type: dc' in two.CASE
    for k,(w0,w1,w2) in enumerate(RK):
        L,F1=s.explicit(u); X=two.Mesh2.solve(s,u,L,F1,w2*s.dt,'A',1); F=s.F[0]; X2=solveA(s,u,L,F1,w2*s.dt); A0=F1[S3].sum(0)[0,1:-1]; A1=s.explicit(u+w2*X)[1][S3].sum(0)[0,1:-1]
        print(os.environ['SVER'],'bump %g K stage %d: E = %.4f (transfer change %.2e kg/m2; dense and sparse solve differ by %.0e)'%(dT,k+1,abs(F-A1)[o].max()/abs(A1-A0)[o].max(),abs(A1-A0)[o].max(),abs(X-X2).max()/abs(X).max()))
