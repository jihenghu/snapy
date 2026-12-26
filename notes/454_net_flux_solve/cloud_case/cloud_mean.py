"""Mean cloud mass over given hours, from the records written by cloud_strip.py.

python cloud_mean.py run1200.json run600.json --ref run18.json [--hours 96 120] [--temp]

--hours: first and last hour, both included (default 96 120, the scored hours).
--ref:   also print the percent above this run. Use the same build and seed.
--temp:  also print the mean temperature of each level minus the reference's, over the same hours.
         Reported, not scored.
"""
import argparse
import json


def select(run, lo, hi):
    rec = [r for r in run["records"] if lo - 1e-6 <= r["hour"] <= hi + 1e-6]
    if not rec or abs(rec[0]["hour"] - lo) > 1e-6 or abs(rec[-1]["hour"] - hi) > 1e-6:
        raise SystemExit(f"no records at both hour {lo:g} and hour {hi:g}")
    return rec


def mean(rows):
    return sum(rows) / len(rows)


def levels(rec):
    return [mean(t) for t in zip(*(r["temp_profile"] for r in rec))]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("runs", nargs="+")
    a.add_argument("--ref")
    a.add_argument("--hours", type=float, nargs=2, default=(96.0, 120.0))
    a.add_argument("--temp", action="store_true")
    a.add_argument("--height", type=float, default=300000.0, help="column height in m, x1max of the deck")
    o = a.parse_args()
    if o.temp and not o.ref:
        a.error("--temp needs --ref")
    ref = json.load(open(o.ref)) if o.ref else None
    if ref:
        rrec = select(ref, *o.hours)
        cref = mean([r["cloud"] for r in rrec])
    for f in o.runs:
        run = json.load(open(f))
        rec = select(run, *o.hours)
        if run["stopped"]:
            print(f"{f}: INVALID, stopped at {run['stopped']}")
        c = mean([r["cloud"] for r in rec])
        line = f"{f} step {run['args']['dt']:g} s seed {run['args']['seed']} records {len(rec)} cloud {c:.6f} kg/m2"
        if ref:
            if run["args"]["seed"] != ref["args"]["seed"] or [r["hour"] for r in rec] != [r["hour"] for r in rrec]:
                raise SystemExit(f"{f}: seed or record hours differ from the reference")
            line += f" {100 * (c / cref - 1):+.3f} %"
        print(line)
        if o.temp:
            d = [x - y for x, y in zip(levels(rec), levels(rrec))]
            dz = o.height / len(d)
            for k, x in enumerate(d):
                print(f"  {(k + 0.5) * dz / 1000:7.2f} km {x:+.4f} K")
            k = max(range(len(d)), key=lambda i: abs(d[i]))
            print(f"  largest: {d[k]:+.4f} K at {(k + 0.5) * dz / 1000:.2f} km")


if __name__ == "__main__":
    main()
