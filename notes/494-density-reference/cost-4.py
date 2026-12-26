"""Cost of density-over-reference-pressure, explicit scheme: ms per step, key off and on in turn in one process.
usage: cost.py "COMMIT AND PATCH" BUILD_TYPE [repeats steps1d steps2d]"""
import importlib.util, os, statistics as st, sys, tempfile, time, torch, yaml, snapy
sp = importlib.util.spec_from_file_location("issue", os.environ.get("ISSUE", "issue/repro.py")); I = importlib.util.module_from_spec(sp); sp.loader.exec_module(I)
torch.set_num_threads(1); torch.set_grad_enabled(False); rep, s1, s2 = [int(a) for a in sys.argv[3:]] or (9, 60, 12)
print("COST code:", sys.argv[1]); print("COST build type:", sys.argv[2], "| torch", torch.__version__, "| threads", torch.get_num_threads(), "| CPUs", os.cpu_count(), "| device cpu, float64")
def make(key, n2, ct=False):
    c = yaml.safe_load(I.DECK); c["integration"]["implicit-scheme"] = 0; c["forcing"]["const-gravity"]["grav1"] = -10.; c["geometry"]["cells"]["nx2"] = n2; c["geometry"]["bounds"]["x2max"] = 500. * n2
    v = c["dynamics"]["reconstruct"]["vertical"]
    if key: v["density-over-reference-pressure"] = True
    with tempfile.NamedTemporaryFile("w", suffix=".yaml") as f: yaml.safe_dump(c, f); f.flush(); m = snapy.Mesh(snapy.MeshOptions.from_yaml(f.name))
    b = m.blocks[0]; b.to(torch.device("cpu")); w = torch.zeros(7, 1, n2, 390, dtype=torch.float64); w[6] = .3; w[5] = .15; z = (torch.arange(390) - 2.5) * 500.
    w[4] = 1e5 * torch.exp(-z / 1.2e5); w[0] = w[4] / (3000. * 300.); w[1] = -1.
    return m, m.initialize([{"hydro_w": w if n2 == 1 else torch.nn.functional.pad(w, (0, 0, 3, 3), mode="replicate")}])[0]
def steps(o, k):
    m, s = o; t = time.perf_counter()
    for _ in range(k):
        for a in range(3): m.forward(s, .05, a)
    return (time.perf_counter() - t) / k * 1e3
for name, n2, k in (("1-D 384 x 1", 1, s1), ("2-D 384 x 64", 64, s2)):
    O = [make(0, n2), make(1, n2)]; [steps(o, k) for o in O]; T = [[], []]; l0 = os.getloadavg()
    for r in range(rep):
        for i in ((0, 1) if r % 2 else (1, 0)): T[i].append(steps(O[i], k))
    a, b = (st.median(t) for t in T); d = [y / x - 1 for x, y in zip(*T)]
    print(f"COST {name}: off {a:.3f} ({min(T[0]):.3f}-{max(T[0]):.3f}) on {b:.3f} ({min(T[1]):.3f}-{max(T[1]):.3f}) ms/step, median ratio {100*(b/a-1):+.1f} %, per repeat {100*min(d):+.1f} to {100*max(d):+.1f} %, "
          f"{rep} repeats of {k} steps, load before {l0[0]:.1f} after {os.getloadavg()[0]:.1f}")
