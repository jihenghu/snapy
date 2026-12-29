// schedule_points against the plain loop it replaces (#430): bit for bit, on
// ordinary cadences, random ones, ties of the rounding, and schedules that
// stop moving part of the way.

// C/C++
#include <cmath>
#include <cstring>
#include <limits>
#include <random>

// external
#include <gtest/gtest.h>

// snap
#include <snap/output/output_type.hpp>

namespace {
// the reference: `while (next <= time) next += dt`, with the last point kept
// and a stop where the addition no longer moves it
snap::SchedulePoints loop(double point, double dt, double time) {
  while (true) {
    double next = point + dt;
    if (next == point) return {point, std::nextafter(time, 1.e300)};
    if (next > time) return {point, next};
    point = next;
  }
}

bool same(double a, double b) { return !std::memcmp(&a, &b, sizeof a); }

void check(double point, double dt, double time) {
  auto ref = loop(point, dt, time),
       got = snap::schedule_points(point, dt, time);
  ASSERT_TRUE(same(ref.last, got.last) && same(ref.next, got.next))
      << std::hexfloat << "point " << point << " dt " << dt << " time " << time
      << ": loop " << ref.last << " " << ref.next << ", got " << got.last << " "
      << got.next;
}
}  // namespace

TEST(SchedulePoints, equal_the_loop_bit_for_bit) {
  std::mt19937_64 rng(430);
  auto u = [&](double a, double b) {
    return std::uniform_real_distribution<double>(a, b)(rng);
  };
  double const cadences[] = {0.01, 0.05,   0.1, 0.125, 0.3,    0.5,
                             1.,   1. / 3, 7.,  60.,   2.5e-4, 1.e-3};
  for (double dt : cadences)
    for (int n = 0; n < 20; ++n) check(0., dt, dt * u(0., 1.e6));
  for (int n = 0; n < 200000 && !HasFatalFailure(); ++n) {
    double dt = std::exp(u(-12., 5.));
    double point = rng() % 3 ? u(0., 1.) * std::exp(u(-5., 12.)) : 0.;
    check(point, dt, point + dt * std::exp(u(0., 8.)));
  }
  // dt of a few eighths of the spacing of doubles at `point`: ties, and
  // schedules that stop at the next power of two
  for (int n = 0; n < 200000 && !HasFatalFailure(); ++n) {
    uint64_t low =
        rng() % 8 ? rng() % (1ull << 52) : (1ull << 52) - 1 - rng() % 3000;
    int e = static_cast<int>(rng() % 40) - 45;
    double point = std::ldexp(static_cast<double>((1ull << 52) + low), e);
    double dt = std::ldexp(static_cast<double>(1 + rng() % 64), e - 3);
    check(point, dt, point + dt * static_cast<double>(rng() % 2000));
  }
  // the time is itself a schedule point
  for (int n = 0; n < 2000 && !HasFatalFailure(); ++n) {
    double dt = cadences[rng() % 12], time = 0.;
    for (int k = rng() % 5000; k > 0; --k) time += dt;
    check(0., dt, time);
  }
}

// these would keep the loop busy for hours, or for ever
TEST(SchedulePoints, end_when_dt_is_tiny_or_does_not_move_the_schedule) {
  double const inf = std::numeric_limits<double>::infinity();
  struct {
    double point, dt, time;
  } const cases[] = {{0., 1.e-12, 1.e5},    {0., 1.e-300, 1.e7},
                     {1.e7, 1.e-12, 1.e7},  {0., 5.e-324, 1.},
                     {0., 0., 0.},          {0., 0., 0.3125},
                     {0.25, -0.125, 0.3125}};
  for (auto const& c : cases) {
    auto p = snap::schedule_points(c.point, c.dt, c.time);
    EXPECT_EQ(p.next, std::nextafter(c.time, inf)) << c.dt << " " << c.time;
    EXPECT_LE(p.last, c.time);
    EXPECT_GE(p.last, c.point);
  }
  // 1e15 additions, and the schedule still moves at the end of them
  auto p = snap::schedule_points(0., 1.e-10, 99999.9);
  EXPECT_LE(p.last, 99999.9);
  EXPECT_GT(p.next, 99999.9);
  EXPECT_EQ(p.next, p.last + 1.e-10);
}
