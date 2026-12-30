#pragma once

// C/C++
#include <algorithm>
#include <cmath>
#include <cstdint>

// snap
#include "forward_sweep_impl.h"
#include "implicit_dispatch.hpp"

namespace snap {

//! Face values where the net flux reverses the explicit one or the explicit
//! flux is almost zero (integration/vic-net-flux). Elsewhere donor and
//! flux_recon keep the explicit flux's own composition, enthalpy and
//! tangential velocity; recon takes the reconstructed state on every face.
enum class NetFluxRule : int { donor, flux_recon, recon };

//! One column of n uniform cells and nm = n + 1 faces, FP64, energies without
//! the internal-energy offsets. A row r of cell i is x[r * n + i], of face f
//! x[r * nm + f]; face f is the lower face of cell f. Gas 0 is the dry gas.
//! Increments and transfers are those of the full step dt; h is the stage's
//! implicit step.
struct NetFluxColumn {
  int n, ng;
  double dt, h, dz, grav;
  double const *cv, *R;        //!< [ng] heat capacity, gas constant
  double const* rho;           //!< [ng, n]
  double const* vel;           //!< [3, n]; row 0 is vertical
  double const* pres;          //!< [n]
  double const *Lr, *Lm, *Le;  //!< [ng, n], [3, n], [n]: explicit increments
  double const *Ar, *At, *Ae;  //!< [ng, nm], [2, nm], [nm]: explicit transfers
  double const *ylr, *Hlr, *tlr;  //!< [2, ng, nm], [2, nm], [2, 2, nm]: the
                                  //!< Riemann solver's states (not for donor)
  //! the corrected potential energy's work rows (GravityWork::update_rows)
  double const *klo, *kmid, *khi;
  double kt0, kt1;
  NetFluxRule rule;
  //! [n] each, the grid's factors, all 1 on a Cartesian grid. alo, ahi: A dz /
  //! V of a cell's lower and upper face; wlo, whi: 2 A (r_c - r_lo) / V and 2 A
  //! (r_hi - r_c) / V. Transfers are per unit face area
  double const *alo, *ahi, *wlo, *whi;
  //! an FP32 stage: round each net transfer to FP32 once, before the two cells
  //! of its face are updated with it
  bool narrow = false;
};

//! the solved increments and the net transfers of the full step. The end
//! faces keep the explicit transfers.
struct NetFluxResult {
  double *dr, *dm, *de;  //!< as Lr, Lm, Le
  double *Fr, *Ft, *Ge;  //!< as Ar, At, Ae
  int iterations = 0;
  bool cycle = false;   //!< the donor sides did not settle
  int limited = 0;      //!< (cell, gas) pairs whose outflow was cut
  int short_cells = 0;  //!< pairs short before the vertical transfer
};

//! The scratch of net_flux_column: one buffer of size(n, ng) doubles, the
//! caller's (a device column cannot allocate). Nothing in it outlives a column
struct NetFluxWork {
  using M3 = Eigen::Matrix<double, 3, 3>;
  using V3 = Eigen::Matrix<double, 3, 1>;
  static constexpr int kMaxIter = 29;  //!< the most repeats of a solve

  M3 *a, *b, *c;               //!< [n]
  V3 *x, *z0, *z1;             //!< [n]
  double *rhs, *cell, *face;   //!< [5, n], [8 + ng, n], [8 + ng, nm]
  int* dn;                     //!< [nm] the donor sides
  int words;                   //!< of one set of donor sides, a bit a face
  uint64_t* seen;              //!< [kMaxIter, words] the sides already tried

