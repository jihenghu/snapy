"""An embedded boundary is set after the mesh is built, so its refusal comes at the first step. Uses the deck of tests/test_eb_moist_gravity.py
(its directory on PYTHONPATH), without its cloud. usage: test_eb_refusal.py"""
import tempfile, torch, yaml, snapy, test_eb_moist_gravity as E
torch.set_default_dtype(torch.float64); dump = yaml.safe_dump
def run(key, eb):
    def patched(c, *a, **k):
        c["species"] = c["species"][:2]; c.pop("reactions", None)
        for q in c["dynamics"]["reconstruct"].values(): q.update(scale=True, shock=True)
        if key: c["dynamics"]["reconstruct"]["vertical"]["density-over-reference-pressure"] = True
        return dump(c, *a, **k)
    yaml.safe_dump = patched
    try:
        with tempfile.TemporaryDirectory() as d:
            b = E.deck(d, "ideal-moist", temp=300.); 
            if eb: E.terrain(b, 2400.)
            w = torch.zeros_like(b.buffer("hydro.D")); r = 8.314462618 / b.module("hydro.eos.thermo").buffer("mu")[0].item() if False else 287.
            z = b.module("coord").buffer("x1v"); w[snapy.kIPR] = E.P0 * torch.exp(-E.G * z / (r * 300.)); w[snapy.kIDN] = w[snapy.kIPR] / (r * 300.)
            f, _ = b.initialize({"hydro_w": w}); E.step(b, f, 2); return "ran 2 steps"
    except Exception as e: return str(e).split("\n")[0][:200]
    finally: yaml.safe_dump = dump
R = {(k, e): run(k, e) for k in (0, 1) for e in (0, 1)}
for k, v in R.items(): print("EB key", k[0], "embedded", k[1], "|", v)
ok = R[0, 1] == R[1, 0] == "ran 2 steps" and "not available with an embedded" in R[1, 1]; print("EB", "ok" if ok else "FAIL")
