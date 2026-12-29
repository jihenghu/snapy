// The output schedule a restart file saves (#430): a resumed run neither
// repeats nor loses the record of the dump time.
//
// Every time here is a multiple of 1/64, so the frame lists are exact. The
// model step is 1/16 and a run that "only finalizes" makes no ordinary pass of
// make_outputs before its final write at t0 = 5/16. The budget cases need
// NETCDF=ON, like the budget series itself.

// C/C++
#include <cmath>
#include <cstdio>
#include <filesystem>
#include <limits>
#include <string>
#include <utility>
#include <vector>

// external
#include <gtest/gtest.h>

// base
#include <configure.h>

// snap
#include <snap/snap.h>

#include <snap/mesh/mesh.hpp>
#include <snap/output/output_type.hpp>
#include <snap/output/restart.hpp>

#ifdef NETCDFOUTPUT
#include <netcdf.h>

using namespace snap;
namespace fs = std::filesystem;

namespace {
double const kStep = 0.0625, kT0 = 0.3125, kEnd = 0.75;

using Deck = std::vector<std::pair<std::string, double>>;  // type, dt
using Times = std::vector<double>;

struct Sim {
  Mesh mesh = nullptr;
  MeshVariables vars;
  double time = 0.;

  Sim(fs::path const& dir, Deck const& deck, std::string const& restart = "") {
    auto bo = MeshBlockOptionsImpl::from_yaml("test_budget.yaml");
    std::vector<OutputOptions> outs;
    for (auto const& [type, dt] : deck) {
      auto op = OutputOptionsImpl::create();
      op->file_type(type).dt(dt).fid(outs.size());
      if (type == "netcdf") op->variables({"prim"});
      outs.push_back(op);
    }
    bo->outputs(outs);
    bo->output_dir(dir.string()).basename("s");
    auto mo = MeshOptionsImpl::create();
    mo->block(bo);
    mo->blocks_per_process(2);
    mesh = Mesh(mo);
    vars.resize(mesh->blocks.size());
    for (size_t i = 0; i < vars.size(); ++i) {
      auto const& b = mesh->blocks[i];
      auto co = b->pcoord->options;
      auto x1 = b->pcoord->x1v.to(torch::kFloat64);
      auto w = torch::zeros(
          {b->phydro->peos->nvar(), co->nc3(), co->nc2(), co->nc1()},
          torch::kFloat64);
      w[IDN] = (1. + 0.3 * torch::sin(2. * M_PI * x1 / 1600.)).view({1, 1, -1});
      w[IVX] = 50.;
      w[IPR] = 1.e5;
      vars[i]["hydro_w"] = w;
    }
    time = restart.empty() ? mesh->initialize(vars)
                           : mesh->initialize(vars, restart.c_str());
  }

  void write(bool final_write = false) {
    mesh->make_outputs(vars, time, final_write);
  }

