#!/usr/bin/env python3
"""The pilot of plan-pilot.md: periods2 on Gaia DR4 epoch photometry, seven experiments.

Stages (run in order; each reads the previous stage's output):

  select   exclusion list (candidates of the re-evaluation study and their 5" neighbours),
           hash-ranked samples, one batched epoch-photometry read per stage call; writes
           evidence/pilot-samples.json and the light curves to tmp/cache/<study>/epochs.pkl
  run      experiments 1-4 and 7 (periods2 calls), evidence/pilot-exp*.jsonl
  summary  experiments 5 and 6 and the tables of every experiment, evidence/pilot-summary.json

Data: the local Gaia DR4 store only (`ultrastronomy.gaia_dr4`, DuckDB on its Parquet files).
`ultrastronomy.periods2.best_periods` is used unchanged. Credit: ESA/Gaia/DPAC.
"""

from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import hashlib
import json
import math
import pickle
import subprocess
import sys
import time
from pathlib import Path

import duckdb
import numpy as np

from ultrastronomy import data_paths, gaia_dr4, periods, periods2

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
REPO = HERE.parents[1]
PREFIX = "pilot:"
REG_COMMIT = "628b8b1"
N_CONST, N_UNFL, N_BENCH = 300, 300, 60
OVERSAMPLE_POOL = 2.0          # hash-ranked ids read per sample, as a multiple of N (for the >= 50 point rule)
MIN_POINTS = periods.MIN_POINTS
JD_OFFSET = gaia_dr4.TIME_ZERO_BJD
EXCL_RADIUS_ARCSEC = 5.0
MATCH_TOL = 0.02
COMB_TOL, SPIN_TOL = 0.002, 0.01
F_PREC, YEAR = 5.8, 365.25
FAP_LEVELS = [-2.0, -3.0, -5.0, -10.0]
SEED = 20261207
N_NULL_DRAWS, N_INJ = 5, 10
INJ_P = (0.1, 100.0)
INJ_A = (0.005, 0.3)
MAD_K = 1.4826

CLASS_TABLES = {
    # table: (sql expression for the published period in days, description)
    "VariEclipsingBinary": ("1.0 / frequency", "1/frequency"),
    "VariRrlyrae": ("coalesce(pf, p1_o)", "pf, else p1_o"),
    "VariCepheid": ("coalesce(pf, p1_o)", "pf, else p1_o"),
    "VariLongPeriodVariable": ("1.0 / model_phot_frequency[1]", "1/model_phot_frequency[1]"),
    "VariRotationModulation": ("best_rotation_period", "best_rotation_period"),
    "VariShortTimescale": ("1.0 / frequency", "1/frequency"),
}
EPOCH_COLS = ["g_obs_time", "g_flux", "g_flux_error", "g_n_obs", "g_mag",
              "bp_obs_time", "bp_flux", "rp_obs_time", "rp_flux",
              "transit_acq_flags", "transit_proc_flags", "phot_ccd_proc_flags", "xp_ccd_info_flags"]
FLAG_COLS = ["transit_acq_flags", "transit_proc_flags", "phot_ccd_proc_flags", "xp_ccd_info_flags"]


def root() -> Path:
    return gaia_dr4.default_root()


def cache(name: str) -> Path:
    return data_paths.study_untracked_file(EVIDENCE, name)


def h(source_id: int) -> str:
    return hashlib.sha256(f"{PREFIX}{int(source_id)}".encode()).hexdigest()


def connect():
    con = duckdb.connect(":memory:")
    con.execute("SET threads=4; SET memory_limit='4GB';")
    return con


def files(product: str) -> list[str]:
    return sorted(str(p) for p in (root() / product / "data").glob("region=*/sector_*/*.parquet"))


def write_jsonl(path: Path, header: dict, records: list[dict]) -> None:
    with path.open("w") as fh:
        fh.write(json.dumps({"header": header}, ensure_ascii=False) + "\n")
        for r in records:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def read_jsonl(path: Path) -> tuple[dict, list[dict]]:
    lines = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    return lines[0]["header"], lines[1:]


# --- exclusion list -----------------------------------------------------------------------------


def git_show(rev: str, path: str) -> str:
    return subprocess.run(["git", "-C", str(REPO), "show", f"{rev}:{path}"], check=True,
                          capture_output=True, text=True).stdout


def candidate_positions() -> tuple[list[dict], list[dict]]:
    ids = json.loads(git_show(REG_COMMIT, "studies/exploration-registry.json"))["known_candidate_ids"]
    want = set(ids)
    paths = subprocess.run(["git", "-C", str(REPO), "ls-files", "studies/*/evidence/discovery-summary.json"],
                           check=True, capture_output=True, text=True).stdout.split()
    found: dict[str, dict] = {}
    for p in paths:
        d = json.loads(git_show("HEAD", p))          # committed version, not the working tree
        for o in d.get("flagged_objects", []):
            if o.get("id") in want and o["id"] not in found and o.get("ra") is not None:
                found[o["id"]] = {"id": o["id"], "ra": float(o["ra"]), "dec": float(o["dec"]),
                                  "period_r": o.get("period_r"), "log10_fap_r": o.get("log10_fap_r"),
                                  "position_from": p}
    # HQ-001: J2000 position in HUMAN_QUEUE.md, period from the catflags0 study (re-evaluation plan)
    if "ZTFDR-430213200005392" in want and "ZTFDR-430213200005392" not in found:
        found["ZTFDR-430213200005392"] = {"id": "ZTFDR-430213200005392", "ra": 244.123523, "dec": 0.674412,
                                          "period_r": 0.634616, "log10_fap_r": None,
                                          "position_from": "HUMAN_QUEUE.md (HQ-001 J2000) and "
                                          "studies/2026-12-01-ztfdr-430213200005392-catflags0/report.md"}
    missing = []
    for i in ids:
        if i not in found:
            rec = {"id": i, "reason": "no position in a committed record"}
            if i == "ZTFDR-415210200007574":
                rec["period_r"] = 0.564526
                rec["period_from"] = "studies/2026-12-06-hats-n5-10239-p679/report.md"
                rec["note"] = ("the p679 records give only the search cone centre (135.639789, -1.541289), "
                               "radius 0.08 deg, not the object's position")
            missing.append(rec)
    return [found[i] for i in ids if i in found], missing


