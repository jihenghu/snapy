# New diagnostic (2026-12-25), not part of the original check: signed T-348 for the -40 m/s, g = 0, 50 s case.
# Shows where the 7.2e-9 K peak and the 2.6e-9 K disturbance sit, and their signs. usage: python signed.py
import sys; sys.argv=["x","none"]
exec(open("chk.py").read().split('if mode=="contact"')[0])
def go(name,yb,fixd,n):
    if n==768: E.DECK=E.DECK.replace("x1max: 192000.","x1max: 384000.")
    m,b,sl=mk(n,True); h=n//2; eos=b.module("hydro.eos"); y=torch.full((n,),.05,dtype=torch.float64); y[:h]=yb
    w=state(y,348.,-40.,E.RU); w=fix(w,348.,eos) if fixd else w
    s=m.initialize([{"hydro_w":pad(w)}])[0]; pk=0.; at=None
    for k in range(160):
        m.set_cycle(k+1)
        for q in range(3): m.forward(s,.3125,q)
        assert not m.check_redo(s)
        d=temp(s,eos,sl)-348.; v=d[h-16:h+16]; i=int(v.abs().argmax())
        if float(v[i].abs())>pk: pk=float(v[i].abs()); at=(k+1,i-16,float(v[i]))
    print("SIGNED",name,"n",n,"peak over all 160 steps %.4e K at step %d layer %+d signed %.4e"%(pk,*at))
    print("  step 160, layers -16..+15:"," ".join("%+.2e"%x for x in v.tolist()),flush=True)
    return v
for yb in (.65,.8,.9):
    r=go("%.2f/0.05 raw density"%yb,yb,False,384); f=go("%.2f/0.05 EOS density"%yb,yb,True,384)
    i=int(r.abs().argmax()); print("AT PEAK %.2f/0.05: layer %+d total %.4e = offset part %.4e + disturbance %.4e"%(yb,i-16,r[i],r[i]-f[i],f[i]))
go("0.05/0.05 EOS density",.05,True,384)
go("0.65/0.05 EOS density",.65,True,768); go("0.80/0.05 EOS density",.8,True,768)  # double height, same 500 m layers; run last
