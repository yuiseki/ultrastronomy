"""Phase 1 (exploratory): S rules combining photometric and astrometric scan-angle diagnostics.

S(s, c, a): accept a comb frequency when phot_g_scanangle_sig24 <= s, |phot_g_corr_ipd| <= c,
|phot_g_corr_exf| <= c and astro_scanangle_sig35 <= a (all present). Same design groups as
design_s_thresholds.py. Writes evidence/design-s-combined.json.
"""

from __future__ import annotations

import json
from pathlib import Path

from ultrastronomy import gaia_dr4

HERE = Path(__file__).resolve().parent
COLS = ["phot_g_scanangle_sig24", "phot_g_corr_ipd", "phot_g_corr_exf", "astro_scanangle_sig35"]


def accept(r, s, c, a):
    v = [r.get(k) for k in COLS]
    if any(x is None for x in v):
        return False
    return v[0] <= s and abs(v[1]) <= c and abs(v[2]) <= c and v[3] <= a


def main() -> None:
    probe = json.loads((HERE / "evidence/design-diag-probe.json").read_text())
    null = [x["source_id"] for x in json.loads((HERE / "evidence/design-window-probe.json").read_text())["null"]]
    real = probe["design_ids"]
    ss = {r["source_id"]: r for r in gaia_dr4.query_by_source_ids("SpuriousSignal", null + real, columns=COLS)}
    grid = []
    for s in (4, 5, 7.206, 10):
        for c in (0.3, 0.5):
            for a in (2.5, 3, 4, 5, 100):
                kn = sum(accept(ss[x], s, c, a) for x in null if x in ss)
                kr = sum(accept(ss[x], s, c, a) for x in real if x in ss)
                grid.append({"sig24_max": s, "corr_max": c, "astro_sig35_max": a,
                             "null_accepted": kn, "null_n": len(null), "real_accepted": kr, "real_n": len(real)})
    accepted_null = {x: ss[x] for x in null if x in ss and accept(ss[x], 10, 0.5, 100)}
    out = {"definition": __doc__, "grid": grid, "null_accepted_at_loosest": accepted_null}
    (HERE / "evidence/design-s-combined.json").write_text(json.dumps(out, indent=1) + "\n")
    for g in grid:
        print(g["sig24_max"], g["corr_max"], g["astro_sig35_max"], f'{g["null_accepted"]}/{g["null_n"]}', f'{g["real_accepted"]}/{g["real_n"]}')
    for x, r in accepted_null.items():
        print(x, {k: round(r[k], 3) for k in COLS})


if __name__ == "__main__":
    main()
