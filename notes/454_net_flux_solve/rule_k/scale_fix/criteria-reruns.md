# Reruns with the corrected scale: cases and limits, saved before the first run

Scripts at jihenghu/snapy 0910954f50e2e5050a5729560431cb4c04a921b9 with one change: h/dt on the two mean-flow terms (two.py:89,91; netflux.py:51,56; smooth.py:23,24; bench.cpp).
Seen before saving: all results of scale-test-454.md. Not seen: any result below.
Limits are the existing ones; none is new.
- T1 at rest, closure off, filter off (main.py, A = Bp): RULE.md verdicts (growth > 1.02 unstable; stable: <= 1.001, transient <= 10, nothing broken, nonlinear peak <= 0.1 K); test limit T1 of PART2.md: peak <= 0.05 K.
- T2 the same with the filter, 8 columns, 4 seeds of 40 steps: peak <= 0.05 K; growth and transient as RULE2.md.
- Growth D, P, K, B, closure on and off, filter on and off: criteria_pb.md flag: more than 0.001 above the larger of K's and D's; limit 4 as in criteria_p.md.
- Limit counts, half pairs, heat left by the limit (RULE-heat-variant.md, limit 2: 0.1 K for the bound), small steps, +40 m/s, no limit runs: values compared with the records; no limit applies except where PART2.md gives one.
- bench.cpp: check against two.py at most 1e-10 relative at h = dt and at h = dt/4 and 2dt/3; timings are not replaced unless A's time changes by more than the 2 % between identical copies... judged in turn-by-turn runs of the old and new program.
A verdict change (pass/fail, stable/unstable, recommendation, provisional rule) stops the push.
