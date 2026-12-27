# Q7: source lines, answers and test files

Code: jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`. Companion to `Q7-wall-term.md` (SHA-256 `20ba636eb8f7f81e4a0d8f85ab56b994c414f73b97e200766dcc92caa5038e00`) and `TOLERANCE.md` (`fb60b8f7ba45c42d08e4c40bd1d254d94dd4dafa87780f8607bfa9ac1aafecb6`), which are unchanged. "Read" is what the lines say; "inferred" is my algebra on them.

## 1. Does the source support each term?

| Term | Result | Lines |
|---|---|---|
| X = (u_out - w0 u0 - w1 u_in)/w2 | supported, if nothing else changes the state after the update (floors) | A, B |
| dp | supported | C, D, E, I |
| W_b = +h (dp_b - Z_b dv_b), W_t = -h (dp_t + Z_t dv_t) | supported | F, D |
| h = w2 dt | supported | G |
| 1/6, 1/6, 2/3 | recursion supported; the weight values are in pyharp, not in snapy | A, B, H |

No line contradicts the formula. Two citations in `Q7-wall-term.md` are incomplete: `meshblock_advance.cpp:560` only calls the integrator, so the update and its weights are in pyharp (B); `flux_register.cpp:858-864` is the recursion for the flux sums, the same as for the state, but holds no numbers.

Inferred, walls: row 1 of cell 0 reads dm + (h/dz) Z dv - (h/dz) dp = ..., with dv = (dm - v drho)/rho. Times dz and moved to the right side it is h (dp - Z dv), the impulse of the lower wall. The upper wall has the other sign on dp: -h (dp + Z dv).

Inferred, dp: the solved row 2 is dp = k (dE - v.dm + K drho) + sum_s T (R_s - k c_s) dr_s, all three velocity components in v.dm. The potential-work terms of lines 131 and 179-181 look like extra terms, but the solve puts the same work into the final dE (lines 355-357), so they are inside dE already. This equality needs the final dE, dm and dr to be the solved ones, which a transfer-limit cut breaks.

Inferred, weights: S3 = 2/3 (1/4 Q1 + 1/4 Q2) + 2/3 Q3 = Q1/6 + Q2/6 + 2 Q3/3.

## 2. Quoted lines

**A. State update** `src/mesh/meshblock_advance.cpp`

```
 560        pintg->forward(stage, initial, state, tendency, state);
...
 563    combine(_state.u0(), hydro_u, fut_hydro_du);
```

**B. Weights and update, pyharp 2.9.0 (installed package)** `harp/integrator/integrator.cpp`

```
  43        {"rk3",
  44         {{0.0, 1.0, 1.0},
  45          {3. / 4., 1. / 4., 1. / 4.},
  46          {1. - 2. / 3., 2. / 3., 2. / 3.}}},
...
 102    at::add_out(*out, w.wght0() * u0, w.wght1() * u1);
 103    return out->add_(w.wght2() * u2);
```

**C. Cell values** `src/implicit/vic_net_flux_impl.h`

```
  91      for (int s = 0; s < ng; ++s) {
  92        double rs = q.rho[s * n + i];
  93        r += rs, rcv += rs * q.cv[s], rR += rs * q.R[s];
  94        cp += rs * (q.cv[s] + q.R[s]);
  95        l += q.Lr[s * n + i];
  96      }
  97      double const *v = q.vel, p = q.pres[i];
  98      rho[i] = r, k[i] = rR / rcv, T[i] = p / rR, Lsum[i] = l;
  99      Z[i] = std::sqrt((1. + k[i]) * p * r);  // rho c
 100      ke[i] =
 101          .5 * (v[i] * v[i] + v[n + i] * v[n + i] + v[2 * n + i] * v[2 * n + i]);
 102      H[i] = cp / r * T[i] + ke[i];
 103      for (int s = 0; s < ng; ++s)
 104        co[s * n + i] = T[i] * (q.R[s] - k[i] * q.cv[s]);
 105      if (!(Z[i] > 0.) || !std::isfinite(Z[i])) return false;
 106    }
```

**D. Pressure row and gravity** `src/implicit/vic_net_flux_impl.h`

```
 129    // the pressure right-hand side without the explicit transfers
 130    for (int i = 0; i < n; ++i) {
 131      double e = q.Le[i] + rise(q.Ae, i) - lift(A, i) - work(i, Lsum);
 132      for (int t = 0; t < 2; ++t)
 133        e -= q.vel[(1 + t) * n + i] *
 134             (q.Lm[(1 + t) * n + i] + rise(q.At + t * nm, i));
 135      base[i] = k[i] * e;
 136      for (int s = 0; s < ng; ++s)
 137        base[i] += co[s * n + i] * (q.Lr[s * n + i] + rise(q.Ar + s * nm, i));
 138    }