  //! steps to `end`; with `outputs` as a driver does, one pass at the start
  //! and one after each step
  void advance(double end, bool outputs) {
    if (outputs) write();
    while (time < end) {
      int stages = mesh->blocks.front()->pintg->stages.size();
      for (int s = 0; s < stages; ++s) mesh->forward(vars, kStep, s);
      ASSERT_EQ(mesh->check_redo(vars), 0);
      mesh->set_cycle(mesh->blocks.front()->cycle + 1);
      time += kStep;
      if (outputs) write();
    }
  }
};

fs::path fresh_dir(std::string const& tag) {
  // the files one by one: remove_all resolves into libtorch's copy here
  auto dir = fs::temp_directory_path() / ("snapy_schedule_" + tag);
  if (fs::exists(dir))
    for (auto const& e : fs::directory_iterator(dir)) fs::remove(e.path());
  fs::create_directories(dir);
  return dir;
}

Times nc_var(fs::path const& file, char const* name) {
  int nc, var, dim;
  size_t n = 0;
  EXPECT_EQ(nc_open(file.c_str(), NC_NOWRITE, &nc), NC_NOERR) << file;
  EXPECT_EQ(nc_inq_dimid(nc, "time", &dim), NC_NOERR);
  EXPECT_EQ(nc_inq_dimlen(nc, dim, &n), NC_NOERR);
  EXPECT_EQ(nc_inq_varid(nc, name, &var), NC_NOERR);
  Times t(n);
  EXPECT_EQ(nc_get_var_double(nc, var, t.data()), NC_NOERR);
  nc_close(nc);
  return t;
}

//! the times of the numbered files from 0 on, which must have no gap
Times numbered(fs::path const& dir, std::string const& head,
               std::string const& tail) {
  Times out;
  for (int n = 0;; ++n) {
    char number[8];
    snprintf(number, sizeof number, "%05d", n);
    auto file = dir / (head + number + tail);
    if (!fs::exists(file)) return out;
    out.push_back(
        tail == ".nc"
            ? nc_var(file, "time").at(0)
            : load_restart(file.string(), 0).at("last_time").item<double>());
  }
}
Times frames(fs::path const& dir, int fid) {
  return numbered(dir, "s.out" + std::to_string(fid) + ".", ".nc");
}
Times restarts(fs::path const& dir) { return numbered(dir, "s.", ".restart"); }

//! the saved due times, which must agree between the two blocks
Times saved(fs::path const& file) {
  Times out[2];
  for (int b = 0; b < 2; ++b) {
    auto t = load_restart(file.string(), b).at("next_time");
    for (int64_t n = 0; n < t.numel(); ++n)
      out[b].push_back(t[n].item<double>());
  }
  EXPECT_EQ(out[0], out[1]);
  return out[0];
}

Times show(char const* what, Times t) {
  printf("%s:", what);
  for (double x : t) printf(" %.17g", x);
  printf("\n");
  return t;
}

Times every_step(double from, double to) {
  Times t;
  for (; from <= to; from += kStep) t.push_back(from);
  return t;
}

//! only a final write at t0, then a resume from it to `end` in the same place
fs::path finalize_then_resume(std::string const& tag, Deck const& deck,
                              double t0, double end) {
  auto dir = fresh_dir(tag);
  Sim first(dir, deck);
  first.advance(t0, false);
  first.write(true);
  Sim second(dir, deck, (dir / "s.final.restart").string());
  EXPECT_EQ(second.time, t0);
  second.advance(end, true);
  return dir;
}
double after(double t) {
  return std::nextafter(t, std::numeric_limits<double>::max());
}
}  // namespace

// budget and restart do write in the final pass, in either deck order
class RestartScheduleOrder : public ::testing::TestWithParam<bool> {};
TEST_P(RestartScheduleOrder, final_only_budget_and_restart_are_not_repeated) {
  Deck deck = {{"budget", 0.125}, {"restart", 0.125}};
  if (GetParam()) std::swap(deck[0], deck[1]);
  auto dir = finalize_then_resume(GetParam() ? "restart_first" : "budget_first",
                                  deck, kT0, kEnd);
  Times budget = {0.3125, 0.375, 0.5, 0.625, 0.75};
  EXPECT_EQ(show("budget", nc_var(dir / "s.budget.nc", "time")), budget);
  show("budget intervals", nc_var(dir / "s.budget.nc", "interval"));
  // the state at t0 is in the final file: no numbered copy of it
  Times restart = {0.375, 0.5, 0.625, 0.75};
  EXPECT_EQ(show("restart", restarts(dir)), restart);
}
INSTANTIATE_TEST_SUITE_P(DeckOrder, RestartScheduleOrder, ::testing::Bool(),
                         [](auto const& info) {
                           return info.param ? "restart_first" : "budget_first";
                         });

// a gridded output does not: its t0 frame is due on the resume, once
TEST(RestartSchedule, final_only_gridded_output_writes_t0_once) {
  auto dir = finalize_then_resume(
      "gridded", {{"netcdf", 0.125}, {"netcdf", 0.}, {"restart", 1.e9}}, kT0,
      kEnd);
  Times expected = {0.3125, 0.375, 0.5, 0.625, 0.75};
  EXPECT_EQ(show("dt 0.125", frames(dir, 0)), expected);
  EXPECT_EQ(show("dt 0", frames(dir, 1)), every_step(kT0, kEnd));
}

