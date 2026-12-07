#!/usr/bin/env python3
"""Exploratory yield pilot for a redesigned control selection (ZTF only; no Gaia data is read).

Pool and exclusions as controls.py; rank by sha256("extval2-pilot:" + objectid); the first 50,000 r light curves.
Establishment v2:
  1. screen: band_search.band_peak(t, r, 0.01, 0.125), log10 FAP <= -10;
  2. periods2.best_period on r (>= 100 points); if its best period is outside 8-100 d with log10 FAP <= -10,
     subtract a least-squares sinusoid plus first harmonic at that frequency f0 and run band_peak on the
     residual; otherwise band_peak on the raw r;
  3. the same on g (nearest g object within 1.5" among those with >= 50 clean rows);
  4. r and g band periods within 1 %, both log10 FAP <= -10;
  5. half-split persistence of the (residual) r: band_peak in each half within 2 %, log10 FAP <= -5.
For prewhitened cases, P is checked against aliases of f0: |1/P - |f0 - k|| and |1/P - |f0 +- k/365.25|| within
2 % of 1/P, k = 0..3. Writes tmp/cache/<study>/pilot-yield-v2.json. Not committed. Credit: ZTF (Caltech/IPAC).
"""

from __future__ import annotations

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import hashlib
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import controls as C  # noqa: E402  (pool, exclusions, ZTF readers; no Gaia call is made here)

from ultrastronomy import periods2  # noqa: E402
from ultrastronomy.band_search import band_peak  # noqa: E402

PREFIX = "extval2-pilot:"
N_FIRST = 50_000
CHUNK = 10_000
FAP = -10.0
ALIAS_TOL = 0.02


def rank() -> tuple[list[dict], dict]:
    con = C.connect()
    rows = con.execute(
        "SELECT objectid, Npix, objra, objdec, sha256(? || objectid::VARCHAR) AS hk "
        "FROM read_parquet(?, hive_partitioning=true) WHERE filterid = 2 AND nepochs >= 100 ORDER BY hk",
        [PREFIX, C.ztf_files()]).fetchall()
    assert all(hashlib.sha256(f"{PREFIX}{int(r[0])}".encode()).hexdigest() == r[4] for r in rows[:20])
    ra = np.array([r[2] for r in rows], float)
    dec = np.array([r[3] for r in rows], float)
    excl = np.zeros(len(rows), bool)
    for _, cra, cdec in C.candidate_positions():
        idx = np.flatnonzero(np.abs(dec - cdec) < 0.01)
        if len(idx):
            excl[idx[C.sep_arcsec(ra[idx], dec[idx], cra, cdec) <= C.EXCL_ARCSEC]] = True
    ranked = [{"objectid": int(r[0]), "npix": int(r[1]), "ra": float(r[2]), "dec": float(r[3]), "hk": r[4]}
              for r, e in zip(rows, excl) if not e]
    return ranked, {"n_pool": len(rows), "n_excluded_near_candidates": int(excl.sum())}


def harmonic_fit(t, m, f):
    w = 2 * math.pi * f
    X = np.column_stack([np.ones_like(t), np.sin(w * t), np.cos(w * t), np.sin(2 * w * t), np.cos(2 * w * t)])
    coef, *_ = np.linalg.lstsq(X, m, rcond=None)
    return m - X @ coef


def process(t, m, min_full):
    """Steps 2/3 for one band. Returns the series used and the band result."""
    out = {"n": int(len(t))}
    if len(t) < min_full:
        out["stop"] = "points"
        return None, out
    full = periods2.best_period(t, m)
    out["full"] = full
    y = m
    if full is not None and not (8.0 <= full["period"] <= 100.0) and full["log10_fap"] <= FAP:
        y = harmonic_fit(t, m, 1.0 / full["period"])
        out["prewhitened"] = True
        out["f0"] = 1.0 / full["period"]
        out["removed_period"] = full["period"]
    else:
        out["prewhitened"] = False
    b = band_peak(t, y, C.F_LO, C.F_HI)
    out["band"] = None if b is None else {"period": round(b["period"], 6), "log10_fap": b["log10_fap"]}
    return y, out


