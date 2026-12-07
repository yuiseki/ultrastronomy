#!/usr/bin/env python3
"""plan.md: Gaia DR4 on the 5,095 catalogued positive controls (tiers A and B of evidence/yield-controls.jsonl).

Stages:
  gaia     one batched G epoch read and one batched SpuriousSignal read; periods2.best_period on G (PoC row
           filters); match (2 %) or harmonic (P_ref/2, 2 P_ref) of p_ref_d; log10 FAP; comb; B0, SA, SB
           (gaia_alias); category. evidence/evaluation.jsonl (judgements, derived numbers, diagnostic threshold
           bins and present/missing flags only) and the full copy tmp/cache/<study>/evaluation-full.jsonl.
  summary  E1 and E2 for all controls (adoption) and for rotation (reported): one-sided 95 % Clopper-Pearson
           (ultrastronomy.binomial) and a cluster bootstrap over the 20 Gaia regions (10,000 resamples, seed
           20261212, 5th percentile), the smaller bound used; categories per method; SA rejection reasons; the
           plan's stratified tables for all, rotation, tier A and tier B; design effect. evidence/summary.json

`periods2` unchanged. Credit: the catalogues' authors and VizieR; ESA/Gaia/DPAC.
"""

from __future__ import annotations

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ultrastronomy import data_paths, gaia_dr4, periods, periods2
from ultrastronomy.binomial import clopper_pearson_lower
from ultrastronomy.gaia_alias import SRule, alias_baseline, alias_s, on_comb

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
SEED = 20261212
N_BOOT = 10_000
MATCH_TOL = 0.02
T_FAP = -3.0
JD_OFFSET = gaia_dr4.TIME_ZERO_BJD
RULES = {"SA": SRule(4.0, 0.3, 3.0, missing_astro_ok=True), "SB": SRule(7.206, 0.3, 3.0, missing_astro_ok=True)}
DIAG = ["phot_g_scanangle_sig24", "phot_g_corr_ipd", "phot_g_corr_exf", "astro_scanangle_sig35"]
EPOCH_COLS = ["g_obs_time", "g_flux", "g_n_obs", "g_mag"]
WORKERS = 4


def cache_file(name: str) -> Path:
    p = data_paths.repo_tmp_dir() / "cache" / HERE.name / name
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def regions20() -> list[str]:
    return gaia_dr4._local_regions(gaia_dr4.default_root(), gaia_dr4.EPOCH)


def load_controls() -> list[dict]:
    rows = [json.loads(x) for x in (EVIDENCE / "yield-controls.jsonl").read_text().splitlines() if x.strip()]
    return [r for r in rows if r.get("tier") in ("A", "B")]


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
    if len(m):
        m = m - np.median(m)
    gm = gm[np.isfinite(gm)]
    return t, m, (float(np.median(gm)) if len(gm) else None)


def diag_bins(d: dict | None) -> dict:
    d = d or {}
    s24, ipd, exf, s35 = (d.get(k) for k in DIAG)
    return {"sig24": "missing" if s24 is None else ("<=4" if s24 <= 4 else ("4-7.206" if s24 <= 7.206 else ">7.206")),
            "abs_corr_ipd": "missing" if ipd is None else ("<=0.3" if abs(ipd) <= 0.3 else ">0.3"),
            "abs_corr_exf": "missing" if exf is None else ("<=0.3" if abs(exf) <= 0.3 else ">0.3"),
            "astro_sig35": "missing" if s35 is None else ("<=3" if s35 <= 3 else ">3")}


def sa_reasons(d: dict | None) -> list[str]:
    r = RULES["SA"]
    if not d:
        return ["no_spurious_signal_row"]
    s24, ipd, exf, s35 = (d.get(k) for k in DIAG)
    out = []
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


def _init():
    periods.THREADS = 1


def search(item):
    sid, t, m = item
    return sid, periods2.best_period(t, m)


