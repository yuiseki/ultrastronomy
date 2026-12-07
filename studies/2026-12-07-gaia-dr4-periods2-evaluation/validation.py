#!/usr/bin/env python3
"""plan-validation.md: independent null samples (prefix `validation:`), q(P_ref, T) and T*.

Stages:
  select   constant (NON_VARIABLE) and possible (POSSIBLE), N = 10,000 each: hash-ranked, >= 50 filtered G
           rows (counted in DuckDB, checked in Python), not in a pilot or main sample, not within 5" of a
           candidate (the pilot's exclusion list). One batched epoch read. evidence/validation-samples.json;
           light curves to tmp/cache/<study>/validation-epochs.pkl.
  run      periods2 on G of every constant and possible light curve, and on one Gaussian draw per constant
           source (same times; searched in the same `best_periods` call as the real magnitudes, which gives
           the same result per column as separate calls). evidence/validation-null.jsonl
  summary  false-alarm rates, per-P_ref events counted per light curve, one-sided 95 % Clopper-Pearson
           bounds from `ultrastronomy.binomial.clopper_pearson_upper`, q, T*. evidence/validation-summary.json

Row filters, magnitudes and robust scatter: `pilot.py`; comb flag: the PoC's `scan_flags` via `main.on_comb`.
`periods2` unchanged. Credit: ESA/Gaia/DPAC.
"""

from __future__ import annotations

import hashlib
import json
import pickle
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pilot  # noqa: E402
import main  # noqa: E402

import numpy as np  # noqa: E402

from ultrastronomy import gaia_dr4, periods2  # noqa: E402
from ultrastronomy.binomial import clopper_pearson_upper  # noqa: E402

EVIDENCE = HERE / "evidence"
PREFIX = "validation:"
N_EACH = 10_000
SEED = 20261209
MIN_POINTS = pilot.MIN_POINTS
ALPHA = 0.05
Q_MAX = 1e-3
TS = [None, -2.0, -3.0]
FAP_LEVELS = [-2.0, -3.0, -5.0]
SETS = ["gaussian", "constant", "possible"]


def ub(k: int, n: int) -> float:
    return clopper_pearson_upper(k, n, alpha=ALPHA)


