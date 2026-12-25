"""Counterflow key in the acoustic filter's second column solve (private test).

Compares the H2O flux in the register with the upwind flux of the final net
transfer at a contact, with SNAP_DIAG_SECOND=0 and 1. See README.md.
"""
import os
import sys
from pathlib import Path

import torch
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
import snapy  # noqa: E402
from test_vic_counterflow import CASE, contact, initialize  # noqa: E402

CFL, DT = 1.2, 10.0  # filter active; dt below the code's own step limit
WIDTH = 18000.0  # x2 width of each of the 8 columns (m)
FACE = 23  # inner face between cells 23 and 24, where the contact is
Y_LOW, Y_UP = 0.65, 0.05  # H2O mass fraction below and above the contact


@torch.no_grad()
def fluxes(active):
    """Register x1 flux of dry gas, He, H2O at inner faces, kg/m2/s."""
    cfg = yaml.safe_load(CASE)
    cfg["integration"]["cfl"] = CFL
    cfg["dynamics"]["acoustic-filter"] = active
    cfg["forcing"]["const-gravity"]["grav1"] = -10.0
    cfg["geometry"]["bounds"]["x2max"] = 8 * WIDTH
    mesh, block, sl, w = contact("cpu", cfg, enabled=True)
    w = snapy.balance_column(w, w.new_full((48,), 500.0), 10.0)[0]
    w[1] = 0.1
    w[2, ..., ::4, :24] = 0.5
    w[2, ..., 2::4, :24] = -0.5
    state = initialize(mesh, w)
    mesh.set_cycle(1)
    bound = float(mesh.max_time_step(state))
    assert DT <= bound, (DT, bound)
    mesh.forward(state, DT, 0)
    _, k, j, i = sl
    flux = block.buffer("hydro.F1")[[0, 5, 6], k, j, i.start + 1 : i.stop]
    clamp = float(dict(block.named_buffers())["hydro.icorr.clamp_residual"].max())
    return flux[:, 0].clone(), bound, clamp


def main():
    torch.set_num_threads(1)
    os.environ["SNAP_DIAG_SECOND"] = "0"
    first, bound, _ = fluxes(False)
    net1 = first.sum(0)[:, FACE]
    print(f"\nRES step limit {bound:.2f} s, dt {DT:g} s")
    for key in ("0", "1"):
        os.environ["SNAP_DIAG_SECOND"] = key
        flux, _, clamp = fluxes(True)
        net = flux.sum(0)[:, FACE]
        donor = torch.where(net > 0, Y_LOW, Y_UP).to(net.dtype)
        err = float((flux[2, :, FACE] - donor * net).abs().max())
        opposed = int(((net - net1) * net1 < 0).sum())
        print(
            f"\nRES second-solve key {key}: max|F_H2O - y_donor*F_net| = {err:.2e}"
            f" kg/m2/s, relative to max|F_net| = {err / float(net.abs().max()):.2e},"
            f" opposed columns {opposed}/8, clamp residual {clamp:.1e},"
            f" sum|F_net| = {float(net.abs().sum()):.12e}"
        )


if __name__ == "__main__":
    main()