def stage_gaia() -> None:
    t0 = time.time()
    ctl = load_controls()
    ids = [c["gaia_dr4_source_id"] for c in ctl]
    regs = regions20()
    t1 = time.time()
    lcs = {int(d["source_id"]): d for d in gaia_dr4.epoch_photometry(ids, columns=EPOCH_COLS)}
    t_ep = time.time() - t1
    diag = {}
    for row in gaia_dr4.query_by_source_ids("SpuriousSignal", ids, columns=DIAG):
        diag[int(row["source_id"])] = {k: (None if row[k] is None or (isinstance(row[k], float) and math.isnan(row[k])) else float(row[k]))
                                       for k in DIAG}
    print(f"epochs of {len(lcs)} in {t_ep:.0f}s; diagnostics of {len(diag)}; {time.time()-t0:.0f}s", flush=True)
    series = {}
    for c in ctl:
        sid = c["gaia_dr4_source_id"]
        series[sid] = g_series(lcs[sid]) if sid in lcs else (np.array([]), np.array([]), None)
    t2 = time.time()
    with Pool(WORKERS, initializer=_init) as pool:
        res = dict(pool.map(search, [(s, v[0], v[1]) for s, v in series.items()], chunksize=20))
    t_search = time.time() - t2
    pub, full = [], []
    for c in ctl:
        sid = c["gaia_dr4_source_id"]
        t, m, med_g = series[sid]
        r = res[sid]
        d = diag.get(sid)
        rec = {"gaia_dr4_source_id": sid, "tier": c["tier"], "type": c["type"], "families": c["families"],
               "p_ref_d": c["p_ref_d"], "region": gaia_dr4.region_of(sid, regs), "n_g": int(len(t)),
               "median_g": None if med_g is None else round(med_g, 3)}
        if r is None:
            rec.update(period=None, log10_fap=None, f_best=None, outcome="none", on_comb=None,
                       alias={"B0": None, "SA": None, "SB": None}, category="not_redetected")
        else:
            f = 1.0 / r["period"]
            out = classify(r["period"], c["p_ref_d"])
            red = out in ("match", "harmonic") and r["log10_fap"] <= T_FAP
            oc = on_comb(f)
            rec.update(period=r["period"], log10_fap=r["log10_fap"], f_best=round(f, 7), outcome=out, on_comb=oc,
                       alias={"B0": alias_baseline(f), **{k: alias_s(f, d, rule) for k, rule in RULES.items()}},
                       category="not_redetected" if not red else ("redetected_off_comb" if not oc else "redetected_on_comb"))
        rec["rule_accepts"] = {k: rule.accepts(d) for k, rule in RULES.items()}
        rec["sa_rejection_reasons"] = [] if rec["rule_accepts"]["SA"] else sa_reasons(d)
        rec["diagnostic_bins"] = diag_bins(d)
        rec["diagnostics_present"] = {k: (d or {}).get(k) is not None for k in DIAG}
        rec["spurious_signal_row"] = d is not None
        pub.append(rec)
        full.append({**rec, "diagnostics": d})
    head = {"credit": "catalogue authors and VizieR; ESA/Gaia/DPAC", "definition": __doc__,
            "note": "no raw Gaia catalogue values: diagnostics only as threshold bins and present/missing flags; "
                    "full copy under tmp/cache/2026-12-08-gaia-dr4-alias-positive-controls/",
            "timing_s": {"epoch_read": round(t_ep, 1), "search": round(t_search, 1), "total": round(time.time() - t0, 1)}}
    (EVIDENCE / "evaluation.jsonl").write_text("\n".join([json.dumps({"header": head})] + [json.dumps(x) for x in pub]) + "\n")
    cache_file("evaluation-full.jsonl").write_text("\n".join(json.dumps(x) for x in full) + "\n")
    print(f"evaluated {len(pub)}; {head['timing_s']}")


# --- summary ------------------------------------------------------------------------------------


def boot_lower(kc: np.ndarray, nc: np.ndarray) -> float | None:
    c = len(nc)
    if c == 0:
        return None
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, c, size=(N_BOOT, c))
    w = np.zeros((N_BOOT, c))
    for j in range(c):
        w[:, j] = (idx == j).sum(axis=1)
    kk, nn = w @ kc, w @ nc
    frac = np.where(nn > 0, kk / np.maximum(nn, 1), np.nan)
    return float(np.nanpercentile(frac, 5))


def bound_block(rows, pred, min_n, threshold) -> dict:
    n = len(rows)
    k = sum(1 for r in rows if pred(r))
    out = {"k": k, "N": n, "min_N": min_n, "threshold_lower": threshold}
    if n == 0:
        return {**out, "evaluable": False, "pass": False, "reason": "N = 0"}
    cp = clopper_pearson_lower(k, n, 0.05)
    cl = sorted({r["region"] for r in rows})
    kc = np.array([sum(1 for r in rows if r["region"] == c and pred(r)) for c in cl], float)
    nc = np.array([sum(1 for r in rows if r["region"] == c) for c in cl], float)
    bt = boot_lower(kc, nc)
    p = k / n
    lower = min(cp, bt) if bt is not None else cp
    out.update(rate=p, cp_lower=cp, bootstrap_lower_p5=bt, n_regions=len(cl), lower_used=lower,
               design_effect_width_ratio=((p - bt) / (p - cp)) if (bt is not None and p > cp) else None)
    if out["design_effect_width_ratio"] is not None:
        out["design_effect_width_ratio_squared"] = out["design_effect_width_ratio"] ** 2
    out["evaluable"] = n >= min_n
    out["pass"] = bool(out["evaluable"] and lower >= threshold)
    if not out["evaluable"]:
        out["reason"] = f"N = {n} < {min_n}: not evaluable, not met"
    return out


def e_blocks(rows) -> dict:
    on = [r for r in rows if r["category"] == "redetected_on_comb"]
    return {"E1": bound_block(on, lambda r: not r["alias"]["SA"], 100, 0.30),
            "E2": bound_block(rows, lambda r: r["category"] != "not_redetected" and not r["alias"]["SA"], 300, 0.10),
            "SB_E1_like": bound_block(on, lambda r: not r["alias"]["SB"], 100, 0.30),
            "SB_E2_like": bound_block(rows, lambda r: r["category"] != "not_redetected" and not r["alias"]["SB"], 300, 0.10)}


