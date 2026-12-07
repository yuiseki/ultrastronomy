#!/usr/bin/env python3
"""Stages 2-5 of plan.md: Gaia on the ZTF-established controls, E1 and E2, the interval check, and the
stratified tables; also the bootstrap re-analysis of the alias mission's final evaluation from its committed
evidence.

Reads evidence/controls.jsonl (controls.py). For each control: G epoch photometry (PoC row filters),
periods2.best_period, match (2 %) or harmonic (P/2, 2P) of P_ZTF, log10 FAP, the comb flag, the four
SpuriousSignal diagnostics, the judgements of B0, SA, SB (gaia_alias), the category. Bounds: one-sided 95 %
Clopper-Pearson (ultrastronomy.binomial) and a cluster bootstrap over the 15 ZTF partitions (10,000 resamples,
seed 20261211, 5th percentile); the smaller lower bound is used.

Writes evidence/evaluation.jsonl (judgements and derived numbers; no raw Gaia catalogue values: diagnostics
appear only as threshold bins and class membership only as counts in the summary) and evidence/summary.json.
The full per-control values go to tmp/cache/<study>/evaluation-full.jsonl. Credit: ZTF (Caltech/IPAC), ESA/Gaia/DPAC.
"""

from __future__ import annotations

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import math
import sys
from pathlib import Path

import numpy as np

from ultrastronomy import data_paths, gaia_dr4, periods2
from ultrastronomy.binomial import clopper_pearson_lower, clopper_pearson_upper
from ultrastronomy.gaia_alias import SRule, alias_baseline, alias_s, on_comb

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
ALIAS = HERE.parent / "2026-12-07-gaia-dr4-alias-judgement" / "evidence"
P_REF_SRC = HERE.parent / "2026-12-07-gaia-dr4-periods2-evaluation" / "evidence" / "pilot-summary.json"
SEED = 20261211
N_BOOT = 10_000
MATCH_TOL = 0.02
T_FAP = -3.0
RULES = {"SA": SRule(4.0, 0.3, 3.0, missing_astro_ok=True), "SB": SRule(7.206, 0.3, 3.0, missing_astro_ok=True)}
DIAG = ["phot_g_scanangle_sig24", "phot_g_corr_ipd", "phot_g_corr_exf", "astro_scanangle_sig35"]
CLASS_TABLES = ["VariEclipsingBinary", "VariRrlyrae", "VariCepheid", "VariLongPeriodVariable",
                "VariRotationModulation", "VariShortTimescale"]
JD_OFFSET = gaia_dr4.TIME_ZERO_BJD


def cache(name: str) -> Path:
    return data_paths.study_untracked_file(EVIDENCE, name)