def r_work(item):
    oid, hm, mg, cf = item
    t, m = C.clean(hm, mg, cf)
    res = {"objectid": oid, "n_r": int(len(t))}
    s = band_peak(t, m, C.F_LO, C.F_HI)
    if s is None:
        res["stop"] = "1_screen_not_evaluable"
        return res
    if s["log10_fap"] > FAP:
        res["stop"] = "1_screen"
        return res
    y, r = process(t, m, C.R_MIN)
    res["r"] = r
    if y is None:
        res["stop"] = "2_r_points"
        return res
    if r["band"] is None or r["band"]["log10_fap"] > FAP:
        res["stop"] = "2_r_band_fap"
        return res
    # halves (step 5), computed now and applied after steps 3-4
    P = r["band"]["period"]
    tm = float(np.median(t))
    halves = []
    for sel in (t < tm, t >= tm):
        hb = band_peak(t[sel], y[sel], C.F_LO, C.F_HI)
        halves.append(bool(hb is not None and abs(hb["period"] / P - 1) <= C.HALF_TOL and hb["log10_fap"] <= C.HALF_FAP))
    res["halves_ok"] = all(halves)
    w = 2 * math.pi / P
    X = np.column_stack([np.ones_like(t), np.sin(w * t), np.cos(w * t)])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    res["r_semi_amplitude_mag"] = round(float(math.hypot(coef[1], coef[2])), 5)
    res["stop"] = None
    return res


def g_work(item):
    oid, gid, hm, mg, cf = item
    t, m = C.clean(hm, mg, cf)
    _, g = process(t, m, C.G_MIN)
    return {"objectid": oid, "g_objectid": gid, "g": g}


def alias_flags(P: float, f0: float) -> list[str]:
    f = 1.0 / P
    out = []
    for k in range(4):
        cands = {f"|f0-{k}|": abs(f0 - k), f"|f0+{k}/365.25|": abs(f0 + k / 365.25), f"|f0-{k}/365.25|": abs(f0 - k / 365.25)}
        for name, fa in cands.items():
            if abs(f - fa) <= ALIAS_TOL * f:
                out.append(name)
    return sorted(set(out))


