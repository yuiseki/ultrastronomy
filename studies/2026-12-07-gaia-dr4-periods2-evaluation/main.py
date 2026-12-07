#!/usr/bin/env python3
"""The main experiment of plan-main.md: M1-M4 and T* of the support rule.

Stages:
  select   hash prefix `main:`; constant (NON_VARIABLE, N 5000) and possible (POSSIBLE, N 2000); the first N
           with >= 50 filtered G rows (counted in DuckDB, checked again in Python), not in a pilot sample,
           not in the pilot's exclusion list; one batched epoch read. Writes evidence/main-samples.json and
           tmp/cache/<study>/main-epochs.pkl.
  run      M1, M2, M3 (periods2 calls), evidence/main-m*.jsonl
  summary  false-alarm tables, M3 recovery tables, M4 q(P_ref) and T*, evidence/main-summary.json

Row filters, magnitudes and the robust scatter are the pilot's (`pilot.py`, imported). The scanning-law
comb flag is the PoC's `scan_flags(f)["near_precession_comb"]` (studies/2026-12-07-gaia-dr4-poc/analyze.py,
loaded unchanged). `ultrastronomy.periods2` unchanged. Credit: ESA/Gaia/DPAC.
"""

from __future__ import annotations

import importlib.util
import json
import math
import pickle
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pilot  # noqa: E402  (sets the BLAS thread variables before numpy is imported)

import numpy as np  # noqa: E402

from ultrastronomy import gaia_dr4, periods2  # noqa: E402

_spec = importlib.util.spec_from_file_location("poc_analyze", HERE.parent / "2026-12-07-gaia-dr4-poc" / "analyze.py")
poc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(poc)

EVIDENCE = HERE / "evidence"
PREFIX = "main:"
N_CONST, N_POSS, N_INJ_SRC = 5000, 2000, 2000
N_DRAWS, N_INJ = 2, 5
SEED = 20261208
MIN_POINTS = pilot.MIN_POINTS
FAP_LEVELS = [-2.0, -3.0, -5.0, -10.0]
M4_T = [None, -2.0, -3.0]
Q_MAX = 1e-3
EPOCH_COLS = ["g_obs_time", "g_flux", "g_n_obs", "g_mag"]


def on_comb(f: float) -> bool:
    return bool(poc.scan_flags(float(f))["near_precession_comb"])


# --- selection ----------------------------------------------------------------------------------


def ranked_counted(con, flag: str, depth: int, exclude: set[int]) -> list[tuple[int, str, int]]:
    """(source_id, hash, filtered G rows) of the first `depth` ids by hash with the flag, exclusions removed."""
    con.execute("DROP TABLE IF EXISTS pool")
    con.execute(
        "CREATE TEMP TABLE pool AS SELECT source_id, sha256(? || source_id::VARCHAR) AS hk FROM read_parquet(?) "
        "WHERE has_epoch_photometry AND phot_variable_flag = ? ORDER BY hk LIMIT ?",
        [PREFIX, pilot.files("All-source/AllSourceFlags"), flag, depth + len(exclude)])
    cnt = dict(con.execute(
        "SELECT e.source_id, count(*) FROM read_parquet(?) e SEMI JOIN pool p ON e.source_id = p.source_id "
        "WHERE isfinite(e.g_obs_time) AND isfinite(e.g_flux) AND e.g_flux > 0 AND e.g_n_obs > 0 GROUP BY e.source_id",
        [pilot.files(gaia_dr4.EPOCH)]).fetchall())
    rows = con.execute("SELECT source_id, hk FROM pool ORDER BY hk").fetchall()
    out = [(int(s), hk, int(cnt.get(s, 0))) for s, hk in rows if int(s) not in exclude]
    return out[:depth]


