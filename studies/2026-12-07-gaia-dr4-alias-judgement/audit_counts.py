"""Audit before the alias mission: match vs harmonic, strata, diagnostic coverage.

Reads only data already used (validation nulls, re-evaluation objects) and local catalogue
tables. Writes evidence/audit-counts.json.

1. q(P_ref) at T = -3 off the comb, from the validation nulls, split into match only,
   harmonic only and either (the rule's union), with one-sided 95 % Clopper-Pearson bounds.
2. Regions of the 109 candidate counterparts, against the regions of the validation nulls.
3. Coverage of SpuriousSignal (scan-angle and systematics diagnostics) for the validation
   null sources.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from ultrastronomy import gaia_dr4
from ultrastronomy.binomial import clopper_pearson_upper as cp

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "2026-12-07-gaia-dr4-periods2-evaluation"
REEV = HERE.parent / "2026-12-07-gaia-dr4-candidate-reevaluation"
REGIONS = json.loads((HERE.parent / "2026-12-07-gaia-dr4-local-store/regions.json").read_text())["regions"]
_spec = importlib.util.spec_from_file_location("poc", HERE.parent / "2026-12-07-gaia-dr4-poc/analyze.py")
poc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(poc)


def main() -> None:
    pref = json.loads((EVAL / "evidence/pilot-summary.json").read_text())["exp6"]["p_ref_list"]
    lines = [json.loads(x) for x in (EVAL / "evidence/validation-null.jsonl").read_text().splitlines()[1:]]
    sets = {
        "gaussian": [r["gaussian"] for r in lines if r["sample"] == "constant"],
        "constant": [r["constant"] for r in lines if r["sample"] == "constant"],
        "possible": [next(v for v in r.values() if isinstance(v, dict) and "log10_fap" in v)
                     for r in lines if r["sample"] == "possible"],
    }
    split = {}
    for kind in ("match", "harmonic", "either"):
        qs = []
        for p in pref:
            bounds = []
            for v in sets.values():
                k = 0
                for c in v:
                    if not c["period"] or c["log10_fap"] > -3 or poc.scan_flags(c["f_best"])["near_precession_comb"]:
                        continue
                    mc = poc.match_class(c["period"], p)
                    k += (mc == kind) if kind != "either" else (mc != "no match")
                bounds.append(cp(k, len(v)))
            qs.append(max(bounds))
        split[kind] = {"n_p_ref_q_le_1e-3": sum(q <= 1e-3 for q in qs), "q_max": max(qs),
                       "q_median": sorted(qs)[len(qs) // 2]}

    objs = json.loads((REEV / "evidence/objects.json").read_text())
    cand_regions = {}
    for o in objs:
        prim = [s for s, g in (o.get("gaia_catalogue") or {}).items() if g.get("role") == "primary"]
        if prim:
            r = gaia_dr4.region_of(int(prim[0]), REGIONS)
            cand_regions[r] = cand_regions.get(r, 0) + 1
    null_regions = {}
    for r in lines:
        g = gaia_dr4.region_of(r["source_id"], REGIONS)
        null_regions.setdefault(g, {"constant": 0, "possible": 0})[r["sample"]] += 1

    ids = [r["source_id"] for r in lines]
    ss = gaia_dr4.query_by_source_ids("SpuriousSignal", ids, columns=["phot_g_scanangle_sig24", "phot_g_corr_ipd", "phot_g_corr_exf"])
    have = {r["source_id"]: r for r in ss}
    cov = {}
    for s in ("constant", "possible"):
        sid = [r["source_id"] for r in lines if r["sample"] == s]
        cov[s] = {"n": len(sid), "with_row": sum(x in have for x in sid),
                  "with_sig24": sum(x in have and have[x]["phot_g_scanangle_sig24"] is not None for x in sid)}

    out = {"definition": __doc__, "q_at_-3_split": split, "candidate_regions": cand_regions,
           "null_regions": null_regions, "spurious_signal_coverage": cov}
    (HERE / "evidence/audit-counts.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "definition"}, indent=1))


if __name__ == "__main__":
    main()
