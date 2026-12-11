// dynamics/horizontal-sound-reduction: the reduced speed of sound technique
// (RSST) of Iijima, Hotta & Imada (2019, A&A 622, A157), semi-conservative PVS
// form, on the x2/x3 part of the tendency only.
// (i) parsing: the key is a finite number >= 1; a value other than 1 needs
//     Cartesian geometry, the lmars solver and explicit x2/x3;
// (ii) the default spelled out (1.0) steps bitwise like the deck without the
//      key, on a moist deck with x1 implicit;
// (iii) a 1-D x2 acoustic pulse travels at c / xi for xi = 1, 2, 4;
// (iv) an x1 pulse travels at c whatever xi is.

#include <gtest/gtest.h>
#include <torch/torch.h>

#include <cmath>
#include <cstdio>
#include <fstream>
#include <snap/mesh/meshblock.hpp>
#include <string>

using namespace snap;

namespace {

MeshBlock block_from(std::string const& card, std::string const& tag) {
  auto path = "test-horizontal-rsst-" + tag + ".yaml";
  {
    std::ofstream f(path);
    f << card;
  }
  struct Rm {
    std::string p;
    ~Rm() { std::remove(p.c_str()); }
  } rm{path};
  auto opts = MeshBlockOptionsImpl::from_yaml(path);
  return MeshBlock(opts);
}

//! a moist slab (the m6b deck's physics, 16 x 8 cells) with x1 implicit
std::string moist_card(std::string const& dynamics_extra,
                       std::string const& dirs = "[1]",
                       std::string const& solver = "lmars") {
  return R"(
reference-state: {Tref: 0., Pref: 1.e5}
species:
  - name: dry
    composition: {O: 0.42, N: 1.56, Ar: 0.01}
    cv_R: 2.5
  - name: H2O
    composition: {H: 2, O: 1}
    cv_R: 2.5
    u0_R: 0.
  - name: H2O(l)
    composition: {H: 2, O: 1}
    cv_R: 9.0
    u0_R: -3430.
  - name: H2O(l,p)
    composition: {H: 2, O: 1}
    cv_R: 9.0
    u0_R: -3430.
geometry:
  type: cartesian
  bounds: {x1min: 0., x1max: 1600., x2min: 0., x2max: 2000., x3min: -0.5, x3max: 0.5}
  cells: {nx1: 16, nx2: 8, nx3: 1, nghost: 3}
dynamics:
  equation-of-state: {type: ideal-moist, density-floor: 1.e-10, pressure-floor: 1.e-10, limiter: true}
  reconstruct:
    vertical: {type: weno5, scale: false, shock: false}
    horizontal: {type: weno5, scale: false, shock: false}
  riemann-solver: {type: )" +
         solver + "}" + dynamics_extra + R"(
boundary-condition:
  external: {x1-inner: reflecting, x1-outer: reflecting, x2-inner: periodic,
             x2-outer: periodic, x3-inner: periodic, x3-outer: periodic}
integration:
  type: rk3
  cfl: 0.9
  implicit-scheme: 9
  implicit-directions: )" +
         dirs + R"(
  nlim: -1
  tlim: 1.e9
forcing:
  const-gravity: {grav1: -9.8}
reactions:
  - equation: H2O <=> H2O(l)
    type: nucleation
    rate-constant: {formula: h2o_ideal}
)";
}

//! a dry ideal-gas box of n1 x n2 cells of 1 m, no gravity, no implicit
std::string dry_card(int n1, int n2, std::string const& dynamics_extra) {
  return R"(
geometry:
  type: cartesian
  cells: {nx1: )" +
         std::to_string(n1) + ", nx2: " + std::to_string(n2) +
         R"(, nx3: 1, nghost: 3}
  bounds: {x1min: 0, x1max: )" +
         std::to_string(n1) + ", x2min: 0, x2max: " + std::to_string(n2) +
         R"(, x3min: 0, x3max: 1}
dynamics:
  equation-of-state: {type: ideal-gas, gammad: 1.4, weight: 0.029}
  reconstruct:
    vertical: {type: weno5, scale: false, shock: false}
    horizontal: {type: weno5, scale: false, shock: false}
  riemann-solver: {type: lmars})" +
         dynamics_extra + R"(
