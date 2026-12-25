# #454: the two in-solve changes with gravity and with a moving contact

Follow-up to the equations addendum. Base: chengcli/snapy at `b495250d46ffa780a8ea830daa4243a84991971e` (tree `c14f371a5ada9a10fb33a2a9f343a84379fe8e34`). CPU, FP64, key `vic-cancel-counterflow` on unless stated. No recommendation on #454 is made here.

## Summary

The addendum showed that either of two changes inside the implicit solve stops the growth at a steep contact at rest without gravity. **Neither carries over as a general fix.**

| | (a) energy flux consistent with the species, addendum form | (b) composition part of the pressure response |
|---|---|---|
| At rest, with gravity | **Hurts.** Growth appears where the unmodified code has none: up to 1.50 per step at 0.80/0.05, and 2.14 at 0.90/0.05 with 40 s steps | **Helps partly** at 0.90/0.05, 110 s: growth 2.405 falls to 1.151, not to 1. Not testable at 0.80/0.05, where the unmodified code does not grow |
| Moving, -40 m/s, 1.25 s | **Hurts.** Peak error 37.7 K against 9.83 K | **Does nothing.** 10.1 K against 9.83 K |
| Moving, 1 m/s, large steps | **Hurts** in all six usable cases | **Mixed.** Helps in five of six, hurts in one |
| Moving, with gravity | Not settled | Not settled |

Two further results matter for the final note:

- **Gravity changes the stability of the unmodified code with the key on.** At 110 s the growth is 1.000 instead of 1.473 at 0.80/0.05, and 2.405 instead of 5.219 at 0.90/0.05. The addendum's onset times hold only without gravity.
- **A moving contact has a much larger error as soon as x1 gravity is on, and #454 does not cause it.** In plain snapy the -40 m/s case goes from 9.8 K to 94 K when gravity is set to only -0.001 m/s2. Key on and key off agree within 0.1 K.

## 1. Setup

*Labels: **[run]** checked numerically, **[code]** read from the code, **[derived]**, **[hypothesis]**.*

**Tool.** The variants ran in a private column model, not in snapy itself. The model takes snapy's own explicit stage, equation of state and RK3 weights. It redoes the implicit solve, the redistribution and the key outside the code, so single terms can be changed inside the solve. For this work it gained the gravity terms of the solve (body force, face work, corrected potential-energy work with its wall rows), mean flow, and the code's radiating open ends.

**Check against snapy [run].** One noisy step differs from snapy's by at most 2.1e-10 of the change, in every checked case that snapy accepts. "Control" below always means unmodified snapy. Over full runs the unmodified model gives the same peaks and growth, except for two cases marked void.

**Common settings.** H2/He/H2O gas at 348 K; vapour mass fraction below/above the contact as given; 500 m layers; WENO5; HLLC; no clouds, reactions, filter or sedimentation.

**Changes tested**, with A the explicit and B the implicit face mass transfer:

| Name | Change inside the solve |
|---|---|
| **a** | Total face energy = donor cell's enthalpy times (A+B). This is the addendum's test E |
| **b** | Pressure responds to the composition change, with species flux = donor composition times (A+B). This is the addendum's test P |
| **a2** | Energy follows only the *change* the implicit part and the key make to the species flux; the explicit energy flux stays as it is |
| **b2** | As b, but with the species flux the key really posts |

At rest without gravity, a and a2 agree, and so do b and b2. For a moving contact they differ, because the explicit flux then carries a reconstructed composition, not the donor cell's. a2 and b2 were in the rule before the runs. The combinations a+b and a2+b2 were **added later**.

## 2. The rule, written before the variant runs

- **Void:** the unmodified model differs from snapy by more than 1 % in growth or peak error.
- **At rest with gravity (-10 m/s2).** The column is balanced by snapy's own `balance_column`.
  - *Separating drift:* growth is the size of `step(U+d) - step(U)` over the size of `d`, with the balanced state `U` restored at each step, so drift of `U` cancels. The unperturbed column and a column without a vapour jump are run as well.
  - *Works:* growth at most 1.02 (or the no-jump column plus 0.02) at both contrasts at 110 s, and none at the shorter step. *Helps partly:* growth minus 1 at least halved. *Hurts:* more than 10 % larger, or growth at the shorter step. *Not tested:* the control does not grow at 110 s.