def stage_select() -> None:
    t0 = time.time()
    P = json.loads((EVIDENCE / "pilot-samples.json").read_text())
    pilot_ids = {p["source_id"] for v in P["samples"].values() for p in v}
    excl = set(P["exclusion"]["excluded_source_ids"])
    exclude = pilot_ids | excl
    con = pilot.connect()
    con.execute("SET preserve_insertion_order=false")
    for s in [int(r[0]) for r in con.execute("SELECT DISTINCT source_id FROM read_parquet(?) LIMIT 20",
                                               [pilot.files("All-source/AllSourceFlags")[-1:]]).fetchall()]:
        assert con.execute("SELECT sha256(? || ?::BIGINT::VARCHAR)", [PREFIX, s]).fetchone()[0] == \
            __import__("hashlib").sha256(f"{PREFIX}{s}".encode()).hexdigest()
    plan = {"constant": ("NON_VARIABLE", N_CONST, 9000), "possible": ("POSSIBLE", N_POSS, 6000)}
    picked, scan = {}, {}
    for name, (flag, n, depth) in plan.items():
        while True:
            ranked = ranked_counted(con, flag, depth, exclude)
            qual = [x for x in ranked if x[2] >= MIN_POINTS]
            if len(qual) >= int(n * 1.02) or len(ranked) < depth:
                break
            depth *= 2
        picked[name] = qual[:int(n * 1.02)]
        scan[name] = {"depth_ranked": len(ranked), "qualifying_in_depth": len(qual)}
        print(name, scan[name], f"{time.time()-t0:.0f}s", flush=True)
    all_ids = sorted({x[0] for v in picked.values() for x in v})
    t1 = time.time()
    lcs = {int(d["source_id"]): d for d in gaia_dr4.epoch_photometry(all_ids, columns=EPOCH_COLS)}
    t_epoch = time.time() - t1
    print(f"epoch rows of {len(lcs)} sources in {t_epoch:.0f}s", flush=True)
    samples = {}
    for name, (flag, n, _) in plan.items():
        chosen, mism = [], []
        for s, hk, k_sql in picked[name]:
            k = pilot.n_g_kept(lcs[s]) if s in lcs else 0
            if k != k_sql:
                mism.append({"source_id": s, "sql": k_sql, "python": k})
            if k >= MIN_POINTS:
                chosen.append({"source_id": s, "rank_hash": hk, "n_g_kept": k})
            if len(chosen) >= n:
                break
        assert len(chosen) == n, (name, len(chosen))
        samples[name] = chosen
        scan[name]["sql_python_row_count_mismatches"] = mism
        scan[name]["last_chosen_rank_hash"] = chosen[-1]["rank_hash"]
    samples["injection"] = [{"source_id": p["source_id"]} for p in samples["constant"][:N_INJ_SRC]]
    keep = {p["source_id"] for p in samples["constant"] + samples["possible"]}
    with pilot.cache("main-epochs.pkl").open("wb") as fh:
        pickle.dump({s: lcs[s] for s in keep}, fh)
    out = {"credit": "ESA/Gaia/DPAC (Gaia Collaboration et al. 2016b; 2026b)",
           "selection": {"rank": f"sha256('{PREFIX}' || source_id) ascending (hex)",
                         "qualifying": "flag as defined, has_epoch_photometry, >= 50 G rows after the PoC filters "
                                       "(counted in DuckDB, checked in Python), not in a pilot sample, not in the "
                                       "pilot's 5-arcsec exclusion list",
                         "n_excluded_pilot_ids": len(pilot_ids), "n_excluded_candidate_neighbours": len(excl),
                         "scan": scan},
           "epoch_read_seconds": round(t_epoch, 1), "samples": samples}
    (EVIDENCE / "main-samples.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"select done in {time.time()-t0:.0f}s")


# --- experiments --------------------------------------------------------------------------------


def series(lc):
    t, m, ok = pilot.band_series(lc, "g")
    return t, m, ok


def m1(S, lcs, timer):
    recs = []
    for s in S["constant"]:
        sid = s["source_id"]
        t, m, _ = series(lcs[sid])
        sig = pilot.robust_scatter(m)
        ent = [SEED, 1, sid & 0xFFFFFFFF, sid >> 32]
        cols = np.random.default_rng(np.random.SeedSequence(ent)).normal(0.0, sig, size=(N_DRAWS, len(t)))
        t0 = time.time()
        out = periods2.best_periods(t, cols)
        timer.append(time.time() - t0)
        draws = []
        for r in out:
            d = pilot.res(r)
            d["on_comb"] = on_comb(d["f_best"]) if d["f_best"] else None
            draws.append(d)
        recs.append({"source_id": sid, "n": int(len(t)), "span_d": round(float(np.ptp(t)), 2),
                     "robust_scatter": round(sig, 6), "seed_entropy": ent, "draws": draws})
    return recs


def m2(S, lcs, timer):
    recs = []
    for name in ("constant", "possible"):
        for s in S[name]:
            sid = s["source_id"]
            lc = lcs[sid]
            t, m, ok = series(lc)
            t0 = time.time()
            r = pilot.res(periods2.best_period(t, m))
            timer.append(time.time() - t0)
            recs.append({"sample": name, "source_id": sid, "n": int(len(t)), "span_d": round(float(np.ptp(t)), 2),
                         "median_g": pilot.median_g(lc, ok), "robust_scatter": round(pilot.robust_scatter(m), 6),
                         **r, "on_comb": on_comb(r["f_best"]) if r["f_best"] else None})
    return recs


def m3(S, lcs, timer):
    recs = []
    for s in S["injection"]:
        sid = s["source_id"]
        lc = lcs[sid]
        t, m, ok = series(lc)
        sig = pilot.robust_scatter(m)
        ent = [SEED, 3, sid & 0xFFFFFFFF, sid >> 32]
        rng = np.random.default_rng(np.random.SeedSequence(ent))
        Pp = np.exp(rng.uniform(math.log(pilot.INJ_P[0]), math.log(pilot.INJ_P[1]), N_INJ))
        A = np.exp(rng.uniform(math.log(pilot.INJ_A[0]), math.log(pilot.INJ_A[1]), N_INJ))
        ph = rng.uniform(0, 2 * math.pi, N_INJ)
        cols = m[None, :] + A[:, None] * np.sin(2 * math.pi * t[None, :] / Pp[:, None] + ph[:, None])
        t0 = time.time()
        out = periods2.best_periods(t, cols)
        timer.append(time.time() - t0)
        inj = []
        for k in range(N_INJ):
            r = pilot.res(out[k])
            inj.append({"p_inj": round(float(Pp[k]), 6), "amp_mag": round(float(A[k]), 6), "phase": round(float(ph[k]), 6),
                        "amp_over_scatter": round(float(A[k] / sig), 4) if sig > 0 else None,
                        "f_inj_masked_by_periods2": bool(periods2.masked(np.array([1 / Pp[k]]))[0]),
                        **r, "on_comb": on_comb(r["f_best"]) if r["f_best"] else None,
                        "outcome": pilot.classify(r["period"], float(Pp[k])) if r["period"] else "none"})
        recs.append({"source_id": sid, "n": int(len(t)), "median_g": pilot.median_g(lc, ok),
                     "robust_scatter": round(sig, 6), "seed_entropy": ent, "injections": inj})
    return recs


def stage_run(limit: int | None = None) -> None:
    S = json.loads((EVIDENCE / "main-samples.json").read_text())["samples"]
    if limit:
        S = {k: v[:limit] for k, v in S.items()}
    with pilot.cache("main-epochs.pkl").open("rb") as fh:
        lcs = pickle.load(fh)
    hdr = {"credit": "ESA/Gaia/DPAC", "search": "ultrastronomy.periods2.best_periods, unchanged",
           "rows": "finite time, finite positive flux, g_n_obs > 0; mag = -2.5 log10 flux, median subtracted",
           "comb_flag": "PoC analyze.scan_flags(f)['near_precession_comb']: within 0.002 d^-1 of (5.8 m + n)/365.25, |m|<=6, |n|<=10",
           "seed": SEED}
    jobs = {"m1": ("main-m1-gaussian-null.jsonl", m1, {"draws_per_source": N_DRAWS,
                   "rng": "default_rng(SeedSequence([seed, 1, sid & 0xffffffff, sid >> 32])).normal(0, 1.4826 MAD, (2, n))"}),
            "m2": ("main-m2-real-null.jsonl", m2, {}),
            "m3": ("main-m3-injection.jsonl", m3, {"per_source": N_INJ, "period_d_loguniform": pilot.INJ_P,
                   "semi_amplitude_mag_loguniform": pilot.INJ_A,
                   "rng": "default_rng(SeedSequence([seed, 3, sid & 0xffffffff, sid >> 32])): P (5), A (5), phase (5)"})}
    for key, (fname, fn, extra) in jobs.items():
        timer: list[float] = []
        t0 = time.time()
        recs = fn(S, lcs, timer)
        tm = {"wall_s": round(time.time() - t0, 1), "periods2_calls": len(timer), "periods2_s": round(sum(timer), 1)}
        print(key, tm, flush=True)
        if not limit:
            pilot.write_jsonl(EVIDENCE / fname, {**hdr, **extra, "timing": tm}, recs)


# --- summary ------------------------------------------------------------------------------------


def binom_cdf(k: int, n: int, p: float) -> float:
    if p <= 0:
        return 1.0
    if p >= 1:
        return 1.0 if k >= n else 0.0
    lp, lq = math.log(p), math.log1p(-p)
    terms = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq for i in range(k + 1)]
    mx = max(terms)
    return min(1.0, math.exp(mx) * sum(math.exp(x - mx) for x in terms))