integration: {type: rk3, cfl: 0.9, nlim: -1, tlim: 1.e9}
boundary-condition:
  external: {x1-inner: periodic, x1-outer: periodic, x2-inner: periodic,
             x2-outer: periodic, x3-inner: periodic, x3-outer: periodic}
)";
}

std::string xi_key(double xi) {
  char buf[64];
  std::snprintf(buf, sizeof(buf), "\n  horizontal-sound-reduction: %.17g", xi);
  return buf;
}

//! a column at rest with a horizontal temperature wave and some cloud
Variables moist_init(MeshBlock& b) {
  auto pc = b->pcoord;
  auto c = pc->options;
  int nvar = b->phydro->peos->nvar();
  auto w = torch::zeros({nvar, c->nc3(), c->nc2(), c->nc1()}, torch::kFloat64);
  auto z = pc->x1v.view({1, 1, -1});
  auto x = pc->x2v.view({1, -1, 1});
  w[IPR] = 1.e5 * torch::exp(-z / 8000.) *
           (1. + 1.e-3 * torch::sin(2. * M_PI * x / 2000.));
  w[IDN] = 1.16 * torch::exp(-z / 8000.) + 0. * x;
  w[IVY] = 2. * torch::cos(2. * M_PI * x / 2000.) + 0. * z;
  w[ICY + 0] = 1.e-3;
  w[ICY + 1] = torch::where(z > 800., 1.e-4, 0.) + 0. * x;
  Variables vars{{"hydro_w", w}};
  b->initialize(vars);
  return vars;
}

//! n RK3 steps of dt
torch::Tensor run_moist(std::string const& extra, std::string const& tag,
                        double dt, int n) {
  auto b = block_from(moist_card(extra), tag);
  auto v = moist_init(b);
  for (int k = 0; k < n; ++k)
    for (int s = 0; s < 3; ++s) b->forward(v, dt, s);
  return v.at("hydro_u").clone();
}

//! the position of the right-going crest of a Gaussian pressure pulse
//! (amplitude 1e-3, width 8 m, at the box centre, isentropic density) after
//! it has travelled `dist` metres at the speed c / xi_expect along `dir`
//! (2: x2, 1: x1). Returns the measured distance travelled.
double pulse_distance(int dir, double xi, double xi_expect, double dist) {
  int L = 256, W = 4;
  int n1 = dir == 1 ? L : W, n2 = dir == 1 ? W : L;
  auto b = block_from(dry_card(n1, n2, xi == 1. ? "" : xi_key(xi)),
                      "pulse" + std::to_string(dir));
  auto pc = b->pcoord;
  auto c = pc->options;
  double const gamma = 1.4, rho0 = 1.2, p0 = 1.e5, amp = 1.e-3, sig = 8.;
  double const x0 = 0.5 * L;
  double const cs = std::sqrt(gamma * p0 / rho0);
  auto w = torch::zeros({5, c->nc3(), c->nc2(), c->nc1()}, torch::kFloat64);
  auto x = dir == 1 ? pc->x1v.view({1, 1, -1}) : pc->x2v.view({1, -1, 1});
  auto bump = torch::exp(-(x - x0).square() / (sig * sig));
  w[IPR] = p0 * (1. + amp * bump) + 0. * w[IPR];
  w[IDN] = rho0 * (1. + amp / gamma * bump) + 0. * w[IDN];
  Variables v{{"hydro_w", w}};
  b->initialize(v);

  double speed = cs / xi_expect;
  double dt = 0.3 / speed;  // Courant 0.3 on the expected speed, dx = 1 m
  int nstep = static_cast<int>(std::lround(dist / speed / dt));
  for (int k = 0; k < nstep; ++k)
    for (int s = 0; s < 3; ++s) b->forward(v, dt, s);
  double travelled_t = nstep * dt * speed;

  // the pressure along the line, interior cells, right half
  auto p = v.at("hydro_w")[IPR];
  auto xs = dir == 1 ? pc->x1v : pc->x2v;
  int lo = dir == 1 ? pc->il() : pc->jl();
  p = dir == 1 ? p.select(0, pc->kl()).select(0, pc->jl())
               : p.select(0, pc->kl()).select(1, pc->il());
  p = p.narrow(0, lo, L).cpu();
  xs = xs.narrow(0, lo, L).cpu();
  int half = L / 2;
  auto right = p.narrow(0, half, L - half);
  int k = right.argmax().item<int>() + half;
  // parabolic crest between the neighbours
  double pm = p[k - 1].item<double>(), pk = p[k].item<double>(),
         pp = p[k + 1].item<double>();
  double shift = 0.5 * (pm - pp) / (pm - 2. * pk + pp);
  double crest = xs[k].item<double>() + shift * 1.;
  double travelled = crest - x0;
  std::printf(
      "[rsst] dir x%d xi %g: crest travelled %.3f m in %.4f s; expected %.3f "
      "m at c/xi = %.3f m/s (ratio %.4f)\n",
      dir, xi, travelled, nstep * dt, travelled_t, speed,
      travelled / travelled_t);
  EXPECT_TRUE(torch::isfinite(v.at("hydro_u")).all().item<bool>());
  return travelled / travelled_t;
}

}  // namespace

