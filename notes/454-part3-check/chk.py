# section 8.5 figures on a bede14e9 build. args: mode
import sys, math, torch, yaml, tempfile, snapy
torch.set_num_threads(1)
mode=sys.argv[1]; sys.argv=[sys.argv[0]]
import explicit as E
MU=E.MU
def mk(n,on,g=0.):
    c=yaml.safe_load(E.DECK); c["geometry"]["cells"]["nx1"]=n; c["forcing"]["const-gravity"]["grav1"]=g
    if on: c["dynamics"]["reconstruct"]["vertical"]["consistent-temperature"]=True
    with tempfile.NamedTemporaryFile("w",suffix=".yaml") as f:
        yaml.safe_dump(c,f); f.flush(); m=snapy.Mesh(snapy.MeshOptions.from_yaml(f.name))
    b=m.blocks[0]; b.to(torch.device("cpu")); return m,b,tuple(b.part((0,0,0),False))
def state(y,T,wind,RU):
    n=len(y); w=torch.zeros(7,1,1,n,dtype=torch.float64); w[6]=y; w[5]=(1-w[6])*(.15*MU[1]/(.85*MU[0]+.15*MU[1]))
    R=(RU/MU*torch.stack((1-w[5]-w[6],w[5],w[6]),-1)).sum(-1)[0,0]; w[4]=1e5; w[0]=w[4]/(R*T); w[1]=wind; return w
def fix(w,T,eos):  # density from the EOS's own temperature
    w=w.clone(); w[0]*=eos.compute("W->T",(w,))/T; return w
pad=lambda w: torch.nn.functional.pad(w,(3,3,0,0,0,0),mode="replicate")
def temp(s,eos,sl): return eos.compute("W->T",(eos.compute("U->W",(s[0]["hydro_u"].clone(),)),))[sl[1:]][0,0]
def contact(fixd,wind,steps,n=384):
    m,b,sl=mk(n,True); eos=b.module("hydro.eos"); y=torch.full((n,),.05,dtype=torch.float64); y[:n//2]=.65
    w=state(y,348.,wind,E.RU)
    if fixd: w=fix(w,348.,eos)
    s=m.initialize([{"hydro_w":pad(w)}])[0]; mid=slice(n//2-16,n//2+16)
    T=temp(s,eos,sl)-348.; print("contact eosinit",fixd,"wind",wind,"start: signed min/max %.7e %.7e"%(T.min(),T.max()))
    pk=0
    for k in range(steps):
        m.set_cycle(k+1)
        for q in range(3): m.forward(s,.3125,q)
        assert not m.check_redo(s)
        pk=max(pk,float((temp(s,eos,sl)-348.)[mid].abs().max()))
        if k+1 in (80,steps): print("  steps",k+1,"peak %.4e"%pk,flush=True)
def order(fixd,on,n):
    L=192000.; m,b,sl=mk(n,on); eos=b.module("hydro.eos"); dz=L/n; z=(torch.arange(n,dtype=torch.float64)+.5)*dz
    pr=lambda z:(.35+.3*torch.sin(2*math.pi*z/L),348.+20.*torch.sin(2*math.pi*z/L+1.))
    y,T=pr(z); w=state(y,T,-40.,E.RU)
    if fixd: w=fix(w,T,eos)
    s=m.initialize([{"hydro_w":pad(w)}])[0]; dt=.3125*dz/500.; N=round(10/dt)
    for k in range(N):
        m.set_cycle(k+1)
        for q in range(3): m.forward(s,dt,q)
    _,Te=pr(z+40.*N*dt); return float((temp(s,eos,sl)-Te)[slice(n//2-n//12,n//2+n//12)].abs().mean())
if mode=="contact":
    for fd in (False,True):
        for wd in (-40.,40.): contact(fd,wd,160)
else:
    fd=mode=="fixed"; po=pn=None
    for n in (192,384,768,1536):
        a,c=order(fd,False,n),order(fd,True,n)
        print("order eosinit",fd,n,"T L1 off %.4e on %.4e gain %.1f"%(a,c,a/c),"" if po is None else "orders %.2f %.2f"%(math.log2(po/a),math.log2(pn/c)),flush=True); po,pn=a,c