  static DISPATCH_MACRO int64_t size(int n, int ng) {
    int64_t nm = n + 1;
    return 36 * n + 5 * n + (8 + ng) * (n + nm) + (nm + 1) / 2 +
           kMaxIter * ((nm + 63) / 64);
  }
  DISPATCH_MACRO NetFluxWork(double* p, int n, int ng) {
    int const nm = n + 1;
    a = reinterpret_cast<M3*>(p), b = a + n, c = b + n;
    x = reinterpret_cast<V3*>(p + 27 * n), z0 = x + n, z1 = z0 + n;
    rhs = p + 36 * n, cell = rhs + 5 * n, face = cell + (8 + ng) * n;
    double* rest = face + (8 + ng) * nm;
    dn = reinterpret_cast<int*>(rest);
    words = (nm + 63) / 64;
    seen = reinterpret_cast<uint64_t*>(rest + (nm + 1) / 2);
  }
};

//! The net-flux column solve (#454 study, design A, PART2.md section 2). One
//! velocity carries mass, every gas, heat and tangential momentum through a
//! face: linearised HLLC star values about the cell states, unknowns (drho,
//! dm, dp), and the donor sides repeated until they settle. Then one factor
//! per donor cell and gas cuts the outflow to what the cell holds. Returns
//! false when the column cannot be solved.
DISPATCH_MACRO inline bool net_flux_column(NetFluxColumn const& q,
                                           NetFluxResult& out,
                                           NetFluxWork& wk) {
  int const n = q.n, ng = q.ng, nm = n + 1;
  double const h = q.h, dz = q.dz, g = q.grav, hdt = q.h / q.dt;

  for (int i = 0; i < 5 * n; ++i) wk.rhs[i] = 0.;
  double *rho = wk.cell, *k = rho + n, *Z = k + n, *T = Z + n,
         *H = T + n, *ke = H + n, *Lsum = ke + n, *base = Lsum + n,
         *co = base + n;  // [ng, n]
  double *A = wk.face, *A1 = A + nm, *F = A1 + nm, *Hf = F + nm,
         *vt = Hf + nm /* [2, nm] */, *own = vt + 2 * nm, *spare = own + nm,
         *yf = spare + nm;  // [ng, nm]

  //// ---- cell values ---- ////
  for (int i = 0; i < n; ++i) {
    double r = 0., rcv = 0., rR = 0., cp = 0., l = 0.;
    for (int s = 0; s < ng; ++s) {
      double rs = q.rho[s * n + i];
      r += rs, rcv += rs * q.cv[s], rR += rs * q.R[s];
      cp += rs * (q.cv[s] + q.R[s]);
      l += q.Lr[s * n + i];
    }
    double const *v = q.vel, p = q.pres[i];
    rho[i] = r, k[i] = rR / rcv, T[i] = p / rR, Lsum[i] = l;
    Z[i] = std::sqrt((1. + k[i]) * p * r);  // rho c
    ke[i] =
        .5 * (v[i] * v[i] + v[n + i] * v[n + i] + v[2 * n + i] * v[2 * n + i]);
    H[i] = cp / r * T[i] + ke[i];
    for (int s = 0; s < ng; ++s)
      co[s * n + i] = T[i] * (q.R[s] - k[i] * q.cv[s]);
    if (!(Z[i] > 0.) || !std::isfinite(Z[i])) return false;
  }
  // the corrected potential energy's work of a density change
  auto work = [&](int i, double const* d) {
    double s = q.kmid[i] * d[i];
    if (i > 0) s += q.klo[i] * d[i - 1];
    if (i < n - 1) s += q.khi[i] * d[i + 1];
    if (i == 0) s += q.kt0 * d[2];
    if (i == n - 1) s += q.kt1 * d[n - 3];
    return s;
  };
  // the rise of a transfer across cell i's faces, end faces left out: they
  // keep the explicit transfer, which the increments hold already
  auto rise = [&](double const* f, int i) {
    return ((i < n - 1 ? q.ahi[i] * f[i + 1] : 0.) -
            (i > 0 ? q.alo[i] * f[i] : 0.)) /
           dz;
  };
  auto lift = [&](double const* f, int i) {  // g times the faces' mean
    return .5 * g *
           ((i < n - 1 ? q.whi[i] * f[i + 1] : 0.) +
            (i > 0 ? q.wlo[i] * f[i] : 0.));
  };

  for (int f = 0; f < nm; ++f) {
    A[f] = 0.;
    for (int s = 0; s < ng; ++s) A[f] += q.Ar[s * nm + f];
  }
  // the pressure right-hand side without the explicit transfers
  for (int i = 0; i < n; ++i) {
    double e = q.Le[i] + rise(q.Ae, i) - lift(A, i) - work(i, Lsum);
    for (int t = 0; t < 2; ++t)
      e -= q.vel[(1 + t) * n + i] *
           (q.Lm[(1 + t) * n + i] + rise(q.At + t * nm, i));
    base[i] = k[i] * e;
    for (int s = 0; s < ng; ++s)
      base[i] += co[s * n + i] * (q.Lr[s * n + i] + rise(q.Ar + s * nm, i));
  }

  //// ---- the solve, repeated until the donor sides settle ---- ////
  // dn[f] = 1: the donor of face f is the cell above it
  for (int f = 1; f < n; ++f) wk.dn[f] = A[f] <= 0.;
  int nseen = 0;
  for (out.iterations = 1;; ++out.iterations) {
    // face values and the coefficients of F on the cells below and above
    for (int f = 1; f < n; ++f) {
      int lo = f - 1, up = f, d = wk.dn[f] ? up : lo, dA = A[f] <= 0. ? up : lo;
      double zs = Z[lo] + Z[up];
      bool keep = d == dA && std::abs(A[f]) > 1.e-10 * h * zs;
      A1[f] = d == dA ? A[f] : A[f] * rho[d] / rho[dA];
      if (q.rule == NetFluxRule::recon ||
          (!keep && q.rule != NetFluxRule::donor)) {
        int o = wk.dn[f];  // the state on the net flux's upwind side
        for (int s = 0; s < ng; ++s)
          yf[s * nm + f] = q.ylr[(o * ng + s) * nm + f];
        Hf[f] = q.Hlr[o * nm + f];
        for (int t = 0; t < 2; ++t)
          vt[t * nm + f] = q.tlr[(o * 2 + t) * nm + f];
      } else if (keep) {
        for (int s = 0; s < ng; ++s) yf[s * nm + f] = q.Ar[s * nm + f] / A[f];
        Hf[f] = q.Ae[f] / A[f];
        for (int t = 0; t < 2; ++t) vt[t * nm + f] = q.At[t * nm + f] / A[f];
      } else {
        for (int s = 0; s < ng; ++s) yf[s * nm + f] = q.rho[s * n + d] / rho[d];
        Hf[f] = H[d];
        for (int t = 0; t < 2; ++t) vt[t * nm + f] = q.vel[(1 + t) * n + d];
      }
    }

    // unknowns and rows are scaled by (rho, rho c, p)
    auto scale = [&](int i, int r) {
      return r == 0 ? rho[i] : r == 1 ? Z[i] : q.pres[i];
    };
    for (int i = 0; i < n; ++i) {
      double v = q.vel[i];
      wk.a[i].setIdentity(), wk.b[i].setZero(), wk.c[i].setZero();
      wk.a[i](1, 0) -= h * g;
      wk.a[i](2, 1) += k[i] * v;
      wk.a[i](2, 0) -= k[i] * (ke[i] + q.kmid[i]);
      if (i > 0) wk.b[i](2, 0) -= k[i] * q.klo[i];
      if (i < n - 1) wk.c[i](2, 0) -= k[i] * q.khi[i];
      wk.rhs[i] = Lsum[i] + rise(A, i) - rise(A1, i);
      wk.rhs[IVX * n + i] = q.Lm[i];
      wk.rhs[IPR * n + i] = base[i];
    }
    // F on face f = A1 + sum over its two cells of B . (drho, dm, dp)
    auto row_F = [&](int f, int side, double* B) {
      int i = f - 1 + side, d = f - 1 + wk.dn[f];
      double hr = h * rho[d] / (Z[f - 1] + Z[f]), bv = hr * Z[i];
      B[0] = -bv * q.vel[i] / rho[i] + (i == d ? hdt * A1[f] / rho[d] : 0.);
      B[1] = bv / rho[i];
      B[2] = side ? -hr : hr;
    };
    for (int f = 1; f < n; ++f) {
      int lo = f - 1, up = f, d = lo + wk.dn[f];
      double zs = Z[lo] + Z[up], vd = q.vel[d];
      for (int side = 0; side < 2; ++side) {
        int j = lo + side;
        double B[3], P[3];
        row_F(f, side, B);
        // the momentum flux h dP + v_d dF + (h/dt) A1 dv_d
        double cv =
            (side ? -h : h) * Z[lo] * Z[up] / zs + (j == d ? hdt * A1[f] : 0.);
        P[0] = vd * B[0] - cv * q.vel[j] / rho[j];
        P[1] = vd * B[1] + cv / rho[j];
        P[2] = vd * B[2] + h * (side ? Z[lo] : Z[up]) / zs;
        // its pressure part h dP, whose difference is a plain gradient, as in
        // the explicit step: a uniform dP gives no force where areas vary
        double cp = (side ? -h : h) * Z[lo] * Z[up] / zs;
        double Q[3] = {-cp * q.vel[j] / rho[j], cp / rho[j],
                       h * (side ? Z[lo] : Z[up]) / zs};
        for (int c = 0; c < 2; ++c) {  // the cell below, the cell above
          int i = lo + c;
          auto& M = c == side ? wk.a[i] : c ? wk.b[i] : wk.c[i];
          double s1 = c ? -1. / dz : 1. / dz;
          double s = s1 * (c ? q.alo[i] : q.ahi[i]);
          // the pressure response to one unit through the face
          double pf = k[i] * (.5 * g * (c ? q.wlo[i] : q.whi[i]) - s * Hf[f]);
          for (int t = 0; t < 2; ++t)
            pf += k[i] * q.vel[(1 + t) * n + i] * s * vt[t * nm + f];
          for (int m = 0; m < ng; ++m) pf -= co[m * n + i] * s * yf[m * nm + f];
          for (int col = 0; col < 3; ++col) {
            M(0, col) += s * B[col];
            M(1, col) += s * P[col] + (s1 - s) * Q[col];
            M(2, col) -= pf * B[col];
          }
          if (side == 0) wk.rhs[IPR * n + i] += pf * A1[f];
        }
      }
    }
    // both ends, reflecting or filled by the driver: the implicit change sees
    // a wall, no transfer and dp* = dp -+ Z dv
    auto wall = [&](int i, double s) {
      wk.a[i](1, 0) -= h * Z[i] / dz * q.vel[i] / rho[i];
      wk.a[i](1, 1) += h * Z[i] / dz / rho[i];
      wk.a[i](1, 2) += s * h / dz;
    };
    wall(0, -1.);
    wall(n - 1, 1.);

    for (int i = 0; i < n; ++i)
      for (int r = 0; r < 3; ++r) {
        for (int c = 0; c < 3; ++c) {
          wk.a[i](r, c) *= scale(i, c) / scale(i, r);
          if (i > 0) wk.b[i](r, c) *= scale(i - 1, c) / scale(i, r);
          if (i < n - 1) wk.c[i](r, c) *= scale(i + 1, c) / scale(i, r);
        }
        wk.rhs[(r == 0 ? IDN : r == 1 ? IVX : IPR) * n + i] /= scale(i, r);
      }
    if (!ForwardSweep<2>(wk.a, wk.b, wk.c, wk.x, wk.rhs, 1., 0, n - 1, 0, 0, n,
                         1, true, true, false, wk.z0, wk.z1, 0, n - 1))
      return false;
    for (int i = n - 2; i >= 0; --i) {
      wk.x[i] -= wk.a[i] * wk.x[i + 1];
      wk.z0[i] -= wk.a[i] * wk.z0[i + 1];
      wk.z1[i] -= wk.a[i] * wk.z1[i + 1];
    }
    // the wall slopes' third points, by Woodbury
    {
      double k0 = -k[0] * q.kt0 * rho[2] / q.pres[0];
      double k1 = -k[n - 1] * q.kt1 * rho[n - 3] / q.pres[n - 1];
      auto *z0 = wk.z0, *z1 = wk.z1;
      double m00 = 1. + k0 * z0[2](0), m01 = k0 * z1[2](0);
      double m10 = k1 * z0[n - 3](0), m11 = 1. + k1 * z1[n - 3](0);
      double r0 = k0 * wk.x[2](0), r1 = k1 * wk.x[n - 3](0);
      double det = m00 * m11 - m01 * m10;
      double s0 = (m11 * r0 - m01 * r1) / det, s1 = (m00 * r1 - m10 * r0) / det;
      for (int i = 0; i < n; ++i) wk.x[i] -= z0[i] * s0 + z1[i] * s1;
    }
    for (int i = 0; i < n; ++i)
      for (int r = 0; r < 3; ++r) {
        wk.x[i](r) *= scale(i, r);
        if (!std::isfinite(wk.x[i](r))) return false;
      }

    bool settled = true;
    for (int f = 1; f < n; ++f) {
      F[f] = A1[f];
      for (int side = 0; side < 2; ++side) {
        double B[3];
        row_F(f, side, B);
        for (int c = 0; c < 3; ++c) F[f] += B[c] * wk.x[f - 1 + side](c);
      }
      settled = settled && (F[f] <= 0.) == (wk.dn[f] != 0);
    }
    if (settled) break;
    // the sides were tried before, or no more tries: keep this solution
    for (int j = 0; j < nseen && !out.cycle; ++j) {
      bool same = true;
      for (int f = 1; f < n && same; ++f)
        same = (wk.seen[j * wk.words + f / 64] >> (f % 64) & 1) ==
               uint64_t(F[f] <= 0.);
      out.cycle = same;
    }
    if (out.iterations == NetFluxWork::kMaxIter) out.cycle = true;
    if (out.cycle) break;
    uint64_t* tried = wk.seen + nseen * wk.words;
    for (int j = 0; j < wk.words; ++j) tried[j] = 0;
    for (int f = 1; f < n; ++f)
      tried[f / 64] |= uint64_t(wk.dn[f] != 0) << (f % 64);
    ++nseen;
    for (int f = 1; f < n; ++f) wk.dn[f] = F[f] <= 0.;
  }

  //// ---- the net transfers, the outflow cut to what a cell holds ---- ////
  for (int i = 0; i < n; ++i) out.dm[i] = wk.x[i](1);
  for (int f = 0; f < nm; f += n) {
    for (int s = 0; s < ng; ++s) out.Fr[s * nm + f] = q.Ar[s * nm + f];
    for (int t = 0; t < 2; ++t) out.Ft[t * nm + f] = q.At[t * nm + f];
    out.Ge[f] = q.Ae[f];
  }
  for (int f = 1; f < n; ++f) {
    for (int s = 0; s < ng; ++s) out.Fr[s * nm + f] = yf[s * nm + f] * F[f];
    for (int t = 0; t < 2; ++t) out.Ft[t * nm + f] = vt[t * nm + f] * F[f];
    out.Ge[f] = Hf[f] * F[f];
  }
  for (int s = 0; s < ng; ++s) {
    double* Fs = out.Fr + s * nm;
    // theta of cell i, in own[i]
    for (int i = 0; i < n; ++i) {
      double held =
          q.rho[s * n + i] + (q.Lr[s * n + i] + rise(q.Ar + s * nm, i));
      if (held < 0.) ++out.short_cells;
      held = std::max(held, 0.);
      double go = ((i < n - 1 ? q.ahi[i] * std::max(Fs[i + 1], 0.) : 0.) +
                   (i > 0 ? q.alo[i] * std::max(-Fs[i], 0.) : 0.)) /
                  dz;
      own[i] = go > held ? held / go : 1.;
      if (go > held) ++out.limited;
    }
    for (int f = 1; f < n; ++f) {
      int d = Fs[f] <= 0. ? f : f - 1;
      if (own[d] == 1.) continue;
      // the withheld mass keeps its donor's enthalpy and velocity
      double w = (1. - own[d]) * Fs[f];
      Fs[f] -= w;
      F[f] -= w;
      out.Ge[f] -= w * ((q.cv[s] + q.R[s]) * T[d] + ke[d]);
      for (int t = 0; t < 2; ++t)
        out.Ft[t * nm + f] -= w * q.vel[(1 + t) * n + d];
      out.dm[f - 1] += q.ahi[f - 1] * w * q.vel[d] / dz;
      out.dm[f] -= q.alo[f] * w * q.vel[d] / dz;
    }
  }

  if (q.narrow)
    for (int f = 1; f < n; ++f) {
      auto once = [](double& x) { x = static_cast<float>(x); };
      F[f] = 0.;
      for (int s = 0; s < ng; ++s) {
        once(out.Fr[s * nm + f]);
        F[f] += out.Fr[s * nm + f];
      }
      for (int t = 0; t < 2; ++t) once(out.Ft[t * nm + f]);
      once(out.Ge[f]);
    }

  //// ---- the increments, from the transfers ---- ////
  auto change = [&](double const* f, double const* a, int i) {
    return ((i < n - 1 ? q.ahi[i] * (f[i + 1] - a[i + 1]) : 0.) -
            (i > 0 ? q.alo[i] * (f[i] - a[i]) : 0.)) /
           dz;
  };
  double* drho = Lsum;  // the change of the density beyond the explicit one
  for (int i = 0; i < n; ++i) {
    drho[i] = 0.;
    for (int s = 0; s < ng; ++s) {
      double d = -change(out.Fr + s * nm, q.Ar + s * nm, i);
      out.dr[s * n + i] = q.Lr[s * n + i] + d;
      drho[i] += d;
    }
    for (int t = 0; t < 2; ++t)
      out.dm[(1 + t) * n + i] =
          q.Lm[(1 + t) * n + i] - change(out.Ft + t * nm, q.At + t * nm, i);
  }
  for (int i = 0; i < n; ++i)
    out.de[i] = q.Le[i] - change(out.Ge, q.Ae, i) + lift(F, i) - lift(A, i) +
                work(i, drho);
  return true;
}

//! All columns of a stage: the pointers of q and out are those of column 0 of
//! contiguous arrays with the column first, the grid's rows (cv, R, k.., a..,
//! w..) are shared. One call solves column c in the scratch at work.
struct NetFluxColumns {
  NetFluxColumn q;
  NetFluxResult out;
  bool const* ok;   //!< [columns] every input is finite
  int32_t* bit;     //!< [columns] VicStatusBit, 0 on entry
  int32_t* counts;  //!< [columns, 4] 0 on entry: iterations, cycle, limited,
                    //!< short_cells of a solved column

