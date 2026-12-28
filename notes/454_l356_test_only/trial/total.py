"""Pass check of TRIAL.md from the logs. usage: python total.py OUTDIR"""
import json, sys

D, bad = sys.argv[1], 0
for run in sys.argv[2:] or ("A-true", "A-false", "M", "B", "W", "G"):
    seen = {}
    for b in "NT":
        try:
            q, res = [json.loads(x) for x in open(f"{D}/{run}.{b}.log")], json.load(open(f"{D}/{run}.{b}.json"))["result"]
        except FileNotFoundError as e:
            print(run, b, "NO RESULT", e.filename); bad += 1
            continue
        per = {}
        for x in q:
            a = per.setdefault(x["attempt"], dict(stages=0, cuts=0.0, short=0.0, redo="threw", each=[], last=None))
            if x["call"] == "stage":
                old = [0.0] * 4 if x["stage"] == 0 else x["before"]
                a["stages"] += 1
                a["each"].append(x["after"][2] - old[2])
                a["cuts"] += x["after"][2] - old[2]
                a["short"] += x["after"][3] - old[3]
                a["last"] = x["after"]
            else:
                a["redo"] = x["redo"]
        p = list(per.values())
        log = dict(cuts_total=sum(a["cuts"] for a in p), short_total=sum(a["short"] for a in p), attempts=len(p), attempts_rejected=sum(a["redo"] != 0 for a in p))
        own = {k: res[k] for k in log}
        c = {"1 sums": log == own, "2 stages": all(a["stages"] == 3 or a["redo"] == "threw" for a in p), "3 cleared": q[0]["before"][2] == 1000.0 and q[0]["after"][2] < 1000.0}
        if "attempts_list" in res:
            l = res["attempts_list"]
            c["2 returned"] = all(x.get("returned", a["last"]) == a["last"] for x, a in zip(l, p))
            c["6 restored"] = all(x["restored"] for x in l if x.get("redo")) and not any(x["restored"] for x in l if x.get("redo") == 0)
        elif res.get("rows"):
            c["2 returned"] = [r[6] for r in res["rows"]] == [a["last"][2] for a in p][: len(res["rows"])]
        if b == "T":
            c["4 zero"] = all(x["after"][2] == 0 for x in q if x["call"] == "stage")
        seen[b] = [x for x in q if x["call"] == "stage"]
        bad += not all(c.values())
        print(f"{run:8}{b} CutSum {own}\n          log    {log}\n          cuts per stage {[a['each'] for a in p]} redo {[a['redo'] for a in p]} ended: {res.get('ended', '-')}\n         ", c)
        if any(a["redo"] == "threw" for a in p):
            print("          threw:", [x["threw"] for x in q if "threw" in x])
    if len(seen) == 2 and run != "G":
        n, t = seen["N"], seen["T"]
        inc = [x["after"][2] - (0 if x["stage"] == 0 else x["before"][2]) for x in n]
        cut = next((i for i, v in enumerate(inc) if v), None)
        dif = next((i for i, (x, y) in enumerate(zip(n, t)) if x.get("state") != y.get("state")), None)
        bad += cut != dif
        print(f"{run:8}5 first stage with a cut {cut}, first stage in which N and T differ {dif}: {'equal' if cut == dif else 'NOT EQUAL'}")
print("ALL CHECKS PASS" if not bad else f"{bad} FAILED")
