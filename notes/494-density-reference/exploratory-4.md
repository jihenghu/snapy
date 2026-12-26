# Exploratory, never counted in rule 4's verdict (`runs-4-exploratory.txt`)

## Column solve at 110 s: R is worse in all nine cases

The refusal bypassed in a diagnostic build. #454's key on, closure off, 348 K, g = -10, 48 layers, seeds 41-43: the nine cases of rule 2's group g.
"Worse" as defined beforehand in rule 4: peak error more than 10 % and more than 0.01 K above today's.

| Case | Seed | Today: peak / last, K | R: peak / last, K | R is |
|---|---|---|---|---|
| .80/.05, 0.1 m/s | 41 | 1.19 / 1.05 | 10.2 / 10.2 | worse |
| .80/.05, 0.1 m/s | 42 | 1.19 / 1.05 | 9.75 / 9.75 | worse |
| .80/.05, 0.1 m/s | 43 | 1.19 / 1.09 | 9.63 / 9.63 | worse |
| .80/.05, at rest | 41 | 0.00134 / 0.00134 | 9.44 / 9.44 | worse |
| .80/.05, at rest | 42 | 0.000281 / 5.26e-05 | 9.16 / 9.16 | worse |
| .80/.05, at rest | 43 | 0.000908 / 0.000908 | 9.45 / 9.45 | worse |
| .90/.05, at rest | 41 | 13.5 / 13.5 | 69.4 / 69.1 | worse |
| .90/.05, at rest | 42 | 11.7 / 11.7 | 202 / 92.6 | worse |
| .90/.05, at rest | 43 | 0.00779 / 0.00779 | 72.7 / 72 | worse |

So R is a fix for the explicit scheme only. Why it fails here is not tested. The hypothesis from rule 2 is unchanged: the column solve needs a face density that matches its own treatment
of the contact.

**Code:** cshsgy/snapy `27ee739dab9da0d711c320705b80c9af6f6faf0b` (on #454 `b495250d46ffa780a8ea830daa4243a84991971e`) with `src/recon` of
`bede14e9930a65ac6919b5128e00b9555191436a`, plus `ratio.patch`; `SNAP_TEST_RATIO=1` selects R. #454's key does not exist at `bede14e9`. On `bede14e9` that diagnostic form and the keyed
form gave bitwise equal fields in 2 of 2 explicit runs. Today's values equal those recorded for rule 2.

## Why the order misses: the smooth wave without gravity, and one finer grid

Mean error of T, K, closure off:

| Vapour | g | Density | 192 | 384 | 768 | 1536 | 3072 layers | Order, finest two |
|---|---|---|---|---|---|---|---|---|
| .30 | 0 | today | 0.00236 | 7.15e-05 | 2.16e-06 | 6.43e-08 | not run | 5.07 |
| .30 | -10 | today | 0.0643 | 0.0173 | 0.00402 | 0.000858 | 0.000166 | 2.37 |
| .30 | -10 | R | 0.00262 | 0.000699 | 0.000185 | 4.65e-05 | 1.16e-05 | 2.00 |
| .30 +- .10 | 0 | today | 0.0097 | 0.00262 | 0.000665 | 0.000167 | not run | 2.00 |
| .30 +- .10 | -10 | today | 0.127 | 0.0262 | 0.00652 | 0.00152 | 0.0003 | 2.34 |
| .30 +- .10 | -10 | R | 0.0101 | 0.00279 | 0.000709 | 0.000178 | 4.44e-05 | 2.00 |

- Without gravity the temperature is about fifth order in uniform vapour, and second order where the vapour varies. With gravity R is second order in both. So R's order equals what the
  scheme gives without gravity where vapour varies, but not in uniform vapour. What limits it there is not tested.
- At 3072 layers today's reference still falls faster, and R's error is still 7 to 16 times smaller (temperature and density).

## The isothermal 150 K column at rest, four times as long (28160 steps)

The missed wind limit (seed 61) and the two seeds that met it:

| Seed | Key | Largest wind in each quarter, m/s | Last wind, m/s | Peak error, K |
|---|---|---|---|---|
| 61 | off | 0.0264, 0.0158, 0.0133, 0.0117 | 0.0034 | 0.0032 |
| 61 | R | 0.0264, 0.0158, 0.0133, 0.0117 | 0.0034 | 0.0032 |
| 62 | off | 0.0448, 0.0391, 0.0338, 0.0285 | 0.00922 | 0.00507 |
| 63 | off | 0.0185, 0.015, 0.0145, 0.0138 | 0.00489 | 0.00209 |

The largest wind per quarter falls in all four runs, and for seed 61 it is the same with the key off and on. The wind oscillates, and its value at one step can be far below or above its
neighbours, so the missed limit read a moment of an oscillation, not growth. This does not change the verdict. R was not run at this length for seeds 62 and 63.
