import sys; n=int(sys.argv[1]); tend=float(sys.argv[2]); sys.argv=["x","none"]
exec(open("chk.py").read().split('if mode=="contact"')[0])
def rho(on):
    L=192000.; m,b,sl=mk(n,on); eos=b.module("hydro.eos"); dz=L/n; z=(torch.arange(n,dtype=torch.float64)+.5)*dz
    pr=lambda z:(.35+.3*torch.sin(2*math.pi*z/L),348.+20.*torch.sin(2*math.pi*z/L+1.))
    s=m.initialize([{"hydro_w":pad(state(*pr(z),-40.,E.RU))}])[0]; dt=.3125*dz/500.; N=round(tend/dt)
    for k in range(N):
        m.set_cycle(k+1)
        for q in range(3): m.forward(s,dt,q)
    r=eos.compute("U->W",(s[0]["hydro_u"].clone(),))[0][sl[1:]][0,0]; e=state(*pr(z+40.*N*dt),-40.,E.RU)[0,0,0]
    return float((r-e)[slice(n//2-n//12,n//2+n//12)].abs().mean())
a,c=rho(False),rho(True); print("n",n,"t",tend,"rho off %.3e on %.3e ratio %.1f"%(a,c,c/a))