...
 174      for (int i = 0; i < n; ++i) {
 175        double v = q.vel[i];
 176        wk.a[i].setIdentity(), wk.b[i].setZero(), wk.c[i].setZero();
 177        wk.a[i](1, 0) -= h * g;
 178        wk.a[i](2, 1) += k[i] * v;
 179        wk.a[i](2, 0) -= k[i] * (ke[i] + q.kmid[i]);
 180        if (i > 0) wk.b[i](2, 0) -= k[i] * q.klo[i];
 181        if (i < n - 1) wk.c[i](2, 0) -= k[i] * q.khi[i];
 182        wk.rhs[i] = Lsum[i] + rise(A, i) - rise(A1, i);
 183        wk.rhs[IVX * n + i] = q.Lm[i];
 184        wk.rhs[IPR * n + i] = base[i];
 185      }
```

**E. Final increments** `src/implicit/vic_net_flux_impl.h`

```
 343    double* drho = Lsum;  // the change of the density beyond the explicit one
 344    for (int i = 0; i < n; ++i) {
 345      drho[i] = 0.;
 346      for (int s = 0; s < ng; ++s) {
 347        double d = -change(out.Fr + s * nm, q.Ar + s * nm, i);
 348        out.dr[s * n + i] = q.Lr[s * n + i] + d;
 349        drho[i] += d;
 350      }
 351      for (int t = 0; t < 2; ++t)
 352        out.dm[(1 + t) * n + i] =
 353            q.Lm[(1 + t) * n + i] - change(out.Ft + t * nm, q.At + t * nm, i);
 354    }
 355    for (int i = 0; i < n; ++i)
 356      out.de[i] = q.Le[i] - change(out.Ge, q.Ae, i) + lift(F, i) - lift(A, i) +
 357                  work(i, drho);
 358    return true;
```

**F. Wall rows** `src/implicit/vic_net_flux_impl.h`

```
 225      // both ends, reflecting or filled by the driver: the implicit change sees
 226      // a wall, no transfer and dp* = dp -+ Z dv
 227      auto wall = [&](int i, double s) {
 228        wk.a[i](1, 0) -= h * Z[i] / dz * q.vel[i] / rho[i];
 229        wk.a[i](1, 1) += h * Z[i] / dz / rho[i];
 230        wk.a[i](1, 2) += s * h / dz;
 231      };
 232      wall(0, -1.);
 233      wall(n - 1, 1.);