def read_jsonl(p: Path):
    lines = [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
    return lines[0]["header"], lines[1:]


def classify(p: float, ref: float) -> str:
    if abs(p / ref - 1) <= MATCH_TOL:
        return "match"
    if abs(p / (ref / 2) - 1) <= MATCH_TOL or abs(p / (2 * ref) - 1) <= MATCH_TOL:
        return "harmonic"
    return "other"


def g_series(lc: dict):
    t = np.array([np.nan if x is None else x for x in lc["g_obs_time"]], float)
    f = np.array([np.nan if x is None else x for x in lc["g_flux"]], float)
    n = np.array([0 if x is None else x for x in lc["g_n_obs"]], float)
    gm = np.array([np.nan if x is None else x for x in lc["g_mag"]], float)
    ok = np.isfinite(t) & np.isfinite(f) & (f > 0) & (n > 0)
    t, f, gm = t[ok] + JD_OFFSET, f[ok], gm[ok]
    m = -2.5 * np.log10(f)
    m = m - np.median(m) if len(m) else m
    gm = gm[np.isfinite(gm)]
    return t, m, (float(np.median(gm)) if len(gm) else None)


def diag_bins(d: dict | None) -> dict:
    def b(v, edges, labels):
        if v is None:
            return "missing"
        for e, lab in zip(edges, labels):
            if v <= e:
                return lab
        return labels[-1]
    d = d or {}
    s24, ipd, exf, s35 = (d.get(k) for k in DIAG)
    return {"sig24": b(s24, [4, 7.206], ["<=4", "4-7.206", ">7.206"]),
            "abs_corr_ipd": "missing" if ipd is None else ("<=0.3" if abs(ipd) <= 0.3 else ">0.3"),
            "abs_corr_exf": "missing" if exf is None else ("<=0.3" if abs(exf) <= 0.3 else ">0.3"),
            "astro_sig35": b(s35, [3], ["<=3", ">3"])}


def sa_reasons(d: dict | None) -> list[str]:
    """Which of SA's conditions fail (missing photometric values count; a missing astrometric value passes)."""
    r = RULES["SA"]
    if not d:
        return ["no_spurious_signal_row"]
    out = []
    s24, ipd, exf, s35 = (d.get(k) for k in DIAG)
    for name, v, ok in (("phot_g_scanangle_sig24", s24, lambda x: x <= r.sig24_max),
                        ("phot_g_corr_ipd", ipd, lambda x: abs(x) <= r.corr_max),
                        ("phot_g_corr_exf", exf, lambda x: abs(x) <= r.corr_max)):
        if v is None:
            out.append(name + ":missing")
        elif not ok(v):
            out.append(name)
    if s35 is not None and s35 > r.astro_sig35_max:
        out.append("astro_scanangle_sig35")
    return out


def stage_gaia() -> None:
    hdr, recs = read_jsonl(EVIDENCE / "controls.jsonl")
    ctl = [r for r in recs if r["is_control"]]
    ids = [r["gaia"]["gaia_source_id"] for r in ctl]
    lcs = {int(d["source_id"]): d for d in gaia_dr4.epoch_photometry(ids, columns=["g_obs_time", "g_flux", "g_n_obs", "g_mag"])}
    diag = {}
    for row in gaia_dr4.query_by_source_ids("SpuriousSignal", ids, columns=DIAG):
        diag[int(row["source_id"])] = {k: (None if row[k] is None or (isinstance(row[k], float) and math.isnan(row[k])) else float(row[k])) for k in DIAG}
    flags = {int(r["source_id"]): r for r in gaia_dr4.query_by_source_ids(
        "All-source/AllSourceFlags", ids, columns=["phot_variable_flag", "phot_variable_best_class"])}
    member = {t: set() for t in CLASS_TABLES}
    for t in CLASS_TABLES:
        try:
            member[t] = {int(r["source_id"]) for r in gaia_dr4.query_by_source_ids(f"Variability/{t}", ids, columns=["source_id"])}
        except gaia_dr4.NotInStore as exc:  # ids outside the table's local regions: looked up region by region
            ok_ids = []
            regions = gaia_dr4._local_regions(gaia_dr4.default_root(), f"Variability/{t}")
            ok_ids = [s for s in ids if gaia_dr4.region_of(s, regions) is not None]
            member[t] = {int(r["source_id"]) for r in gaia_dr4.query_by_source_ids(f"Variability/{t}", ok_ids, columns=["source_id"])}
            member[t + "_not_covered"] = set(ids) - set(ok_ids)
            print(t, "partly outside local regions:", str(exc)[:120])
    full, pub = [], []
    for c in ctl:
        sid = c["gaia"]["gaia_source_id"]
        t, m, med_g = g_series(lcs[sid])
        r = periods2.best_period(t, m)
        d = diag.get(sid)
        rec = {"objectid": c["objectid"], "gaia_source_id": sid, "npix": c["npix"], "p_ztf": c["p_ztf"],
               "r_semi_amplitude_mag": c["r_semi_amplitude_mag"], "n_g_gaia": int(len(t)),
               "median_g": None if med_g is None else round(med_g, 3)}
        if r is None:
            rec.update(period=None, log10_fap=None, outcome="none", on_comb=None, category="not_redetected",
                       alias={"B0": None, "SA": None, "SB": None})
        else:
            f = 1.0 / r["period"]
            out = classify(r["period"], c["p_ztf"])
            red = out in ("match", "harmonic") and r["log10_fap"] <= T_FAP
            oc = on_comb(f)
            rec.update(period=r["period"], log10_fap=r["log10_fap"], f_best=round(f, 7), outcome=out, on_comb=oc,
                       alias={"B0": alias_baseline(f), **{k: alias_s(f, d, rule) for k, rule in RULES.items()}},
                       category="not_redetected" if not red else ("redetected_off_comb" if not oc else "redetected_on_comb"))
        rec["rule_accepts"] = {k: rule.accepts(d) for k, rule in RULES.items()}
        rec["sa_rejection_reasons"] = sa_reasons(d) if not rec["rule_accepts"]["SA"] else []
        rec["diagnostic_bins"] = diag_bins(d)
        rec["diagnostics_present"] = {k: (d or {}).get(k) is not None for k in DIAG}
        rec["in_class_table"] = {t: sid in member[t] for t in CLASS_TABLES}
        pub.append(rec)
        fl = flags.get(sid, {})
        full.append({**rec, "diagnostics": d, "phot_variable_flag": fl.get("phot_variable_flag"),
                     "phot_variable_best_class": fl.get("phot_variable_best_class")})
    cache("evaluation-full.jsonl").write_text("\n".join(json.dumps(x) for x in full) + "\n")
    head = {"credit": "ZTF (Caltech/IPAC); ESA/Gaia/DPAC", "definition": __doc__,
            "note": "no raw Gaia catalogue values: diagnostics as threshold bins, class membership as booleans; "
                    "phot_variable_best_class only as counts in summary.json"}
    (EVIDENCE / "evaluation.jsonl").write_text("\n".join([json.dumps({"header": head})] + [json.dumps(x) for x in pub]) + "\n")
    print(f"evaluated {len(pub)} controls")


# --- bounds -------------------------------------------------------------------------------------


def boot_lower(k_by_cluster: np.ndarray, n_by_cluster: np.ndarray, q: float = 5.0, seed: int = SEED) -> float | None:
    rng = np.random.default_rng(seed)
    c = len(n_by_cluster)
    if c == 0:
        return None
    idx = rng.integers(0, c, size=(N_BOOT, c))
    w = np.zeros((N_BOOT, c))
    for j in range(c):
        w[:, j] = (idx == j).sum(axis=1)
    kk, nn = w @ k_by_cluster, w @ n_by_cluster
    frac = np.where(nn > 0, kk / np.maximum(nn, 1), np.nan)
    return float(np.nanpercentile(frac, q))


def cluster_counts(rows, key, pred):
    cl = sorted({r[key] for r in rows})
    k = np.array([sum(1 for r in rows if r[key] == c and pred(r)) for c in cl], float)
    n = np.array([sum(1 for r in rows if r[key] == c) for c in cl], float)
    return cl, k, n


def bound_block(rows, pred, min_n, threshold):
    n = len(rows)
    k = sum(1 for r in rows if pred(r))
    out = {"k": k, "N": n, "min_N": min_n, "threshold_lower": threshold}
    if n == 0:
        return {**out, "evaluable": False, "pass": False, "reason": "N = 0"}
    cp = clopper_pearson_lower(k, n, 0.05)
    cl, kc, nc = cluster_counts(rows, "npix", pred)
    bt = boot_lower(kc, nc)
    lower = min(cp, bt) if bt is not None else cp
    p = k / n
    out.update(rate=p, cp_lower=cp, bootstrap_lower_p5=bt, n_clusters=len(cl), lower_used=lower,
               width_ratio_bootstrap_over_cp=((p - bt) / (p - cp)) if bt is not None and p > cp else None)
    out["evaluable"] = n >= min_n
    out["pass"] = bool(out["evaluable"] and lower >= threshold)
    if not out["evaluable"]:
        out["reason"] = f"N = {n} < {min_n}: not evaluable, not met"
    return out


# --- re-analysis of the final evaluation --------------------------------------------------------


def reanalyse_final() -> dict:
    _, injs = read_jsonl(ALIAS / "final-injections.jsonl")
    _, nulls = read_jsonl(ALIAS / "final-nulls.jsonl")
    orig = json.loads((ALIAS / "final-summary.json").read_text())["conditions"]
    prefs = json.loads(P_REF_SRC.read_text())["exp6"]["p_ref_list"]
    rng = np.random.default_rng(SEED)
    H = len(injs)
    alpha_pct = 100 * (0.05 / 3)

    def passes(r, m):
        return r["log10_fap"] is not None and r["log10_fap"] <= T_FAP and not r["alias"][m]

    out = {"note": "the original result stands as recorded; this is a check of its intervals",
           "bootstrap": f"{N_BOOT} resamples, seed {SEED}; hosts for conditions 1-2, regions for 3-5; "
                        f"percentiles at 5/95 (this plan) and at {alpha_pct:.3f}/{100-alpha_pct:.3f} (the original alpha 0.05/3)"}
    hidx = rng.integers(0, H, size=(N_BOOT, H))
    wh = np.bincount((np.arange(N_BOOT)[:, None] * H + hidx).ravel(), minlength=N_BOOT * H).reshape(N_BOOT, H)
    for m in ("B0", "SA", "SB"):
        rec_long = np.array([sum(1 for i in h["injections"] if i["kind"] == "long" and i["outcome"] == "match" and passes(i, m)) for h in injs], float)
        n_long = np.array([sum(1 for i in h["injections"] if i["kind"] == "long") for h in injs], float)
        lost = np.array([sum(1 for i in h["injections"] if i["kind"] == "short" and i["outcome"] == "match"
                             and passes(i, "B0") and not passes(i, m)) for h in injs], float)
        n_short = np.array([sum(1 for i in h["injections"] if i["kind"] == "short") for h in injs], float)
        f1 = (wh @ rec_long) / (wh @ n_long)
        f2 = (wh @ lost) / (wh @ n_short)
        o1, o2 = orig[m]["1_long_recovery"], orig[m]["2_short_loss"]
        out[m] = {"1_long_recovery": {"rate": o1["rate"], "original_cp_lower": o1["lower"],
                                      "bootstrap_lower_p5": float(np.percentile(f1, 5)),
                                      "bootstrap_lower_alpha": float(np.percentile(f1, alpha_pct)),
                                      "holds_bootstrap_alpha": bool(np.percentile(f1, alpha_pct) >= 0.20)},
                  "2_short_loss": {"k": o2["k"], "original_cp_upper": o2["upper"],
                                   "bootstrap_upper_p95": float(np.percentile(f2, 95)),
                                   "bootstrap_upper_alpha": float(np.percentile(f2, 100 - alpha_pct)),
                                   "holds_bootstrap_alpha": bool(np.percentile(f2, 100 - alpha_pct) <= 0.02)}}
    # regions
    sets = {"gaussian": [(n["region"], n["gaussian"]) for n in nulls if n["sample"] == "pooled_constant"],
            "constant": [(n["region"], n["result"]) for n in nulls if n["sample"] == "pooled_constant"],
            "possible": [(n["region"], n["result"]) for n in nulls if n["sample"] == "pooled_possible"],
            "stratum_constant": [(n["region"], n["result"]) for n in nulls if n["sample"] == "stratum_constant"],
            "stratum_possible": [(n["region"], n["result"]) for n in nulls if n["sample"] == "stratum_possible"]}
    regions = sorted({r for v in sets.values() for r, _ in v})
    R = len(regions)
    ridx = rng.integers(0, R, size=(N_BOOT, R))
    wr = np.bincount((np.arange(N_BOOT)[:, None] * R + ridx).ravel(), minlength=N_BOOT * R).reshape(N_BOOT, R)
    rpos = {r: i for i, r in enumerate(regions)}

    def per_region(v, pred):
        k = np.zeros(R)
        n = np.zeros(R)
        for reg, r in v:
            n[rpos[reg]] += 1
            k[rpos[reg]] += pred(r)
        return k, n

    for m in ("B0", "SA", "SB"):
        c3 = {}
        for sn in ("gaussian", "constant", "possible"):
            k, n = per_region(sets[sn], lambda r: passes(r, m) and r["alias"]["B0"])
            fr = (wr @ k) / np.maximum(wr @ n, 1)
            o = orig[m]["3_false_positives"][sn]
            c3[sn] = {"k": o["k"], "original_cp_upper": o["upper"], "bootstrap_upper_p95": float(np.percentile(fr, 95)),
                      "bootstrap_upper_alpha": float(np.percentile(fr, 100 - alpha_pct)),
                      "holds_bootstrap_alpha": bool(np.percentile(fr, 100 - alpha_pct) <= 1e-3)}
        out[m]["3_false_positives"] = c3
        for cname, group in (("4_q_pooled", ("gaussian", "constant", "possible")), ("5_q_stratum_01122", ("stratum_constant", "stratum_possible"))):
            qs = []
            for pr in prefs:
                ups = []
                for sn in group:
                    k, n = per_region(sets[sn], lambda r: passes(r, m) and classify(r["period"], pr) != "other")
                    fr = (wr @ k) / np.maximum(wr @ n, 1)
                    present = n > 0
                    ups.append(float(np.percentile(fr[(wr[:, present].sum(axis=1) > 0)], 100 - alpha_pct)))
                qs.append(max(ups))
            n_ok = sum(q <= 1e-3 for q in qs)
            out[m][cname] = {"original_n_p_ref_q_le_1e-3": orig[m][cname]["n_p_ref_q_le_1e-3"],
                             "bootstrap_n_p_ref_q_le_1e-3": n_ok, "holds_bootstrap_alpha": n_ok >= 100,
                             "n_regions_in_sets": {sn: int(len({r for r, _ in sets[sn]})) for sn in group}}
    out["caveats"] = ["a bootstrap over clusters gives 0 for every P_ref and set with no event at all, so it cannot bound "
                      "zero counts the way Clopper-Pearson does; the stratum sets lie in one region (01122), so their "
                      "region bootstrap has a single cluster and returns the point estimate"]
    return out


# --- summary ------------------------------------------------------------------------------------


def strat_tables(rows, flags_full):
    def cat(r):
        c = r["category"]
        if c == "redetected_on_comb":
            return c
        return c

    def tab(keyf):
        t = {}
        for r in rows:
            k = keyf(r)
            b = t.setdefault(str(k), {"n": 0, "not_redetected": 0, "redetected_off_comb": 0, "redetected_on_comb": 0,
                                      "on_comb_SA_accepted": 0, "on_comb_SB_accepted": 0,
                                      "kept_by_B0": 0, "kept_by_SA": 0, "kept_by_SB": 0})
            b["n"] += 1
            b[r["category"]] += 1
            if r["category"] == "redetected_on_comb":
                b["on_comb_SA_accepted"] += not r["alias"]["SA"]
                b["on_comb_SB_accepted"] += not r["alias"]["SB"]
            if r["category"] != "not_redetected":
                for m in ("B0", "SA", "SB"):
                    b[f"kept_by_{m}"] += not r["alias"][m]
        return dict(sorted(t.items()))

    def band(v, edges, labels):
        if v is None:
            return "missing"
        for (lo, hi), lab in zip(zip(edges[:-1], edges[1:]), labels):
            if lo <= v < hi:
                return lab
        return "other"

    out = {
        "phot_variable_best_class": tab(lambda r: flags_full[r["gaia_source_id"]].get("phot_variable_best_class")),
        "phot_variable_flag": tab(lambda r: flags_full[r["gaia_source_id"]].get("phot_variable_flag")),
        "class_tables": tab(lambda r: "+".join(t for t, v in r["in_class_table"].items() if v) or "none"),
        "p_ztf_band_d": tab(lambda r: band(r["p_ztf"], [8, 15, 25.7, 34.6, 60, 100.0001], ["8-15", "15-25.7", "25.7-34.6", "34.6-60", "60-100"])),
        "r_semi_amplitude_mag": tab(lambda r: band(r["r_semi_amplitude_mag"], [0, 0.02, 0.05, 0.1, 0.3, 1e9], ["<0.02", "0.02-0.05", "0.05-0.1", "0.1-0.3", ">0.3"])),
        "median_g": tab(lambda r: band(r["median_g"], [0, 15, 17, 19, 99], ["<15", "15-17", "17-19", ">=19"])),
        "gaia_g_points": tab(lambda r: band(r["n_g_gaia"], [50, 70, 90, 10**6], ["50-70", "70-90", ">=90"])),
    }
    for k in ("sig24", "abs_corr_ipd", "abs_corr_exf", "astro_sig35"):
        out["diag_" + k] = tab(lambda r, k=k: r["diagnostic_bins"][k])
    return out


def stage_summary() -> None:
    chdr, crecs = read_jsonl(EVIDENCE / "controls.jsonl")
    _, rows = read_jsonl(EVIDENCE / "evaluation.jsonl")
    full = {r["gaia_source_id"]: r for r in (json.loads(x) for x in cache("evaluation-full.jsonl").read_text().splitlines() if x.strip())}
    cats = {}
    for r in rows:
        cats[r["category"]] = cats.get(r["category"], 0) + 1
    on = [r for r in rows if r["category"] == "redetected_on_comb"]
    per_method = {}
    for m in ("B0", "SA", "SB"):
        per_method[m] = {"redetected_off_comb_kept": sum(1 for r in rows if r["category"] == "redetected_off_comb" and not r["alias"][m]),
                         "redetected_on_comb_accepted": sum(1 for r in on if not r["alias"][m]),
                         "redetected_on_comb_rejected": sum(1 for r in on if r["alias"][m]),
                         "not_redetected": cats.get("not_redetected", 0)}
    reasons = {}
    for r in on:
        if r["alias"]["SA"]:
            for x in r["sa_rejection_reasons"]:
                reasons[x] = reasons.get(x, 0) + 1
    E1 = bound_block(on, lambda r: not r["alias"]["SA"], 100, 0.30)
    E2 = bound_block(rows, lambda r: r["category"] != "not_redetected" and not r["alias"]["SA"], 300, 0.10)
    sb = {"E1_like": bound_block(on, lambda r: not r["alias"]["SB"], 100, 0.30),
          "E2_like": bound_block(rows, lambda r: r["category"] != "not_redetected" and not r["alias"]["SB"], 300, 0.10)}
    out = {"credit": "ZTF (Caltech/IPAC); ESA/Gaia/DPAC",
           "controls": {k: chdr[k] for k in ("n_pool", "n_excluded_near_candidates", "n_screened", "stop_reason",
                                             "n_established", "n_controls", "established_outcomes",
                                             "stage_stops_over_all_chunks_processed")},
           "N_controls_evaluated": len(rows), "categories": cats, "per_method": per_method,
           "outcome_counts": {o: sum(1 for r in rows if r["outcome"] == o) for o in ("match", "harmonic", "other", "none")},
           "sa_rejection_reasons_on_comb": reasons,
           "E1": E1, "E2": E2, "SB_reported_only": sb,
           "adoption": {"E1_pass": E1["pass"], "E2_pass": E2["pass"],
                        "SA_formally_adopted": bool(E1["pass"] and E2["pass"]),
                        "rule": "SA adopted for independent support only if E1 and E2 both hold; not evaluable is not met"},
           "final_evaluation_reanalysis": reanalyse_final(),
           "stratified": strat_tables(rows, full)}
    (EVIDENCE / "summary.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "stratified"}, indent=1))


if __name__ == "__main__":
    st = sys.argv[1]
    if st == "gaia":
        stage_gaia()
    elif st == "summary":
        stage_summary()
    else:
        raise SystemExit("stage: gaia | summary")
