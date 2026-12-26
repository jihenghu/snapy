"""The option switched from Python on a built mesh: refused at the first step, on to off and off to on; unchanged it runs. usage: test_switch_refusal.py"""
import importlib.util, os, tempfile, torch, yaml, snapy
sp = importlib.util.spec_from_file_location("issue", os.environ.get("ISSUE", "issue/repro.py")); I = importlib.util.module_from_spec(sp); sp.loader.exec_module(I)
def run(start, end):
    c = yaml.safe_load(I.DECK); c["integration"]["implicit-scheme"] = 0; c["forcing"]["const-gravity"]["grav1"] = -10.; c["dynamics"]["reconstruct"]["vertical"]["density-over-reference-pressure"] = start
    with tempfile.NamedTemporaryFile("w", suffix=".yaml") as f: yaml.safe_dump(c, f); f.flush(); op = snapy.MeshOptions.from_yaml(f.name); m = snapy.Mesh(op)
    b = m.blocks[0]; w = torch.zeros(7, 1, 1, 390, dtype=torch.float64); w[6] = .3; w[5] = .1; w[4] = 1e5 * torch.exp(-torch.arange(390) * 500. / 1.2e5); w[0] = w[4] / 9e5
    s = m.initialize([{"hydro_w": w}])[0]
    if end != start: b.module("hydro").options.recon1().density_over_reference_pressure(end)
    try: m.forward(s, .1, 0); return "ran"
    except Exception as e: return str(e).split("\n")[0][:200]
R = {(a, b): run(a, b) for a in (False, True) for b in (False, True)}; ok = True
for (a, b), r in R.items(): good = r == "ran" if a == b else "was switched after" in r; ok &= good; print("SWITCH built", a, "stepped", b, "|", r)
print("SWITCH", "ok" if ok else "FAIL")