```

**G. Implicit step** `src/hydro/hydro.cpp`

```
 553  StepDt HydroImpl::_implicit_dt(StepDt dt) const {
 554    if (pmb->pintg->stages.size() < 3) return dt;
 555    if (rk_stage >= 0 && rk_stage < pmb->pintg->stages.size())
 556      return dt.scaled(pmb->pintg->stages[rk_stage].wght2());
```

**G. Its use** `src/implicit/vic_net_flux.cpp`

```
 351    q0.dt = post_dt.value(), q0.h = dt.value();
```

**H. Flux sums** `src/hydro/flux_register.cpp`

```
 858  void FluxRegister::end_stage(StepDt dt) {
 859    auto w2dt = dt.scaled(_w2);  // V3 D: on the device in a captured stage
 860    for (int d = 0; d < 3; ++d) {
 861      if (!_step[d].defined()) continue;
 862      // in FP64 (FP32 on MPS), whatever the flux dtype: S <- w1 S + w2 dt T
 863      if (!_split_posted[d]) {
 864        axpy_(_step[d].mul_(_w1), _total[d].to(_step[d].scalar_type()), w2dt);
```

**I. Face terms of the pressure row** `src/implicit/vic_net_flux_impl.h`

```
 211            // the pressure response to one unit through the face
 212            double pf = k[i] * (.5 * g - s * Hf[f]);
 213            for (int t = 0; t < 2; ++t)
 214              pf += k[i] * q.vel[(1 + t) * n + i] * s * vt[t * nm + f];
 215            for (int m = 0; m < ng; ++m) pf -= co[m * n + i] * s * yf[m * nm + f];
 216            for (int col = 0; col < 3; ++col) {
 217              M(0, col) += s * B[col];
 218              M(1, col) += s * P[col];
 219              M(2, col) -= pf * B[col];
 220            }
 221            if (side == 0) wk.rhs[IPR * n + i] += pf * A1[f];
```

## 3. Answers

**a) `net_flux_stats` is one row of four numbers per block.** It is summed over all columns and all stages of the step so far, and set to zero at stage 0 of every attempt. It cannot show the cell, gas or column. The rise from one stage to the next is that stage's count.

| Entry | Meaning |
|---|---|
| 0 | most repeats of any column's solve (a maximum, not a sum) |
| 1 | solves whose donor sides did not settle |
| 2 | (cell, gas) outflows cut to what the cell held |
| 3 | (cell, gas) pairs already short before the vertical transfer |

**Counting** `src/implicit/vic_net_flux.cpp`

```
 341    std::atomic<int> most{0}, cycles{0}, limited{0}, shorts{0};
...
 385        int seen = most.load();
 386        while (seen < r.iterations &&
 387               !most.compare_exchange_weak(seen, r.iterations));
 388        cycles += r.cycle, limited += r.limited, shorts += r.short_cells;
...
 409    _nf_stats[0] = std::max(_nf_stats[0].item<double>(), double(most.load()));
 410    _nf_stats[1] += cycles.load();
 411    _nf_stats[2] += limited.load();
 412    _nf_stats[3] += shorts.load();
```

**Per cell and gas** `src/implicit/vic_net_flux_impl.h`

```
 311      for (int i = 0; i < n; ++i) {
 312        double held =
 313            q.rho[s * n + i] + (q.Lr[s * n + i] + rise(q.Ar + s * nm, i));
 314        if (held < 0.) ++out.short_cells;
 315        held = std::max(held, 0.);
 316        double go = ((i < n - 1 ? std::max(Fs[i + 1], 0.) : 0.) +
 317                     (i > 0 ? std::max(-Fs[i], 0.) : 0.)) /
 318                    dz;
 319        own[i] = go > held ? held / go : 1.;
 320        if (go > held) ++out.limited;
 321      }
```

**Reset** `src/implicit/implicit_hydro.cpp`

```
 172      _nf_stats =
 173          register_buffer("net_flux_stats", torch::zeros({4}, torch::kFloat64));
...
 311  void ImplicitHydroImpl::reset_status() {
 312    if (_status.defined()) _status.zero_();
 313    if (_stage_failed.defined()) _stage_failed.zero_();
 314    if (_nf_stats.defined()) _nf_stats.zero_();
 315  }
```

**Reset, at stage 0 only** `src/mesh/meshblock_advance.cpp`

```
 163    // -------- (1) save initial state --------
 164    if (stage == 0) {
...
 206      if (phydro->picorr) {
 207        phydro->picorr->reset_dry_clamp_step();
 208        phydro->picorr->reset_status();
 209      }
```

**b) Yes: a cut of a neighbour's outflow can break the formula.** Read: a cut at face f changes the transfers and the momentum of both cells at that face (lines 322-334), and the increments are formed from the changed transfers (344-357), while the wall used the uncut solution. Inferred: the potential work of cell i uses the density change of cells i-1, i, i+1, and at the wall also the third cell (108-115). So cuts in the four cells nearest a wall can reach the end cell in the same stage. A cut elsewhere does not reach it in that stage, and later stages start from the saved state.

**Cut** `src/implicit/vic_net_flux_impl.h`

```
 322      for (int f = 1; f < n; ++f) {
 323        int d = Fs[f] <= 0. ? f : f - 1;
 324        if (own[d] == 1.) continue;
 325        // the withheld mass keeps its donor's enthalpy and velocity
 326        double w = (1. - own[d]) * Fs[f];
 327        Fs[f] -= w;
 328        F[f] -= w;
 329        out.Ge[f] -= w * ((q.cv[s] + q.R[s]) * T[d] + ke[d]);
 330        for (int t = 0; t < 2; ++t)
 331          out.Ft[t * nm + f] -= w * q.vel[(1 + t) * n + d];
 332        out.dm[f - 1] += w * q.vel[d] / dz;
 333        out.dm[f] -= w * q.vel[d] / dz;
 334      }
```

**Potential work** `src/implicit/vic_net_flux_impl.h`

```
 107    // the corrected potential energy's work of a density change
 108    auto work = [&](int i, double const* d) {
 109      double s = q.kmid[i] * d[i];
 110      if (i > 0) s += q.klo[i] * d[i - 1];
 111      if (i < n - 1) s += q.khi[i] * d[i + 1];
 112      if (i == 0) s += q.kt0 * d[2];
 113      if (i == n - 1) s += q.kt1 * d[n - 3];
 114      return s;
 115    };
```

Unscored check on the test column (section 4, `neigh.py`): one cell is emptied of vapour with 60 m/s around it, one 20 s step, limit 1e-14 P. "cut so far" is entry 2 after each stage. Cells count from 0 at the lower wall. That the emptied cell is the one cut is inferred, because the counter cannot say. The formula misses the lower wall when cell 1, 2 or 3 is emptied and cut, and stays at round-off when cell 8 is.

```
emptied cell 1 wind -60.0 donor cut so far [0.0, 0.0, 0.0] redo 0 floors 0 lower gap ['8.2e-16', '5.1e-17', '1.1e-16'] upper ['1.2e-17', '5.6e-17', '1.7e-17']
emptied cell 1 wind -60.0 recon cut so far [1.0, 2.0, 2.0] redo 0 floors 0 lower gap ['5.3e-08', '4.5e-05', '3.8e-16'] upper ['6.1e-18', '1.7e-18', '7.6e-17']
emptied cell 2 wind -60.0 donor cut so far [0.0, 0.0, 0.0] redo 0 floors 0 lower gap ['8.3e-16', '5.2e-17', '9.7e-17'] upper ['3.0e-18', '5.7e-17', '1.8e-17']
emptied cell 2 wind -60.0 recon cut so far [1.0, 1.0, 1.0] redo 0 floors 0 lower gap ['6.5e-08', '5.3e-17', '8.8e-17'] upper ['1.9e-17', '2.3e-18', '5.4e-17']
emptied cell 3 wind -60.0 donor cut so far [1.0, 1.0, 1.0] redo 0 floors 0 lower gap ['1.5e-08', '3.9e-17', '1.5e-18'] upper ['5.9e-18', '4.0e-17', '4.8e-17']
emptied cell 3 wind -60.0 recon cut so far [1.0, 2.0, 2.0] redo 0 floors 1 lower gap ['1.5e-08', '3.0e-09', '2.2e-17'] upper ['3.0e-17', '4.5e-17', '2.9e-17']
emptied cell 1 wind 60.0 donor cut so far [0.0, 0.0, 0.0] redo 0 floors 0 lower gap ['4.7e-17', '7.9e-17', '2.8e-16'] upper ['2.9e-17', '2.1e-17', '4.6e-18']
emptied cell 1 wind 60.0 recon cut so far [1.0, 2.0, 2.0] redo 0 floors 0 lower gap ['1.5e-04', '3.8e-08', '1.9e-16'] upper ['9.9e-18', '2.8e-17', '2.6e-17']
emptied cell 8 wind -60.0 donor cut so far [0.0, 0.0, 0.0] redo 0 floors 0 lower gap ['4.3e-18', '3.1e-17', '5.4e-18'] upper ['2.8e-17', '3.2e-18', '4.3e-17']
emptied cell 8 wind -60.0 recon cut so far [1.0, 2.0, 2.0] redo 0 floors 0 lower gap ['5.8e-18', '1.7e-17', '7.7e-17'] upper ['2.8e-17', '2.0e-17', '8.6e-17']
```

**c) Reference energy: yes, the stored energy contains sum_s(e0_s r_s).** The solve subtracts it before and adds it back after, so its own dE excludes it. The formula defines E as the energy without it. With the saved `hydro_u` as it is, two corrections are needed: dE -> dE - sum_s(e0_s dr_s), which is the extra term -k sum_s(e0_s dr_s) in dp, and E -> E - sum_s(e0_s r_s) in T. The constants are zero in the test column: read from the built block, `hydro.eos.u0` = [0, 0, 0]. The C2, C3, C4 and C7 decks at ea348c8f361ed8f6e0d2f4d9991bcb0a58be7294 set no `u0_R` in their species, and kintera 2.7.8 then uses 0.

**Offset** `src/eos/ideal_moist.cpp`

```
  53    u0 = register_buffer(
  54        "u0", torch::tensor(options->thermo()->uref_R(), torch::kFloat64));
  55  
  56    u0 *= kintera::constants::Rgas * pthermo->inv_mu;
...
  69  torch::Tensor IdealMoistImpl::internal_energy_offset(
  70      torch::Tensor hydro_like) const {
  71    int ny = nspecies();
  72  
  73    auto offset = hydro_like[IDN] * u0[0];
  74    if (ny == 0) return offset;
  75    if (fp32_rows_(hydro_like))  // the stored dtype throughout
  76      return offset + species_dot(hydro_like.narrow(0, ICY, ny),
  77                                  as_(u0, u0_cast_, hydro_like).narrow(0, 1, ny));
  78  
  79    // (in the promoted type of hydro_like and u0, as the broadcast product was)
  80    auto dtype = torch::promote_types(hydro_like.scalar_type(), u0.scalar_type());
  81    auto ys = hydro_like.narrow(0, ICY, ny).to(dtype);
  82    offset += species_dot(ys, u0.narrow(0, 1, ny).to(ys.device(), dtype));
  83    return offset;
  84  }
```

**Taken out and put back** `src/hydro/hydro.cpp`

```
 650    du[IPR].sub_(peos->internal_energy_offset(du));
...
 698    du[IPR].add_(peos->internal_energy_offset(du));
 699    correction[IPR].add_(peos->internal_energy_offset(correction));
```

**Condensate:** design A refuses any deck with a condensed species, so the formula is never used with one, and the test column had none (H2, He and water vapour). Inferred only: elsewhere in the equation of state a condensate has mass and heat capacity but gas constant 0, so rho would include it, k = sum R_s r_s / sum c_s r_s would fall, and Z would follow from both. No derivation or test covers that case.

**Refusal** `src/implicit/vic_net_flux.cpp`

```
 146    auto const &thermo = hydro.eos()->thermo();
 147    require(!thermo || thermo->cloud_ids().empty(),
 148            "gas species only: condensates (species with a condensed phase) are "
 149            "not supported yet, got ",
 150            thermo ? thermo->cloud_ids().size() : 0);
```

**Gas constant of condensates** `src/eos/ideal_moist.cpp`

```
 104      split_gas_ = kintera::constants::Rgas * inv_mu;
 105      split_gas_.narrow(0, ngas, ncloud).zero_();
```

## 4. Test files

Copied word for word. The build helper script is left out because it holds only local paths. The patch's four base files have the same git blob ids as at the commit above. A repeat of `test.py` gave the same six result lines.

### deck.yaml

SHA-256 `da8262d90317a5a5868c36998af90d0d8e19a5c2db26c4b26cf5115e8a6692d4`

```yaml
reference-state: {Tref: 0., Pref: 100000.}
species:
- {name: H2, composition: {H: 2}, cv_R: 2.5, phase: gas}
- {name: He, composition: {He: 1}, cv_R: 1.5, phase: gas}
- {name: H2O, composition: {H: 2, O: 1}, cv_R: 3., phase: gas}
geometry:
  type: cartesian
  bounds: {x1min: 0., x1max: 8000., x2min: 0., x2max: 6400000., x3min: 0., x3max: 1.}
  cells: {nx1: 32, nx2: 1, nx3: 1, nghost: 3}
distribute: {layout: slab, backend: gloo, nb2: 1, nb3: 1, blocks_per_process: 1}
dynamics:
  precision: float64
  face-event-counts: true
  equation-of-state: {type: ideal-moist, density-floor: 1.e-10, pressure-floor: 1.e-10, limiter: true}
  reconstruct:
    vertical: {type: weno5, scale: true, shock: true, consistent-temperature: true, consistent-temperature-umin: 0.}
    horizontal: {type: weno5, scale: true, shock: true}
  riemann-solver: {type: hllc}
boundary-condition:
  external: {x1-inner: reflecting, x1-outer: reflecting, x2-inner: periodic, x2-outer: periodic, x3-inner: periodic, x3-outer: periodic}
integration: {type: rk3, cfl: 0.3, implicit-scheme: 1, vic-net-flux: donor, nlim: -1, tlim: 1.e9, ncycle_out: 0, execution: eager}
forcing: {const-gravity: {grav1: -5.}}
outputs: []
```

### wall.py

SHA-256 `d9c2100a4efc6376913f885c4a1da551e623b7ccf1197d48d5845bb634afec84`

```python
"""Implicit wall term of design A's column solve, from saved states only. No solver call.
Checked against the solve's own value by test.py. Column sums per unit horizontal area."""
import numpy as np

RK3 = ((0.0, 1.0, 1.0), (0.75, 0.25, 0.25), (1 / 3, 2 / 3, 2 / 3))  # w0, w1, w2
RU = 8.31446261815324
MU = np.array([0.002016, 0.004002602, 0.018015])  # H2, He, H2O, kg/mol
CV_R = np.array([2.5, 1.5, 3.0])
GAS = [0, 5, 6]


def wall_term(u_in, X, h, sign_dv=1.0):
    """Impulses [Pa s] of the lower and the upper wall on the column, for one stage.
    u_in, X: [7, n], the stage's input state and its increment for the full step dt; h = w2 dt."""
    R, cv = RU / MU, CV_R * RU / MU
    out = []
    for i, side in ((0, 1.0), (-1, -1.0)):
        r, d = u_in[GAS, i], X[GAS, i]
        rho, drho = r.sum(), d.sum()
        v = u_in[1:4, i] / rho
        ke = 0.5 * (v @ v)
        T = (u_in[4, i] - rho * ke) / (cv @ r)  # energies without internal-energy offsets
        p = (R @ r) * T
        k = (R @ r) / (cv @ r)
        Z = np.sqrt((1 + k) * p * rho)
        dv = (X[1, i] - v[0] * drho) / rho
        dp = k * (X[4, i] - v @ X[1:4, i] + ke * drho) + T * ((R - k * cv) @ d)
        out.append(side * h * (dp - side * sign_dv * Z * dv))
    return np.array(out)


def step_terms(start, stage_u, stage_f1, dt, dz, g, sign_dv=1.0, h_full=False, no_w2=False):
    """start [7, n]; stage_u [3, 7, n]; stage_f1 [3, 7, n + 1]. Per stage: explicit wall impulse,
    gravity impulse, implicit wall impulses (lower, upper), for the increments of the full dt."""
    u_in, rows = start, []
    for s, (w0, w1, w2) in enumerate(RK3):
        X = stage_u[s] - w0 * start - w1 * u_in
        X = X if no_w2 else X / w2
        h = dt if h_full else w2 * dt
        rho_in, drho = u_in[GAS].sum(), X[GAS].sum()
        wall = dt * (stage_f1[s, 1, 0] - stage_f1[s, 1, -1])
        grav = g * dz * (dt * rho_in + h * drho)
        rows.append((wall, grav, *wall_term(u_in, X, h, sign_dv)))
        u_in = stage_u[s]
    return np.array(rows)


def combine(q, weights=True):
    """S <- w1 S + w2 q over the stages: 1/6, 1/6, 2/3."""
    S = 0.0 * q[0]
    for (w0, w1, w2), x in zip(RK3, q):
        S = w1 * S + w2 * x if weights else S + x
    return S
```

### test.py

SHA-256 `8a8dbdf4728923312b2fb34be36f32a73a3f43e0d73d3b3b6ecace9c8d516d25`

```python
import sys
import numpy as np, torch, yaml, tempfile, snapy
from wall import *
torch.set_num_threads(1)
G, N, DZ, GR, DT, STEPS = 3, 32, 250.0, -5.0, 20.0, 5
DECK = yaml.safe_load(open("deck.yaml"))

def build(rule, closure):
    c = yaml.safe_load(yaml.safe_dump(DECK)); c["integration"]["vic-net-flux"] = rule
    if not closure: del c["dynamics"]["reconstruct"]["vertical"]["consistent-temperature"]
    with tempfile.NamedTemporaryFile("w", suffix=".yaml") as f:
        yaml.safe_dump(c, f); f.flush(); o = snapy.MeshOptions.from_yaml(f.name)
    if not closure: o.block().hydro().icorr().test_only_closure_off(True)
    return snapy.Mesh(o)

def column(lower=0.5, upper=0.1, wind=-3.0, at=12):
    w = np.zeros((7, N)); w[6] = upper; w[6, :at] = lower; w[5] = (1 - w[6]) * 0.2595
    y = np.array([1 - w[5] - w[6], w[5], w[6]]); R = (RU / MU) @ y
    w[4] = 1e5 * np.exp(np.cumsum(GR * DZ / (R * 330.0))); w[0] = w[4] / (R * 330.0)
    w[1] = wind + 0.5 * np.random.default_rng(7).standard_normal(N); w[2], w[3] = 10.0, -5.0
    return w

def run(rule, closure, w, dt=DT, steps=STEPS):
    m = build(rule, closure); b = dict(m.blocks[0].named_buffers())
    full = torch.nn.functional.pad(torch.from_numpy(w)[:, None], (G, G), mode="replicate")[:, None]
    st = m.initialize([{"hydro_w": full}])[0]; get = lambda: st[0]["hydro_u"][:, 0, 0, G:-G].numpy().copy()
    for k in range(steps):
        start, us, fs, ws, cut = get(), [], [], [], []
        m.set_cycle(k + 1)
        for s in range(3):
            m.forward(st, dt, s); us.append(get()); fs.append(b["hydro.F1"][:, 0, 0, G:G + N + 1].numpy().copy())
            ws.append(b["hydro.icorr.net_flux_wall"].numpy().copy()); cut.append(float(b["hydro.icorr.net_flux_stats"][2]))
        redo = int(m.check_redo(st))
        yield start, np.array(us), np.array(fs), np.array(ws), cut, redo, b["floor_counts"].sum().item()
        if redo: return

if __name__ == "__main__":
    bad = 0
    for rule in ("donor", "flux-recon", "recon"):
        for closure in (True, False):
            top = {k: 0.0 for k in "T1 F1 F2 F3 T3 F4 F5 size expl".split()}; cuts = floors = redos = 0
            for start, us, fs, ws, cut, redo, fl in run(rule, closure, column()):
                P = (abs(fs[:, 1, 0]) + abs(fs[:, 1, -1])) * DT; cuts += cut[-1]; floors += fl; redos += redo
                a = (start, us, fs, DT, DZ, GR); t = step_terms(*a)
                gap = lambda q: (abs(q[:, 2:4] - ws[:, :2]) / P[:, None]).max()
                up = lambda k, v: top.__setitem__(k, max(top[k], v))
                up("T1", gap(t)); up("size", (abs(ws[:, :2]) / P[:, None]).max())
                up("F1", gap(step_terms(*a, sign_dv=-1.0))); up("F2", gap(step_terms(*a, h_full=True))); up("F3", gap(step_terms(*a, no_w2=True)))
                up("expl", (abs(t[:, 0] + t[:, 1] - ws[:, 2] - ws[:, 3]) / P).max())
                M = DZ * (us[-1][1].sum() - start[1].sum())
                scale = DZ * abs(start[1]).sum() + P.max() + abs(combine(t[:, 1]))
                res = lambda q: abs(M - q) / scale
                up("T3", res(combine(t.sum(1)))); up("F4", res(combine(t.sum(1), False))); up("F5", res(combine(t[:, :2].sum(1))))
            ok = top["T1"] <= 1e-14 and top["T3"] <= 1e-13 and top["size"] >= 1e-11 and min(top["F1"], top["F2"], top["F3"]) > 1e-14 and min(top["F4"], top["F5"]) > 1e-13
            ok &= cuts == 0 and redos == 0; bad += not ok
            print("PASS" if ok else "FAIL", f"{rule:10s} closure {'on ' if closure else 'off'}", " ".join(f"{k} {v:.1e}" for k, v in top.items()), f"cut {cuts:.0f} floors {floors} rejected {redos}", flush=True)
    sys.exit(bad)
```

### cut.py

SHA-256 `91a05dc642ae0759a46d1f3a2ec50f4e404838548ad81fcf02b8af4958bfd66c`

```python
"""Case L: the transfer limit cuts the outflow of an end cell."""
from test import *
w = column(wind=0.0); w[6, 0] = 0.0; w[6, 0] = 1e-6; w[1] = 0.0; w[1, 0:3] = 60.0
y = np.array([1 - w[5] - w[6], w[5], w[6]]); w[0] = w[4] / (((RU / MU) @ y) * 330.0)
for rule in ("donor", "recon"):
    for start, us, fs, ws, cut, redo, fl in run(rule, True, w, dt=20.0, steps=2):
        P = (abs(fs[:, 1, 0]) + abs(fs[:, 1, -1])) * 20.0
        t = step_terms(start, us, fs, 20.0, DZ, GR)
        print(rule, "limited per stage (cumulative)", cut, "rejected", redo, "floors", fl, "gap lower", abs(t[:, 2] - ws[:, 0]) / P, "upper", abs(t[:, 3] - ws[:, 1]) / P)
```

### instrument.patch

SHA-256 `32f7be9c6beb3d4c79105adde938fbe50454195b75affaed4357798985fefe8a`

```diff
diff --git a/src/implicit/implicit_hydro.cpp b/src/implicit/implicit_hydro.cpp
index 4f73234..c07aa72 100644
--- a/src/implicit/implicit_hydro.cpp
+++ b/src/implicit/implicit_hydro.cpp
@@ -169,6 +169,8 @@ void ImplicitHydroImpl::reset() {
       register_buffer("dry_clamp_step", torch::zeros({1}, torch::kFloat64));
   _nf_total = _nf_wlr = _nf_du0 = _nf_net = _nf_stats = torch::Tensor();
   if (options->net_flux_on()) {
+    _nf_wall =
+        register_buffer("net_flux_wall", torch::zeros({4}, torch::kFloat64));
     _nf_stats =
         register_buffer("net_flux_stats", torch::zeros({4}, torch::kFloat64));
     if (options->net_flux() != "donor")
diff --git a/src/implicit/implicit_hydro.hpp b/src/implicit/implicit_hydro.hpp
index f119db3..256b9f3 100644
--- a/src/implicit/implicit_hydro.hpp
+++ b/src/implicit/implicit_hydro.hpp
@@ -218,6 +218,7 @@ class ImplicitHydroImpl : public torch::nn::Cloneable<ImplicitHydroImpl> {
   //! solves whose donor sides did not settle, the (cell, gas) outflows cut to
   //! what the cell held, and the ones short before the vertical transfer
   torch::Tensor _nf_stats;
+  torch::Tensor _nf_wall;
   //! the block printed the TEST ONLY line (options->test_only_closure_off)
   bool _test_only = false;
 
diff --git a/src/implicit/vic_net_flux.cpp b/src/implicit/vic_net_flux.cpp
index 3530113..aeb4428 100644
--- a/src/implicit/vic_net_flux.cpp
+++ b/src/implicit/vic_net_flux.cpp
@@ -382,6 +382,8 @@ torch::Tensor ImplicitHydroImpl::forward_net_flux_(torch::Tensor du,
         bit[c] = kVicSingular;
         continue;
       }
+      if (c == 0)
+        for (int j = 0; j < 4; ++j) _nf_wall[j] = r.wall[j];
       int seen = most.load();
       while (seen < r.iterations &&
              !most.compare_exchange_weak(seen, r.iterations));
diff --git a/src/implicit/vic_net_flux_impl.h b/src/implicit/vic_net_flux_impl.h
index fb94738..59fda17 100644
--- a/src/implicit/vic_net_flux_impl.h
+++ b/src/implicit/vic_net_flux_impl.h
@@ -44,6 +44,7 @@ struct NetFluxResult {
   double *dr, *dm, *de;  //!< as Lr, Lm, Le
   double *Fr, *Ft, *Ge;  //!< as Ar, At, Ae
   int iterations = 0;
+  double wall[4] = {0., 0., 0., 0.};  // Q7: lower, upper, explicit, gravity
   bool cycle = false;   //!< the donor sides did not settle
   int limited = 0;      //!< (cell, gas) pairs whose outflow was cut
   int short_cells = 0;  //!< pairs short before the vertical transfer
@@ -295,6 +296,17 @@ inline bool net_flux_column(NetFluxColumn const& q, NetFluxResult& out,
 
   //// ---- the net transfers, the outflow cut to what a cell holds ---- ////
   for (int i = 0; i < n; ++i) out.dm[i] = wk.x[i](1);
+  {
+    auto dv = [&](int i) {
+      return (wk.x[i](1) - q.vel[i] * wk.x[i](0)) / rho[i];
+    };
+    out.wall[0] = h * (wk.x[0](2) - Z[0] * dv(0));
+    out.wall[1] = -h * (wk.x[n - 1](2) + Z[n - 1] * dv(n - 1));
+    for (int i = 0; i < n; ++i) {
+      out.wall[2] += dz * q.Lm[i];
+      out.wall[3] += h * g * dz * wk.x[i](0);
+    }
+  }
   for (int f : {0, n}) {
     for (int s = 0; s < ng; ++s) out.Fr[s * nm + f] = q.Ar[s * nm + f];
     for (int t = 0; t < 2; ++t) out.Ft[t * nm + f] = q.At[t * nm + f];
```

### neigh.py

SHA-256 `99703e041f2098aa10580dde919675cefbbbb4829c54bd05b879173d3fc0b0ef` (new, written for answer b)

```python
"""Unscored: the vapour of ONE cell (index C) is emptied and it blows to one side; the end cells are vapour-rich.
Reports the cut count per stage, the gap at both walls, and which cells were short of vapour outflow."""
import sys; from test import *
for C,sgn in ((1,-60.),(2,-60.),(3,-60.),(1,60.),(8,-60.)):
  for rule in ("donor","recon"):
    w = column(wind=0.0); w[1]=0.; w[6,C]=1e-6; w[1,max(C-1,0):C+2]=sgn
    y = np.array([1-w[5]-w[6],w[5],w[6]]); w[0]=w[4]/(((RU/MU)@y)*330.)
    for start,us,fs,ws,cut,redo,fl in run(rule,True,w,dt=20.,steps=1):
        P=(abs(fs[:,1,0])+abs(fs[:,1,-1]))*20.; t=step_terms(start,us,fs,20.,DZ,GR)
        print('emptied cell',C,'wind',sgn,rule,'cut so far',cut,'redo',redo,'floors',fl,'lower gap',['%.1e'%v for v in abs(t[:,2]-ws[:,0])/P],'upper',['%.1e'%v for v in abs(t[:,3]-ws[:,1])/P],'vapour cells 0-3 per stage',[['%.1e'%v for v in u[6,:4]] for u in us])
```

### Results of test.py

```
PASS donor      closure on  T1 8.0e-17 F1 4.5e-03 F2 2.1e-03 F3 5.2e-04 T3 3.8e-17 F4 9.4e-04 F5 1.4e-03 size 1.9e-03 expl 8.4e-17 cut 0 floors 0 rejected 0
PASS donor      closure off T1 8.6e-17 F1 4.5e-03 F2 2.1e-03 F3 5.3e-04 T3 7.1e-17 F4 9.3e-04 F5 1.4e-03 size 1.9e-03 expl 5.8e-17 cut 0 floors 0 rejected 0
PASS flux-recon closure on  T1 7.2e-17 F1 4.5e-03 F2 2.1e-03 F3 5.2e-04 T3 7.7e-17 F4 9.4e-04 F5 1.4e-03 size 1.9e-03 expl 8.4e-17 cut 0 floors 0 rejected 0
PASS flux-recon closure off T1 8.4e-17 F1 4.5e-03 F2 2.1e-03 F3 5.3e-04 T3 5.4e-17 F4 9.3e-04 F5 1.4e-03 size 1.9e-03 expl 7.1e-17 cut 0 floors 0 rejected 0
PASS recon      closure on  T1 8.4e-17 F1 4.5e-03 F2 2.1e-03 F3 5.2e-04 T3 7.4e-17 F4 9.4e-04 F5 1.4e-03 size 1.9e-03 expl 5.5e-17 cut 0 floors 0 rejected 0
PASS recon      closure off T1 9.1e-17 F1 4.5e-03 F2 2.1e-03 F3 5.3e-04 T3 5.3e-17 F4 9.3e-04 F5 1.4e-03 size 1.9e-03 expl 7.8e-17 cut 0 floors 0 rejected 0
```