def ranked_counted(con, flag: str, depth: int, exclude: set[int]):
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
    M = json.loads((EVIDENCE / "main-samples.json").read_text())
    pilot_ids = {p["source_id"] for v in P["samples"].values() for p in v}
    main_ids = {p["source_id"] for v in M["samples"].values() for p in v}
    excl = set(P["exclusion"]["excluded_source_ids"])
    exclude = pilot_ids | main_ids | excl
    con = pilot.connect()
    con.execute("SET preserve_insertion_order=false")
    check = []
    for s in [int(r[0]) for r in con.execute("SELECT DISTINCT source_id FROM read_parquet(?) LIMIT 20",
                                               [pilot.files("All-source/AllSourceFlags")[1:2]]).fetchall()]:
        check.append(con.execute("SELECT sha256(? || ?::BIGINT::VARCHAR)", [PREFIX, s]).fetchone()[0]
                     == hashlib.sha256(f"{PREFIX}{s}".encode()).hexdigest())
    assert all(check) and len(check) == 20
    plan = {"constant": ("NON_VARIABLE", 16000), "possible": ("POSSIBLE", 28000)}
    picked, scan = {}, {}
    for name, (flag, depth) in plan.items():
        while True:
            ranked = ranked_counted(con, flag, depth, exclude)
            qual = [x for x in ranked if x[2] >= MIN_POINTS]
            if len(qual) >= int(N_EACH * 1.02) or len(ranked) < depth:
                break
            depth *= 2
        picked[name] = qual[:int(N_EACH * 1.02)]
        n_rank_to_last = next(i for i, x in enumerate(ranked) if x[0] == qual[min(N_EACH, len(qual)) - 1][0]) + 1
        scan[name] = {"depth_ranked": len(ranked), "qualifying_in_depth": len(qual),
                      "ranks_to_nth_qualifying_by_sql": n_rank_to_last,
                      "qualifying_fraction": round(N_EACH / n_rank_to_last, 4)}
        print(name, scan[name], f"{time.time()-t0:.0f}s", flush=True)
    ids = sorted({x[0] for v in picked.values() for x in v})
    t1 = time.time()
    lcs = {int(d["source_id"]): d for d in gaia_dr4.epoch_photometry(ids, columns=main.EPOCH_COLS)}
    t_epoch = time.time() - t1
    print(f"epoch rows of {len(lcs)} sources in {t_epoch:.0f}s", flush=True)
    samples = {}
    for name in plan:
        chosen, mism = [], []
        for s, hk, k_sql in picked[name]:
            k = pilot.n_g_kept(lcs[s]) if s in lcs else 0
            if k != k_sql:
                mism.append({"source_id": s, "sql": k_sql, "python": k})
            if k >= MIN_POINTS:
                chosen.append({"source_id": s, "rank_hash": hk, "n_g_kept": k})
            if len(chosen) >= N_EACH:
                break
        assert len(chosen) == N_EACH, (name, len(chosen))
        samples[name] = chosen
        scan[name]["sql_python_row_count_mismatches"] = mism
    keep = {p["source_id"] for v in samples.values() for p in v}
    with pilot.cache("validation-epochs.pkl").open("wb") as fh:
        pickle.dump({s: lcs[s] for s in keep}, fh)
    out = {"credit": "ESA/Gaia/DPAC (Gaia Collaboration et al. 2016b; 2026b)",
           "selection": {"rank": f"sha256('{PREFIX}' || source_id) ascending (hex)",
                         "qualifying": "flag as defined, has_epoch_photometry, >= 50 G rows after the PoC filters "
                                       "(DuckDB count, checked in Python), not in a pilot or main sample, not in the "
                                       "pilot's 5-arcsec candidate exclusion list",
                         "hash_check_duckdb_vs_hashlib_20_ids": all(check),
                         "n_excluded": {"pilot_ids": len(pilot_ids), "main_ids": len(main_ids),
                                        "candidate_neighbours": len(excl), "union": len(exclude)},
                         "scan": scan,
                         "gaussian": "times of the constant sources, one draw per source, sigma = 1.4826 MAD, "
                                     "default_rng(SeedSequence([20261209, 1, sid & 0xffffffff, sid >> 32]))"},
           "epoch_read_seconds": round(t_epoch, 1), "samples": samples}
    (EVIDENCE / "validation-samples.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"select done in {time.time()-t0:.0f}s")


def result(r) -> dict:
    d = pilot.res(r)
    d["on_comb"] = main.on_comb(d["f_best"]) if d["f_best"] else None
    return d


def stage_run(limit: int | None = None) -> None:
    S = json.loads((EVIDENCE / "validation-samples.json").read_text())["samples"]
    if limit:
        S = {k: v[:limit] for k, v in S.items()}
    with pilot.cache("validation-epochs.pkl").open("rb") as fh:
        lcs = pickle.load(fh)
    recs, timer = [], []
    t0 = time.time()
    for name in ("constant", "possible"):
        for s in S[name]:
            sid = s["source_id"]
            lc = lcs[sid]
            t, m, ok = pilot.band_series(lc, "g")
            sig = pilot.robust_scatter(m)
            rec = {"sample": name, "source_id": sid, "n": int(len(t)), "span_d": round(float(np.ptp(t)), 2),
                   "median_g": pilot.median_g(lc, ok), "robust_scatter": round(sig, 6)}
            t1 = time.time()
            if name == "constant":
                ent = [SEED, 1, sid & 0xFFFFFFFF, sid >> 32]
                noise = np.random.default_rng(np.random.SeedSequence(ent)).normal(0.0, sig, size=len(t))
                real, gauss = periods2.best_periods(t, [m, noise])
                rec["constant"] = result(real)
                rec["gaussian"] = {**result(gauss), "seed_entropy": ent}
            else:
                rec["possible"] = result(periods2.best_period(t, m))
            timer.append(time.time() - t1)
            recs.append(rec)
    tm = {"wall_s": round(time.time() - t0, 1), "periods2_calls": len(timer), "periods2_s": round(sum(timer), 1),
          "light_curves_searched": sum(2 if r["sample"] == "constant" else 1 for r in recs)}
    print(tm, flush=True)
    if not limit:
        pilot.write_jsonl(EVIDENCE / "validation-null.jsonl",
                          {"credit": "ESA/Gaia/DPAC", "search": "ultrastronomy.periods2.best_periods, unchanged",
                           "rows": "finite time, finite positive flux, g_n_obs > 0; mag = -2.5 log10 flux, median subtracted",
                           "comb_flag": "PoC analyze.scan_flags(f)['near_precession_comb']",
                           "gaussian": "one draw per constant source on its times, sigma 1.4826 MAD; searched in the same "
                                       "best_periods call as the real magnitudes (columns are independent)",
                           "seed": SEED, "timing": tm}, recs)


def stage_summary() -> None:
    P = json.loads((EVIDENCE / "pilot-samples.json").read_text())
    pos = P["exclusion"]["candidates"] + P["exclusion"]["without_position"]
    prefs = [(c["id"], float(c["period_r"])) for c in pos if c.get("period_r")]
    PS = json.loads((EVIDENCE / "pilot-summary.json").read_text())
    assert [p for _, p in prefs] == PS["exp6"]["p_ref_list"], "P_ref list differs from the pilot's p_ref_list"
    _, recs = pilot.read_jsonl(EVIDENCE / "validation-null.jsonl")
    sets = {k: [r[k] for r in recs if k in r] for k in SETS}
    out = {"credit": "ESA/Gaia/DPAC (Gaia Collaboration et al. 2016b; 2026b)",
           "bound": "one-sided 95 % Clopper-Pearson upper bound, ultrastronomy.binomial.clopper_pearson_upper(k, N, alpha=0.05)",
           "N": {k: len(v) for k, v in sets.items()},
           "n_without_result": {k: sum(1 for r in v if r["period"] is None) for k, v in sets.items()}}
    # false alarms and comparison with main
    ms = json.loads((EVIDENCE / "main-summary.json").read_text())["false_alarm"]
    main_key = {"gaussian": "M1_gaussian", "constant": "M2_constant", "possible": "M2_possible"}
    fa = {}
    for k, v in sets.items():
        n = len(v)
        blk = {"N": n}
        for lv in FAP_LEVELS:
            kk = sum(1 for r in v if r["log10_fap"] is not None and r["log10_fap"] <= lv)
            ko = sum(1 for r in v if r["log10_fap"] is not None and r["log10_fap"] <= lv and not r["on_comb"])
            mm = ms[main_key[k]][f"le_{lv:g}"]
            mn = ms[main_key[k]]["n"]
            blk[f"le_{lv:g}"] = {"k": kk, "rate": kk / n, "upper95": ub(kk, n),
                                 "k_off_comb": ko, "rate_off_comb": ko / n, "upper95_off_comb": ub(ko, n),
                                 "main": {"k": mm["k"], "n": mn, "rate": mm["k"] / mn, "upper95": ub(mm["k"], mn),
                                          "k_off_comb": mm["k_off_comb"], "rate_off_comb": mm["k_off_comb"] / mn}}
        blk["on_comb_frac"] = sum(bool(r["on_comb"]) for r in v) / n
        blk["main_on_comb_frac"] = ms[main_key[k]]["on_comb_frac_all"]
        fa[k] = blk
    out["false_alarm"] = fa
    # M4-style events per light curve
    arr = {k: (np.array([np.nan if r["period"] is None else r["period"] for r in v]),
               np.array([np.nan if r["log10_fap"] is None else r["log10_fap"] for r in v]),
               np.array([bool(r["on_comb"]) for r in v])) for k, v in sets.items()}
    per_ref = []
    for cid, pr in prefs:
        rec = {"id": cid, "p_ref": pr}
        for T in TS:
            tk = "none" if T is None else f"{T:g}"
            blk, qs, qs_c = {}, [], []
            for k, (Pa, Fa, Ca) in arr.items():
                n = len(Pa)
                ratio = Pa / pr
                mh = np.isfinite(Pa) & ((np.abs(ratio - 1) <= pilot.MATCH_TOL) | (np.abs(ratio / 0.5 - 1) <= pilot.MATCH_TOL)
                                        | (np.abs(ratio / 2 - 1) <= pilot.MATCH_TOL))
                if T is not None:
                    mh &= Fa <= T
                k_off = int((mh & ~Ca).sum())
                k_all = int(mh.sum())
                b, bc = ub(k_off, n), ub(k_all, n)
                blk[k] = {"k": k_off, "N": n, "upper95": b, "k_comb_allowed": k_all, "upper95_comb_allowed": bc}
                qs.append(b)
                qs_c.append(bc)
            blk["q"] = max(qs)
            blk["q_comb_allowed"] = max(qs_c)
            rec[tk] = blk
        per_ref.append(rec)
    summ = {}
    for T in TS:
        tk = "none" if T is None else f"{T:g}"
        q = [r[tk]["q"] for r in per_ref]
        n_ok = sum(x <= Q_MAX for x in q)
        worst = sorted(per_ref, key=lambda r: (-r[tk]["q"], r["p_ref"]))[:12]
        summ[tk] = {"n_ref": len(q), "n_q_le_1e-3": n_ok, "frac": n_ok / len(q),
                    "n_q_comb_allowed_le_1e-3": sum(r[tk]["q_comb_allowed"] <= Q_MAX for r in per_ref),
                    "q_min": min(q), "q_median": float(np.median(q)), "q_max": max(q),
                    "failing": [{"id": r["id"], "p_ref": r["p_ref"], "q": r[tk]["q"],
                                 "k": {k: r[tk][k]["k"] for k in SETS}} for r in per_ref if r[tk]["q"] > Q_MAX],
                    "worst": [{"id": r["id"], "p_ref": r["p_ref"], "q": r[tk]["q"],
                               "k": {k: r[tk][k]["k"] for k in SETS}} for r in worst]}
    n2, n3 = summ["-2"]["n_q_le_1e-3"], summ["-3"]["n_q_le_1e-3"]
    need = int(np.ceil(0.9 * len(prefs)))
    t_star = -2 if n2 >= need else (-3 if n3 >= need else None)
    out["per_ref"] = per_ref
    out["summary"] = summ
    out["T_star"] = {"value": t_star, "usable": t_star is not None, "need_at_least": need, "n_ref": len(prefs),
                     "n_q_le_1e-3_at_-2": n2, "n_q_le_1e-3_at_-3": n3,
                     "rule": "plan-validation.md step 4: -2 if q(P_ref,-2) <= 1e-3 for >= 90 % (100 or more) of the 111; "
                             "else -3 if so at -3; else not usable"}
    (EVIDENCE / "validation-summary.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "per_ref"}, indent=1))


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
