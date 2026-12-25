# Addendum to the provisional equations draft: growth at steep contacts, and the filter over many steps

**Seat 2 (Jiheng), item 1.** [PR #454](https://github.com/chengcli/snapy/pull/454) at head `b495250d46ffa780a8ea830daa4243a84991971e`, tree `c14f371a5ada9a10fb33a2a9f343a84379fe8e34`, 2026-12-25. CPU only, FP64. The posted draft is unchanged. This addendum makes no recommendation on merge, change or replace.

## Summary

- **A. Does the leftover heat error drive the growth at steep contacts? Yes, as one of two necessary links.** The rule was written before the runs, and the result meets its "support" condition.
    - Making the energy flux consistent **inside** the coupled solve cuts the growth from 1.473 and 5.219 per step to 1.000. Strengthening the heat error raises it.
    - A control added later shows the second link: the solve does not see the pressure change caused by a change of composition. Putting that into the solve also stops the growth, even with the heat error left in.
    - Growth starts at about 81 s for 0.80/0.05 and 47 s for 0.90/0.05 (500 m layers). At 110 s it starts at vapour 0.74/0.05.
    - The limiter, the donor clamp and the explicit stage on its own are ruled out as the cause.
- **B. What do the pairs left by #480's second solve do over many steps? They saturate.** Their effect levels off at 0.12 K and 4e-4 in vapour fraction (10 s steps), and 0.16 K and 8e-4 (60 s steps). It is a little over half of the difference that the filter makes with the key on. Mass, species and energy are conserved to 5e-15.
- **Moving contact.** The −40 m/s numbers repeat at this head: 9.83 K with the key on, 8.96 K with it off.
- **Two errors in the draft's section 5, for Sihe's check:** the 60 s filter row used a step above the code's own limit, and the statement that the key would count twice in the second solve is wrong. See "Effect on the draft".

Evidence labels are those of the draft: **[derived]**, **[checked]** (script name), **[read]**, **[hypothesis]**.

## A. Cause of the growth

### A.1 Method

Correcting the heat after the solve breaks the pressure balance, so those runs could not settle the cause. The energy flux has to change inside the solve. I used a model of the column step:

- **Kept from the code itself:** the explicit stage, the RK3 combination and the equation of state.
- **Redone outside the code:** the 3×3 column solve, the donor-cell species transfer and the key. Single terms can then be changed inside the solve.
- **Left out:** the donor clamp and the key's limiter.
- **Growth rate:** the perturbation about the contact at rest is rescaled every step, so it stays small and the rate is not limited by run length.

*Check of the model* [checked: `hyb.py`]: its growth equals the code's to four decimals.

| vapour low/up, 110 s, key on | code | model |
|---|---:|---:|
| 0.65/0.05 | 1.0000 | 1.0000 |
| 0.80/0.05 | 1.4727 | 1.4727 |
| 0.90/0.05 | 5.2190 | 5.2190 |

These replace the draft's 1.44 and 5.1, which came from the last few steps of short growing runs.

### A.2 Rule written before the runs

- **Test E:** set the implicit energy transfer so that the net energy flux is the enthalpy of the net mass transfer, `G = h_d (A + B)`, with d the donor of A + B. Everything else stays.
- **Support:** the heat residual q falls at least 10 times, and growth is at most 1.02 at both contrasts.
- **Refute:** q falls at least 10 times, and at least 80 % of the growth excess remains at both contrasts.
- **Otherwise:** unsettled.

The plan said 200 steps. I ran 60 to 80, because the rate was already constant to four decimals wherever the contact grew.

### A.3 Results

**Growth per step at 110 s** [checked: `varA.py`; both signs of the starting perturbation gave the same rate]

| change inside the solve | heat residual | 0.80/0.05 | 0.90/0.05 |
|---|---|---:|---:|
| none (as in the code) | present | 1.473 | 5.219 |
| **E:** energy flux follows the net mass | removed | **1.000** | **1.000** |
| M: mass and energy both use the explicit flux's donor | removed | 1.000 | 1.000 |
| P: composition part of the pressure change included | **left in** | 1.000 | 1.000 |

**Dose** [checked: `dose.py`]. L blends the code's energy row (0) with test E (1); L = −0.5 strengthens the error.

| L | −0.5 | 0 | 0.25 | 0.5 | 0.75 | 1 |
|---|---:|---:|---:|---:|---:|---:|
| 0.80/0.05 | 3.168 | 1.473 | 1.001 | 1.000 | 1.000 | 1.000 |
| 0.90/0.05 | 11.30 | 5.219 | 2.723 | 1.176 | 1.000 | 1.000 |

**One step from the same growing state** (0.90/0.05, 1.0e-3 K at the start) [checked: `dose.py`]

| change | largest \|q\| over the 3 stages (J/m²) | largest A + B (kg/m²) | pressure error after the step (Pa) | temperature error after the step (K) |
|---|---:|---:|---:|---:|
| none | 2.6e3 | 2.7e-3 | 1.1e-1 | 5.2e-3 |
| E | 3.8e-5 | 1.5e-5 | 5.0e-3 | 9.8e-4 |
| P | 7.5e2 | 8.0e-4 | 7.8e-3 | 1.9e-3 |

### A.4 What this shows

The growth is a loop with two links:

1. **Heat link.** The net transfer A + B crosses the contact without its enthalpy and changes the temperature on both sides. [checked: E, M and the dose test]
2. **Pressure link.** The solve uses one frozen heat-capacity ratio per cell ([`src/implicit/vic_assemble_impl.h:89-119`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/vic_assemble_impl.h#L89-L119)), so it misses the pressure change that comes with the composition change. The pressure left over drives the next transfer. [read; checked: P]

Breaking either link stops the growth, so the heat error is **necessary but not sufficient**. The order of the two links is my reading of these tests. [hypothesis]

**A limit of test E.** With the pressure balanced, requiring heat to follow mass also drives A + B itself towards zero. The heat error and the net mass leak are the same quantity here (`q ≈ −h_d (A+B)`), so these tests cannot separate them. [derived]

E, M and P are diagnostics on a contact at rest without gravity. They are not proposed code.

### A.5 Where growth starts

[checked: `scan.py`; code itself, key on, 48 layers of 500 m, upper vapour 0.05; growth above 1.001 per step]

| lower vapour | density ratio | growth starts at dt | acoustic Courant number, upper side |
|---:|---:|---:|---:|
| 0.75 | 2.76 | 105 s | 272 |
| 0.80 | 3.16 | 81 s | 210 |
| 0.85 | 3.69 | 62 s | 160 |
| 0.90 | 4.44 | 47 s | 123 |
| 0.95 | 5.56 | 35 s | 90 |

At a fixed step, growth starts at vapour 0.86 (60 s), 0.74 (110 s) and 0.50 (400 s). So 0.65/0.05, stable at 110 s, grows 1.12 per step at 200 s and 4.9 at 400 s.

**Refinement.** Without gravity, the step depends on dt and dz only through dt/dz for a given number of layers. [derived] Halving both kept the rate: 1.473 against 1.465, and 5.219 against 5.159. [checked: `scan.py`; the number of layers doubles, which can explain the small difference] So refining at a fixed Courant number does not remove the growth, and refining dz at a fixed dt moves towards it.

### A.6 Other causes checked

| candidate | result | verdict |
|---|---|---|
| key's limiter, donor clamp | absent from the model, same growth to four decimals | ruled out |
| explicit stage's own limit | test E keeps the explicit stage unchanged and is stable | ruled out as sufficient |
| reconstruction | 0.80: 1.473 (WENO5), 1.269 (donor cell, PLM); 0.90: 5.22, 11.39, 11.39 | changes the rate, not the growth |
| Riemann solver | 0.80: 1.473 (HLLC), 1.510 (LMARS), 1.052 (Roe); 0.90: 5.22, 5.28, 2.16 | changes the rate, not the growth |
| density jump alone | same composition, temperature jump up to 6 times: growth 1.0000 | ruled out; a composition jump is needed |
| kink in the switch | see below | not needed to keep the growth going |

[checked: `scan.py`, `hyb.py`, `varA.py`]

**The kink.** In the growing state the signs of A, B and A + B were the same in all three stages of each of the last 20 steps: A from the vapour-rich side, B opposing, |A| larger. On that state the step acts as one fixed linear map. [checked: `varA.py`] The reversed state does not grow: its temperature error falls to 0.98 (0.80) and 0.75 (0.90) of its value in one step. [checked: `dose.py`] So the switch makes the growth one-sided, but the growing state never crosses it.

## B. The filter's second solve over many steps

**Setup** [checked: `multi.py`]. #454's joint-test column: 48 layers, 8 columns, gravity, configured CFL 1.2, starting vapour 0.65/0.05. The columns are 18 km wide at 10 s. At that width the code's own limit is 16.55 s, and a 60 s run is rejected at step 3 or 4 in every variant. For 60 s I widened them to 72 km (limit 66.2 s).

To isolate the pairs left by the second solve, I added a run in a private diagnostic build where the key also acts there. "Pairs" below is key on minus that run.

Largest difference in the column, temperature (K) / vapour fraction:

| step | after | filter on − off, key off | filter on − off, key on | pairs only, key on |
|---|---:|---:|---:|---:|
| 10 s | 10 steps | 0.21 / 8.1e-4 | 0.21 / 9.2e-4 | 0.063 / 2.2e-4 |
| 10 s | 100 | 0.16 / 6.7e-4 | 0.21 / 8.4e-4 | 0.12 / 4.1e-4 |
| 10 s | 600 | 0.16 / 6.6e-4 | 0.21 / 8.4e-4 | 0.12 / 4.1e-4 |
| 60 s | 10 | 3.2 / 1.4e-2 | 0.19 / 1.1e-3 | 0.11 / 5.0e-4 |
| 60 s | 50 | 2.6 / 1.2e-2 | 0.25 / 1.5e-3 | 0.16 / 8.0e-4 |
| 60 s | 200 | 0.69 / 4.4e-3 | 0.25 / 1.5e-3 | 0.16 / 7.9e-4 |

- **Key on: the difference saturates.** It is flat after about 100 steps at 10 s and 50 steps at 60 s. It neither grows nor decays.
- **Share due to the pairs.** With the key also in the second solve, the filter's difference falls from 0.21 to 0.094 K (10 s) and from 0.25 to 0.105 K (60 s). The rest is the filter's own effect.
- **Key off at 60 s.** The difference peaks near 3 K and then falls, but these runs are already 61 K away from their starting temperature with or without the filter. That column says little about the filter.
- **Conservation.** Over 600 steps (10 s) and 200 steps (60 s), the largest relative drift was 1.6e-15 in total mass, 5.3e-15 in any species and 1.1e-15 in energy plus potential energy. No step was rejected and no density went negative.

**Not explained here.** With the key on and the filter **off**, this column also moves away from its starting temperature, by 6.0 K (10 s) and 4.1 K (60 s), and then stays there. That is far larger than the filter's effect. The start includes a 0.1 m/s updraft and gravity, so part of it may be physical. I did not analyse it.

## Moving contact

Setup of [#455's own test](https://github.com/chengcli/snapy/pull/455): 384 layers of 500 m, vapour 0.65/0.05, 20 steps of 1.25 s, middle 32 layers sampled. Peak temperature error [checked: `moving.py`]:

| speed | key off | key on |
|---:|---:|---:|
| +40 m/s | 8.958 K | 8.826 K |
| −40 m/s | 8.955 K | 9.834 K |

All four match the earlier review of `333f72d7`. The acoustic Courant number is about 3 here, far below the onset in A.5. Key off shows nearly the same error, so this is mostly a different error from the growth in section A. [hypothesis]

## Effect on the draft

**Confirmed**

- Section 3.2: the net transfer moves mass without its heat, `q ≈ −h_d (A+B)`.
- Section 3.2: with the key on, 0.65/0.05 at 110 s and all listed contacts at 40 s or less are stable.
- Section 5: the second solve leaves pairs that are not cancelled.

**Corrected**

1. **Section 5, 60 s row (5 %).** The 60 s step was above the code's limit for 18 km columns, so that row should not be used. With 72 km columns the largest pair left is 0.9 % (CFL 1.2) and 1.4 % (CFL 1.5) of the largest pair removed. The 10 s rows stand. [checked: `filt2.py`]
2. **Section 5, "No double counting".** The draft says the key's formula would count the first VIC transfer twice in the second solve. That is wrong. The register then holds A + B, and pairing it with the second transfer B₂ gives the donor flux of A + B + B₂. [derived] In the diagnostic build the vapour flux at the contact matched that flux to 2.5e-15, against a mismatch of 1.24e-3 in the code as it is (register units). [checked: `second.py`] The code's guard is a choice, not a need.
3. **Section 3.2, growth numbers.** Use 1.473 and 5.219 in place of 1.44 and 5.1.
4. **Section 3.2, "linear instability".** The growth is linear on the growing state but one-sided, as described in A.6.
5. **Section 3.2, cause.** "The heat residual drives it" moves from hypothesis to: necessary and checked, together with the missing pressure response.
6. **Section 3.4 and summary, "vanishes under refinement".** This holds when dt/dz stays below the onset in A.5. At a fixed Courant number above it, the growth remains.

**Still open**

- Whether an in-solve change works with gravity, moving contacts, clouds or energy offsets.
- The −40 m/s error, and the 4 to 6 K departure in the joint-test column with the filter off.
- Everything in the draft's section 8, including CUDA.

## Commands

| command | purpose |
|---|---|
| `python hyb.py` | model against code |
| `python varA.py code` (also `E`, `M,MP`, `EP,P`) | growth with a change inside the solve |
| `python dose.py 0.8`, `0.9` | dose test; one step from the same state |
| `python scan.py a` (also `b`, `c`, `d`) | scan, onset, refinement, other causes |
| `python multi.py 10 18000 600 1.2`, `60 72000 200 1.2` | filter over many steps (diagnostic build) |
| `python filt2.py 1.2 60 72000`, `1.5 60 72000` | corrected 60 s row |
| `python second.py 1.2 10 18000` | key in the second solve (diagnostic build) |
| `python moving.py` | moving contact |

With its switches off, the diagnostic build gave the same state hash as the normal build over 3 steps, with the key on and off. EP and MP, which combine P with E or M, also gave 1.000.