def cp_upper(k: int, n: int, conf: float = 0.95, two_sided: bool = True) -> float:
    """Clopper-Pearson upper limit: p with P(X <= k | n, p) = alpha (alpha = (1-conf)/2 two-sided)."""
    if k >= n:
        return 1.0
    alpha = (1 - conf) / 2 if two_sided else (1 - conf)
    lo, hi = k / n, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if binom_cdf(k, n, mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def fap_rates(rows: list[dict]) -> dict:
    out = {"n": len(rows)}
    for lv in FAP_LEVELS:
        k = sum(1 for r in rows if r["log10_fap"] is not None and r["log10_fap"] <= lv)
        ko = sum(1 for r in rows if r["log10_fap"] is not None and r["log10_fap"] <= lv and not r["on_comb"])
        out[f"le_{lv:g}"] = {"k": k, "frac": round(k / len(rows), 5), "cp95_upper": round(cp_upper(k, len(rows)), 6),
                             "k_off_comb": ko, "frac_off_comb": round(ko / len(rows), 5)}
    out["on_comb_frac_all"] = round(sum(bool(r["on_comb"]) for r in rows) / len(rows), 5)
    return out


def rec_table(inj, key, edges):
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = [i for i in inj if i[key] is not None and lo <= i[key] < hi]
        n = len(sel)
        raw = sum(i["outcome"] in ("match", "harmonic") for i in sel)
        k = sum(i["outcome"] in ("match", "harmonic") and i["log10_fap"] is not None and i["log10_fap"] <= -2
                and not i["on_comb"] for i in sel)
        out.append({"bin": [lo, hi], "n": n, "recovered_fap_le_-2_off_comb": k, "frac": round(k / n, 4) if n else None,
                    "match_or_harmonic_any_fap": raw, "frac_any_fap": round(raw / n, 4) if n else None})
    return out


def stage_summary() -> None:
    P = json.loads((EVIDENCE / "pilot-samples.json").read_text())
    pos = P["exclusion"]["candidates"] + P["exclusion"]["without_position"]
    prefs = [(c["id"], float(c["period_r"])) for c in pos if c.get("period_r")]
    _, e1 = pilot.read_jsonl(EVIDENCE / "main-m1-gaussian-null.jsonl")
    _, e2 = pilot.read_jsonl(EVIDENCE / "main-m2-real-null.jsonl")
    _, e3 = pilot.read_jsonl(EVIDENCE / "main-m3-injection.jsonl")
    nulls = {"M1_gaussian": [d for r in e1 for d in r["draws"]],
             "M2_constant": [r for r in e2 if r["sample"] == "constant"],
             "M2_possible": [r for r in e2 if r["sample"] == "possible"]}
    out = {"credit": "ESA/Gaia/DPAC (Gaia Collaboration et al. 2016b; 2026b)",
           "n_null": {k: len(v) for k, v in nulls.items()},
           "n_null_without_result": {k: sum(1 for r in v if r["period"] is None) for k, v in nulls.items()},
           "false_alarm": {k: fap_rates(v) for k, v in nulls.items()}}
    # M3
    inj = [{**i, "n": r["n"], "median_g": r["median_g"]} for r in e3 for i in r["injections"]]
    ok = lambda i: i["outcome"] in ("match", "harmonic") and i["log10_fap"] is not None and i["log10_fap"] <= -2 and not i["on_comb"]  # noqa: E731
    out["M3"] = {"n_injections": len(inj),
                 "overall": {"recovered_fap_le_-2_off_comb": sum(ok(i) for i in inj),
                             "match": sum(i["outcome"] == "match" for i in inj),
                             "harmonic": sum(i["outcome"] == "harmonic" for i in inj),
                             "other": sum(i["outcome"] == "other" for i in inj),
                             "injected_f_masked": sum(i["f_inj_masked_by_periods2"] for i in inj)},
                 "by_amp_over_scatter": rec_table(inj, "amp_over_scatter", [0, 0.25, 0.5, 1, 2, 4, 8, 1e9]),
                 "by_median_g": rec_table(inj, "median_g", [0, 13, 15, 16, 17, 18, 19, 20, 30]),
                 "by_n_points": rec_table(inj, "n", [50, 60, 70, 80, 100, 150, 10000]),
                 "by_period_d": rec_table(inj, "p_inj", [0.1, 0.3, 1, 3, 10, 30, 100.0001])}
    out["M3"]["overall"]["frac"] = round(out["M3"]["overall"]["recovered_fap_le_-2_off_comb"] / len(inj), 4)
    # M4
    arrs = {}
    for k, v in nulls.items():
        arrs[k] = (np.array([np.nan if r["period"] is None else r["period"] for r in v]),
                   np.array([np.nan if r["log10_fap"] is None else r["log10_fap"] for r in v]),
                   np.array([bool(r["on_comb"]) for r in v]))
    per_ref = []
    for cid, pr in prefs:
        rec = {"id": cid, "p_ref": pr}
        for T in M4_T:
            tk = "none" if T is None else f"{T:g}"
            block = {}
            qs, qs1 = [], []
            for k, (Pa, Fa, Ca) in arrs.items():
                n = len(Pa)
                ratio = Pa / pr
                mh = (np.abs(ratio - 1) <= pilot.MATCH_TOL) | (np.abs(ratio / 0.5 - 1) <= pilot.MATCH_TOL) | (np.abs(ratio / 2 - 1) <= pilot.MATCH_TOL)
                sel = mh & ~Ca & np.isfinite(Pa)
                if T is not None:
                    sel &= Fa <= T
                kk = int(sel.sum())
                u2, u1 = cp_upper(kk, n), cp_upper(kk, n, two_sided=False)
                block[k] = {"k": kk, "n": n, "frac": kk / n, "cp95_upper": u2, "cp95_upper_one_sided": u1}
                qs.append(u2)
                qs1.append(u1)
            block["q"] = max(qs)
            block["q_one_sided"] = max(qs1)
            rec[tk] = block
        per_ref.append(rec)
    out["M4"] = {"p_ref_source": "the pilot's list: period_r of the 111 known_candidate_ids at 628b8b1",
                 "condition": "best period match or harmonic (2 %) of P_ref, log10 FAP <= T, not on the PoC comb",
                 "cp": "95 % Clopper-Pearson upper bound; 'cp95_upper' is the two-sided interval's upper end (0.975 quantile), "
                       "'cp95_upper_one_sided' the one-sided 95 % bound; q = max over the three null sets",
                 "per_ref": per_ref}
    summ = {}
    for T in M4_T:
        tk = "none" if T is None else f"{T:g}"
        q = [r[tk]["q"] for r in per_ref]
        q1 = [r[tk]["q_one_sided"] for r in per_ref]
        worst = sorted(per_ref, key=lambda r: -r[tk]["q"])[:8]
        summ[tk] = {"n_ref": len(q), "n_q_le_1e-3": int(sum(x <= Q_MAX for x in q)),
                    "frac_q_le_1e-3": round(sum(x <= Q_MAX for x in q) / len(q), 4),
                    "n_q_one_sided_le_1e-3": int(sum(x <= Q_MAX for x in q1)),
                    "q_min": min(q), "q_median": float(np.median(q)), "q_max": max(q),
                    "per_set_bound_at_k0": {k: cp_upper(0, len(v)) for k, v in nulls.items()},
                    "per_set_bound_at_k0_one_sided": {k: cp_upper(0, len(v), two_sided=False) for k, v in nulls.items()},
                    "worst": [{"id": r["id"], "p_ref": r["p_ref"], "q": r[tk]["q"],
                               "k": {k: r[tk][k]["k"] for k in nulls}} for r in worst]}
    out["M4"]["summary"] = summ
    f2 = summ["-2"]["frac_q_le_1e-3"]
    f3 = summ["-3"]["frac_q_le_1e-3"]
    t_star = -2 if f2 >= 0.9 else (-3 if f3 >= 0.9 else None)
    out["T_star"] = {"value": t_star, "usable": t_star is not None,
                     "rule": "T* = -2 if q <= 1e-3 for >= 90 % of the 111 P_ref at T = -2; else -3 if so at -3; else not usable",
                     "frac_q_le_1e-3_at_-2": f2, "frac_q_le_1e-3_at_-3": f3,
                     "same_with_one_sided_bounds": {"at_-2": summ["-2"]["n_q_one_sided_le_1e-3"] / len(prefs),
                                                    "at_-3": summ["-3"]["n_q_one_sided_le_1e-3"] / len(prefs)}}
    (EVIDENCE / "main-summary.json").write_text(json.dumps(out, indent=1) + "\n")
    show = {k: v for k, v in out.items() if k != "M4"}
    show["M4_summary"] = summ
    print(json.dumps(show, indent=1))


if __name__ == "__main__":
    st = sys.argv[1]
    if st == "select":
        stage_select()
    elif st == "run":
        stage_run(int(sys.argv[2]) if len(sys.argv) > 2 else None)
    elif st == "summary":
        stage_summary()
    else:
        raise SystemExit("stage: select | run [limit] | summary")
