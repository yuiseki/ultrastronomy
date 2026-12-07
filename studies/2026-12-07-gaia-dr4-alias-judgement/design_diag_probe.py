"""Phase 1 (exploratory): do Gaia's scan-angle and systematics diagnostics separate comb false alarms from real long periods?

Groups: (a) the 131 validation null light curves with log10 FAP <= -3 on the comb
(design-window-probe.json); (b) design sample of real variables: sources of
VariRotationModulation and VariLongPeriodVariable / VariCepheid / VariEclipsingBinary with a
published period in 8-100 d, first 600 by sha256("design:" + id), excluding every id of the
periods2 evaluation samples. These design ids are recorded and are excluded from the final
evaluation. SpuriousSignal columns are read for both. Writes evidence/design-diag-probe.json.
"""

from __future__ import annotations

import glob
import hashlib
import json
from pathlib import Path

import duckdb
import numpy as np

from ultrastronomy import gaia_dr4

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "2026-12-07-gaia-dr4-periods2-evaluation"
ROOT = gaia_dr4.default_root()
COLS = ["phot_g_scanangle_sig24", "phot_g_scanangle_sig2", "phot_g_scanangle_sig4", "phot_g_scanangle_red_chi2",
        "phot_g_corr_ipd", "phot_g_corr_exf", "phot_g_freq", "phot_g_freq_fap", "astro_scanangle_sig35"]
TABLES = {
    "Variability/VariRotationModulation": "best_rotation_period",
    "Variability/VariLongPeriodVariable": "1.0 / model_phot_frequency[1]",
    "Variability/VariCepheid": "pf",
    "Variability/VariEclipsingBinary": "1.0 / frequency",
}


def used_ids() -> set[int]:
    ids = set()
    for name in ("pilot-samples.json", "main-samples.json", "validation-samples.json"):
        txt = (EVAL / "evidence" / name).read_text()
        for tok in txt.replace("[", " ").replace("]", " ").replace(",", " ").replace('"', " ").split():
            if tok.isdigit() and len(tok) >= 15:
                ids.add(int(tok))
    return ids


def main() -> None:
    con = duckdb.connect()
    used = used_ids()
    real = []
    for prod, expr in TABLES.items():
        files = sorted(glob.glob(str(ROOT / prod / "data/region=*/*/*.parquet")))
        rows = con.execute(f"SELECT source_id, {expr} AS p FROM read_parquet(?) WHERE {expr} BETWEEN 8 AND 100", [files]).fetchall()
        rows = [(s, p) for s, p in rows if s not in used]
        rows.sort(key=lambda r: hashlib.sha256(f"design:{r[0]}".encode()).hexdigest())
        real += [{"table": prod.split("/")[-1], "source_id": s, "p_pub": p} for s, p in rows[:600]]
    null = json.loads((HERE / "evidence/design-window-probe.json").read_text())["null"]
    ids = [x["source_id"] for x in null] + [x["source_id"] for x in real]
    ss = {}
    for r in gaia_dr4.query_by_source_ids("SpuriousSignal", ids, columns=COLS):
        ss[r["source_id"]] = r
    out = {"definition": __doc__, "design_ids": sorted({x["source_id"] for x in real}), "groups": {}}
    groups = {"null_comb_fa": [x["source_id"] for x in null]}
    for t in {x["table"] for x in real}:
        groups["real_" + t] = [x["source_id"] for x in real if x["table"] == t]
    for g, sids in groups.items():
        res = {"n": len(sids), "with_row": sum(s in ss for s in sids)}
        for c in COLS:
            v = np.array([ss[s][c] for s in sids if s in ss and ss[s][c] is not None], float)
            if len(v):
                res[c] = {"n": int(len(v)), "q10_50_90": [round(float(q), 4) for q in np.quantile(v, [0.1, 0.5, 0.9])]}
        out["groups"][g] = res
    (HERE / "evidence/design-diag-probe.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["groups"], indent=1))


if __name__ == "__main__":
    main()
