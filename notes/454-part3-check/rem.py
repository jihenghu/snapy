import sys; which=sys.argv[1]; sys.argv=["x","none"]
import torch
src=open("chk.py").read().split('if mode=="contact"')[0]; exec(src)
def go(yb,on,n,wind=-40.):
    m,b,sl=mk(n,on); m2=n//2; eos=b.module("hydro.eos"); dz=192000./n
    # n=768 is a taller column at the same 500 m layers
    y=torch.full((n,),.05,dtype=torch.float64); y[:m2]=yb
    w=fix(state(y,348.,wind,E.RU),348.,eos); s=m.initialize([{"hydro_w":pad(w)}])[0]; out=[]
    for k in range(160):
        m.set_cycle(k+1)
        for q in range(3): m.forward(s,.3125,q)
        if k+1 in (80,120,140,160):
            d=(temp(s,eos,sl)-348.)[m2-16:m2+16].abs(); out.append("%d: %.2e at %+d"%(k+1,d.max(),int(d.argmax())-16))
    d=(temp(s,eos,sl)-348.); print("yb",yb,"on",on,"n",n,out,"profile +0..+60 step 160:",["%.1e"%d[m2+i] for i in (0,4,8,12,15,20,30,40,60)],flush=True)
if which=="a": go(.65,True,384); go(.05,True,384); go(.05,False,384)
else:
    E.DECK=E.DECK.replace("x1max: 192000.","x1max: 384000."); go(.65,True,768); go(.8,True,768)