TEST(RestartSchedule, final_only_at_time_zero_keeps_the_first_frame) {
  auto dir = finalize_then_resume(
      "zero", {{"netcdf", 0.125}, {"netcdf", 0.}, {"restart", 1.e9}}, 0., 0.5);
  Times expected = {0., 0.125, 0.25, 0.375, 0.5};
  EXPECT_EQ(show("dt 0.125", frames(dir, 0)), expected);
  EXPECT_EQ(show("dt 0", frames(dir, 1)), every_step(0., 0.5));
}

// an ordinary run: dt below the step, and dt 0, are due on every pass
TEST(RestartSchedule, resume_from_the_final_restart_writes_no_duplicate) {
  Deck deck = {{"netcdf", 0.03125}, {"netcdf", 0.}, {"restart", 1.e9}};
  auto dir = fresh_dir("ordinary");
  Sim first(dir, deck);
  first.advance(kT0, true);
  first.write(true);
  Sim second(dir, deck, (dir / "s.final.restart").string());
  second.advance(kEnd, true);
  EXPECT_EQ(show("dt 0.03125", frames(dir, 0)), every_step(0., kEnd));
  EXPECT_EQ(show("dt 0", frames(dir, 1)), every_step(0., kEnd));
}

// the saved due times themselves, for outputs on both sides of the restart
TEST(RestartSchedule, saved_due_times) {
  Deck deck = {{"netcdf", 0.125}, {"netcdf", 0.03125}, {"netcdf", 0.},
               {"budget", 0.125}, {"restart", 0.125},  {"netcdf", 0.125},
               {"netcdf", 0.},    {"budget", 0.125}};
  double const up = after(kT0);

  // only a final write: the gridded outputs are not written at t0
  auto dir = fresh_dir("saved_final_only");
  Sim bare(dir, deck);
  bare.advance(kT0, false);
  bare.write(true);
  Times unwritten = {0.25, 0.3125, 0., 0.375, 0.375, 0.25, 0., 0.375};
  EXPECT_EQ(show("final only", saved(dir / "s.final.restart")), unwritten);

  // ordinary passes up to t0, then the final write
  dir = fresh_dir("saved_ordinary");
  Sim full(dir, deck);
  full.advance(kT0, true);
  full.write(true);
  Times written = {0.375, 0.34375, up, 0.375, 0.375, 0.375, up, 0.375};
  EXPECT_EQ(show("ordinary, final", saved(dir / "s.final.restart")), written);
  // the numbered restart of t = 0.25, saved in the pass that writes the rest
  Times numbered = {0.375, 0.28125, after(0.25), 0.375,
                    0.375, 0.375,   after(0.25), 0.375};
  EXPECT_EQ(show("ordinary, #2", saved(dir / "s.00002.restart")), numbered);

  // ordinary passes up to t0, then a final write three steps later: the
  // gridded outputs were written before, but not at that time
  dir = fresh_dir("saved_gap");
  Sim gap(dir, deck);
  gap.advance(kT0, true);
  gap.advance(0.5, false);
  gap.write(true);
  Times late = {0.5, 0.5, 0., 0.625, 0.625, 0.5, 0., 0.625};
  EXPECT_EQ(show("final after a gap", saved(dir / "s.final.restart")), late);
}

// dt too small to move the schedule: this did not return before
TEST(RestartSchedule, a_dt_that_does_not_move_the_schedule_ends) {
  Deck deck = {{"netcdf", 1.e-20}, {"restart", 1.e9}};
  auto dir = fresh_dir("tiny");
  Sim first(dir, deck);
  first.advance(kT0, true);
  first.write(true);
  Times expected = {after(kT0), 1.e9};
  EXPECT_EQ(show("saved", saved(dir / "s.final.restart")), expected);
}
#endif  // NETCDFOUTPUT