def build_exclusion() -> dict:
    pos, missing = candidate_positions()
    excluded: dict[int, list[str]] = {}
    per = []
    for c in pos:
        try:
            rows = gaia_dr4.cone(c["ra"], c["dec"], EXCL_RADIUS_ARCSEC / 3600.0)
            ids = [int(r["source_id"]) for r in rows]
            per.append({**c, "in_store": True, "n_within_5arcsec": len(ids), "source_ids": ids})
            for s in ids:
                excluded.setdefault(s, []).append(c["id"])
        except gaia_dr4.NotInStore as exc:
            per.append({**c, "in_store": False, "reason": str(exc)})
    return {"candidates": per, "without_position": missing,
            "excluded_source_ids": sorted(excluded), "n_excluded": len(excluded)}


# --- samples ------------------------------------------------------------------------------------


def ranked_flag_pool(con, where: str, limit: int, exclude: set[int]) -> list[int]:
    f = files("All-source/AllSourceFlags")
    rows = con.execute(
        f"SELECT source_id, sha256(? || source_id::VARCHAR) AS hk FROM read_parquet(?) "
        f"WHERE has_epoch_photometry AND {where} ORDER BY hk LIMIT ?",
        [PREFIX, f, limit + len(exclude)]).fetchall()
    out = [int(s) for s, _ in rows if int(s) not in exclude]
    return out[:limit]


def ranked_class_pool(con, table: str, limit: int, exclude: set[int], epoch_regions: list[str]) -> list[dict]:
    expr, _ = CLASS_TABLES[table]
    f = files(f"Variability/{table}")
    rows = con.execute(
        f"SELECT source_id, ({expr})::DOUBLE AS p, sha256(? || source_id::VARCHAR) AS hk FROM read_parquet(?) "
        f"WHERE ({expr}) IS NOT NULL AND isfinite(({expr})::DOUBLE) AND ({expr}) > 0 ORDER BY hk",
        [PREFIX, f]).fetchall()
    out = []
    for s, p, _ in rows:
        s = int(s)
        if s in exclude or gaia_dr4.region_of(s, epoch_regions) is None:
            continue
        out.append({"source_id": s, "p_pub": float(p)})
        if len(out) >= limit:
            break
    return out, len(rows)


def band_series(lc: dict, band: str):
    """Rows as in the PoC: finite time, finite positive flux (G also g_n_obs > 0); mag median-subtracted."""
    t = np.array([np.nan if x is None else x for x in lc[f"{band}_obs_time"]], dtype=float)
    fl = np.array([np.nan if x is None else x for x in lc[f"{band}_flux"]], dtype=float)
    ok = np.isfinite(t) & np.isfinite(fl) & (fl > 0)
    if band == "g":
        nobs = np.array([0 if x is None else x for x in lc["g_n_obs"]], dtype=float)
        ok &= nobs > 0
    t, fl = t[ok] + JD_OFFSET, fl[ok]
    mag = -2.5 * np.log10(fl)
    if len(mag):
        mag = mag - np.median(mag)
    return t, mag, ok


def n_g_kept(lc: dict) -> int:
    return int(len(band_series(lc, "g")[0]))