def main() -> None:
    t0 = time.time()
    ranked, meta = rank()
    part = ranked[:N_FIRST]
    print(f"ranked {meta} in {time.time()-t0:.0f}s", flush=True)
    con = C.connect()
    stops = {}
    est = []
    prew_r = 0
    reached = {"1_screen_pass": 0, "2_r_band_ok": 0, "3_g_ok": 0, "4_rg_agree": 0, "5_halves_ok": 0}
    pmeta = {p["objectid"]: p for p in part}
    with Pool(C.WORKERS, initializer=C._init) as pool:
        for lo in range(0, len(part), CHUNK):
            tc = time.time()
            ch = part[lo:lo + CHUNK]
            lcs = C.fetch_lcs(con, [p["objectid"] for p in ch], 2)
            rres = pool.map(r_work, [(p["objectid"], *lcs.get(p["objectid"], (None, None, None))) for p in ch], chunksize=50)
            for x in rres:
                if x.get("stop"):
                    stops[x["stop"]] = stops.get(x["stop"], 0) + 1
                if "r" in x:
                    reached["1_screen_pass"] += 1
            ok = [x for x in rres if x.get("stop") is None]
            reached["2_r_band_ok"] += len(ok)
            prew_r += sum(1 for x in ok if x["r"]["prewhitened"])
            nb = C.fetch_g_neighbours(con, [pmeta[x["objectid"]] for x in ok]) if ok else {}
            stops["3_g_no_neighbour_ge_50"] = stops.get("3_g_no_neighbour_ge_50", 0) + sum(1 for x in ok if x["objectid"] not in nb)
            gres = {g["objectid"]: g for g in pool.map(g_work, [(x["objectid"], nb[x["objectid"]][1], *nb[x["objectid"]][2:])
                                                                for x in ok if x["objectid"] in nb], chunksize=2)}
            for x in ok:
                g = gres.get(x["objectid"])
                if g is None:
                    continue
                gb = g["g"].get("band")
                if gb is None or gb["log10_fap"] > FAP:
                    stops["3_g_band_fap"] = stops.get("3_g_band_fap", 0) + 1
                    continue
                reached["3_g_ok"] += 1
                P = x["r"]["band"]["period"]
                if abs(gb["period"] / P - 1) > C.RG_TOL:
                    stops["4_rg_disagree"] = stops.get("4_rg_disagree", 0) + 1
                    continue
                reached["4_rg_agree"] += 1
                if not x["halves_ok"]:
                    stops["5_halves"] = stops.get("5_halves", 0) + 1
                    continue
                reached["5_halves_ok"] += 1
                p = pmeta[x["objectid"]]
                rec = {"objectid": x["objectid"], "npix": p["npix"], "ra": p["ra"], "dec": p["dec"], "rank": part.index(p) + 1,
                       "P": P, "r_band_log10_fap": x["r"]["band"]["log10_fap"], "g_band_period": gb["period"],
                       "g_band_log10_fap": gb["log10_fap"], "n_r": x["n_r"], "n_g": g["g"]["n"],
                       "r_prewhitened": x["r"]["prewhitened"], "r_removed_period": x["r"].get("removed_period"),
                       "g_prewhitened": g["g"]["prewhitened"], "g_removed_period": g["g"].get("removed_period"),
                       "r_full": x["r"]["full"], "g_full": g["g"]["full"], "r_semi_amplitude_mag": x["r_semi_amplitude_mag"]}
                rec["alias_flags_r_f0"] = alias_flags(P, x["r"]["f0"]) if x["r"]["prewhitened"] else []
                rec["alias_flags_g_f0"] = alias_flags(P, g["g"]["f0"]) if g["g"]["prewhitened"] else []
                est.append(rec)
            print(f"chunk {lo // CHUNK}: reached {reached} established {len(est)} ({time.time()-tc:.0f}s)", flush=True)
    n = len(part)
    per100k = len(est) / n * 1e5
    remaining = len(ranked) - n
    pre = [e for e in est if e["r_prewhitened"] or e["g_prewhitened"]]
    dups = 0
    for i, a in enumerate(est):
        for b in est[:i]:
            if float(C.sep_arcsec(a["ra"], a["dec"], b["ra"], b["dec"])) <= 1.5:
                dups += 1
                break
    bands = {"8-15": (8, 15), "15-25.7": (15, 25.7), "25.7-34.6": (25.7, 34.6), "34.6-60": (34.6, 60), "60-100": (60, 100.0001)}
    out = {"definition": __doc__, **meta, "n_pool_after_exclusion": len(ranked), "n_processed": n,
           "stage_reached": reached, "stops": stops,
           "n_established": len(est), "yield_per_100k": per100k,
           "extrapolated_over_remaining_pool": {"remaining": remaining, "expected": per100k * remaining / 1e5},
           "extrapolated_over_whole_pool": per100k * len(ranked) / 1e5,
           "screen_passes_r_prewhitened_frac": prew_r / max(reached["2_r_band_ok"], 1),
           "established_prewhitened": {"r": sum(e["r_prewhitened"] for e in est), "g": sum(e["g_prewhitened"] for e in est),
                                       "either": len(pre), "frac_either": len(pre) / max(len(est), 1)},
           "alias_check": {"r_f0_flagged": sum(1 for e in est if e["alias_flags_r_f0"]),
                           "g_f0_flagged": sum(1 for e in est if e["alias_flags_g_f0"]),
                           "either_flagged": sum(1 for e in est if e["alias_flags_r_f0"] or e["alias_flags_g_f0"]),
                           "of_prewhitened": len(pre), "tolerance": "2 % of 1/P"},
           "period_distribution": {k: sum(1 for e in est if lo <= e["P"] < hi) for k, (lo, hi) in bands.items()},
           "positional_duplicates_within_1.5arcsec": dups,
           "seconds": round(time.time() - t0, 1), "established": est}
    path = C.cache("pilot-yield-v2.json")
    path.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("established", "definition")}, indent=1))


if __name__ == "__main__":
    main()
