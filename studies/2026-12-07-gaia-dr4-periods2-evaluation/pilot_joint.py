"""Direct count of joint events in the pilot nulls, replacing the product estimate of report-pilot.md.

A joint event for one null light curve and one reference period P_ref: the best period is a match
(within 2 %) or harmonic (P_ref/2, 2 P_ref) of P_ref AND log10 FAP <= T (AND, in the off-comb
variant, the best frequency is not on the precession comb). No independence between FAP and
period agreement is assumed: both conditions are evaluated on the same light curve.

For each null set, T in {none, -2, -3} and comb variant: per P_ref the count k of light curves
with the event out of N, the largest k over the P_ref, and the one-sided 95 % Clopper-Pearson
upper bound (`intervals.clopper_pearson_upper`) of k/N. Reads only evidence/pilot-*.jsonl.

Run from the repository root: uv run python studies/2026-12-07-gaia-dr4-periods2-evaluation/pilot_joint.py
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from ultrastronomy.intervals import clopper_pearson_upper

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"

_spec = importlib.util.spec_from_file_location("poc", HERE.parent / "2026-12-07-gaia-dr4-poc/analyze.py")
poc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(poc)


def rows(name):
    lines = (EV / name).read_text().splitlines()
    return [json.loads(x) for x in lines[1:]]


def null_sets() -> dict[str, list[dict]]:
    gauss = [d for r in rows("pilot-exp1-gaussian-null.jsonl") for d in r["draws"]]
    real = rows("pilot-exp2-real-null.jsonl")
    return {
        "gaussian_draws": [{"period": d["period"], "log10_fap": d["log10_fap"], "f": d["f_best"]} for d in gauss],
        "constant": [{"period": r["period"], "log10_fap": r["log10_fap"], "f": r["f_best"]} for r in real if r["sample"] == "constant"],
        "possible": [{"period": r["period"], "log10_fap": r["log10_fap"], "f": r["f_best"]} for r in real if r["sample"] == "unflagged"],
    }


def main() -> None:
    summary = json.loads((EV / "pilot-summary.json").read_text())
    prefs = summary["exp6"]["p_ref_list"]
    out = {"definition": __doc__.split("\n\n")[1].replace("\n", " "), "n_p_ref": len(prefs), "sets": {}}
    for name, curves in null_sets().items():
        res = {"n_curves": len(curves)}
        for t in (None, -2, -3):
            for off_comb in (False, True):
                ks = []
                for pref in prefs:
                    k = 0
                    for c in curves:
                        if c["period"] is None or poc.match_class(c["period"], pref) not in ("match", "harmonic"):
                            continue
                        if t is not None and not c["log10_fap"] <= t:
                            continue
                        if off_comb and poc.scan_flags(c["f"])["near_precession_comb"]:
                            continue
                        k += 1
                    ks.append(k)
                kmax = max(ks)
                res[f"T={t}" + (",off_comb" if off_comb else "")] = {
                    "k_total_pairs": sum(ks),
                    "k_max_over_p_ref": kmax,
                    "p_ref_with_k_gt_0": sum(k > 0 for k in ks),
                    "upper95_one_sided_at_k_max": round(clopper_pearson_upper(kmax, len(curves)), 6),
                    "upper95_one_sided_at_k0": round(clopper_pearson_upper(0, len(curves)), 6),
                }
        out["sets"][name] = res
    out["note"] = ("gaussian_draws are 5 draws per source on the same times; they are counted as separate "
                   "trials, which is optimistic if draws on one time sampling are correlated.")
    (EV / "pilot-joint-events.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
