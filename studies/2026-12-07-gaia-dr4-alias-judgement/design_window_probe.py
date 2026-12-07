"""Phase 1 (exploratory): does the source's own spectral window separate comb false alarms from real long periods?

Data already used: validation nulls (constant, possible) with log10 FAP <= -3 and best frequency on
the comb; main-experiment injections with P in 8-100 d recovered as a match (best frequency on the
comb by construction). For each, W(f_best) = |sum_j exp(2 pi i f t_j)|^2 / n^2 from the source's own
G times (the row filters of the pilot), and the rank of W(f_best) among W on the periods2 grid
between 0.01 and 0.125 d^-1. Writes evidence/design-window-probe.json. Exploratory: no condition.
"""

from __future__ import annotations

import json
import pickle
from pathlib import Path

import numpy as np

from ultrastronomy.data_paths import repo_tmp_dir

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "2026-12-07-gaia-dr4-periods2-evaluation"
CACHE = repo_tmp_dir() / "cache" / EVAL.name / "evidence"


def times(rec):
    t = np.asarray(rec["g_obs_time"], float)
    f = np.asarray(rec["g_flux"], float)
    n = np.asarray([x or 0 for x in rec["g_n_obs"]])
    k = np.isfinite(t) & np.isfinite(f) & (f > 0) & (n > 0)
    return t[k]


def window(t, f):
    f = np.atleast_1d(f)
    return np.abs(np.exp(2j * np.pi * np.outer(f, t)).sum(axis=1)) ** 2 / len(t) ** 2


GRID = np.arange(0.01, 0.125, 2e-5)


def features(t, fb):
    wg = window(t, GRID)
    w = float(window(t, fb)[0])
    return {"w": round(w, 5), "w_pct_in_band": round(float((wg < w).mean()), 4),
            "w_max_in_band": round(float(wg.max()), 5), "w_median_in_band": round(float(np.median(wg)), 5)}


def main() -> None:
    out = {"definition": __doc__, "null": [], "inj": []}
    ep = pickle.loads((CACHE / "validation-epochs.pkl").read_bytes())
    for line in (EVAL / "evidence/validation-null.jsonl").read_text().splitlines()[1:]:
        r = json.loads(line)
        for key in ("constant", "possible"):
            c = r.get(key) if r["sample"] == "constant" or key == "possible" else None
            if r["sample"] == "possible" and key == "constant":
                continue
            if c is None or c["log10_fap"] > -3 or not c["on_comb"]:
                continue
            out["null"].append({"set": r["sample"], "source_id": r["source_id"], "f": c["f_best"],
                                "log10_fap": c["log10_fap"], **features(times(ep[r["source_id"]]), c["f_best"])})
    ep = pickle.loads((CACHE / "main-epochs.pkl").read_bytes())
    for line in (EVAL / "evidence/main-m3-injection.jsonl").read_text().splitlines()[1:]:
        r = json.loads(line)
        for j in r["injections"]:
            if 8 <= j["p_inj"] <= 100 and j["outcome"] == "match" and j["log10_fap"] <= -3:
                out["inj"].append({"source_id": r["source_id"], "p_inj": j["p_inj"], "f": j["f_best"],
                                   "on_comb": j["on_comb"], "log10_fap": j["log10_fap"],
                                   **features(times(ep[r["source_id"]]), j["f_best"])})
    for k in ("null", "inj"):
        w = np.array([x["w"] for x in out[k]])
        pct = np.array([x["w_pct_in_band"] for x in out[k]])
        out[f"summary_{k}"] = {"n": int(len(w)),
                               "w_quantiles_10_50_90": [round(float(q), 5) for q in np.quantile(w, [0.1, 0.5, 0.9])],
                               "pct_quantiles_10_50_90": [round(float(q), 4) for q in np.quantile(pct, [0.1, 0.5, 0.9])]}
    (HERE / "evidence/design-window-probe.json").write_text(json.dumps(out, indent=0) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k.startswith("summary")}, indent=1))


if __name__ == "__main__":
    main()