def counts(rows) -> dict:
    b = {"n": len(rows), "not_redetected": 0, "redetected_off_comb": 0, "redetected_on_comb": 0,
         "on_comb_SA_accepted": 0, "on_comb_SB_accepted": 0, "kept_B0": 0, "kept_SA": 0, "kept_SB": 0,
         "match": 0, "harmonic": 0}
    for r in rows:
        b[r["category"]] += 1
        if r["category"] != "not_redetected":
            b[r["outcome"]] += 1
            for m in ("B0", "SA", "SB"):
                b[f"kept_{m}"] += not r["alias"][m]
        if r["category"] == "redetected_on_comb":
            b["on_comb_SA_accepted"] += not r["alias"]["SA"]
            b["on_comb_SB_accepted"] += not r["alias"]["SB"]
    return b


def band(v, edges, labels):
    if v is None:
        return "missing"
    for (lo, hi), lab in zip(zip(edges[:-1], edges[1:]), labels):
        if lo <= v < hi:
            return lab
    return "other"


STRATA = {
    "p_ref_band_d": lambda r: band(r["p_ref_d"], [8, 15, 25.7, 34.6, 60, 100.0001], ["8-15", "15-25.7", "25.7-34.6", "34.6-60", "60-100"]),
    "type": lambda r: r["type"],
    "family": lambda r: "+".join(sorted(r["families"])),
    "median_g": lambda r: band(r["median_g"], [-99, 13, 15, 17, 99], ["<13", "13-15", "15-17", ">=17"]),
    "g_epochs": lambda r: band(r["n_g"], [0, 50, 70, 90, 10**6], ["<50", "50-70", "70-90", ">=90"]),
    "diag_sig24": lambda r: r["diagnostic_bins"]["sig24"],
    "diag_abs_corr_ipd": lambda r: r["diagnostic_bins"]["abs_corr_ipd"],
    "diag_abs_corr_exf": lambda r: r["diagnostic_bins"]["abs_corr_exf"],
    "diag_astro_sig35": lambda r: r["diagnostic_bins"]["astro_sig35"],
    "region": lambda r: r["region"],
}


def tables(rows) -> dict:
    out = {}
    for name, f in STRATA.items():
        g = {}
        for r in rows:
            g.setdefault(str(f(r)), []).append(r)
        out[name] = {k: counts(v) for k, v in sorted(g.items())}
    return out


def reasons(rows) -> dict:
    out = {"n_on_comb_rejected_by_SA": 0, "by_reason": {}, "by_combination": {}}
    for r in rows:
        if r["category"] == "redetected_on_comb" and r["alias"]["SA"]:
            out["n_on_comb_rejected_by_SA"] += 1
            for x in r["sa_rejection_reasons"]:
                out["by_reason"][x] = out["by_reason"].get(x, 0) + 1
            key = "+".join(r["sa_rejection_reasons"]) or "?"
            out["by_combination"][key] = out["by_combination"].get(key, 0) + 1
    return out


def stage_summary() -> None:
    _, *rows = [json.loads(x) for x in (EVIDENCE / "evaluation.jsonl").read_text().splitlines() if x.strip()]
    groups = {"all": rows, "rotation": [r for r in rows if r["type"] == "rotation"],
              "tier_A": [r for r in rows if r["tier"] == "A"], "tier_B": [r for r in rows if r["tier"] == "B"]}
    out = {"credit": "catalogue authors and VizieR; ESA/Gaia/DPAC", "alpha": 0.05, "bootstrap": f"{N_BOOT} resamples over Gaia regions, seed {SEED}, 5th percentile",
           "N": {k: len(v) for k, v in groups.items()},
           "n_with_ge_50_g_epochs": sum(1 for r in rows if r["n_g"] >= 50),
           "n_without_result": sum(1 for r in rows if r["period"] is None),
           "n_spurious_signal_row": sum(1 for r in rows if r["spurious_signal_row"]),
           "E_all": e_blocks(groups["all"]), "E_rotation": e_blocks(groups["rotation"]),
           "E_tier_A": e_blocks(groups["tier_A"]), "E_tier_B": e_blocks(groups["tier_B"])}
    a = out["E_all"]
    rot = out["E_rotation"]
    adopted = bool(a["E1"]["pass"] and a["E2"]["pass"])
    out["adoption"] = {"E1_pass": a["E1"]["pass"], "E2_pass": a["E2"]["pass"], "SA_formally_adopted": adopted,
                       "rotation_E1": "met" if rot["E1"]["pass"] else ("not evaluable" if not rot["E1"]["evaluable"] else "not met"),
                       "rotation_E2": "met" if rot["E2"]["pass"] else ("not evaluable" if not rot["E2"]["evaluable"] else "not met"),
                       "note": ("adopted; not established for rotational variables" if adopted and not rot["E1"]["pass"]
                                else ("adopted, rotation E1 also met" if adopted else "not adopted; adoption stays deferred"))}
    out["categories"] = {k: counts(v) for k, v in groups.items()}
    out["sa_rejection_reasons"] = {k: reasons(v) for k, v in groups.items()}
    out["stratified"] = {k: tables(v) for k, v in groups.items()}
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
