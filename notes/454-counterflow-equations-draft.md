# Provisional draft, before Yichen's derivation

**Seat 2 (Jiheng), item 1: equations.** [PR #454](https://github.com/chengcli/snapy/pull/454) at head `b495250d46ffa780a8ea830daa4243a84991971e`, tree `c14f371a5ada9a10fb33a2a9f343a84379fe8e34`, 2026-12-25. This draft takes no position on merge, change or replace.

Cheng has since [told Yichen](https://github.com/chengcli/snapy/pull/454#issuecomment-8073187009) that a derivation is welcome but not required. Section 6 lists what one could change; nothing here waits for it.

## Summary

Notation: at one inner face, *A* is the total mass moved in a step by the explicit flux and *B* is the total mass moved by the VIC correction. *y_A* and *y_B* are the compositions they carry.

1. **Meaning.** Only the net transfer *A + B* approximates the physical mass flux. When *A* and *B* oppose, the uncancelled code adds an exchange of `min(|A|,|B|) (y_low − y_up)` at zero net mass. This is a diffusion whose size is set by the time step. It has no counterpart in the equations and is a splitting artefact.
2. **What the key does.** On an opposing face it replaces the sum by `y_dom (A + B)`, where `y_dom` is the composition of the larger transfer. That is the donor-cell flux of the net transfer. One stage of the code agrees with this formula to 3e-15.
3. **Conservation, positivity, consistency.** Total mass, each species and energy stay conserved. Wall faces do not change. The limiter keeps partial densities non-negative. The change is O(dt·dz) in smooth flow and O(dt) at a sharp contact, so it vanishes under refinement. The switch is continuous but has kinks.
4. **Energy is the open point.** The species transfer changes and the solved energy flux does not. At a contact the key therefore replaces one heat error with another, usually of the opposite sign and often of comparable size. In the 0.65/0.05 run I analysed, the ratio was −0.1 to −1.2 after the first stage.
    - With the key off, the contact at rest is unstable at large steps. With the key on, it is stable over a much wider range.
    - Beyond that range it is still unstable. Vapour 0.80/0.05 at 110 s grows 1.44 times per step, and 0.90/0.05 grows 5.1 times. The rate does not depend on the noise size. This matches the drift in [#473](https://github.com/chengcli/snapy/issues/473).
    - Adding the missing heat **after** the solve made the contact fail within 2 to 3 steps, in both forms I tried.
5. **Unsplit problem.** For composition, the key moves the result to the donor-cell flux of the net transfer, given the assumptions in section 4. For temperature there is no such guarantee.
6. **Filter, #480, #488.** The key acts once, after the #488 clamp of the first solve. With the acoustic filter on, #480's second solve can create new opposing pairs, and these are not cancelled. In #454's own joint-test column at 10 s they were 13 % to 19 % of the largest pair removed at the contact. **#480 and three commits of #488 are mine, so section 5 needs an independent check.**

Evidence labels: **[derived]**, **[checked]** (numerically, with the script name), **[read]** (path and line at the head above), **[hypothesis]**. Appendix A lists the scripts.

## 1. Continuous meaning

For partial densities ρ_n (dry gas and each species), ρ = Σρ_n, y_n = ρ_n/ρ, vertical velocity w and no diffusion or settling:

```
∂t ρ_n    + ∂z(ρ_n w)          = 0            for each n
∂t ρ      + ∂z(ρ w)            = 0            (the sum over n)
∂t (ρw)   + ∂z(ρw² + p)        = −ρ g
∂t E      + ∂z((E + p) w)      = −ρ w g
E = Σ ρ_n (cv_n T + u0_n) + ρ|v|²/2 ,   p = Σ ρ_n R_n T
```

Horizontal terms are left out. Every component moves with the same w, so its flux is `F_n = y_n m` with `m = ρw`. Without diffusion or settling, **no species can cross a face when m = 0**. [derived]

**What the two transfers approximate.** [derived]

- Explicit: `A = dt·S·m(tⁿ)` and `a_n = y_A,n A`, where S is the face area. For HLLC the composition comes from one side, chosen by the sign of the contact speed ([`src/riemann/riemann_kernels.h:192-232`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/riemann/riemann_kernels.h#L192-L232)). [read]
- VIC: with a linear flux Jacobian J and explicit tendency L, the solve returns `(I + β dt J)⁻¹ dt L`. Its difference from `dt L` is a flux increment `B ≈ β dt²·S·∂t m` for resolved motion. β is the RK stage weight for schemes with three or more stages ([`src/hydro/hydro.cpp:519-532`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/hydro/hydro.cpp#L519-L532)). [read]
- The VIC species correction is `b_n = y_B,n B`, with `y_B` taken from the donor cell of **B** ([`src/implicit/vic_redistribute_impl.h:195-207`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/vic_redistribute_impl.h#L195-L207)). [read]

The increment of a species flux is `δ(y m) = y δm + m δy`. So VIC keeps `y δm` and omits `m δy`, which is an ordinary O(dt) splitting error. The upwind value of y should follow the sign of the **total** m. Taking it from the sign of the increment δm is the step that creates the pair. [derived]

**The opposing pair.** Let `y_low`, `y_up` be the compositions below and above the face. For either sign of A, and whichever of |A| and |B| is larger:

```
a + b = y_dom (A + B)  −  min(|A|,|B|) (y_up − y_low)
        net transport      exchange at zero net mass, down-gradient
```

[derived; checked: `algebra.py`]

- **Physical part:** the first term.
- **Artefact:** the second term. It acts as a diffusion with coefficient `K = min(|A|,|B|) dz / (ρ S dt)`, or `K ≈ β dt |∂t m| dz / ρ` when |B| < |A|. It depends on dt and dz, not on a molecular or turbulent property, so it does not stand in for real mixing.

## 2. What the code does

All lines are **[read]** at the head above.

**Conditions** ([`src/implicit/implicit_hydro.cpp:26-45`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L26-L45), [`src/implicit/implicit_hydro.cpp:428-430`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L428-L430), [`src/implicit/implicit_hydro.cpp:748-759`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L748-L759))

- The deck key `integration/vic-cancel-counterflow` is true (default false).
- There is more than one x1 cell and at least one species.
- Otherwise the code raises an error unless all of these hold: scheme 1, `ideal-moist`, total state, x1 flux on, no diffusion, no active settling, no passive scalars, no embedded boundary, FP64 solve.
- It runs only in the first column solve (`base` undefined), and not in an FP64 retry.
- It needs the flux register and a positive `post_dt`. A caller without a register gets no cancellation and no message.

**Order within one RK stage**

1. The explicit x1 flux, after its positivity limiter ([`src/hydro/hydro_forward.cpp:1141-1142`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/hydro/hydro_forward.cpp#L1141-L1142)), goes into `du` with forcing and gravity work.
2. Species energy offsets `Σ u0_n ρ_n` are removed from the energy row ([`src/hydro/hydro.cpp:616`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/hydro/hydro.cpp#L616)).
3. The 3×3 column solve runs for total mass, x1 momentum and energy ([`src/implicit/implicit_hydro.cpp:675-692`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L675-L692)).
4. Redistribution turns the mass increment into face transfers and applies the donor clamps ([`src/implicit/vic_redistribute_impl.h:94-228`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/vic_redistribute_impl.h#L94-L228)). It carries tangential momentum with the total transfer ([`src/implicit/vic_redistribute_impl.h:239-253`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/vic_redistribute_impl.h#L239-L253)) and writes the solved momentum and energy ([`src/implicit/vic_redistribute_impl.h:258-277`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/vic_redistribute_impl.h#L258-L277)).
5. **`cancel_counterflow` runs** ([`src/implicit/implicit_hydro.cpp:51-106`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L51-L106), called at [`src/implicit/implicit_hydro.cpp:756-759`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L756-L759)).
6. The gravity-work remainder is booked from the moved total mass ([`src/implicit/implicit_hydro.cpp:776-788`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L776-L788)), and the transfers are posted to the register ([`src/implicit/implicit_hydro.cpp:910-911`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L910-L911)).
7. Energy offsets are restored from the corrected species ([`src/hydro/hydro.cpp:664-665`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/hydro/hydro.cpp#L664-L665)).
8. The acoustic filter and #480's second solve run, if enabled ([`src/hydro/hydro_forward.cpp:1602-1603`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/hydro/hydro_forward.cpp#L1602-L1603), [`src/hydro/hydro.cpp:567-590`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/hydro/hydro.cpp#L567-L590)).

**Formula** at each inner face, with `kdt = S·dt`:

```
a_n = F1_n kdt                 A = F1_dry kdt + Σ a_n
b_n = −Σ_{cells below} Δρ_n V  B = total transfer moved after the clamps
if A and B have strictly opposite signs:
    fix_n = −(a_n |B| + b_n |A|) / max(|A|,|B|)      else 0
```

([`src/implicit/implicit_hydro.cpp:59-72`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L59-L72)). This equals `sgn(A) min(|A|,|B|) (y_B − y_A)`. [derived; checked: `algebra.py`]

**Limiter** ([`src/implicit/implicit_hydro.cpp:73-94`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L73-L94))

- For each species, a cell's inventory after both updates, times `1 − 4096 ε`, is shared between the losses at its two faces: `r = min(1, inventory / total loss)`. Inflow is not counted.
- The dry change is `−Σ fix_n`, so each face stays balanced. If the dry inventory limits it, one factor scales all rows of that face.

**What is written** ([`src/implicit/implicit_hydro.cpp:95-105`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L95-L105)): dry and species rows of `du` and of the mass record, and the dry face transfer. Not changed: total transfer, momentum, solved energy, and the dry-clamp mark.

**Check of the code against the formula** [checked: `ident.py`, 48 cells, random composition and wind, one 20 s stage]: 46 of 47 inner faces opposed, with |A| larger on 26 of them. The largest difference from `y_dom (A+B)` was 3.1e-15, while the key changed transfers by up to 3.0 kg/m².

## 3. Effect of removing the pair

### 3.1 Mass and species

- **Interior faces.** Each change is added to one cell and removed from its neighbour, and the rows sum to zero on every face. Column totals of every component and the density of every cell are unchanged. [derived] The largest differences between key on and off were 2.8e-17 in cell density and 4.4e-16 in species column sums. [checked: `ident.py`]
- **Boundary faces.** Only the n−1 inner faces are touched ([`src/implicit/implicit_hydro.cpp:57`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L57), [`src/implicit/implicit_hydro.cpp:95-97`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L95-L97)). [read] The register's wall faces were identical on and off. [checked: `ident.py`] With an open boundary, the explicit boundary flux would be left as it is. [derived; not run]

### 3.2 Energy

**Column total.** The solved energy row is unchanged bit for bit. [checked: `ident.py`] The offset energy moves with the species, and total mass and gravity work do not change, so the column total is conserved. [derived] My runs had zero offsets, so the offset part was not run.

**Local consistency.** Let *G* be the net sensible-energy transfer through the face, and `h_n = cp_n T`. At equal T and p, transport that keeps the contact isothermal needs `G = Σ h_n F_n`. Define the heat residual `q = G − Σ h_n F_n`. With `H_A = Σ h_n y_A,n`, `H_B` likewise and `H̄ = G_B / B`:

```
key off:                  q = (H̄ − H_B) B
key on, |A| larger:       q = (H̄ − H_A) B
key on, |B| larger:       q = (H̄ − H_B) B + (H_A − H_B) A
key on − key off:         −Σ h_n fix_n ,  size  min(|A|,|B|) |H_A − H_B|
```

[derived; checked: `algebra.py`] So the energy flux is **not** consistent with the changed species fluxes. It was not consistent before the change either.

- If H̄ lies between H_A and H_B, the key **reverses the sign** of the heat error when A ≈ −B, and does not remove it. H̄ is not always between them, because the VIC energy and mass fluxes have different dissipative parts ([`src/implicit/vic_assemble_impl.h:163-168`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/vic_assemble_impl.h#L163-L168)).
- In a key-off run of the 0.65/0.05 contact (110 s, four steps, twelve stages), I applied the key's formula to the same transfers. The ratio q(on)/q(off) was +0.44 in the first stage, where H̄ lay outside, and −0.11 to −1.18 in the other eleven. For the weak 0.30/0.25 contact it was +0.15 to +0.78 in the first three stages and negative in the next nine. [checked: `resid.py`]
- The solve holds the pressure by making G nearly zero at the contact. In the first stage G = 0.94 J/m², against q = 612 (off) and 270 (on). So with the key on, `q ≈ −H_dom (A + B)`: the net transfer moves mass without its heat. [derived; checked: `diagcheck.py`]

**Stability of the contact at rest** [checked: `growth.py`; 48 cells of 500 m, one column, seeded 5e-5 m/s noise, at most 40 steps, stopped above 1 K or on a rejected step]

| vapour low/up | dt (s) | key off, growth per step | key on, growth per step |
|---|---:|---:|---:|
| 0.30/0.25 | 110 | 1.00 (1.1e-4 K) | 1.00 (4.6e-6 K) |
| 0.65/0.05 | 10 | 1.00 (1.2e-4 K) | 1.00 (3.4e-5 K) |
| 0.65/0.05 | 40 | 2.47 | 1.00 (3.4e-6 K) |
| 0.65/0.05 | 110 | 37 | 1.00 (3.1e-4 K) |
| 0.80/0.05 | 40 | 9.1 | 1.00 (1.7e-4 K) |
| 0.80/0.05 | 110 | 356 | **1.44** |
| 0.90/0.05 | 40 | 38 | 1.00 (9.9e-4 K) |
| 0.90/0.05 | 110 | above 1 K at step 2 | **5.1** |

Brackets give the peak error at step 40. Key-off rates at 110 s come from very few steps and are rough. With noise 1000 times smaller, the key-on rates at 110 s were 1.45 and 5.08. The remaining drift is therefore a **linear instability**, not accumulated noise. That the heat residual drives it is a **[hypothesis]**.

**Can the heat be added after the solve?** I tried two forms in a separate diagnostic build, which is not proposed code:

- *The pair's enthalpy moves with it.* This gives back exactly the key-off residual: q = 611.78 in both. [derived and checked: `diagcheck.py`]
- *G is set to Σ h_n F_n on opposing faces.* This gives q = 0.

Both passed 1 K in 2 steps at 110 s for all three steep contacts, and in 3 steps for 0.90/0.05 at 40 s. [checked: `diag.py`] Both undo the balance G ≈ 0. The first-stage pressure error rose from 0.013 Pa to 0.29 Pa and 0.23 Pa. In these two forms, an energy correction outside the solve is worse than none.

**Relation to [#490](https://github.com/chengcli/snapy/issues/490).** It is the same kind of mismatch: species transfers change after the solve, and heat does not follow. There, net mass is withheld and all of its heat is misplaced. Here net mass is zero, so only the difference `H_A − H_B` counts. The failures above also bear on #490's option 2, moving heat after the solve, but I did not test that option.

### 3.3 Positivity

- After the limiter, a cell loses at most `(1 − 4096 ε)` of what it held. A non-negative inventory stays non-negative, for each species and for dry gas. The later dry factor only shrinks species losses. [derived]
- On 20,000 random, partly empty columns, a standalone copy of the limiter gave a minimum of 0. Without it the minimum was −10.4. [checked: `limiter.py`]
- In the code, 40 columns with vapour in scattered cells gave no negative density, and the limiter changed the result on 37 of 1880 faces. [checked: `clampkey.py`]
- When the limiter acts, part of the pair remains and the closed form in section 2 no longer holds on that face. [derived]

### 3.4 Consistency and order

- **Smooth flow.** The flux change per unit time is `min(|A|,|B|)|y_up − y_low| / (S dt)`. With B/(S dt) = O(dt) and a composition jump O(dz), this is **O(dt·dz)**, below VIC's own O(dt) error. [derived]
- **Contact.** The jump is O(1), so the flux change is **O(dt)** at a few faces and the solution change per unit time is O(dt/dz) there. The L1 change over a fixed time is about `dt·dz/δ`, where δ is the numerical width of the contact: O(dt) if δ ~ dz, and better if the contact is spread over more cells. [derived estimate]
- **Limit of these rates.** They need the vertical motion to be resolved in time. For grid-scale sound at a large acoustic Courant number, B is comparable to A and the change is not small. The unstable cases above are in that regime. [derived]

Column with a 5 m/s standing sound wave, no gravity; L1 change in H₂O density, key on minus off, relative to the mean [checked: `refine2.py`, 16 s]:

| refinement | smooth profile | order | sharp contact | order |
|---|---|---:|---|---:|
| dz and dt halved together, 48 to 768 cells, dt 4 to 0.25 s | 2.4e-5 → 9.9e-8 | 1.95–2.02 | 5.6e-4 → 1.4e-5 | 1.11–1.76 |
| dt halved, 192 cells, dt 4 to 0.125 s | 6.0e-6 → 2.0e-7 | 0.93–1.00 | 3.8e-4 → 1.6e-5 | 0.80–0.98 |

- With dz and dt halved together over 160 s, the order was 1.32–1.60 (smooth) and 1.00–1.53 (contact). [checked: `refine.py`]
- With dz halved at dt = 1 s over 160 s, the order was 1.00–1.02 (smooth) and 0.36–0.69 (contact). [checked: `refine.py`]
- With dt halved over 160 s, the order fell to 0.31–0.69 (smooth) and 0.71–0.84 (contact). The orders for the full 160 s are therefore below the 16 s ones. Larger steps damp the wave more, which would explain it. [hypothesis]
- In these resolved runs the key is neutral for accuracy. The dt error against a 1/32 s run on the same grid agreed on and off to within 0.2 %. [checked: `refine2.py`]

**Is the switch smooth?** It is continuous: `fix` goes to zero as A or B goes to zero, and both forms agree at |A| = |B|. The slope jumps at A = 0, B = 0 and |A| = |B|, and where the limiter starts. The key-off flux already has a slope jump of size |y_up − y_low| at B = 0. The key moves that jump to A + B = 0, where any donor-cell flux has it. [derived]

## 4. Comparison with the unsplit problem

Take the unsplit species flux as donor-cell transport by the net transfer: `F_n = y_donor(sign(A+B)) (A+B)`. Then `y_dom` is the donor of A + B in all four sign cases, so **the key gives this flux exactly**, and key off differs from it by the exchange term. [derived; checked: `algebra.py`, `ident.py`]

**Assumptions**

1. Each transfer carries the composition of its own upwind side. This holds for HLLC ([`src/riemann/riemann_kernels.h:228-232`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/riemann/riemann_kernels.h#L228-L232)) and for the unclamped VIC transfer.
2. y is taken at the start of the stage. A fully coupled solve would use the new y and include `m δy`.
3. A + B from the solve is accepted as the net mass flux. The solve uses one frozen heat-capacity ratio per cell ([`src/implicit/vic_assemble_impl.h:89-119`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/vic_assemble_impl.h#L89-L119)) and has no species unknowns, so A + B itself is approximate at a contact.
4. The composition is the reconstructed face value when |A| is larger, and the donor-cell average when |B| is larger. The second is first order in dz.

**Where it may not move closer**

- **Temperature.** Energy is not part of the replacement (section 3.2). The PR reports a −40 m/s contact at 1.25 s with 9.83 K against 8.96 K on its base, for an earlier head. I did not rerun it. That the heat residual explains it is a [hypothesis].
- **Clamped VIC transfer with |B| larger.** After a species cut, b/B is no longer the donor composition, and the key spreads that altered composition over A + B. This condition occurred on 56 of 1880 faces in the scattered-vapour test. [derived; checked: `clampkey.py`] I did not measure whether the result is closer to the unsplit flux there.
- **Limiter active.** Only part of the pair is removed.
- **Flux with a real counter-transport** (diffusion, settling). Cancelling would remove physics. The code refuses these cases ([`src/implicit/implicit_hydro.cpp:38-39`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L38-L39)). [read]

## 5. Interactions with #480, #488 and the acoustic filter

> **Needs an independent check.** #480 and three commits of #488 are my own work. Sihe or Xinyue, please verify this section.

**#488, donor clamp (always on)**

- *Order:* the clamp runs first, inside redistribution. The key then uses the clamped transfers ([`src/implicit/vic_redistribute_impl.h:120-227`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/vic_redistribute_impl.h#L120-L227), [`src/implicit/implicit_hydro.cpp:62-65`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L62-L65)). [read]
- *Not undone:* nothing clamps again after the key in that solve. The key has its own limiter. [read]
- *Different rules:* the clamp counts inflow before limiting outflow and the key's limiter does not, so the key's limiter is the stricter one. [read]
- *Cut made for a pair that is then removed:* the clamp can cut B for want of a species that the key would not have needed. The reduced B stays, and so does its #490 heat mismatch. [derived]
- *Dry-clamp mark:* the key does not clear it ([`src/implicit/implicit_hydro.cpp:842-845`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L842-L845)), so the step is still judged on the solve before cancellation. [read] In 40 scattered-vapour columns the mark was set in 7 with the key off and in the same number with it on. [checked: `clampkey.py`]

- *Clamp and key on the same faces, by others:* Linfeng's [case C](https://github.com/chengcli/snapy/pull/454#issuecomment-8057318588) reports both acting on the same 8 faces, with drift of at most 2.2e-16 and no negative density over 20 steps. I did not rerun it.

**#480, second solve (only with the filter on, configured CFL above its start value, and more than one column)**

- *Order:* first solve X with the key, then the filter F, then the second solve V on the change only: `X + V(F(X) − X)` ([`src/hydro/hydro.cpp:567-590`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/hydro/hydro.cpp#L567-L590)). The key is off in that solve ([`src/implicit/implicit_hydro.cpp:428-430`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L428-L430)). [read]
- *No double counting:* the second solve is linear in its right-hand side, and the first solve's result enters only through the clamps ([`src/implicit/implicit_hydro.cpp:694-713`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L694-L713)). The register at that point already includes the first VIC transfer, so running the key there with the same formula would count it twice. The guard prevents that. [read; derived]
- *Partly undone:* let the second solve move B₂. If B₂ opposes `A + B`, a new exchange `min(|A+B|,|B₂|) |y_up − y_low|` appears and stays. The unsplit argument of section 4 would apply to `A + B + B₂`, and the code does not do that. [derived]

Size at the contact face in #454's joint-test column, first stage, 8 columns [checked: `filt.py`]:

| configured CFL | dt (s) | largest pair removed in first solve (kg/m²) | largest pair left by second solve (kg/m²) | ratio |
|---:|---:|---:|---:|---:|
| 1.2 | 10 | 9.6e-3 | 1.24e-3 | 13 % |
| 1.5 | 10 | 9.6e-3 | 1.82e-3 | 19 % |
| 1.5 | 60 | 9.6e-3 | 5.1e-4 | 5 % |

In two of the eight columns the first solve had no pair to remove and the second solve created one. #454's own test requires this second transfer to keep its donor composition, so it is the intended behaviour. No clamp acted here, and I did not run the effect over many steps.

**Acoustic filter itself.** It exchanges between columns at one height and posts no x1 flux, so it has no vertical pair of its own. It does see the state the key changed: switching the key altered the second solve's H₂O transfer by up to 6e-5 to 1.1e-4 kg/m². [checked: `filt.py`]

**What holds only with an option on**

| statement | needs |
|---|---|
| net donor-cell species flux at every opposing face | key on, filter inactive, no clamp or limiter acting |
| the same for the first solve only | key on, filter active |
| the key's non-negative partial densities | key on; #488's clamp covers the solve itself with the key on or off |
| any claim about heat | not covered by the key in any combination |

## 6. Questions for Yichen

1. **Target.** Is the intended flux `y_donor(A+B)·(A+B)`, or do you derive the pair rule from something else? If y should be the new-time value, the assumptions in section 4 change.
2. **Energy.** Do you claim that the solved energy flux is right for the changed species flux, or only that the temperature error is smaller? Does your derivation give a sign or bound for `(H̄ − H_A) B`? A bound would change section 3.2.
3. **Stability.** Why does the key stabilise the contact at rest? Do you get a limit in dt and composition contrast? It should reproduce growth of 1.44 (0.80/0.05) and 5.1 (0.90/0.05) at 110 s, and none at 40 s.
4. **Which transfer dominates.** Is taking the composition of the larger transfer a derived result or a choice? Do you intend the change from face value to cell average when |B| becomes larger?
5. **Clamped transfers.** Should the rule use the requested or the clamped B? If requested, the 56-face case in section 4 goes away.
6. **Second solve.** Should the rule apply to `A + B + B₂` when the filter is on? If not, why may the second pair stay?
7. **Stages.** Is the derivation per RK stage or per step? A and B can oppose in one stage and not in the step's total.
8. **Moving contacts.** Does your derivation predict the larger error at −40 m/s? If so, what is the range of validity in Mach number or advective Courant number?

## 7. What would help the other seats

- **Xinyue:**
    - A fully coupled column with species as unknowns, for 0.80/0.05 at 40 s and 110 s. It would show whether the remaining growth belongs to the split or to the frozen heat-capacity ratio.
    - A moving contact, with the heat residual q recorded as well as the temperature.
    - A run of many steps with the filter on and the key on and off, to see whether the pairs left by the second solve matter.
- **Sihe:**
    - Methods where an implicit vertical step carries species by the **net** (explicit plus implicit) mass flux, and how they treat energy at a composition contact.
    - Whether the energy correction is made inside the solve. My two attempts after the solve failed.

## 8. Not checked

- CUDA, graph capture, FP32 explicit fluxes, and Riemann solvers other than HLLC.
- Clouds, reactions, and species with energy offsets.
- Gravity, except in the one-stage filter test. Open x1 boundaries.
- The cause of the remaining instability (hypothesis only).

## Appendix A. Checks

CPU build of the head above (Release, CUDA off), torch 2.10.0, FP64. #454's own `tests/test_vic_counterflow.py` passed on this build, with a peak error of 0.0030 K with the key on.

| command | what it checks |
|---|---|
| `python algebra.py` | closed form, donor, exchange term and heat residual in all four sign cases (sympy) |
| `python limiter.py` | positivity and balance of a standalone copy of the limiter |
| `python ident.py` | one stage of the code against the closed form; conservation; wall faces |
| `python resid.py 0.65 0.05 110 4` | heat residual with key off and on, from the same transfers |
| `python growth.py` | growth per step of the contact at rest |
| `python diagcheck.py`, `python diag.py` | the two after-solve heat corrections (diagnostic build; `SNAP_DIAG_PAIR=0`, `1` or `2`) |
| `python refine.py`, `python refine2.py smooth both` (also `contact`; `dt`, `err`) | refinement |
| `python clampkey.py` | clamp and key together, 40 scattered-vapour columns |
| `python filt.py 1.2 10` (also `1.5 10`, `1.5 60`) | pairs left by the second solve |

With its switch off, the diagnostic build gave the same state hash as the normal build over 3 steps, with the key on and off. The scripts and both builds are kept for the revision.

<details><summary>Shared helper and the one-stage code check</summary>

`col.py` (`TESTS` is the repository's `tests` directory)

```python
"""Helpers: closed 1-D columns through snapy's own RK stages; face transfers from the cell increments."""
import sys, copy, math, torch, yaml, os
sys.path.insert(0, os.environ['TESTS'])
from test_vic_counterflow import CASE, make_mesh, KEY
torch.set_num_threads(1)
RU=8.314462618; MW=torch.tensor([.002016,.004002602,.018015],dtype=torch.float64); CVR=torch.tensor([2.5,1.5,3.],dtype=torch.float64)
def build(nx1,key,nx2=1,edit=None):
    c=yaml.safe_load(CASE); c['geometry']['cells'].update(nx1=nx1,nx2=nx2); c['integration'][KEY]=bool(key)
    if edit: edit(c)
    m=make_mesh(c); b=m.blocks[0]; b.to(torch.device('cpu')); return m,b,tuple(b.part((0,0,0),False))
def state(m,b,sl,yv,T=348.,p=1e5,vel=None):
    w=torch.zeros_like(dict(b.named_buffers())['hydro.D'])[sl].contiguous()
    w[6]=yv; md=.85*.002016+.15*.004002602; w[5]=(1-w[6])*(.15*.004002602/md); w[4]=p; w[0]=1.
    e=b.module('hydro.eos'); w[0]=e.compute('W->T',(w,))/T
    if vel is not None: w[1]=vel
    return m.initialize([{'hydro_w':torch.nn.functional.pad(w,(3,3)+((3,3) if w.shape[2]>1 else (0,0))+(0,0),mode='replicate')}])[0]
def temp(b,sl,u):
    e=b.module('hydro.eos'); return e.compute('W->T',(e.compute('U->W',(u,)),))[sl[1:]]
def faces(b,sl,dz):
    """rows dry,He,H2O,E: explicit and implicit transfers through inner faces [per area, per stage]"""
    B=dict(b.named_buffers()); R=[0,5,6,4]
    f=lambda t:-(t[sl][R][:,0,0]*dz).cumsum(-1)[:,:-1]
    return f(B['hydro.icorr.du0']),f(B['hydro.icorr.corr'])
```

`ident.py`

```python
"""One RK stage from one state, key off and on: compare the code with the closed form."""
from col import *
N=48; g=torch.Generator().manual_seed(3); z=torch.arange(N,dtype=torch.float64)
y=.35+.25*torch.rand(N,dtype=torch.float64,generator=g); v=(3*torch.randn(1,1,N,dtype=torch.float64,generator=g)); r={}
for key in (0,1):
    m,b,sl=build(N,key); s=state(m,b,sl,y,vel=v); u0=s[0]['hydro_u'].clone(); m.set_cycle(1); m.forward(s,20.,0)
    F=b.buffer('hydro.F1')[[0,5,6]][:,0,0,sl[3].start:sl[3].stop+1].clone(); r[key]=(*faces(b,sl,500.),s[0]['hydro_u'][sl][:,0,0].clone(),F)
(E0,I0,U0,F0),(E1,I1,U1,F1)=r[0],r[1]; print('RES same explicit part:',torch.equal(E0,E1))
a,b_=E0[:3],I0[:3]; A,B=a.sum(0),b_.sum(0); op=A*B<0; dom=torch.where(A.abs()>=B.abs(),a/A,b_/B)
want=torch.where(op,dom*(A+B),a+b_); got=E1[:3]+I1[:3]
print(f'RES opposing faces {int(op.sum())} of {N-1} (|A| larger on {int((op&(A.abs()>B.abs())).sum())}); max |code - y_dom(A+B)| {float((got-want).abs().max()):.1e}, max |off - on| {float((got-a-b_).abs().max()):.1e}')
pair=-torch.minimum(A.abs(),B.abs())*(torch.where(A>0,b_/B,a/A)-torch.where(A>0,a/A,b_/B)); print(f'RES removed pair vs -min(|A|,|B|)(y_up-y_low): {float(((a+b_-got)-torch.where(op,pair,0.))[:, :].abs().max()):.1e}')
print('RES momentum rows and energy row bitwise equal on/off:',torch.equal(U0[1:5],U1[1:5]),f'; total density max diff {float((U0[[0,5,6]].sum(0)-U1[[0,5,6]].sum(0)).abs().max()):.1e}; species column sums diff {float((U0[[0,5,6]].sum(-1)-U1[[0,5,6]].sum(-1)).abs().max()):.1e}')
print('RES wall faces equal on/off:',torch.equal(F0[:,[0,-1]],F1[:,[0,-1]]),' register total-mass flux max diff',f'{float((F0.sum(0)-F1.sum(0)).abs().max()):.1e}')
print('RES smoothness: number of faces with |A+B| < 1e-2 max|A|:',int(((A+B).abs()<1e-2*A.abs().max()).sum()))
```

</details>
