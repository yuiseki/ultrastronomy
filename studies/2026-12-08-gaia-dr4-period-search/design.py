#!/usr/bin/env python3
"""Phase 1 (design, exploratory) of plan.md: P2, G0 and G0s on data already used.

Data: the 5,095 positive controls (tiers A and B of
studies/2026-12-08-gaia-dr4-alias-positive-controls/evidence/yield-controls.jsonl), the validation nulls
(validation-null.jsonl: constant, possible, and the Gaussian draws regenerated from their seeds) and the main
injections (main-m3-injection.jsonl, regenerated from their seeds) of studies/2026-12-07-gaia-dr4-periods2-evaluation.
One batched epoch read for all of them; one batched SpuriousSignal read for the controls.

Methods: P2 = periods2.best_period; G0 = periods_gaia.G0; G0s = periods_gaia.Variant("G0s", spin_half_width=0.01).
Neither module is changed. Row filters and robust scatter: the periods2 evaluation's pilot.py.

Stages: read | search | summary. Outputs evidence/design-*.json(l) (bins, judgements and derived numbers only)
and full copies under tmp/cache/2026-12-08-gaia-dr4-period-search/. Credit: ESA/Gaia/DPAC; catalogue authors, VizieR.
"""

from __future__ import annotations

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import math
import pickle
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "2026-12-07-gaia-dr4-periods2-evaluation"
CTRL = HERE.parent / "2026-12-08-gaia-dr4-alias-positive-controls"
sys.path.insert(0, str(EVAL))
import pilot  # noqa: E402

import numpy as np  # noqa: E402

from ultrastronomy import data_paths, gaia_dr4, periods, periods2, periods_gaia  # noqa: E402
from ultrastronomy.binomial import clopper_pearson_upper  # noqa: E402
from ultrastronomy.gaia_alias import COMB, SRule, alias_baseline, alias_s, on_comb  # noqa: E402

EVIDENCE = HERE / "evidence"
G0S = periods_gaia.Variant("G0s", spin_half_width=0.01)
METHODS = ["P2", "G0", "G0s"]
TS = [-2.0, -3.0, -4.0, -5.0]
SA = SRule(4.0, 0.3, 3.0, missing_astro_ok=True)
DIAG = ["phot_g_scanangle_sig24", "phot_g_corr_ipd", "phot_g_corr_exf", "astro_scanangle_sig35"]
EPOCH_COLS = ["g_obs_time", "g_flux", "g_n_obs", "g_mag"]
MATCH_TOL = 0.02
ALPHA_Q = 0.05 / 3
YEAR = 365.25
WORKERS = 4
WINDOW_FREQS = {"spin_4": 4.0, "spin_8": 8.0, "year": 1 / YEAR, "day_1": 1.0, "moon": 1 / 29.530589,
                "precession_63d": 1 / 63.0, "precession_2x": 2 / 63.0, "fov_13.5": 13.5}