- **Moving.** Measure: peak |T - 348 K|. *Helps:* at most 0.9 of the control. *Hurts:* at least 1.1, or the run breaks when the control does not. *Nothing:* in between.
- **Shorter steps**, below the no-gravity onset: 70 s at 0.80/0.05 (onset 81 s) and 40 s at 0.90/0.05 (onset 47 s).
- **Conservation limit:** 1e-12 relative.

**Added later, limits unchanged.** The rule planned two noise patterns. With gravity the growth depended on the pattern, so 12 were used and the largest growth is judged. The 110 s growth was also averaged over the last 100 of 200 steps.

## 3. Contact at rest with gravity

**Drift [run].** The balanced column has a residual acceleration of at most 1.5e-13 g. Left alone, it moves by at most 1e-11 K in one step. A column with uniform vapour (0.80 or 0.90) has growth 1.0000 in the control and in a, b, a2 and b2. The growth below therefore belongs to the contact.

**Growth per step [run]**, largest of 12 noise patterns:

| Case | Control | a | b | a2 | b2 | a+b | a2+b2 |
|---|---|---|---|---|---|---|---|
| 0.80/0.05, 110 s | 1.000 | **1.501** | 1.000 | **1.432** | 1.000 | **1.576** | 1.000 |
| 0.80/0.05, 70 s | 1.000 | **1.383** | 1.000 | **1.399** | 1.000 | **1.632** | 1.000 |
| 0.90/0.05, 110 s | **2.405** | **2.262** | **1.151** | **2.401** | **1.152** | **2.302** | 1.000 |
| 0.90/0.05, 40 s | 1.000 | **2.141** | 1.000 | **2.059** | 1.000 | **2.210** | 1.000 |

The 110 s values for the control, a, b, a2 and a2+b2 are the 200-step averages. The others are from 60 steps.

**Peak temperature error over 40 steps [run]**, from 5e-5 m/s noise, as largest / median of 12 patterns, in K:

| Case | Control | a | b | a2 | b2 | a2+b2 |
|---|---|---|---|---|---|---|
| 0.80, 110 s | 0.017 / 0.004 | 1e-5 / 5e-6 | 0.004 / 0.002 | 592 / 265, 7 broke | 0.004 / 0.002 | 0.010 / 0.002 |
| 0.80, 70 s | 0.003 / 0.001 | 1e-5 / 5e-6 | 0.002 / 0.001 | 194 / 24, 2 broke | 0.002 / 0.001 | 0.006 / 0.001 |
| 0.90, 110 s | 14.5 / 0.026 | 5.2 / 4.8 | 28.1 / 0.62 | 483 / 53, 12 broke | 57.2 / 0.62 | 212 / 0.007, 3 broke |
| 0.90, 40 s | 0.005 / 0.001 | 2.7 / 1e-4 | 0.002 / 0.001 | 581 / 273, 12 broke | 0.002 / 0.001 | 0.009 / 0.002 |

"Broke" means that a cell left 100-1000 K or lost all of a gas. One other noise pattern gave a an error of 0.32 K at 0.80/0.05, 110 s, so its small values in this table are not a safe bound.

**Verdicts by the rule**

- **a hurts**, at both contrasts, because it grows at the shorter step. At 0.90/0.05, 110 s it hardly changes the control's growth.
- **b helps partly at 0.90/0.05 only.** It removes about 89 % of the excess growth, but its 40-step peak is no smaller than the control's. At 0.80/0.05 it is *not tested*, since the control does not grow there.
- **a2 hurts**, and its columns often break. **b2** behaves as b.
- **a2+b2 (added later)** has no growth from small noise, but 3 of 12 columns still broke at 0.90/0.05, 110 s. It cannot be called stable.

**Also seen [run]**

- With the key *off* and gravity on, growth is 637 (0.80) and 1732 (0.90) per step at 110 s. The key still removes most of the instability.
- The effect of gravity on the control is not gradual. At 0.90/0.05, 110 s the growth is 5.219 at 0, 1.000 at -1 and -3, and 2.405 at -10 m/s2. I have no explanation.
- Change a already grows by 2.25 per step at -1 m/s2, against 1.000 without gravity.

