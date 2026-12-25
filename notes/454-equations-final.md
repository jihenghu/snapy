# #454, item 1: what the equations say about the counterflow key

**Seat 2 (Jiheng), final part.** [PR #454](https://github.com/chengcli/snapy/pull/454) at head `b495250d46ffa780a8ea830daa4243a84991971e`. This replaces my draft and its addendum. It makes no recommendation on merging; that belongs to the combined note.

All runs are mine, on CPU in FP64. Evidence labels: **[derived]**, **[run]**, **[read]** (code at the head above), **[hypothesis]**. Letters such as [D] name the source file, listed at the end.

**Corrected 2026-12-25:** the statements on non-negative densities in sections 3 and 11 now carry their condition. This version replaces commit `ba18134350cdf065d873746cb7fab075a204d107`.

## 1. Summary

1. **What the key does.** Where the explicit and the implicit mass transfers oppose each other, the key (`integration/vic-cancel-counterflow`) replaces the two species transfers with one: the upwind flux of the net transfer. For composition, this is what the unsplit equations ask for with donor-cell transport.
2. **What it keeps.** Total mass, each species and energy are conserved. Wall faces do not change.
3. **What it leaves open.** The species flux changes and the energy flux does not. The heat error at a contact is replaced by another, not removed.
4. **Stability.** The key removes most of the instability of a steep contact at rest, not all of it. Vapour 0.90/0.05 at 110 s still grows 2.4 times per step with gravity and 5.2 times without.
5. **No simple cure found.** Two changes inside the implicit solve stop the growth at rest without gravity. Neither works in general.
6. **First solve or both.** With the acoustic filter on, the evidence supports the key in the first solve only. It covers one contact at rest.
7. **A separate error.** The 94 K error of a moving contact with gravity is also on main and does not come from #454. It is tracked in [#494](https://github.com/chengcli/snapy/issues/494).

## 2. What the key does

**Continuous equations.** With partial densities ρ_n (dry gas and each species), mass fractions y_n and vertical velocity w:

```
∂t ρ_n + ∂z(ρ_n w)   = 0          for each n
∂t ρ   + ∂z(ρ w)     = 0          (sum over n)
∂t E   + ∂z((E+p) w) = −ρ w g
```

Every component moves with the same w. Without diffusion or settling, no species can cross a face where the net mass flux is zero. [derived]

**The splitting artefact.** At one inner face, let A be the mass moved by the explicit flux and B the mass moved by the implicit correction (VIC). Each carries the composition of its own upwind side. If A and B oppose: [derived]

```
a_n + b_n = y_dom,n (A + B)  −  min(|A|,|B|) (y_up,n − y_low,n)
            net transport       exchange at zero net mass
```

Here a_n and b_n are the species parts of A and B, y_low and y_up are the compositions below and above the face, and y_dom is that of the larger transfer. The second term is a diffusion whose size depends on the time step and the layer depth. Nothing in the equations corresponds to it.

**The key's formula** ([`implicit_hydro.cpp:59-72`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L59-L72)). On opposing faces it adds

```
fix_n = −(a_n |B| + b_n |A|) / max(|A|,|B|)
```

which leaves exactly `y_dom,n (A + B)`. The larger transfer has the sign of A + B, so y_dom is the upwind composition of the net transfer. [derived] In one stage of the code, 46 of 47 inner faces opposed, and the largest difference from this formula was 3.1e-15. [run, D]

**When it runs.** Once per Runge-Kutta stage, in the first column solve only ([`implicit_hydro.cpp:428-430`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L428-L430), [`implicit_hydro.cpp:756-759`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L756-L759)). It needs `implicit-scheme: 1`, `ideal-moist`, total state and an FP64 solve. It refuses diffusion, active settling, passive scalars and embedded boundaries ([`implicit_hydro.cpp:26-45`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L26-L45)). [read]

**The match with the unsplit flux assumes that**

- each transfer carries its own upwind composition, which holds for HLLC and for an unclamped VIC transfer;
- y is taken at the start of the stage, not at the new time;
- A + B from the solve is accepted as the net mass flux, although the solve has no species unknowns and uses one frozen heat-capacity ratio per cell;
- the key's own limiter does not act. Where it does, part of the exchange stays.

## 3. Conservation, positivity and refinement

- **Mass and species.** Each change leaves one cell and enters its neighbour, and the rows sum to zero on every face. [derived] Key on and off differed by at most 2.8e-17 in cell density and 4.4e-16 in species column sums. [run, D]
- **Energy.** The solved energy row is bitwise unchanged. [run, D] Energy offsets move with the species, so the column total is conserved. [derived; my runs had zero offsets]
- **Positivity.** The limiter ([`implicit_hydro.cpp:73-94`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L73-L94)) keeps a partial density non-negative only if the cell's inventory was non-negative before the key acted. It does not repair an inventory that is already negative. [derived] A copy of it gave a minimum of 0 on 20,000 random, partly empty columns, against −10.4 without it. [run, D] In [Linfeng's review of #454](https://github.com/chengcli/snapy/pull/454#pullrequestreview-6504605942) at the head above, random moist columns at a 40 s step, with the EOS limiter off and the filter on, reached a minimum of −0.126 of the row maximum with the key and −0.51 without. I did not rerun this.
- **Refinement.** The key's change is O(dt·dz) in smooth flow and O(dt) at a sharp contact, so it vanishes when the vertical motion is resolved in time. [derived; run, D]
    - **Limit:** at a contact at rest without gravity, growth depends on dt/dz. Refining both together above the onset in section 5 does not remove it: 1.473 became 1.465 per step, and 5.219 became 5.159. Refining dz alone moves towards the onset. [run, A]

## 4. Energy: the open point

Let G be the net sensible-energy transfer through a face, F_n the net species transfers and h_n = cp_n T. A contact at uniform T and p stays isothermal only if `G = Σ h_n F_n`. Call the difference q. The key changes q by `−Σ h_n fix_n`, of size `min(|A|,|B|) |H_A − H_B|`, where H_A and H_B are the enthalpies per unit mass of the two transfers. [derived] So **the energy flux does not follow the species change**.

- At the 0.65/0.05 contact at 110 s, the key usually reversed the heat error. The ratio q(on)/q(off) was +0.44 in the first stage and −0.11 to −1.18 in the other eleven. [run, D]
- With the key on, `q ≈ −H_dom (A + B)`: the net transfer moves mass without its heat. [derived; run, D]
- **Adding the heat after the solve failed.** Both forms I tried passed 1 K in 2 steps at 110 s at all three steep contacts, because they upset the pressure balance. [run, D]

## 5. Stability of a steep contact at rest

Vapour fractions are written below/above the contact, for example 0.80/0.05. Layers are 500 m. Growth is the factor per step of a small perturbation, and 1.000 means no growth.

**Key on, filter off, 110 s** [run, A, I]

| gravity (m/s²) | 0.80/0.05 | 0.90/0.05 |
|---|---:|---:|
| 0 | 1.473 | 5.219 |
| −1e-6 | 1.000 | 1.000 |
| −10 | 1.000 | 2.405 |

- **Tiny gravity is not zero gravity.** Growth is already 1.000 at −1e-6 m/s² [B], so such runs cannot stand in for the case without gravity. Any non-zero gravity switches on the balanced vertical reconstruction ([`hydro_forward.cpp:612-627`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/hydro/hydro_forward.cpp#L612-L627)). That this switch explains the change is a [hypothesis].
- **The effect of gravity is not gradual.** At 0.90/0.05, growth is 1.000 at −1 and −3 m/s² and 2.405 at −10. I have no explanation. [run, I]
- **With eight columns and other starting patterns**, 0.80/0.05 at −10 m/s² gave 1.005–1.007 instead of 1.000. [run, B]
- **Key off is far worse:** 637 (0.80/0.05) and 1732 (0.90/0.05) per step at −10 m/s². [run, I]

**Only at rest and without gravity:**

- *Onset.* Growth starts at about 81 s for 0.80/0.05 and 47 s for 0.90/0.05. The milder 0.65/0.05 contact is stable at 110 s but grows 1.12 per step at 200 s. [run, A]
- *Cause.* Two links are needed: the net transfer moves mass without its heat, and the solve misses the pressure change caused by a change of composition. Making **either** consistent inside the solve gives 1.000 at both contrasts. The heat error is therefore necessary but not sufficient. The growth is one-sided: the same perturbation with its sign reversed does not grow. [run, A]

## 6. The two in-solve changes are not a general fix

I tested both in a private column model, not in snapy. One step of the unmodified model matches snapy to 2.1e-10 of the change. [run, I]

**At rest with gravity (−10 m/s²): growth per step**, largest of 12 noise patterns

| contact, step | unmodified | energy change | pressure change |
|---|---:|---:|---:|
| 0.80/0.05, 110 s | 1.000 | **1.501** | 1.000 |
| 0.80/0.05, 70 s | 1.000 | **1.383** | 1.000 |
| 0.90/0.05, 110 s | 2.405 | 2.262 | **1.151** |
| 0.90/0.05, 40 s | 1.000 | **2.141** | 1.000 |

- **Energy change** (the energy flux follows the net mass transfer). At 0.80/0.05 it hurts at both steps. At 0.90/0.05 it hurts because of the 40 s step; at 110 s its growth is slightly below the unmodified value.
- **Pressure change** (the solve sees the composition's effect on pressure). It lowers the growth at 0.90/0.05, 110 s, but not the peak temperature error over 40 steps. The largest of 12 patterns is 28.1 K against 14.5 K, and the median 0.62 K against 0.026 K. At 0.80/0.05 there was no growth to remove.
- **Moving contact**, −40 m/s without gravity: the peak error is 37.7 K with the energy change and 10.1 K with the pressure change, against 9.83 K unmodified.

Neither change is a general fix. This does not rule out other in-solve changes.

## 7. Acoustic filter, #480 and #488

*#480 and three commits of #488 are my own work. Sihe agreed, by reading at `b495250d`, with the draft's version of this section and the addendum's two corrections to it. The unit fix and the narrower wording of three statements came after that. Nobody has rerun the numbers in the table.*

**Order.** The first solve X runs #488's donor clamp and then the key. The filter F follows, then #480's second solve V, which acts on the filter's change only: `X + V(F(X) − X)` ([`hydro.cpp:567-590`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/hydro/hydro.cpp#L567-L590)). There is a second solve only when the filter is active. [read]

**Leftover pairs.** Let the second solve move B₂. If B₂ opposes A + B, a new exchange `min(|A+B|,|B₂|) |y_up − y_low|` appears, and the key does not cancel it. [derived] Water flux at the contact in #454's joint-test column (first stage, 8 columns): [run, D, A]

| column width, step | CFL | largest pair removed, first solve (kg/m²/s) | largest pair left, second solve (kg/m²/s) | ratio |
|---|---:|---:|---:|---:|
| 18 km, 10 s | 1.2 | 9.6e-3 | 1.24e-3 | 13 % |
| 18 km, 10 s | 1.5 | 9.6e-3 | 1.82e-3 | 19 % |
| 72 km, 60 s | 1.2 | 9.6e-3 | 9.1e-5 | 0.9 % |
| 72 km, 60 s | 1.5 | 9.6e-3 | 1.3e-4 | 1.4 % |

- In the 10 s cases, two of the eight columns had no pair to remove in the first solve and got one from the second. This is not so in the 72 km cases.
- The key also alters the second solve's own water transfer, by up to 6.3e-5 and 9.2e-5 kg/m²/s (10 s, CFL 1.2 and 1.5) and 4.2e-5 and 6.2e-5 (72 km). [run, T]
- **Over many steps the effect levels off**, at 0.12 K and 4e-4 in vapour fraction (10 s, 600 steps) and 0.16 K and 8e-4 (60 s, 200 steps). [run, A]

**No double counting.** Before the second solve, `total(1)` already holds the explicit flux plus the first solve's corrected dry and species transfers. A key in the second solve would therefore act on the final net transfer; using it only in the first solve is a design choice. [read: [`implicit_hydro.cpp:910-958`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L910-L958), [`flux_register.cpp:552-573`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/hydro/flux_register.cpp#L552-L573)] In a test build, the key in both solves matched the upwind flux of the final net transfer to 2.52e-15 kg/m²/s, against 1.24e-3 with the first solve only. [run, K]

**Two points from Sihe.** I checked them, and the `total(1)` statement above, against the code by reading only, and Sihe confirmed the wording by reading:

- *Clamp meters.* Within the solve it acts in, the key leaves the dry-clamp mark unchanged and `clamp_residual` unchanged to round-off ([`implicit_hydro.cpp:817-845`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L817-L845)). The second solve and later stages start from the changed composition, so their clamps can act differently.
- *Factorisation.* The key acts only with `implicit-scheme: 1`, which keeps no factors ([`implicit_hydro.cpp:240-243`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L240-L243)). Whenever the filter calls the second solve in such a run, the matrix is built and factorised again.

## 8. Key in the first solve or in both

These runs used `03020267e440cf296843a3660e35461813f8b988`, not #454's head. It differs from `b495250d` in one source file (+6/−1 lines): an environment switch, `SNAP_DIAG_SECOND`, lets the key act in the second solve too. With the switch unset, the condition is the one at `b495250d`. The other files it adds are a test script and its README.

**The evidence supports the first solve only**, for one contact at rest.

**Growth per step**, 0.80/0.05, −10 m/s², filter on, three seeds [run, S]

| step | key off | first solve only | both solves | by the rule |
|---|---:|---:|---:|---|
| 150 s | 1613–1615 | 2.021–2.048 | 2.021–2.087 | no difference |
| 200 s | 3414–3417 | 1.086–1.117 | 1.235–1.274 | both worse |
| 250 s | 4887–4893 | 1.615–1.626 | 2.118–2.220 | both worse |

- "Both worse" requires at least 25 % more growth above 1. The means give 2.67 times (200 s) and 1.91 times (250 s). At 150 s the ranges overlap.
- Neither choice is stable at these steps. Growth does not rise steadily with the step, and I do not know why.
- At 110 s, "both" makes no difference at 0.80/0.05 (1.006 and 1.005) and is slightly better at 0.90/0.05 (2.57–2.61 becomes 2.46–2.47), short of the rule's 20 %. [run, B]
- **Meters:** `dry_clamp_step` was 0 in all 4500 steps of each arm, and `clamp_residual` at most 9.8e-16. No clamp acted, so these runs say nothing about cases where one does.

**Heat: no consistent gain.** The rule asked for a fall of at least 20 % in the largest temperature difference from the filter-off run, both at its peak and at the end, for both steps. [run, S]

| step | quantity | first only (K) | both (K) | fall |
|---|---|---:|---:|---:|
| 10 s | peak | 0.3726 | 0.3172 | **14.9 %** |
| 10 s | end | 0.2054 | 0.0941 | 54.2 % |
| 60 s | peak | 0.2524 | 0.1790 | 29.1 % |
| 60 s | end | 0.2484 | 0.1051 | 57.7 % |

The 10 s peak misses the limit. "Both" ends closer to the filter-off run, but not closer to a run with a step 4 times smaller:

| step | rms error, first only (K) | rms error, both (K) | both larger by |
|---|---:|---:|---:|
| 10 s | 0.0677947512 | 0.0713538679 | 5.25 % |
| 60 s | 0.2565060661 | 0.2762444924 | 7.70 % |

That reference has not converged, so this shows no gain in accuracy; it does not prove a loss.

## 9. Moving contact: a separate error

Peak temperature error of a 0.65/0.05 contact carried at −40 m/s, 20 steps of 1.25 s, in K: [run, #494]

| x1 gravity (m/s²) | code | key on | key off |
|---|---|---:|---:|
| 0 | `b495250d` | 9.83 | 8.96 |
| −0.001 | `b495250d` | 94.3 | 94.4 |
| −0.001 | `b495250d`, density reference off | 9.87 | 8.98 |
| 0 | main `5c9370f0` | – | 8.955 |
| −0.001 | main `5c9370f0` | – | 94.374 |

- **The comparison with main is the key-off column.** It agrees, so the jump to 94 K is not caused by #454. It comes from the density reference in the balanced vertical reconstruction.
- **The mechanism is a [hypothesis]:** at a sharp vapour jump, face density and face composition are rebuilt separately and no longer describe the same gas. I did not measure face temperatures.
- Turning the density reference off is not a fix. Growth at rest then returns at −0.001 m/s², at up to 1.50 (0.80/0.05) and 8.50 (0.90/0.05) per 110 s step, key on.
- [#455](https://github.com/chengcli/snapy/pull/455) at `87728a7407cd13208ce37c7bf08054581dcb8bd6` acts only at zero vertical gravity, so by reading it should not change the 94 K error. It was not run on this case.
- **Without gravity, the key raises this error** from 8.96 to 9.83 K at −40 m/s and lowers it from 8.96 to 8.83 K at +40 m/s. Making the heat of the implicit part and the key consistent cuts 9.83 to 3.85 K, so most of that peak depends on that heat. [run, I]

## 10. Limits

- CPU and FP64 only. CUDA was not covered.
- H2O in H2/He only: no clouds, reactions or energy offsets. HLLC and WENO5 unless a source says otherwise.
- Contacts are at rest unless stated. A moving contact with the filter on was not run.
- The run time of the key, in one solve or both, was not measured.
- The in-solve changes exist only in the private model, which leaves out snapy's donor limits.
- No run here shows how the first-only and both-solves choices compare when a clamp acts.
- Yichen has posted no derivation on #454 (checked 2026-12-25 19:48 UTC), so there is none to compare with. The [note of 12-24](https://github.com/chengcli/snapy/pull/454#issuecomment-8040831013) says that running the key in the first solve only is a choice; section 7 agrees.

## 11. What the equations do and do not support

**They support #454 as it stands in this:**

- The opposing pair is a splitting artefact, and removing it is right for composition.
- The result is the upwind flux of the net transfer in the first solve, given the assumptions in section 2.
- Mass, species and energy are conserved. Partial densities stay non-negative if the cell's inventory was non-negative before the key acted.
- Using the key in the first solve only is consistent. The evidence here gives no consistent gain from both.

**They do not support these claims:**

- *That the temperature at a contact is right.* The energy flux does not follow the species change.
- *That steep contacts are stable at any step.* Growth remains at large steps, with and without gravity.
- *That every opposing pair is removed when the filter is on.* The second solve can leave new ones.
- *That refinement always helps.* Without gravity, it does not remove the growth at a fixed dt/dz above the onset.
- *That a small in-solve correction would complete the key.* The two I tried do not work in general.

## Sources

| | file (jihenghu/snapy, full commit) |
|---|---|
| D | [draft](https://github.com/jihenghu/snapy/blob/6a4b75eb17bc67798fe6d0ca3fdc67c2789751d7/notes/454-counterflow-equations-draft.md), `6a4b75eb17bc67798fe6d0ca3fdc67c2789751d7` |
| A | [addendum](https://github.com/jihenghu/snapy/blob/f134be2f6e3febb1946336ec8774e13667fefa36/notes/454-counterflow-equations-addendum.md), `f134be2f6e3febb1946336ec8774e13667fefa36` |
| I | [in-solve tests](https://github.com/jihenghu/snapy/blob/7501354afad9ea1c8e5f6fc6dd651a5e7fb996c7/notes/454-insolve-gravity-moving.md), `7501354afad9ea1c8e5f6fc6dd651a5e7fb996c7` |
| K | [second-solve key test](https://github.com/jihenghu/snapy/tree/03020267e440cf296843a3660e35461813f8b988/notes/second_solve_key_test), `03020267e440cf296843a3660e35461813f8b988` |
| B | [both-solves note](https://github.com/jihenghu/snapy/blob/505bec34f320ea5054cf157d2916cf268da6cbc1/notes/454-second-solve-key-heat-stability.md), `505bec34f320ea5054cf157d2916cf268da6cbc1` |
| S | [150/250 s supplement](https://github.com/jihenghu/snapy/blob/bd3f3642f9accdcb74ad44bb1086b8acd67d2d95/notes/second_solve_key_150_250/SUPPLEMENT.md), `bd3f3642f9accdcb74ad44bb1086b8acd67d2d95` |
| T | saved output of the filter test (`filt.py`, `filt2.py`) behind D and A. These four values, and the 72 km pair sizes in section 7, are in no published file; D and A give only a rounded range and the ratios. |

**Corrected from the draft:** growth 1.44 and 5.1 are now 1.473 and 5.219; section 7 fluxes are in kg/m²/s, not kg/m²; the 60 s row for 18 km columns is dropped, because that step was above the code's limit; the statement that the key would count twice in the second solve was wrong; "linear instability" is now one-sided growth; and "vanishes under refinement" now has its limit.