  DISPATCH_MACRO void operator()(int64_t c, double* work) const {
    if (!ok[c]) {
      bit[c] = kVicInputNonfinite;
      return;
    }
    int64_t const n = q.n, nm = n + 1, ng = q.ng;
    NetFluxColumn p = q;
    p.rho += c * ng * n, p.vel += c * 3 * n, p.pres += c * n;
    p.Lr += c * ng * n, p.Lm += c * 3 * n, p.Le += c * n;
    p.Ar += c * ng * nm, p.At += c * 2 * nm, p.Ae += c * nm;
    if (p.ylr) {
      p.ylr += c * 2 * ng * nm, p.Hlr += c * 2 * nm, p.tlr += c * 4 * nm;
    }
    NetFluxResult r = out;
    r.dr += c * ng * n, r.dm += c * 3 * n, r.de += c * n;
    r.Fr += c * ng * nm, r.Ft += c * 2 * nm, r.Ge += c * nm;
    NetFluxWork wk(work, q.n, q.ng);
    if (!net_flux_column(p, r, wk)) {
      bit[c] = kVicSingular;
      return;
    }
    int32_t* k = counts + 4 * c;
    k[0] = r.iterations, k[1] = r.cycle;
    k[2] = r.limited, k[3] = r.short_cells;
  }
};

}  // namespace snap