## 4. Moving contact without gravity

**The PR's case [run]:** 1.25 s, 20 steps, 384 layers, closed ends, peak over the central 32 layers, in K.

| Case | Control | a | b | a2 | b2 | a+b | a2+b2 |
|---|---|---|---|---|---|---|---|
| 0.65/0.05, +40 m/s | 8.83 | 40.70 | 9.75 | 3.09 | 10.09 | 40.81 | 3.27 |
| 0.65/0.05, **-40 m/s** | **9.83** | **37.66** | **10.14** | 3.85 | 10.14 | 37.57 | 3.55 |
| 0.80/0.05, -40 m/s | 14.61 | 53.60 | 14.46 | 7.58 | 14.50 | 53.48 | 7.07 |
| 0.90/0.05, -40 m/s | 18.84 | 67.61 | 18.55 | 10.33 | 18.45 | 67.57 | 9.66 |

With the key off, the 0.65/0.05 control gives 8.96 K at both speeds.

**Large steps [run]:** 1 m/s, 60 steps, 96 layers, open ends, peak over all but the 5 layers next to each end, in K.

| Case | Control | a | b | a2 | b2 | a+b | a2+b2 |
|---|---|---|---|---|---|---|---|
| 0.80/0.05, 110 s, +1 | 47.5 | 72.8 | 23.4 | 6.7 | 32.3 | 65.6 | 13.6 |
| 0.80/0.05, 110 s, -1 | 56.7 | 72.2 | 44.9 | 13.7 | 47.2 | 69.6 | 15.2 |
| 0.80/0.05, 70 s, +1 | 12.2 | 63.4 | 15.3 | 6.1 | 27.7 | 73.3 | 12.4 |
| 0.80/0.05, 70 s, -1 | 38.9 | 64.9 | 28.7 | 11.8 | 31.0 | 68.9 | 13.1 |
| 0.90/0.05, 40 s, +1 | 18.3 | 66.2 | 14.4 | 8.5 | 15.2 | 78.2 | 16.5 |
| 0.90/0.05, 40 s, -1 | 47.3 | 64.6 | 42.3 | 13.7 | 22.4 | 79.4 | 16.4 |
| 0.90/0.05, 110 s, +1 and -1 | **void** | | | | | | |

Void at 0.90/0.05, 110 s: at +1 m/s the model gives 158.6 K and snapy 61.0 K. At -1 m/s snapy rejects the first step, which the model does not reproduce.

**Verdicts by the rule**

- **a hurts everywhere**: 3.6 to 4.6 times the control in the PR's case, and 1.3 to 5.2 times at large steps.
- **b does nothing at -40 m/s** (0.98 to 1.03 of the control). At +40 m/s it just crosses the "hurts" line (1.105). At large steps it helps in five cases and hurts in one (0.80/0.05, 70 s, +1 m/s).
- **a2 helps everywhere** (0.14 to 0.55 of the control). But it is the same change that breaks the column at rest with gravity.
- **b2** ranges from 0.47 to 2.26 of the control.
- **a2+b2 (added later)** gives 0.27 to 0.91 of the control, except at 0.80/0.05, 70 s, +1 m/s, where it does nothing (1.02).

**Why a and a2 differ.** In a, the energy uses the donor *cell's* composition while the species flux uses the *reconstructed* one. At rest these agree. In a moving contact they do not, so a creates a new heat error [derived]. That this mismatch explains the whole 30-50 K is a [hypothesis].

**What a2 says about the -40 m/s error.** Making only the implicit and key part of the energy consistent cuts it from 9.83 to 3.85 K. So most of this peak depends on the heat carried by that part, not on the explicit stage alone [run]. The source of the remaining 3.85 K was not tested.

## 5. Moving contact with gravity: not settled

Run at -40 m/s, 1.25 s, -10 m/s2, closed ends. The error is the difference from the same column with the jump spread over about 40 layers. The rule marked this case as indicative only.

