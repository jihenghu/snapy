# Criterion of the unscored stepping comparison of T3 on 8 columns (H2)

Written before the first run. 3 steps, CPU FP64, clean build of the prototype jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`, rule D, the driver's settings and noise. **Unscored.** The error against 348 K is neither computed nor printed, and nothing is compared with 0.3 K.

- **Two ways of stepping, same start:**
  - *continuous*, as `run_t3_h2.py`: `mesh.initialize` once, then three stages per step on the same state;
  - *reload*, as snapy's own stepping in the recorded `two.py:167-170` with `load` (`two.py:40-42`): before **every** step the interior conserved state is turned into primitives by the recorded formula, padded by 3 ghost cells by copying the edge, and given to `mesh.initialize`; `set_cycle(1)` in every step.
- **Measure:** largest |T(reload) - T(continuous)| over all layers, all 8 columns and the ends of the 3 steps, T by the recorded formula (`two.py:39`). Also given for the 32 layers of the T3 error.
- **Cases:** g = -0.001 and -10, filter off and on (4 pairs).
- **Limit, Jiheng's proposal:** at most 0.003 K (1 % of T3's 0.3 K) counts as negligible. Above it: report and stop; the driver is not changed.
- **No-noise case:** g = -10 with reload, filter off against on: is every saved state bitwise equal? Reported, no limit.
- **Validity:** every step accepted (`check_redo` 0) and every value finite; otherwise the pair is reported as such and gives no number for the limit.
- **Control:** the continuous path of the check script must give bitwise the same states as a run of `run_t3_h2.py` with the same settings.

## Addition: reload before every Runge-Kutta stage

Written before its first run. **Unscored, for information only.** Same start, settings, cases, measure, limit (0.003 K, Jiheng's proposal), validity and control as above.

- **Recorded:** for design A the model reloads before every stage: `two.py:45` in `explicit`, called by `stage` (`two.py:161`) from the Runge-Kutta loop (`two.py:173`), in `notes/454_net_flux_solve/` at jihenghu/snapy `3ab83656dab2479698166d341f8fc9bcfbdd134d`.
- **Here:** before stages 1, 2 and 3 of every step the interior state is reloaded in the same way, then `mesh.forward` takes that stage. The prototype's source is not changed. Its own copy of the state at the step's start (buffer `u0`) must be bitwise unchanged by the reload; otherwise the comparison is not valid.
- **Still different from the recorded script:** its solve and its Runge-Kutta combination run in Python, outside snapy.