// (i) parsing and the configurations a value other than 1 is refused in
TEST(HorizontalRsst, Parsing) {
  EXPECT_NO_THROW(block_from(moist_card(xi_key(1.)), "one"));
  EXPECT_NO_THROW(block_from(moist_card(xi_key(2.)), "two"));
  for (auto bad : {"\n  horizontal-sound-reduction: 0.5",
                   "\n  horizontal-sound-reduction: 0.",
                   "\n  horizontal-sound-reduction: -2.",
                   "\n  horizontal-sound-reduction: .nan",
                   "\n  horizontal-sound-reduction: .inf"}) {
    SCOPED_TRACE(bad);
    try {
      block_from(moist_card(bad), "bad");
      ADD_FAILURE() << "accepted";
    } catch (c10::Error const& e) {
      EXPECT_NE(std::string(e.what()).find("must be a finite number >= 1"),
                std::string::npos)
          << e.what();
    }
  }
  struct Case {
    char const* name;
    std::string card;
    char const* needs;
  } cases[] = {
      {"x2 implicit", moist_card(xi_key(2.), "[1, 2]"), "explicit x2"},
      {"hllc", moist_card(xi_key(2.), "[1]", "hllc"), "lmars"}};
  for (auto const& c : cases) {
    SCOPED_TRACE(c.name);
    try {
      block_from(c.card, "refused");
      ADD_FAILURE() << "accepted";
    } catch (c10::Error const& e) {
      EXPECT_NE(std::string(e.what()).find(c.needs), std::string::npos)
          << e.what();
    }
  }
}

// (ii) the default spelled out is the default, bit for bit
TEST(HorizontalRsst, DefaultIsBitwise) {
  auto def = run_moist("", "def", 0.5, 5);
  auto one = run_moist(xi_key(1.), "one", 0.5, 5);
  ASSERT_TRUE(torch::isfinite(def).all().item<bool>());
  EXPECT_TRUE(torch::equal(def, one))
      << "max |diff| " << (def - one).abs().max().item<double>();
  // and a value other than 1 changes the step
  auto two = run_moist(xi_key(2.), "two", 0.5, 5);
  EXPECT_TRUE(torch::isfinite(two).all().item<bool>());
  double diff = ((two - def).abs().max() / def.abs().max()).item<double>();
  std::printf("[rsst] moist slab xi 2: max |u - default| / max |u| = %.3e\n",
              diff);
  EXPECT_GT(diff, 1.e-12);
}

// (iii) an x2 pulse travels at c / xi
TEST(HorizontalRsst, X2PulseTravelsAtReducedSpeed) {
  for (double xi : {1., 2., 4.}) {
    SCOPED_TRACE(xi);
    double ratio = pulse_distance(2, xi, xi, 60.);
    EXPECT_NEAR(ratio, 1., 0.02);
  }
}

// (iv) an x1 pulse keeps the full speed of sound under xi = 4
TEST(HorizontalRsst, X1PulseKeepsFullSpeed) {
  double ratio = pulse_distance(1, 4., 1., 60.);
  EXPECT_NEAR(ratio, 1., 0.02);
}
