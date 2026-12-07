"""Phase 1 (exploratory): the adoption conditions of plan.md estimated on design data.

Design data (already used): validation nulls (10,000 each of gaussian, constant, possible) and
main-experiment injections (10,000 into 2,000 constant hosts). Same quantities as the final
evaluation, at log10 FAP <= -3, alpha = 0.05/3, for B0 and candidate S rules. This only guides
which rules go to the final evaluation; it decides nothing. Writes evidence/design-evaluate.json.
"""

from __future__ import annotations

import json
from pathlib import Path

from ultrastronomy import gaia_alias as ga
from ultrastronomy import gaia_dr4
from ultrastronomy.binomial import clopper_pearson_lower, clopper_pearson_upper

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "2026-12-07-gaia-dr4-periods2-evaluation"
A = 0.05 / 3
T = -3
COLS = ["phot_g_scanangle_sig24", "phot_g_corr_ipd", "phot_g_corr_exf", "astro_scanangle_sig35"]
RULES = {
    "S_strict": ga.SRule(4.0, 0.3, 3.0),
    "S_mid": ga.SRule(7.206, 0.3, 3.0),
    "S_loose": ga.SRule(7.206, 0.5, 4.0),
    "S_strict_astroopt": ga.SRule(4.0, 0.3, 3.0, missing_astro_ok=True),
    "S_mid_astroopt": ga.SRule(7.206, 0.3, 3.0, missing_astro_ok=True),
}


def match_class(p, pref):
    if abs(p / pref - 1) <= 0.02:
        return "match"
    if abs(p / (pref / 2) - 1) <= 0.02 or abs(p / (2 * pref) - 1) <= 0.02:
        return "harmonic"
    return "no match"


def main() -> None:
    pref = json.loads((EVAL / "evidence/pilot-summary.json").read_text())["exp6"]["p_ref_list"]
    nl = [json.loads(x) for x in (EVAL / "evidence/validation-null.jsonl").read_text().splitlines()[1:]]
    sets = {"gaussian": [], "constant": [], "possible": []}
    for r in nl:
        if r["sample"] == "constant":
            sets["gaussian"].append((r["source_id"], r["gaussian"]))
            sets["constant"].append((r["source_id"], r["constant"]))
        else:
            sets["possible"].append((r["source_id"], next(v for v in r.values() if isinstance(v, dict) and "log10_fap" in v)))
    inj = [json.loads(x) for x in (EVAL / "evidence/main-m3-injection.jsonl").read_text().splitlines()[1:]]
    ids = sorted({s for v in sets.values() for s, _ in v} | {r["source_id"] for r in inj})
    diag = {r["source_id"]: r for r in gaia_dr4.query_by_source_ids("SpuriousSignal", ids, columns=COLS)}

    def alias(name, f, sid):
        return ga.alias_baseline(f) if name == "B0" else ga.alias_s(f, diag.get(sid), RULES[name])

    out = {"definition": __doc__, "rules": {k: v.as_dict() for k, v in RULES.items()}, "methods": {}}
    for name in ["B0", *RULES]:
        res = {}
        # Condition 3: accepted by the method, rejected by B0, among log10 FAP <= T.
        for sname, v in sets.items():
            b = sum(1 for s, c in v if c["log10_fap"] <= T and ga.alias_baseline(c["f_best"]) and not alias(name, c["f_best"], s))
            res[f"c3_b_{sname}"] = b
            res[f"c3_upper_{sname}"] = round(clopper_pearson_upper(b, len(v), A), 6)
        # Condition 4: chance match per P_ref.
        npass = 0
        worst = []
        for p in pref:
            q = 0.0
            ks = []
            for sname, v in sets.items():
                k = sum(1 for s, c in v if c["period"] and c["log10_fap"] <= T and not alias(name, c["f_best"], s)
                        and match_class(c["period"], p) != "no match")
                ks.append(k)
                q = max(q, clopper_pearson_upper(k, len(v), A))
            npass += q <= 1e-3
            worst.append((q, p, ks))
        res["c4_n_p_ref_pass"] = npass
        res["c4_worst"] = [[round(q, 6), p, ks] for q, p, ks in sorted(worst, reverse=True)[:5]]
        # Conditions 1 and 2 on the main injections.
        long_n = long_k = short_n = short_lost = 0
        for r in inj:
            for j in r["injections"]:
                rec = j["outcome"] == "match" and j["log10_fap"] <= T
                ok_m = rec and not alias(name, j["f_best"], r["source_id"])
                ok_b = rec and not ga.alias_baseline(j["f_best"])
                if 8 <= j["p_inj"] <= 100:
                    long_n += 1
                    long_k += ok_m
                elif j["p_inj"] < 8:
                    short_n += 1
                    short_lost += ok_b and not ok_m
        res["c1_long_recovered"] = [long_k, long_n, round(clopper_pearson_lower(long_k, long_n, A), 4)]
        res["c2_short_lost"] = [short_lost, short_n, round(clopper_pearson_upper(short_lost, short_n, A), 6)]
        out["methods"][name] = res
    (HERE / "evidence/design-evaluate.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["methods"], indent=1))


if __name__ == "__main__":
    main()