def cache(name: str) -> Path:
    p = data_paths.repo_tmp_dir() / "cache" / HERE.name / name
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def read_jsonl(p: Path):
    lines = [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
    return lines[0]["header"], lines[1:]


def classify(p: float, ref: float) -> str:
    if abs(p / ref - 1) <= MATCH_TOL:
        return "match"
    if abs(p / (ref / 2) - 1) <= MATCH_TOL or abs(p / (2 * ref) - 1) <= MATCH_TOL:
        return "harmonic"
    return "other"


# --- read ---------------------------------------------------------------------------------------


def stage_read() -> None:
    t0 = time.time()
    ctl = [json.loads(x) for x in (CTRL / "evidence/yield-controls.jsonl").read_text().splitlines() if x.strip()]
    ctl = [c for c in ctl if c.get("tier") in ("A", "B")]
    _, nulls = read_jsonl(EVAL / "evidence/validation-null.jsonl")
    _, injs = read_jsonl(EVAL / "evidence/main-m3-injection.jsonl")
    ids = sorted({c["gaia_dr4_source_id"] for c in ctl} | {n["source_id"] for n in nulls} | {h["source_id"] for h in injs})
    t1 = time.time()
    lcs = {int(d["source_id"]): d for d in gaia_dr4.epoch_photometry(ids, columns=EPOCH_COLS)}
    t_ep = time.time() - t1
    cids = [c["gaia_dr4_source_id"] for c in ctl]
    diag = {}
    for r in gaia_dr4.query_by_source_ids("SpuriousSignal", cids, columns=DIAG):
        diag[int(r["source_id"])] = {k: (None if r[k] is None or (isinstance(r[k], float) and math.isnan(r[k])) else float(r[k])) for k in DIAG}
    with cache("design-input.pkl").open("wb") as fh:
        pickle.dump({"controls": ctl, "nulls": nulls, "injections": injs, "lcs": lcs, "diag": diag}, fh)
    print(f"read {len(lcs)} of {len(ids)} light curves in {t_ep:.0f}s; diagnostics {len(diag)}; total {time.time()-t0:.0f}s")


# --- search (workers) ---------------------------------------------------------------------------


def _init():
    periods.THREADS = 1


def run_methods(t, cols):
    out = {}
    p2 = periods2.best_periods(t, cols)
    out["P2"] = [None if r is None else {"period": r["period"], "log10_fap": r["log10_fap"]} for r in p2]
    for name, var in (("G0", periods_gaia.G0), ("G0s", G0S)):
        rr = periods_gaia.best_periods(t, cols, var)
        out[name] = [None if r is None else {"period": r["period"], "log10_fap": r["log10_fap"]} for r in rr]
    return out


def window(t, freqs):
    ph = 2 * np.pi * np.outer(freqs, t)
    return (np.abs(np.exp(1j * ph).sum(axis=1)) ** 2) / len(t) ** 2


def peak_rank(t, m, f_ref):
    """Rank of the highest local peak within 2 % of f_ref (or its double/half) among all local peaks, G0 grid."""
    span = float(np.ptp(t))
    freqs = periods_gaia.frequency_grid(span, periods_gaia.G0)
    pw = periods.lomb_scargle(t, m - m.mean(), freqs)
    peaks = np.flatnonzero((pw[1:-1] > pw[:-2]) & (pw[1:-1] >= pw[2:])) + 1
    best = None
    for f in (f_ref, 2 * f_ref, f_ref / 2):
        sel = peaks[np.abs(freqs[peaks] / f - 1) <= MATCH_TOL]
        if len(sel):
            v = float(pw[sel].max())
            best = v if best is None else max(best, v)
    if best is None:
        return None
    return int(1 + np.sum(pw[peaks] > best))


def work(item):
    kind = item["kind"]
    t, m = item["t"], item["m"]
    if kind == "control":
        r = run_methods(t, [m])
        f_ref = 1.0 / item["p_ref"]
        rng = np.random.default_rng(12345)
        base = window(t, rng.uniform(0.01, 10, 200))
        comb = np.array(COMB)
        w = {k: float(v) for k, v in zip(WINDOW_FREQS, window(t, np.array(list(WINDOW_FREQS.values()))))}
        w["comb_median"] = float(np.median(window(t, comb)))
        w["comb_max"] = float(np.max(window(t, comb)))
        w["random_median"] = float(np.median(base))
        return {"kind": kind, "sid": item["sid"], "res": {k: v[0] for k, v in r.items()},
                "peak_rank_ref": peak_rank(t, m, f_ref), "window": w, "span": float(np.ptp(t))}
    if kind == "null":
        cols = [m] if item["noise"] is None else [m, item["noise"]]
        r = run_methods(t, cols)
        return {"kind": kind, "sid": item["sid"], "set": item["set"], "res": r, "span": float(np.ptp(t))}
    cols = item["cols"]
    r = run_methods(t, cols)
    return {"kind": kind, "sid": item["sid"], "res": r}


def stage_search() -> None:
    t0 = time.time()
    with cache("design-input.pkl").open("rb") as fh:
        D = pickle.load(fh)
    lcs = D["lcs"]
    items = []
    for c in D["controls"]:
        sid = c["gaia_dr4_source_id"]
        t, m, ok = pilot.band_series(lcs[sid], "g")
        items.append({"kind": "control", "sid": sid, "t": t, "m": m, "p_ref": c["p_ref_d"]})
    for n in D["nulls"]:
        sid = n["source_id"]
        t, m, ok = pilot.band_series(lcs[sid], "g")
        noise = None
        if n["sample"] == "constant":
            ent = n["gaussian"]["seed_entropy"]
            noise = np.random.default_rng(np.random.SeedSequence(ent)).normal(0.0, pilot.robust_scatter(m), size=len(t))
        items.append({"kind": "null", "sid": sid, "set": n["sample"], "t": t, "m": m, "noise": noise})
    inj_meta = {}
    for h in D["injections"]:
        sid = h["source_id"]
        t, m, ok = pilot.band_series(lcs[sid], "g")
        rng = np.random.default_rng(np.random.SeedSequence(h["seed_entropy"]))
        P = np.exp(rng.uniform(math.log(0.1), math.log(100.0), 5))
        A = np.exp(rng.uniform(math.log(0.005), math.log(0.3), 5))
        ph = rng.uniform(0, 2 * math.pi, 5)
        assert all(abs(round(float(P[k]), 6) - h["injections"][k]["p_inj"]) < 1e-6 for k in range(5)), sid
        cols = m[None, :] + A[:, None] * np.sin(2 * math.pi * t[None, :] / P[:, None] + ph[:, None])
        items.append({"kind": "injection", "sid": sid, "t": t, "m": m, "cols": cols})
        inj_meta[sid] = [{"p_inj": float(P[k]), "amp_over_scatter": h["injections"][k]["amp_over_scatter"]} for k in range(5)]
    print(f"{len(items)} items prepared in {time.time()-t0:.0f}s", flush=True)
    t1 = time.time()
    with Pool(WORKERS, initializer=_init) as pool:
        res = pool.map(work, items, chunksize=25)
    t_s = time.time() - t1
    with cache("design-search.pkl").open("wb") as fh:
        pickle.dump({"results": res, "inj_meta": inj_meta, "seconds": t_s}, fh)
    print(f"search of {len(items)} items in {t_s:.0f}s")


# --- summary ------------------------------------------------------------------------------------


def band(v, edges, labels):
    if v is None:
        return "missing"
    for (lo, hi), lab in zip(zip(edges[:-1], edges[1:]), labels):
        if lo <= v < hi:
            return lab
    return "other"


PREF_BANDS = ([8, 15, 25.7, 34.6, 60, 100.0001], ["8-15", "15-25.7", "25.7-34.6", "34.6-60", "60-100"])


def redet(r, pref, T):
    return r is not None and r["log10_fap"] <= T and classify(r["period"], pref) != "other"


def fail_place(f, f_ref, span):
    tol = max(0.02 * f_ref, 2.0 / (3 * span))
    for mult, lab in ((1, ""), (2, "2f_ref "), (0.5, "f_ref/2 ")):
        fr = f_ref * mult
        for k in (1, 2):
            if abs(f - abs(fr + k / YEAR)) <= tol or abs(f - abs(fr - k / YEAR)) <= tol:
                return "yearly_alias_of_" + lab + "f_ref"
    for k in (1, 2):
        for s in (+1, -1):
            if abs(f - abs(4 * k + s * f_ref)) <= tol:
                return "spin_alias_of_f_ref"
    if any(abs(f - 4 * k) <= 0.01 for k in (1, 2)):
        return "spin_4_8"
    if on_comb(f):
        if any(abs(f - abs(f_ref + s * c)) <= tol for c in COMB for s in (1, -1)):
            return "comb_and_f_ref_pm_comb"
        return "precession_comb"
    if any(abs(f - abs(f_ref + s * c)) <= tol for c in COMB for s in (1, -1)):
        return "f_ref_pm_comb"
    if f < 0.02:
        return "low_frequency_lt_0.02"
    return "other"


def stage_summary() -> None:
    with cache("design-input.pkl").open("rb") as fh:
        D = pickle.load(fh)
    with cache("design-search.pkl").open("rb") as fh:
        S = pickle.load(fh)
    res = S["results"]
    ctl = {c["gaia_dr4_source_id"]: c for c in D["controls"]}
    diag = D["diag"]
    lcs = D["lcs"]
    out = {"credit": "ESA/Gaia/DPAC; catalogue authors and VizieR", "exploratory": True,
           "search_seconds": round(S["seconds"], 1), "methods": {"P2": "periods2.best_period",
           "G0": "periods_gaia G0", "G0s": "periods_gaia Variant('G0s', spin_half_width=0.01)"}}
    # ---------------- nulls: reproduction check, false alarms, q, T_M
    nres = [r for r in res if r["kind"] == "null"]
    _, vrecs = read_jsonl(EVAL / "evidence/validation-null.jsonl")
    vmap = {(v["sample"], v["source_id"]): v for v in vrecs}
    mism = 0
    sets = {"gaussian": {m: [] for m in METHODS}, "constant": {m: [] for m in METHODS}, "possible": {m: [] for m in METHODS}}
    for r in nres:
        v = vmap[(r["set"], r["sid"])]
        if r["set"] == "constant":
            for m in METHODS:
                sets["constant"][m].append(r["res"][m][0])
                sets["gaussian"][m].append(r["res"][m][1])
            mism += (r["res"]["P2"][0]["period"] != v["constant"]["period"]) + (r["res"]["P2"][1]["period"] != v["gaussian"]["period"])
        else:
            for m in METHODS:
                sets["possible"][m].append(r["res"][m][0])
            mism += r["res"]["P2"][0]["period"] != v["possible"]["period"]
    out["null_reproduction_P2_vs_committed_validation_period_mismatches"] = int(mism)
    prefs = json.loads((EVAL / "evidence/pilot-summary.json").read_text())["exp6"]["p_ref_list"]

    def b0ok(r):
        return not alias_baseline(1.0 / r["period"])

    fa = {}
    for sn, per in sets.items():
        fa[sn] = {}
        for m in METHODS:
            v = per[m]
            n = len(v)
            row = {"N": n}
            for T in TS:
                k = sum(1 for r in v if r["log10_fap"] <= T)
                ko = sum(1 for r in v if r["log10_fap"] <= T and b0ok(r))
                row[f"{T:g}"] = {"k": k, "rate": k / n, "k_off_comb": ko, "upper_off_comb_alpha_0.05/3": clopper_pearson_upper(ko, n, ALPHA_Q)}
            fa[sn][m] = row
    out["null_false_alarms"] = fa
    qsum, tm = {}, {}
    q_detail = {}
    for m in METHODS:
        qsum[m] = {}
        for T in TS:
            qs = []
            worst = []
            for pr in prefs:
                ups, ks = [], {}
                for sn in sets:
                    v = sets[sn][m]
                    k = sum(1 for r in v if r["log10_fap"] <= T and b0ok(r) and classify(r["period"], pr) != "other")
                    ks[sn] = k
                    ups.append(clopper_pearson_upper(k, len(v), ALPHA_Q))
                qs.append(max(ups))
                worst.append({"p_ref": pr, "q": max(ups), "k": ks})
            n_ok = sum(q <= 1e-3 for q in qs)
            qsum[m][f"{T:g}"] = {"n_p_ref_q_le_1e-3": n_ok, "worst": sorted(worst, key=lambda x: -x["q"])[:5]}
        tm[m] = next((T for T in TS if qsum[m][f"{T:g}"]["n_p_ref_q_le_1e-3"] >= 100), None)
    out["q_after_B0"] = qsum
    out["T_M"] = tm
    # ---------------- controls
    cres = [r for r in res if r["kind"] == "control"]
    rows = []
    for r in cres:
        c = ctl[r["sid"]]
        lc = lcs[r["sid"]]
        t, m, ok = pilot.band_series(lc, "g")
        d = diag.get(r["sid"])
        row = {"sid": r["sid"], "type": c["type"], "tier": c["tier"], "p_ref": c["p_ref_d"], "n": int(len(t)),
               "median_g": pilot.median_g(lc, ok), "robust_scatter": pilot.robust_scatter(m),
               "res": r["res"], "peak_rank_ref": r["peak_rank_ref"], "window": r["window"], "span": r["span"],
               "sa_accepts": SA.accepts(d)}
        rows.append(row)
    TYPE = lambda x: x["type"] if x["type"] in ("rotation", "semiregular_long", "eclipsing") else "other"  # noqa: E731
    strata = {"type": TYPE, "p_ref_band": lambda x: band(x["p_ref"], *PREF_BANDS), "tier": lambda x: x["tier"],
              "median_g": lambda x: band(x["median_g"], [-99, 13, 15, 17, 99], ["<13", "13-15", "15-17", ">=17"]),
              "g_epochs": lambda x: band(x["n"], [0, 70, 90, 10**6], ["50-70", "70-90", ">=90"])}
    search = {}
    for m in METHODS:
        search[m] = {}
        for T in TS:
            blk = {"all": {"n": len(rows), "redetected": sum(redet(x["res"][m], x["p_ref"], T) for x in rows),
                           "match": sum(1 for x in rows if redet(x["res"][m], x["p_ref"], T) and classify(x["res"][m]["period"], x["p_ref"]) == "match")}}
            for sname, f in strata.items():
                tb = {}
                for x in rows:
                    k = str(f(x))
                    b = tb.setdefault(k, {"n": 0, "redetected": 0, "match": 0, "harmonic": 0})
                    b["n"] += 1
                    if redet(x["res"][m], x["p_ref"], T):
                        b["redetected"] += 1
                        b[classify(x["res"][m]["period"], x["p_ref"])] += 1
                blk[sname] = dict(sorted(tb.items()))
            search[m][f"{T:g}"] = blk
    out["controls_search_stage"] = search
    # paired vs P2 at -3
    paired = {}
    for m in ("G0", "G0s"):
        paired[m] = {}
        for T in TS:
            b = sum(1 for x in rows if redet(x["res"][m], x["p_ref"], T) and not redet(x["res"]["P2"], x["p_ref"], -3))
            c = sum(1 for x in rows if not redet(x["res"][m], x["p_ref"], T) and redet(x["res"]["P2"], x["p_ref"], -3))
            rot = [x for x in rows if x["type"] == "rotation"]
            br = sum(1 for x in rot if redet(x["res"][m], x["p_ref"], T) and not redet(x["res"]["P2"], x["p_ref"], -3))
            cr = sum(1 for x in rot if not redet(x["res"][m], x["p_ref"], T) and redet(x["res"]["P2"], x["p_ref"], -3))
            bands = {}
            for x in rows:
                k = band(x["p_ref"], *PREF_BANDS)
                bb = bands.setdefault(k, [0, 0])
                bb[0] += redet(x["res"][m], x["p_ref"], T) and not redet(x["res"]["P2"], x["p_ref"], -3)
                bb[1] += (not redet(x["res"][m], x["p_ref"], T)) and redet(x["res"]["P2"], x["p_ref"], -3)
            paired[m][f"{T:g}"] = {"b": b, "c": c, "gain_pp": 100 * (b - c) / len(rows), "rotation_b": br, "rotation_c": cr,
                                   "by_p_ref_band_b_c": dict(sorted(bands.items()))}
    out["paired_vs_P2_at_-3"] = paired
    # alias stage
    alias = {}
    for m in METHODS:
        alias[m] = {}
        for T in TS:
            red = [x for x in rows if redet(x["res"][m], x["p_ref"], T)]
            onc = [x for x in red if alias_baseline(1.0 / x["res"][m]["period"])]
            alias[m][f"{T:g}"] = {"redetected": len(red), "off_comb_kept_by_B0": len(red) - len(onc), "on_comb": len(onc),
                                  "on_comb_SA_accepts": sum(x["sa_accepts"] for x in onc),
                                  "kept_after_SA": len(red) - len(onc) + sum(x["sa_accepts"] for x in onc)}
    out["controls_alias_stage"] = alias
    # failure analysis: not re-detected by any method at -3
    fails = [x for x in rows if not any(redet(x["res"][m], x["p_ref"], -3) for m in METHODS)]
    place, ranks, scat = {}, {}, {}
    weak = 0
    for x in fails:
        r = x["res"]["G0"]
        f = 1.0 / r["period"]
        if classify(r["period"], x["p_ref"]) != "other":
            lab = "match_or_harmonic_but_fap_above_-3"
            weak += 1
        else:
            lab = fail_place(f, 1.0 / x["p_ref"], x["span"])
        place[lab] = place.get(lab, 0) + 1
        rk = x["peak_rank_ref"]
        rb = "no_peak_near_ref" if rk is None else band(rk, [1, 2, 3, 6, 21, 10**9], ["1", "2", "3-5", "6-20", ">20"])
        ranks[rb] = ranks.get(rb, 0) + 1
        sb = band(x["robust_scatter"], [0, 0.005, 0.01, 0.02, 0.05, 0.1, 99], ["<0.005", "0.005-0.01", "0.01-0.02", "0.02-0.05", "0.05-0.1", ">=0.1"])
        scat[sb] = scat.get(sb, 0) + 1
    succ = [x for x in rows if any(redet(x["res"][m], x["p_ref"], -3) for m in METHODS)]
    scat_s = {}
    for x in succ:
        sb = band(x["robust_scatter"], [0, 0.005, 0.01, 0.02, 0.05, 0.1, 99], ["<0.005", "0.005-0.01", "0.01-0.02", "0.02-0.05", "0.05-0.1", ">=0.1"])
        scat_s[sb] = scat_s.get(sb, 0) + 1
    by_type_place = {}
    for x in fails:
        r = x["res"]["G0"]
        lab = "match_or_harmonic_but_fap_above_-3" if classify(r["period"], x["p_ref"]) != "other" else fail_place(1.0 / r["period"], 1.0 / x["p_ref"], x["span"])
        tt = TYPE(x)
        by_type_place.setdefault(tt, {})
        by_type_place[tt][lab] = by_type_place[tt].get(lab, 0) + 1
    out["failure_analysis_not_redetected_by_any_method_at_-3"] = {
        "n": len(fails), "of": len(rows), "where_G0_best_period_lands": dict(sorted(place.items(), key=lambda kv: -kv[1])),
        "by_type": by_type_place,
        "rank_of_catalogue_period_peak_in_G0_periodogram": ranks,
        "robust_scatter_bins_failures": scat, "robust_scatter_bins_redetected": scat_s,
        "note": "places checked in order: yearly aliases (f_ref, 2f_ref, f_ref/2 +- 1 or 2/365.25), spin aliases (4k +- f_ref), "
                "spin 4/8, comb (with or without f_ref +- comb), f_ref +- comb, f < 0.02; tolerance max(2 % of f_ref, 2 grid steps)"}
    # window
    wk = list(rows[0]["window"].keys())
    out["spectral_window_median_over_controls"] = {k: float(np.median([x["window"][k] for x in rows])) for k in wk}
    out["spectral_window_note"] = "W(f) = |sum exp(2 pi i f t)|^2 / n^2 on each control's G times; random_median: median over 200 random f in 0.01-10"
    # injections at T_M
    ires = [r for r in res if r["kind"] == "injection"]
    meta = S["inj_meta"]
    inj = {}
    edges = [0.1, 0.3, 1, 3, 8, 20, 50, 100.0001]
    labels = ["0.1-0.3", "0.3-1", "1-3", "3-8", "8-20", "20-50", "50-100"]
    for m in METHODS:
        for T in sorted({-3.0, tm[m]} - {None}):
            tb = {}
            for r in ires:
                for k, mm in enumerate(meta[r["sid"]]):
                    x = r["res"][m][k]
                    b = tb.setdefault(band(mm["p_inj"], edges, labels), {"n": 0, "recovered": 0, "recovered_off_comb": 0, "harmonic": 0})
                    b["n"] += 1
                    if x is not None and x["log10_fap"] <= T:
                        cl = classify(x["period"], mm["p_inj"])
                        if cl == "match":
                            b["recovered"] += 1
                            b["recovered_off_comb"] += not alias_baseline(1.0 / x["period"])
                        elif cl == "harmonic":
                            b["harmonic"] += 1
            inj[f"{m}@{T:g}"] = dict(sorted(tb.items(), key=lambda kv: labels.index(kv[0]) if kv[0] in labels else 99))
    # short-period loss vs P2 at -3 (condition-5-like, design)
    short_loss = {}
    for m in ("G0", "G0s"):
        T = tm[m] if tm[m] is not None else -3.0
        c = 0
        n = 0
        for r in ires:
            for k, mm in enumerate(meta[r["sid"]]):
                if mm["p_inj"] >= 8:
                    continue
                n += 1
                p2 = r["res"]["P2"][k]
                x = r["res"][m][k]
                ok2 = p2 is not None and p2["log10_fap"] <= -3 and classify(p2["period"], mm["p_inj"]) == "match"
                okm = x is not None and x["log10_fap"] <= T and classify(x["period"], mm["p_inj"]) == "match"
                c += ok2 and not okm
        short_loss[m] = {"T": T, "c": c, "n_short": n}
    out["injections"] = {"recovery_by_band": inj, "short_loss_vs_P2_at_-3": short_loss}
    # stopping rule 1
    verdict = {}
    for m in ("G0", "G0s"):
        T = tm[m]
        if T is None:
            verdict[m] = {"met": False, "reason": "no T_M: q <= 1e-3 not reached for 100 P_ref at any T"}
            continue
        p = paired[m][f"{T:g}"]
        fa_ok = {sn: fa[sn][m][f"{T:g}"]["k_off_comb"] <= fa[sn]["P2"]["-3"]["k_off_comb"] for sn in sets}
        fa_raw_ok = {sn: fa[sn][m][f"{T:g}"]["k"] <= fa[sn]["P2"]["-3"]["k"] for sn in sets}
        verdict[m] = {"T_M": T, "gain_pp": p["gain_pp"], "gain_ge_2pp": p["gain_pp"] >= 2,
                      "false_alarm_after_B0_not_above_P2_at_-3": fa_ok, "false_alarm_raw_not_above_P2_at_-3": fa_raw_ok,
                      "met": bool(p["gain_pp"] >= 2 and all(fa_ok.values()))}
    out["stopping_rule_1"] = {"per_method": verdict, "met_by_any": any(v["met"] for v in verdict.values()),
                              "reading": "gain = (b - c)/N paired against P2 at -3 on the 5,095 controls; false alarms compared "
                                         "per design null set after B0 (as in adoption condition 3), raw counts also shown"}
    (EVIDENCE / "design-summary.json").write_text(json.dumps(out, indent=1) + "\n")
    # per-light-curve evidence: derived numbers and judgements only
    lines = [json.dumps({"header": {"credit": out["credit"], "note": "controls: per method period, log10 FAP, class vs p_ref, "
                                    "on comb; SA acceptance as a boolean; no Gaia catalogue values"}})]
    for x in rows:
        lines.append(json.dumps({"sid": x["sid"], "type": x["type"], "tier": x["tier"], "p_ref": x["p_ref"], "n": x["n"],
                                 "peak_rank_ref": x["peak_rank_ref"], "sa_accepts": x["sa_accepts"],
                                 **{m: None if x["res"][m] is None else {**x["res"][m], "class": classify(x["res"][m]["period"], x["p_ref"]),
                                                                         "on_comb": alias_baseline(1.0 / x["res"][m]["period"])} for m in METHODS}}))
    (EVIDENCE / "design-controls.jsonl").write_text("\n".join(lines) + "\n")
    nl = [json.dumps({"header": {"note": "validation nulls re-searched; Gaussian regenerated from the committed seeds"}})]
    for r in nres:
        nl.append(json.dumps({"sid": r["sid"], "set": r["set"], "res": r["res"]}))
    (EVIDENCE / "design-nulls.jsonl").write_text("\n".join(nl) + "\n")
    il = [json.dumps({"header": {"note": "main m3 injections regenerated from the committed seeds"}})]
    for r in ires:
        il.append(json.dumps({"sid": r["sid"], "p_inj": [round(mm["p_inj"], 6) for mm in meta[r["sid"]]], "res": r["res"]}))
    (EVIDENCE / "design-injections.jsonl").write_text("\n".join(il) + "\n")
    cache("design-controls-full.jsonl").write_text("\n".join(json.dumps({**{k: v for k, v in x.items()}, "diagnostics": diag.get(x["sid"])}) for x in rows) + "\n")
    show = {k: v for k, v in out.items() if k not in ("controls_search_stage",)}
    print(json.dumps(show, indent=1)[:60000])


if __name__ == "__main__":
    EVIDENCE.mkdir(exist_ok=True)
    st = sys.argv[1]
    {"read": stage_read, "search": stage_search, "summary": stage_summary}[st]()
