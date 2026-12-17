#!/usr/bin/env python3
"""JW06 with dynamics.perturbation on (lane 5): examples/jw06.py's driver,
with the deck switched to the key before it is written.

  python l5jw06pert.py --pert {p64,p32} <examples/jw06.py arguments>

The key replaces anomaly and perturbation-flux, so both are unset; P64 runs
precision float64 and P32 precision float32. The static reference column
(CANOE-77) is the cos(lat)-weighted mean temperature of the JW06 balanced
state at 33 heights from the clipped bottom to the deck's top, given against
x1 = r. Case-specific driver, not for the repository.
"""
import math
import sys
from pathlib import Path

import torch
import yaml

sys.path.insert(0, "/data2/ai_workspace/worker1/l5code/snapy/examples")
import jw06  # noqa: E402

pert = sys.argv[sys.argv.index("--pert") + 1]
del sys.argv[sys.argv.index("--pert"):sys.argv.index("--pert") + 2]


def reference_column(x1min, x1max):
    heights = torch.linspace(x1min - jw06.A, x1max - jw06.A, 33, dtype=torch.float64)
    lat = torch.linspace(-math.pi / 2 + 1e-3, math.pi / 2 - 1e-3, 181, dtype=torch.float64)
    p, rho, _ = jw06.initial_fields(torch.zeros_like(lat)[:, None], lat[:, None],
                                    heights[None, :], False)
    temp = p / (jw06.RD * rho)
    wt = lat.cos()[:, None]
    tmean = (temp * wt).sum(0) / wt.sum()
    return {"pressure": float((p[:, 0] * lat.cos()).sum() / lat.cos().sum()),
            "height": (heights + jw06.A).tolist(), "temperature": tmean.tolist()}


class _Yaml:
    safe_load = staticmethod(yaml.safe_load)

    @staticmethod
    def safe_dump(cfg, stream=None, **kw):
        d = cfg["dynamics"]
        d.update(anomaly=False, perturbation=True,
                 precision="float32" if pert == "p32" else "float64")
        d.pop("perturbation-flux", None)
        b = cfg["geometry"]["bounds"]
        d["reference-column"] = reference_column(b["x1min"], b["x1max"])
        return yaml.safe_dump(cfg, stream, **kw)


jw06.yaml = _Yaml
if __name__ == "__main__":
    exec(compile(Path(jw06.__file__).read_text().split('if __name__ == "__main__":')[1]
                 .replace("\n    ", "\n"), "jw06-main", "exec"), jw06.__dict__)
