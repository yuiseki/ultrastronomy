"""Phase 1 (exploratory): pass fractions of candidate S rules on the design groups.

S(s, c): a best frequency on the comb is accepted when phot_g_scanangle_sig24 <= s,
|phot_g_corr_ipd| <= c and |phot_g_corr_exf| <= c (all present; a missing value rejects).
Groups as in design_diag_probe.py (validation comb false alarms; design sample of real
variables with 8-100 d published periods). Writes evidence/design-s-thresholds.json.
"""

from __future__ import annotations

import json
from pathlib import Path

from ultrastronomy import gaia_dr4

HERE = Path(__file__).resolve().parent
COLS = ["phot_g_scanangle_sig24", "phot_g_corr_ipd", "phot_g_corr_exf"]


def accept(r, s, c):
    v = [r.get(k) for k in COLS]
    if any(x is None for x in v):
        return False
    return v[0] <= s and abs(v[1]) <= c and abs(v[2]) <= c


def main() -> None:
    probe = json.loads((HERE / "evidence/design-diag-probe.json").read_text())
    null = [x["source_id"] for x in json.loads((HERE / "evidence/design-window-probe.json").read_text())["null"]]
    real = probe["design_ids"]
    ss = {r["source_id"]: r for r in gaia_dr4.query_by_source_ids("SpuriousSignal", null + real, columns=COLS)}
    grid = []
    for s in (3, 4, 5, 6, 7.206, 8, 10):
        for c in (0.3, 0.4, 0.5, 0.6):
            kn = sum(accept(ss[x], s, c) for x in null if x in ss)
            kr = sum(accept(ss[x], s, c) for x in real if x in ss)
            grid.append({"sig24_max": s, "corr_max": c, "null_accepted": kn, "null_n": len(null),
                         "real_accepted": kr, "real_n": len(real)})
    out = {"definition": __doc__, "grid": grid,
           "null_accepted_ids_at_7.206_0.5": [x for x in null if x in ss and accept(ss[x], 7.206, 0.5)]}
    (HERE / "evidence/design-s-thresholds.json").write_text(json.dumps(out, indent=1) + "\n")
    for g in grid:
        print(g["sig24_max"], g["corr_max"], f'{g["null_accepted"]}/{g["null_n"]}', f'{g["real_accepted"]}/{g["real_n"]}')


if __name__ == "__main__":
    main()