def stage_select() -> None:
    t0 = time.time()
    EVIDENCE.mkdir(exist_ok=True)
    con = connect()
    # hash check: DuckDB sha256 against Python hashlib on distinct ids
    some = [int(r[0]) for r in con.execute(
        "SELECT DISTINCT source_id FROM read_parquet(?) LIMIT 20", [files("All-source/AllSourceFlags")[:1]]).fetchall()]
    hash_check = [{"source_id": s, "equal": con.execute("SELECT sha256(? || ?::BIGINT::VARCHAR)", [PREFIX, s]).fetchone()[0] == h(s)}
                  for s in some]
    assert all(x["equal"] for x in hash_check), "DuckDB sha256 differs from hashlib"
    flag_values = [{"phot_variable_flag": v, "has_epoch_photometry": e, "n": int(n)} for v, e, n in con.execute(
        "SELECT phot_variable_flag, has_epoch_photometry, count(*) FROM read_parquet(?) GROUP BY ALL ORDER BY ALL",
        [files("All-source/AllSourceFlags")]).fetchall()]
    excl = build_exclusion()
    exclude = set(excl["excluded_source_ids"])
    print(f"exclusion: {excl['n_excluded']} sources, {time.time()-t0:.0f}s", flush=True)
    epoch_regions = gaia_dr4._local_regions(root(), gaia_dr4.EPOCH)
    pools = {
        "constant": [{"source_id": s} for s in ranked_flag_pool(
            con, "phot_variable_flag = 'NON_VARIABLE'", int(N_CONST * OVERSAMPLE_POOL), exclude)],
        "unflagged": [{"source_id": s} for s in ranked_flag_pool(
            con, "phot_variable_flag NOT IN ('VARIABLE', 'NON_VARIABLE')", int(N_UNFL * OVERSAMPLE_POOL), exclude)],
    }
    table_sizes = {}
    for tab in CLASS_TABLES:
        pools[f"benchmark:{tab}"], table_sizes[tab] = ranked_class_pool(
            con, tab, int(N_BENCH * OVERSAMPLE_POOL), exclude, epoch_regions)
    # pv flag of unflagged pool members, recorded
    unfl_ids = [p["source_id"] for p in pools["unflagged"]]
    pv = dict(con.execute("SELECT source_id, phot_variable_flag FROM read_parquet(?) WHERE source_id IN (SELECT unnest(?::BIGINT[]))",
                          [files("All-source/AllSourceFlags"), unfl_ids]).fetchall())
    for p in pools["unflagged"]:
        p["phot_variable_flag"] = pv.get(p["source_id"])
    print(f"pools ranked, {time.time()-t0:.0f}s", flush=True)
    all_ids = sorted({p["source_id"] for v in pools.values() for p in v})
    t1 = time.time()
    lcs = {int(d["source_id"]): d for d in gaia_dr4.epoch_photometry(all_ids, columns=EPOCH_COLS)}
    t_epoch = time.time() - t1
    print(f"epoch rows of {len(lcs)}/{len(all_ids)} sources in {t_epoch:.0f}s", flush=True)
    samples, skipped = {}, {}
    for name, pool in pools.items():
        n = N_BENCH if name.startswith("benchmark") else (N_CONST if name == "constant" else N_UNFL)
        chosen, skip = [], []
        for p in pool:
            lc = lcs.get(p["source_id"])
            k = n_g_kept(lc) if lc else 0
            if k >= MIN_POINTS:
                chosen.append({**p, "rank_hash": h(p["source_id"]), "n_g_kept": k})
            else:
                skip.append({**p, "n_g_kept": k, "has_rows": lc is not None})
            if len(chosen) >= n:
                break
        samples[name], skipped[name] = chosen, skip
        print(name, len(chosen), "chosen,", len(skip), "skipped (<50 G points)", flush=True)
    keep = {p["source_id"] for v in samples.values() for p in v}
    with cache("epochs.pkl").open("wb") as fh:
        pickle.dump({s: lcs[s] for s in keep}, fh)
    out = {
        "credit": "ESA/Gaia/DPAC (Gaia Collaboration et al. 2016b; 2026b)",
        "selection": {"rank": f"sha256('{PREFIX}' || source_id) ascending (hex)", "qualifying":
                      "sample definition of plan-pilot.md, not in the exclusion list, and at least 50 G rows "
                      "after the PoC row filters", "pool_read_per_sample": f"{OVERSAMPLE_POOL} x N hash-ranked ids",
                      "class_period_columns": {k: v[1] for k, v in CLASS_TABLES.items()},
                      "class_tables_also_require": "source in a local EpochPhotometry region",
                      "class_table_rows_with_period": table_sizes},
        "hash_check_duckdb_vs_hashlib": hash_check,
        "phot_variable_flag_values_in_store": flag_values,
        "exclusion": excl,
        "epoch_read_seconds": round(t_epoch, 1),
        "samples": samples,
        "skipped_lt_50_points": skipped,
    }
    (EVIDENCE / "pilot-samples.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"select done in {time.time()-t0:.0f}s")


UNFL_POOL = 400_000


def stage_select_unflagged() -> None:
    """Second pass for `unflagged`: in the first pass 598 of its 600 hash-ranked ids had fewer than 50
    G rows (most NOT_AVAILABLE sources with has_epoch_photometry hold 1-2 transits). The same rule
    (hash order, first N with >= 50 G rows after the PoC filters) is applied to a deeper pool: the
    first UNFL_POOL ids by hash have their filtered G rows counted in DuckDB, the first N with >= 50
    are read, and the count is checked again in Python."""
    t0 = time.time()
    S = json.loads((EVIDENCE / "pilot-samples.json").read_text())
    exclude = set(S["exclusion"]["excluded_source_ids"])
    con = connect()
    con.execute("SET preserve_insertion_order=false")
    f = files("All-source/AllSourceFlags")
    pool = con.execute(
        "SELECT source_id, phot_variable_flag, sha256(? || source_id::VARCHAR) AS hk FROM read_parquet(?) "
        "WHERE has_epoch_photometry AND phot_variable_flag NOT IN ('VARIABLE', 'NON_VARIABLE') ORDER BY hk LIMIT ?",
        [PREFIX, f, UNFL_POOL + len(exclude)]).fetchall()
    pool = [(int(s), v, hk) for s, v, hk in pool if int(s) not in exclude][:UNFL_POOL]
    con.execute("CREATE TEMP TABLE pool(source_id BIGINT, flag VARCHAR, hk VARCHAR)")
    con.executemany("INSERT INTO pool VALUES (?, ?, ?)", pool)
    print(f"pool {len(pool)} in {time.time()-t0:.0f}s", flush=True)
    ef = files(gaia_dr4.EPOCH)
    counts = con.execute(
        "SELECT e.source_id, count(*) AS n FROM read_parquet(?) e SEMI JOIN pool p ON e.source_id = p.source_id "
        "WHERE isfinite(e.g_obs_time) AND isfinite(e.g_flux) AND e.g_flux > 0 AND e.g_n_obs > 0 GROUP BY e.source_id",
        [ef]).fetchall()
    cnt = {int(s): int(n) for s, n in counts}
    print(f"counted {len(cnt)} sources in {time.time()-t0:.0f}s", flush=True)
    ranked = [(s, v, hk, cnt.get(s, 0)) for s, v, hk in pool]
    qual = [x for x in ranked if x[3] >= MIN_POINTS]
    take = qual[:int(N_UNFL * 1.1)]
    lcs_new = {int(d["source_id"]): d for d in gaia_dr4.epoch_photometry([x[0] for x in take], columns=EPOCH_COLS)}
    chosen = []
    for s, v, hk, n in take:
        k = n_g_kept(lcs_new[s]) if s in lcs_new else 0
        if k >= MIN_POINTS:
            chosen.append({"source_id": s, "phot_variable_flag": v, "rank_hash": hk, "n_g_kept": k, "n_g_rows_sql": n})
        if len(chosen) >= N_UNFL:
            break
    last_rank = next(i for i, x in enumerate(ranked) if x[0] == chosen[-1]["source_id"])
    flag_counts_scanned = {}
    for s, v, hk, n in ranked[:last_rank + 1]:
        c = flag_counts_scanned.setdefault(v, {"ranked": 0, "ge_50": 0})
        c["ranked"] += 1
        c["ge_50"] += n >= MIN_POINTS
    n_hist = np.histogram([x[3] for x in ranked[:last_rank + 1]], bins=[0, 1, 2, 3, 5, 10, 20, 50, 100, 10000])
    S["samples"]["unflagged"] = chosen
    S["skipped_lt_50_points"]["unflagged"] = {
        "first_pass": "600 hash-ranked ids read, 2 with >= 50 G rows (superseded by the second pass)",
        "second_pass_ranks_scanned": last_rank + 1,
        "by_flag_in_scanned_ranks": flag_counts_scanned,
        "g_row_count_histogram_in_scanned_ranks": {"edges": n_hist[1].tolist(), "counts": n_hist[0].tolist()},
    }
    S["selection"]["unflagged_second_pass"] = stage_select_unflagged.__doc__.replace("UNFL_POOL", str(UNFL_POOL)).replace("N with", f"{N_UNFL} with")
    with cache("epochs.pkl").open("rb") as fh:
        lcs = pickle.load(fh)
    keep = {p["source_id"] for v in S["samples"].values() for p in v}
    lcs = {s: lc for s, lc in {**lcs, **lcs_new}.items() if s in keep}
    with cache("epochs.pkl").open("wb") as fh:
        pickle.dump(lcs, fh)
    (EVIDENCE / "pilot-samples.json").write_text(json.dumps(S, indent=1, ensure_ascii=False) + "\n")
    print(f"unflagged {len(chosen)} chosen from ranks 1..{last_rank+1}; {flag_counts_scanned}; {time.time()-t0:.0f}s")


# --- experiments --------------------------------------------------------------------------------


def robust_scatter(m: np.ndarray) -> float:
    return float(MAD_K * np.median(np.abs(m - np.median(m))))


def median_g(lc: dict, ok: np.ndarray) -> float | None:
    g = np.array([np.nan if x is None else x for x in lc["g_mag"]], dtype=float)[ok]
    g = g[np.isfinite(g)]
    return round(float(np.median(g)), 4) if len(g) else None


def classify(p: float, ref: float) -> str:
    if abs(p / ref - 1) <= MATCH_TOL:
        return "match"
    if abs(p / (ref / 2) - 1) <= MATCH_TOL or abs(p / (2 * ref) - 1) <= MATCH_TOL:
        return "harmonic"
    return "other"


def res(r: dict | None) -> dict:
    if r is None:
        return {"period": None, "log10_fap": None, "f_best": None}
    return {"period": r["period"], "log10_fap": r["log10_fap"], "f_best": round(1.0 / r["period"], 7)}


def exp1(samples, lcs, timer):
    recs = []
    for i, s in enumerate(samples["constant"]):
        sid = s["source_id"]
        t, m, ok = band_series(lcs[sid], "g")
        sig = robust_scatter(m)
        ss = np.random.SeedSequence([SEED, 1, sid & 0xFFFFFFFF, sid >> 32])
        rng = np.random.default_rng(ss)
        cols = rng.normal(0.0, sig, size=(N_NULL_DRAWS, len(t)))
        t0 = time.time()
        out = periods2.best_periods(t, cols)
        timer.append(time.time() - t0)
        recs.append({"source_id": sid, "n": int(len(t)), "span_d": round(float(np.ptp(t)), 2),
                     "robust_scatter": round(sig, 6), "seed_entropy": [SEED, 1, sid & 0xFFFFFFFF, sid >> 32],
                     "draws": [res(r) for r in out]})
    return recs


def exp2(samples, lcs, timer):
    recs = []
    for name in ("constant", "unflagged"):
        for s in samples[name]:
            sid = s["source_id"]
            lc = lcs[sid]
            t, m, ok = band_series(lc, "g")
            t0 = time.time()
            r = periods2.best_period(t, m)
            timer.append(time.time() - t0)
            recs.append({"sample": name, "source_id": sid, "phot_variable_flag": s.get("phot_variable_flag",
                         "NON_VARIABLE" if name == "constant" else None), "n": int(len(t)),
                         "span_d": round(float(np.ptp(t)), 2), "median_g": median_g(lc, ok),
                         "robust_scatter": round(robust_scatter(m), 6), **res(r)})
    return recs


def exp3(samples, lcs, timer):
    recs = []
    for s in samples["constant"]:
        sid = s["source_id"]
        lc = lcs[sid]
        t, m, ok = band_series(lc, "g")
        sig = robust_scatter(m)
        ent = [SEED, 3, sid & 0xFFFFFFFF, sid >> 32]
        rng = np.random.default_rng(np.random.SeedSequence(ent))
        P = np.exp(rng.uniform(math.log(INJ_P[0]), math.log(INJ_P[1]), N_INJ))
        A = np.exp(rng.uniform(math.log(INJ_A[0]), math.log(INJ_A[1]), N_INJ))
        ph = rng.uniform(0, 2 * math.pi, N_INJ)
        cols = m[None, :] + A[:, None] * np.sin(2 * math.pi * t[None, :] / P[:, None] + ph[:, None])
        t0 = time.time()
        out = periods2.best_periods(t, cols)
        timer.append(time.time() - t0)
        inj = []
        for k in range(N_INJ):
            r = res(out[k])
            inj.append({"p_inj": round(float(P[k]), 6), "amp_mag": round(float(A[k]), 6),
                        "phase": round(float(ph[k]), 6), "amp_over_scatter": round(float(A[k] / sig), 4) if sig > 0 else None,
                        "f_inj_masked_by_periods2": bool(periods2.masked(np.array([1 / P[k]]))[0]),
                        **r, "outcome": classify(r["period"], float(P[k])) if r["period"] else "none"})
        recs.append({"source_id": sid, "n": int(len(t)), "median_g": median_g(lc, ok), "robust_scatter": round(sig, 6),
                     "seed_entropy": ent, "injections": inj})
    return recs


def exp4(samples, lcs, timer):
    recs = []
    for name, pool in samples.items():
        if not name.startswith("benchmark:"):
            continue
        tab = name.split(":", 1)[1]
        for s in pool:
            sid, pp = s["source_id"], s["p_pub"]
            lc = lcs[sid]
            bands = {}
            for b in ("g", "bp", "rp"):
                t, m, ok = band_series(lc, b)
                if len(t) < MIN_POINTS:
                    bands[b.upper()] = {"n": int(len(t)), "evaluable": False}
                    continue
                t0 = time.time()
                r = periods2.best_period(t, m)
                timer.append(time.time() - t0)
                if r is None:
                    bands[b.upper()] = {"n": int(len(t)), "evaluable": False}
                    continue
                bands[b.upper()] = {"n": int(len(t)), "evaluable": True, **res(r), "outcome": classify(r["period"], pp),
                                    "ratio": round(r["period"] / pp, 5)}
            recs.append({"table": tab, "source_id": sid, "p_pub": round(pp, 6),
                         "p_pub_in_grid": bool(1 / periods.F_MAX <= pp <= 1 / periods.F_MIN),
                         "f_pub_masked_by_periods2": bool(periods2.masked(np.array([1 / pp]))[0]),
                         "median_g": median_g(lc, band_series(lc, "g")[2]), "bands": bands})
    return recs


def exp7(samples, lcs):
    recs = []
    for s in samples["constant"]:
        sid = s["source_id"]
        lc = lcs[sid]
        n_rows = len(lc["transit_id"])
        t, m, ok = band_series(lc, "g")
        fl = np.array([np.nan if x is None else x for x in lc["g_flux"]], dtype=float)[ok]
        fe = np.array([np.nan if x is None else x for x in lc["g_flux_error"]], dtype=float)[ok]
        sm = 2.5 / math.log(10) * fe / fl
        sm = sm[np.isfinite(sm) & (sm > 0)]
        mad = float(np.median(np.abs(m - np.median(m))))
        ratio = mad / float(np.median(sm)) if len(sm) else None
        flags = {}
        for c in FLAG_COLS:
            vals = lc[c]
            if c in ("phot_ccd_proc_flags", "xp_ccd_info_flags"):
                rows_nz = sum(1 for v in vals if v is not None and any(x for x in v))
                el = [x for v in vals if v is not None for x in v]
                flags[c] = {"rows_any_nonzero": rows_nz, "elements": len(el), "elements_nonzero": int(sum(1 for x in el if x)),
                            "rows_null": sum(1 for v in vals if v is None)}
            else:
                nz = [v for v in vals if v]
                vc = {}
                for v in nz:
                    vc[v] = vc.get(v, 0) + 1
                flags[c] = {"rows_nonzero": len(nz), "rows_null": sum(1 for v in vals if v is None),
                            "top_values": sorted(vc.items(), key=lambda kv: -kv[1])[:5]}
        recs.append({"source_id": sid, "n_rows": n_rows, "n_kept_g": int(len(t)),
                     "frac_removed_g": round(1 - len(t) / n_rows, 5) if n_rows else None,
                     "median_abs_dev_mag": round(mad, 6), "median_sigma_mag": round(float(np.median(sm)), 6) if len(sm) else None,
                     "mad_over_sigma": round(ratio, 4) if ratio else None,
                     "mad_over_sigma_div_0.6745": round(ratio / 0.6745, 4) if ratio else None,
                     "median_g": median_g(lc, ok), "flags": flags})
    return recs


def stage_run(only: list[str] | None = None, limit: int | None = None) -> None:
    samples = json.loads((EVIDENCE / "pilot-samples.json").read_text())["samples"]
    if limit:
        samples = {k: v[:limit] for k, v in samples.items()}
    with cache("epochs.pkl").open("rb") as fh:
        lcs = pickle.load(fh)
    hdr = {"credit": "ESA/Gaia/DPAC", "search": "ultrastronomy.periods2.best_periods, unchanged",
           "rows": "finite time, finite positive flux, G also g_n_obs > 0; mag = -2.5 log10 flux, median subtracted",
           "seed": SEED, "limit": limit}
    timing = {}
    jobs = {
        "exp1": ("pilot-exp1-gaussian-null.jsonl", exp1, {"draws_per_source": N_NULL_DRAWS,
                 "noise": "Gaussian, sigma = 1.4826 MAD of the source's G mags, on its own times",
                 "rng": "numpy default_rng(SeedSequence([seed, 1, sid & 0xffffffff, sid >> 32]))"}),
        "exp2": ("pilot-exp2-real-null.jsonl", exp2, {}),
        "exp3": ("pilot-exp3-injection.jsonl", exp3, {"per_source": N_INJ, "period_d_loguniform": INJ_P,
                 "semi_amplitude_mag_loguniform": INJ_A, "phase": "uniform 0..2pi",
                 "model": "m_real + A sin(2 pi t / P + phase)", "match_tol": MATCH_TOL,
                 "rng": "numpy default_rng(SeedSequence([seed, 3, sid & 0xffffffff, sid >> 32])), draws P, A, phase in that order"}),
        "exp4": ("pilot-exp4-benchmark.jsonl", exp4, {"match_tol": MATCH_TOL, "harmonic": "1/2 or 2 times the published period",
                 "bands": "G, BP, RP; BP/RP rows: finite time, finite positive flux"}),
    }
    for key, (fname, fn, extra) in jobs.items():
        if only and key not in only:
            continue
        timer: list[float] = []
        t0 = time.time()
        recs = fn(samples, lcs, timer)
        timing[key] = {"wall_s": round(time.time() - t0, 1), "periods2_calls": len(timer),
                       "periods2_s": round(sum(timer), 1)}
        print(key, timing[key], flush=True)
        if not limit:
            write_jsonl(EVIDENCE / fname, {**hdr, **extra, "timing": timing[key]}, recs)
    if not only or "exp7" in only:
        recs = exp7(samples, lcs)
        if not limit:
            write_jsonl(EVIDENCE / "pilot-exp7-flags-errors.jsonl",
                        {**hdr, "error_mag": "2.5/ln10 * g_flux_error / g_flux of kept rows, not renormalised",
                         "ratio": "median |m - median m| / median error; 0.6745 expected for correct Gaussian errors"}, recs)
    if limit:
        print(json.dumps(timing))


# --- summaries ----------------------------------------------------------------------------------


def comb() -> np.ndarray:
    return np.array(sorted({(m * F_PREC + n) / YEAR for m in range(-6, 7) for n in range(-10, 11)
                            if (m * F_PREC + n) / YEAR > 0}))


COMB = comb()


def near_comb(f: np.ndarray) -> np.ndarray:
    return np.min(np.abs(f[:, None] - COMB[None, :]), axis=1) <= COMB_TOL


def near_spin(f: np.ndarray) -> np.ndarray:
    return (np.abs(f - 4.0) <= SPIN_TOL) | (np.abs(f - 8.0) <= SPIN_TOL)


def uniform_fractions(span: float) -> dict:
    g = periods2.frequency_grid(span)
    return {"comb": float(near_comb(g).mean()), "spin": float(near_spin(g).mean())}


def fap_table(faps: list[float]) -> dict:
    a = np.array([x for x in faps if x is not None])
    out = {"n": int(len(a))}
    for lv in FAP_LEVELS:
        k = int((a <= lv).sum())
        out[f"le_{lv:g}"] = {"k": k, "frac": round(k / len(a), 4) if len(a) else None}
    if len(a):
        out["quantiles_log10_fap"] = {q: round(float(np.quantile(a, q)), 3) for q in (0.01, 0.05, 0.1, 0.25, 0.5, 0.75)}
    return out


def alias_block(fs: list[float], spans: list[float]) -> dict:
    f = np.array(fs)
    exp = [uniform_fractions(s) for s in spans]
    hist_edges = [0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10.0001]
    hist = np.histogram(f, bins=hist_edges)[0].tolist()
    # most common best periods (grouped at 0.5 % in frequency)
    order = np.sort(f)
    groups, cur = [], [order[0]]
    for x in order[1:]:
        if x <= cur[0] * 1.005:
            cur.append(x)
        else:
            groups.append(cur)
            cur = [x]
    groups.append(cur)
    groups.sort(key=len, reverse=True)
    return {"n": int(len(f)),
            "near_comb": {"k": int(near_comb(f).sum()), "frac": round(float(near_comb(f).mean()), 4),
                          "uniform_expectation": round(float(np.mean([e["comb"] for e in exp])), 4)},
            "near_spin_4_8": {"k": int(near_spin(f).sum()), "frac": round(float(near_spin(f).mean()), 4),
                              "uniform_expectation": round(float(np.mean([e["spin"] for e in exp])), 4)},
            "f_lt_0.2_frac": round(float((f < 0.2).mean()), 4),
            "uniform_expectation_f_lt_0.2": round(float(np.mean([(periods2.frequency_grid(s) < 0.2).mean() for s in spans])), 4),
            "histogram_f_per_d": {"edges": hist_edges, "counts": hist},
            "top_period_groups": [{"period_d_median": round(1 / float(np.median(g)), 4), "count": len(g)} for g in groups[:10]]}


def coincidence(rows: list[tuple[float, float]], prefs: list[float], spans: list[float]) -> dict:
    """rows: (best period, log10 fap). Probability over (row, P_ref) pairs."""
    P = np.array([r[0] for r in rows])
    F = np.array([r[1] for r in rows])
    R = np.array(prefs)
    ratio = P[:, None] / R[None, :]
    m = np.abs(ratio - 1) <= MATCH_TOL
    hm = (np.abs(ratio / 0.5 - 1) <= MATCH_TOL) | (np.abs(ratio / 2 - 1) <= MATCH_TOL)
    any_ = m | hm
    out = {"n_results": int(len(P)), "n_p_ref": int(len(R))}

    def block(mask_rows):
        return {"p_match": round(float((m & mask_rows[:, None]).mean()), 5),
                "p_harmonic": round(float((hm & ~m & mask_rows[:, None]).mean()), 5),
                "p_match_or_harmonic": round(float((any_ & mask_rows[:, None]).mean()), 5),
                "n_rows_passing": int(mask_rows.sum())}
    out["no_cut"] = block(np.ones(len(P), dtype=bool))
    for lv in FAP_LEVELS:
        out[f"fap_le_{lv:g}"] = block(F <= lv)
    # expectation for best frequencies uniform over the periods2 grid (median span)
    g = periods2.frequency_grid(float(np.median(spans)))
    gp = 1 / g
    rr = gp[:, None] / R[None, :]
    um = np.abs(rr - 1) <= MATCH_TOL
    uh = (np.abs(rr / 0.5 - 1) <= MATCH_TOL) | (np.abs(rr / 2 - 1) <= MATCH_TOL)
    out["uniform_grid_expectation"] = {"p_match": round(float(um.mean()), 5),
                                       "p_match_or_harmonic": round(float((um | uh).mean()), 5)}
    # per P_ref: fraction of null results matching (match or harmonic), no cut
    per = any_.mean(axis=0)
    out["per_p_ref_max"] = {"p_ref": float(R[int(np.argmax(per))]), "p": round(float(per.max()), 5)}
    return out


def binned(rows, key, edges, outcome_key="outcome"):
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = [r for r in rows if r[key] is not None and lo <= r[key] < hi]
        n = len(sel)
        k = sum(1 for r in sel if r[outcome_key] == "match")
        kh = sum(1 for r in sel if r[outcome_key] == "harmonic")
        out.append({"bin": [lo, hi], "n": n, "recovered": k, "frac": round(k / n, 3) if n else None,
                    "harmonic": kh})
    return out


def stage_summary() -> None:
    S = json.loads((EVIDENCE / "pilot-samples.json").read_text())
    _, e1 = read_jsonl(EVIDENCE / "pilot-exp1-gaussian-null.jsonl")
    _, e2 = read_jsonl(EVIDENCE / "pilot-exp2-real-null.jsonl")
    _, e3 = read_jsonl(EVIDENCE / "pilot-exp3-injection.jsonl")
    _, e4 = read_jsonl(EVIDENCE / "pilot-exp4-benchmark.jsonl")
    _, e7 = read_jsonl(EVIDENCE / "pilot-exp7-flags-errors.jsonl")
    out = {"credit": "ESA/Gaia/DPAC (Gaia Collaboration et al. 2016b; 2026b)"}
    # exp 1
    d1 = [(d, r["span_d"]) for r in e1 for d in r["draws"] if d["period"]]
    out["exp1"] = {"n_sources": len(e1), "n_draws": len(d1), "fap": fap_table([d["log10_fap"] for d, _ in d1]),
                   "per_source_min_fap_le": {f"{lv:g}": round(float(np.mean([min(d["log10_fap"] for d in r["draws"]) <= lv for r in e1])), 4) for lv in FAP_LEVELS}}
    # exp 2
    out["exp2"] = {}
    for name in ("constant", "unflagged"):
        rows = [r for r in e2 if r["sample"] == name and r["period"]]
        out["exp2"][name] = {"n": len(rows), "fap": fap_table([r["log10_fap"] for r in rows])}
        if name == "unflagged":
            by = {}
            for r in rows:
                by.setdefault(r["phot_variable_flag"], []).append(r["log10_fap"])
            out["exp2"]["unflagged_by_flag"] = {k: fap_table(v) for k, v in by.items()}
    # exp 3
    inj = [{**i, "n": r["n"], "median_g": r["median_g"]} for r in e3 for i in r["injections"]]
    out["exp3"] = {"n_injections": len(inj),
                   "overall": {"match": sum(i["outcome"] == "match" for i in inj),
                               "harmonic": sum(i["outcome"] == "harmonic" for i in inj),
                               "other": sum(i["outcome"] == "other" for i in inj),
                               "none": sum(i["outcome"] == "none" for i in inj),
                               "injected_f_masked": sum(i["f_inj_masked_by_periods2"] for i in inj)},
                   "by_period_d": binned(inj, "p_inj", [0.1, 0.3, 1, 3, 10, 30, 100.0001]),
                   "by_amp_over_scatter": binned(inj, "amp_over_scatter", [0, 0.25, 0.5, 1, 2, 4, 8, 1e9]),
                   "by_median_g": binned(inj, "median_g", [0, 13, 15, 16, 17, 18, 19, 20, 30]),
                   "by_n_points": binned(inj, "n", [50, 60, 70, 80, 100, 150, 10000])}
    for lv in FAP_LEVELS:
        k = sum(1 for i in inj if i["outcome"] == "match" and i["log10_fap"] is not None and i["log10_fap"] <= lv)
        out["exp3"].setdefault("recovered_and_fap_le", {})[f"{lv:g}"] = {"k": k, "frac": round(k / len(inj), 4)}
    hi = [i for i in inj if i["amp_over_scatter"] and i["amp_over_scatter"] >= 2]
    out["exp3"]["amp_over_scatter_ge_2_by_period_d"] = binned(hi, "p_inj", [0.1, 0.3, 1, 3, 10, 30, 100.0001])
    # exp 4
    t4 = {}
    for r in e4:
        for b, v in r["bands"].items():
            c = t4.setdefault(r["table"], {}).setdefault(b, {"n_sources": 0, "evaluable": 0, "match": 0, "harmonic": 0, "other": 0,
                                                             "match_with_fap_le_-5": 0})
            c["n_sources"] += 1
            if v.get("evaluable"):
                c["evaluable"] += 1
                c[v["outcome"]] += 1
                if v["outcome"] == "match" and v["log10_fap"] <= -5:
                    c["match_with_fap_le_-5"] += 1
    for tab, bands in t4.items():
        rows = [r for r in e4 if r["table"] == tab]
        bands["_p_pub_in_0.1_100d"] = sum(r["p_pub_in_grid"] for r in rows)
        bands["_f_pub_masked"] = sum(r["f_pub_masked_by_periods2"] for r in rows)
        bands["_n"] = len(rows)
        ing = [r for r in rows if r["p_pub_in_grid"] and not r["f_pub_masked_by_periods2"]]
        bands["_G_match_among_in_grid_unmasked"] = {"n": len(ing), "match": sum(r["bands"]["G"].get("outcome") == "match" for r in ing),
                                                    "harmonic": sum(r["bands"]["G"].get("outcome") == "harmonic" for r in ing)}
    out["exp4"] = t4
    # exp 5
    f1 = [d["f_best"] for d, _ in d1]
    s1 = [s for _, s in d1]
    out["exp5"] = {"exp1_gaussian": alias_block(f1, s1)}
    for name in ("constant", "unflagged"):
        rows = [r for r in e2 if r["sample"] == name and r["period"]]
        out["exp5"][f"exp2_{name}"] = alias_block([r["f_best"] for r in rows], [r["span_d"] for r in rows])
        for lv in (-3.0, -5.0):
            sel = [r for r in rows if r["log10_fap"] <= lv]
            if len(sel) >= 5:
                out["exp5"][f"exp2_{name}_fap_le_{lv:g}"] = alias_block([r["f_best"] for r in sel], [r["span_d"] for r in sel])
    # exp 6
    pos = S["exclusion"]["candidates"] + S["exclusion"]["without_position"]
    prefs = [c["period_r"] for c in pos if c.get("period_r")]
    out["exp6"] = {"p_ref_source": f"period_r of the {len(prefs)} known_candidate_ids at {REG_COMMIT} that state one",
                   "p_ref_list": prefs,
                   "exp1_gaussian": coincidence([(d["period"], d["log10_fap"]) for d, _ in d1], prefs, s1)}
    for name in ("constant", "unflagged"):
        rows = [r for r in e2 if r["sample"] == name and r["period"]]
        out["exp6"][f"exp2_{name}"] = coincidence([(r["period"], r["log10_fap"]) for r in rows], prefs, [r["span_d"] for r in rows])
    # exp 7
    fr = np.array([r["frac_removed_g"] for r in e7])
    ra = np.array([r["mad_over_sigma_div_0.6745"] for r in e7 if r["mad_over_sigma_div_0.6745"]])
    out["exp7"] = {"n": len(e7),
                   "frac_rows_removed_g": {"median": round(float(np.median(fr)), 4), "mean": round(float(fr.mean()), 4),
                                           "p90": round(float(np.quantile(fr, 0.9)), 4), "max": round(float(fr.max()), 4)},
                   "robust_scatter_over_error": {"median": round(float(np.median(ra)), 3),
                                                 "q25": round(float(np.quantile(ra, 0.25)), 3), "q75": round(float(np.quantile(ra, 0.75)), 3)},
                   "robust_scatter_over_error_by_g": []}
    for lo, hi_ in [(0, 15), (15, 17), (17, 19), (19, 30)]:
        sel = [r["mad_over_sigma_div_0.6745"] for r in e7 if r["median_g"] is not None and lo <= r["median_g"] < hi_ and r["mad_over_sigma_div_0.6745"]]
        out["exp7"]["robust_scatter_over_error_by_g"].append({"g": [lo, hi_], "n": len(sel), "median": round(float(np.median(sel)), 3) if sel else None})
    fl = {}
    tot_rows = sum(r["n_rows"] for r in e7)
    for c in FLAG_COLS:
        if c in ("phot_ccd_proc_flags", "xp_ccd_info_flags"):
            fl[c] = {"rows_any_nonzero": sum(r["flags"][c]["rows_any_nonzero"] for r in e7),
                     "elements": sum(r["flags"][c]["elements"] for r in e7),
                     "elements_nonzero": sum(r["flags"][c]["elements_nonzero"] for r in e7),
                     "rows_null": sum(r["flags"][c]["rows_null"] for r in e7)}
        else:
            vc = {}
            for r in e7:
                for v, k in r["flags"][c]["top_values"]:
                    vc[v] = vc.get(v, 0) + k
            fl[c] = {"rows_nonzero": sum(r["flags"][c]["rows_nonzero"] for r in e7),
                     "rows_null": sum(r["flags"][c]["rows_null"] for r in e7),
                     "top_values_from_per_source_top5": sorted(vc.items(), key=lambda kv: -kv[1])[:8]}
    out["exp7"]["flags"] = {"total_rows": tot_rows, **fl}
    (EVIDENCE / "pilot-summary.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "exp6"}, indent=1)[:20000])
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "p_ref_list"} if isinstance(v, dict) else v
                      for k, v in out["exp6"].items()}, indent=1))


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage == "select":
        stage_select()
    elif stage == "select_unflagged":
        stage_select_unflagged()
    elif stage == "run":
        lim = int(sys.argv[2]) if len(sys.argv) > 2 else None
        only = sys.argv[3].split(",") if len(sys.argv) > 3 else None
        stage_run(only, lim)
    elif stage == "summary":
        stage_summary()
    else:
        raise SystemExit("stage: select | run [limit] [exp1,exp2,...] | summary")