| Peak after 20 steps, K [run] | Control | a | b | a2 | b2 |
|---|---|---|---|---|---|
| 0.65/0.05 | 99.8 | 37.3 | 100.0 | 98.5 | 100.2 |
| 0.80/0.05 | 222 | 53.0 | 225 | 213 | 226 |
| 0.90/0.05 | 527 | 66.7 | 557 | 432 | 567 |

The control's own error is so large that this table says nothing useful about the changes. Change a looks better only because it replaces the explicit energy flux altogether; its error is about the same as without gravity.

**The large error is in plain snapy [run]**, without the model and without restarts between steps (0.65/0.05, peak |T - 348 K|):

| Gravity, m/s2 | -40 m/s, key on | -40 m/s, key off | +40 m/s, key on |
|---|---|---|---|
| 0 | 9.83 | 8.96 | 8.83 |
| -0.001 | 94.3 | 94.4 | 34.4 |
| -1 | 95.0 | 95.1 | not run |
| -10 | 99.7 | 99.8 | 33.3 |

- A step four times shorter does not help: 101.0 K after the same 25 s at -10 m/s2 (4.7 K without gravity).
- A jump at -0.001 m/s2 points to a switch in the scheme, not to the physics. Any non-zero x1 gravity turns on the well-balanced reconstruction [code: `src/hydro/hydro_forward.cpp:612-627`]. It rebuilds density at faces from a reference profile, while the mass fractions are reconstructed on their own.
- That this mismatch at a sharp vapour jump causes the error is a [hypothesis]. The missing test is the same run with gravity on and the density reference switched off.
- This is separate from #454: the key changes the result by less than 0.13 K.

## 6. Conservation

[run] Largest relative drift in any completed or broken run, up to the last accepted step:

| | Dry gas, He, H2O | Energy |
|---|---|---|
| At rest with gravity, closed (12 patterns) | 5e-14 together with energy | includes potential energy and the code's corrected term |
| Moving, closed | 2e-15 | 3e-15 |
| Moving, open ends, after subtracting the end fluxes (model runs) | 5e-15 | 4e-15 |
| Moving with gravity, closed | 4e-15 together with energy | as above |

All are below the 1e-12 limit. The changes move heat and vapour between layers; they do not create or lose any.

## 7. Effect on the addendum

- **Unchanged:** all its numbers. The no-gravity growth was repeated here (1.4727 and 5.2190), and so was the result that a or b alone gives 1.0000 there.
- **Narrower:** "either change stops the growth" holds only for a contact at rest without gravity. The onset times (81 s, 47 s) also hold only there.
- **Partly answered:** the open question on the -40 m/s error. Most of the peak depends on the heat carried by the implicit and key part.
- **New and open:** the large moving-contact error with x1 gravity, key on or off.

## 8. Yichen's input

No post from Yichen on #454 after 2026-12-25 03:57 UTC, so there is no derivation to compare with. Checked: conversation, reviews and inline comments. Cheng has said there that it is not required.

## 9. Commands

The scripts are private and kept for the final part. `run.sh` selects the CPU build at the commit above, with one thread per process and 4 to 6 processes at once, briefly up to 11.

```
run.sh hyb2.py             # model against snapy, one step per case
run.sh caseA.py            # at rest: two seeds, no-jump columns, no-gravity repeat
run.sh caseA2.py 0.8 70    # at rest: 12 seeds, both steps, key off
run.sh caseA2.py 0.9 40 g  # the same, plus gravity -1 and -3
run.sh longA.py MODES      # 200-step growth at 110 s
run.sh caseB.py            # moving, no gravity
run.sh caseC.py            # moving with gravity; combined changes
run.sh plain.py            # moving with gravity, snapy alone
```

## 10. Limits and what was not run

- a, b and their variants exist only in the model. They were not built into snapy.
- The model leaves out snapy's donor limits inside the implicit part, and its step rejection.
- Not run: CUDA, clouds, reactions, energy offsets, the acoustic filter, other Riemann solvers or reconstructions, more than one column, refinement in dz with gravity, a slow moving contact with gravity.
- No onset scan in step or vapour was made with gravity.
- Not explained: why gravity stabilises the control at some values and not at others, and why a and a2 grow with gravity.
