#!/usr/bin/env python3
"""Stage 1 of plan.md: positive controls with 8-100 d periods established from ZTF alone.

Pool: ZTF DR24 r-band light curves (filterid 2, nepochs >= 100) of the 15 local HATS partitions, rows with
catflags == 0, ranked by sha256("extval:" + objectid), objects within 5" of a candidate position left out.
Screen: band_search.band_peak(t, r, 0.01, 0.125), log10 FAP <= -10.
Established: periods2.best_period on r (>= 100 points) and on g (filterid 1, >= 50 points, nearest within 1.5"
among those): both in 8-100 d, within 1 % of each other, both log10 FAP <= -10; the r period found again by
band_peak in each half of the r light curve split at its median time (within 2 %, log10 FAP <= -5).
Only after an object is established: the Gaia DR4 cone (nearest within 1.5", no other source within 3"
brighter than G + 2) and the count of its G epochs after the PoC row filters (>= 50). No Gaia variability flag,
period or magnitude series is read here. One control per Gaia source (first in hash order). Stop at 1,500
controls with a usable counterpart or 200,000 screened.

Work is done in hash-ordered chunks with a checkpoint under tmp/cache/<study>/; `run` resumes, `finish` writes
evidence/controls.jsonl (ZTF-derived values and ids; no Gaia catalogue values). Credit: ZTF (Caltech/IPAC), ESA/Gaia/DPAC.
"""

from __future__ import annotations

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import glob
import hashlib
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import duckdb
import numpy as np

from ultrastronomy import data_paths, gaia_dr4, periods, periods2
from ultrastronomy.band_search import band_peak

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
REPO = HERE.parents[1]
PREFIX = "extval:"
F_LO, F_HI = 0.01, 0.125
SCREEN_FAP = -10.0
EST_FAP = -10.0
HALF_FAP = -5.0
P_RANGE = (8.0, 100.0)
RG_TOL = 0.01
HALF_TOL = 0.02
R_MIN, G_MIN = 100, 50
G_RADIUS_ARCSEC = 1.5
GAIA_MATCH_ARCSEC, GAIA_BLEND_ARCSEC, GAIA_BLEND_DMAG = 1.5, 3.0, 2.0
GAIA_MIN_EPOCHS = 50
EXCL_ARCSEC = 5.0
TARGET, MAX_SCREEN = 1500, 200_000
CHUNK = 10_000
WORKERS = 4


def ztf_files() -> list[str]:
    return sorted(glob.glob(str(data_paths.data_dir() / "hats/ztf_dr24/lc/dataset/Norder=*/Dir=*/Npix=*/*.parquet")))


def cache(name: str) -> Path:
    return data_paths.study_untracked_file(EVIDENCE, name)


def connect():
    con = duckdb.connect(":memory:")
    con.execute("SET threads=4; SET memory_limit='4GB'; SET preserve_insertion_order=false;")
    return con


def candidate_positions() -> list[tuple[str, float, float]]:
    objs = json.loads((REPO / "studies/2026-12-07-gaia-dr4-candidate-reevaluation/evidence/objects.json").read_text())
    out = []
    for o in objs:
        for i, v in o["inputs"].items():
            if v.get("ra") is not None:
                out.append((i, float(v["ra"]), float(v["dec"])))
    return out


def sep_arcsec(ra1, dec1, ra2, dec2):
    ra1, dec1, ra2, dec2 = map(np.radians, (ra1, dec1, ra2, dec2))
    a = np.sin((dec2 - dec1) / 2) ** 2 + np.cos(dec1) * np.cos(dec2) * np.sin((ra2 - ra1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(np.minimum(a, 1.0)))) * 3600


# --- ranking ------------------------------------------------------------------------------------


def stage_rank() -> None:
    t0 = time.time()
    con = connect()
    rows = con.execute(
        "SELECT objectid, Npix, objra, objdec, nepochs, sha256(? || objectid::VARCHAR) AS hk "
        "FROM read_parquet(?, hive_partitioning=true) WHERE filterid = 2 AND nepochs >= 100 ORDER BY hk",
        [PREFIX, ztf_files()]).fetchall()
    some = rows[:20]
    assert all(hashlib.sha256(f"{PREFIX}{int(r[0])}".encode()).hexdigest() == r[5] for r in some)
    cand = candidate_positions()
    ra = np.array([r[2] for r in rows], float)
    dec = np.array([r[3] for r in rows], float)
    excl = np.zeros(len(rows), bool)
    for _, cra, cdec in cand:
        near = np.abs(dec - cdec) < 0.01
        idx = np.flatnonzero(near)
        if len(idx):
            excl[idx[sep_arcsec(ra[idx], dec[idx], cra, cdec) <= EXCL_ARCSEC]] = True
    ranked = [{"objectid": int(r[0]), "npix": int(r[1]), "ra": float(r[2]), "dec": float(r[3]), "nepochs": int(r[4]),
               "hk": r[5]} for r, e in zip(rows, excl) if not e]
    with cache("ranked.json").open("w") as fh:
        json.dump({"n_pool": len(rows), "n_excluded_near_candidates": int(excl.sum()), "n_candidate_positions": len(cand),
                   "hash_check_20": True, "ranked": ranked}, fh)
    print(f"ranked {len(rows)} (excluded {int(excl.sum())}) in {time.time()-t0:.0f}s")


# --- per-object work (worker processes) ---------------------------------------------------------


def _init():
    periods.THREADS = 1  # one thread per worker process; four processes


def clean(hmjd, mag, cf):
    if hmjd is None:
        return np.array([]), np.array([])
    t = np.array(hmjd, float)
    m = np.array([np.nan if x is None else x for x in mag], float)
    c = np.array([-1 if x is None else x for x in cf], int)
    ok = np.isfinite(t) & np.isfinite(m) & (c == 0)
    o = np.argsort(t[ok])
    return t[ok][o], m[ok][o]


def r_stage(item):
    """Screen and the r-band part of establishment. Returns a dict (always) with the outcome."""
    oid, hmjd, mag, cf = item
    t, m = clean(hmjd, mag, cf)
    out = {"objectid": oid, "n_r": int(len(t))}
    s = band_peak(t, m, F_LO, F_HI)
    if s is None:
        out["stop"] = "screen_not_evaluable"
        return out
    out["screen"] = {"period": round(s["period"], 6), "log10_fap": s["log10_fap"]}
    if s["log10_fap"] > SCREEN_FAP:
        out["stop"] = "screen"
        return out
    if len(t) < R_MIN:
        out["stop"] = "r_points"
        return out
    r = periods2.best_period(t, m)
    out["r"] = r
    if r is None or not (P_RANGE[0] <= r["period"] <= P_RANGE[1]) or r["log10_fap"] > EST_FAP:
        out["stop"] = "r_period"
        return out
    tm = float(np.median(t))
    halves = []
    for sel in (t < tm, t >= tm):
        hb = band_peak(t[sel], m[sel], F_LO, F_HI)
        ok = hb is not None and abs(hb["period"] / r["period"] - 1) <= HALF_TOL and hb["log10_fap"] <= HALF_FAP
        halves.append({"period": None if hb is None else round(hb["period"], 6),
                       "log10_fap": None if hb is None else hb["log10_fap"], "ok": bool(ok), "n": int(sel.sum())})
    out["halves"] = halves
    if not all(x["ok"] for x in halves):
        out["stop"] = "halves"
        return out
    # semi-amplitude of a sinusoid at P_ZTF (least squares with a constant)
    w = 2 * math.pi / r["period"]
    X = np.column_stack([np.ones_like(t), np.sin(w * t), np.cos(w * t)])
    coef, *_ = np.linalg.lstsq(X, m, rcond=None)
    out["r_semi_amplitude_mag"] = round(float(math.hypot(coef[1], coef[2])), 5)
    out["r_median_mag"] = round(float(np.median(m)), 4)
    out["stop"] = None
    return out


def g_stage(item):
    oid, p_r, gid, hmjd, mag, cf = item
    t, m = clean(hmjd, mag, cf)
    out = {"objectid": oid, "g_objectid": gid, "n_g": int(len(t))}
    g = periods2.best_period(t, m) if len(t) >= G_MIN else None
    out["g"] = g
    ok = (g is not None and P_RANGE[0] <= g["period"] <= P_RANGE[1] and g["log10_fap"] <= EST_FAP
          and abs(g["period"] / p_r - 1) <= RG_TOL)
    out["established"] = bool(ok)
    return out


# --- chunks -------------------------------------------------------------------------------------


def fetch_lcs(con, ids: list[int], filterid: int):
    con.execute("CREATE OR REPLACE TEMP TABLE want AS SELECT unnest(?::BIGINT[]) AS objectid", [ids])
    rows = con.execute(
        "SELECT o.objectid, o.lightcurve.hmjd, o.lightcurve.mag, o.lightcurve.catflags FROM read_parquet(?) o "
        "SEMI JOIN want w ON o.objectid = w.objectid WHERE o.filterid = ?", [ztf_files(), filterid]).fetchall()
    return {int(r[0]): (r[1], r[2], r[3]) for r in rows}


def fetch_g_neighbours(con, objs: list[dict]):
    """g objects within a 1.5" box of each object; nearest within 1.5" among those with >= 50 clean rows."""
    rad = G_RADIUS_ARCSEC / 3600
    rows = [(o["objectid"], o["dec"] - rad, o["dec"] + rad,
             o["ra"] - rad / max(math.cos(math.radians(o["dec"])), 1e-6),
             o["ra"] + rad / max(math.cos(math.radians(o["dec"])), 1e-6)) for o in objs]
    con.execute("CREATE OR REPLACE TEMP TABLE box (rid BIGINT, dlo DOUBLE, dhi DOUBLE, rlo DOUBLE, rhi DOUBLE)")
    con.executemany("INSERT INTO box VALUES (?, ?, ?, ?, ?)", rows)
    res = con.execute(
        "SELECT b.rid, o.objectid, o.objra, o.objdec, o.lightcurve.hmjd, o.lightcurve.mag, o.lightcurve.catflags "
        "FROM read_parquet(?) o JOIN box b ON o.objdec BETWEEN b.dlo AND b.dhi AND o.objra BETWEEN b.rlo AND b.rhi "
        "WHERE o.filterid = 1", [ztf_files()]).fetchall()
    pos = {o["objectid"]: (o["ra"], o["dec"]) for o in objs}
    best: dict[int, tuple] = {}
    for rid, gid, gra, gdec, hm, mg, cf in res:
        d = float(sep_arcsec(pos[rid][0], pos[rid][1], float(gra), float(gdec)))
        if d > G_RADIUS_ARCSEC:
            continue
        n = int(sum(1 for a, b, c in zip(hm or [], mg or [], cf or []) if a is not None and b is not None and c == 0))
        if n < G_MIN:
            continue
        if rid not in best or d < best[rid][0]:
            best[rid] = (d, int(gid), hm, mg, cf)
    return best


def gaia_counterpart(o: dict) -> dict:
    try:
        rows = gaia_dr4.cone(o["ra"], o["dec"], GAIA_BLEND_ARCSEC / 3600, columns=["phot_g_mean_mag"])
    except gaia_dr4.NotInStore:
        return {"usable": False, "reason": "not_in_gaia_store"}
    if not rows or rows[0]["dist_arcsec"] > GAIA_MATCH_ARCSEC:
        return {"usable": False, "reason": "no_dr4_source_within_1.5arcsec", "n_within_3arcsec": len(rows)}
    p = rows[0]
    out = {"gaia_source_id": int(p["source_id"]), "sep_arcsec": round(float(p["dist_arcsec"]), 3), "n_within_3arcsec": len(rows)}
    g0 = p.get("phot_g_mean_mag")
    if g0 is None or not math.isfinite(float(g0)):
        return {**out, "usable": False, "reason": "primary_without_G_blending_not_evaluable"}
    blend = [r for r in rows[1:] if r.get("phot_g_mean_mag") is not None and float(r["phot_g_mean_mag"]) < float(g0) + GAIA_BLEND_DMAG]
    if blend:
        return {**out, "usable": False, "reason": "blended_within_3arcsec"}
    return {**out, "usable": None, "reason": None}  # epoch count decides


def gaia_epoch_counts(ids: list[int]) -> dict[int, int]:
    if not ids:
        return {}
    root = gaia_dr4.default_root()
    regions = gaia_dr4._local_regions(root, gaia_dr4.EPOCH)
    need = {gaia_dr4.region_of(s, regions) for s in ids} - {None}
    files = gaia_dr4._region_files(root, gaia_dr4.EPOCH, need)
    con = connect()
    return {int(s): int(n) for s, n in con.execute(
        "SELECT source_id, count(*) FROM read_parquet(?) WHERE source_id IN (SELECT unnest(?::BIGINT[])) "
        "AND isfinite(g_obs_time) AND isfinite(g_flux) AND g_flux > 0 AND g_n_obs > 0 GROUP BY source_id",
        [files, ids]).fetchall()}


def stage_run(max_chunks: int | None = None) -> None:
    R = json.loads(cache("ranked.json").read_text())
    ranked = R["ranked"]
    ck = cache("checkpoint.jsonl")
    done = {}
    if ck.exists():
        for line in ck.read_text().splitlines():
            c = json.loads(line)
            done[c["chunk"]] = c
    con = connect()
    pool = Pool(WORKERS, initializer=_init)
    seen_gaia = set()
    n_usable = 0
    for c in sorted(done.values(), key=lambda c: c["chunk"]):
        for e in c["established"]:
            if e["gaia"].get("usable") and e["gaia"]["gaia_source_id"] not in seen_gaia:
                seen_gaia.add(e["gaia"]["gaia_source_id"])
                n_usable += 1
    k = 0
    while True:
        ci = len(done)
        lo = ci * CHUNK
        if lo >= min(MAX_SCREEN, len(ranked)) or n_usable >= TARGET:
            break
        if max_chunks is not None and k >= max_chunks:
            break
        t0 = time.time()
        part = ranked[lo:min(lo + CHUNK, MAX_SCREEN, len(ranked))]
        lcs = fetch_lcs(con, [p["objectid"] for p in part], 2)
        t_fetch = time.time() - t0
        items = [(p["objectid"], *lcs.get(p["objectid"], (None, None, None))) for p in part]
        rres = pool.map(r_stage, items, chunksize=50)
        t_r = time.time() - t0 - t_fetch
        stops = {}
        for x in rres:
            stops[str(x["stop"])] = stops.get(str(x["stop"]), 0) + 1
        meta = {p["objectid"]: p for p in part}
        surv = [x for x in rres if x["stop"] is None]
        est = []
        if surv:
            nb = fetch_g_neighbours(con, [meta[x["objectid"]] for x in surv])
            gitems = [(x["objectid"], x["r"]["period"], nb[x["objectid"]][1], *nb[x["objectid"]][2:])
                      for x in surv if x["objectid"] in nb]
            stops["g_no_neighbour_ge_50"] = sum(1 for x in surv if x["objectid"] not in nb)
            gres = {g["objectid"]: g for g in pool.map(g_stage, gitems, chunksize=4)}
            for x in surv:
                g = gres.get(x["objectid"])
                if g is None:
                    continue
                if not g["established"]:
                    stops["g_period"] = stops.get("g_period", 0) + 1
                    continue
                p = meta[x["objectid"]]
                rec = {"objectid": x["objectid"], "rank_hash": p["hk"], "rank": lo + part.index(p) + 1, "npix": p["npix"],
                       "ra": p["ra"], "dec": p["dec"], "n_r": x["n_r"], "p_ztf": x["r"]["period"],
                       "r_log10_fap": x["r"]["log10_fap"], "screen": x["screen"], "halves": x["halves"],
                       "r_semi_amplitude_mag": x["r_semi_amplitude_mag"], "r_median_mag": x["r_median_mag"],
                       "g_objectid": g["g_objectid"], "n_g": g["n_g"], "p_g": g["g"]["period"], "g_log10_fap": g["g"]["log10_fap"]}
                est.append(rec)
        stops["established"] = len(est)
        for e in est:  # Gaia only now, after establishment
            e["gaia"] = gaia_counterpart(e)
        cnt = gaia_epoch_counts([e["gaia"]["gaia_source_id"] for e in est if e["gaia"].get("usable") is None])
        for e in est:
            gg = e["gaia"]
            if gg.get("usable") is None:
                n = cnt.get(gg["gaia_source_id"], 0)
                gg["n_g_epochs_filtered"] = n
                gg["usable"] = n >= GAIA_MIN_EPOCHS
                gg["reason"] = None if gg["usable"] else "fewer_than_50_G_epochs"
            if gg["usable"]:
                if gg["gaia_source_id"] in seen_gaia:
                    gg["duplicate_of_earlier_control"] = True
                else:
                    seen_gaia.add(gg["gaia_source_id"])
                    n_usable += 1
        rec = {"chunk": ci, "ranks": [lo + 1, lo + len(part)], "n": len(part), "n_lc_rows_fetched": len(lcs),
               "stops": stops, "seconds": {"fetch": round(t_fetch, 1), "r_stage": round(t_r, 1),
                                            "total": round(time.time() - t0, 1)}, "established": est}
        with ck.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")
        done[ci] = rec
        k += 1
        print(f"chunk {ci} ranks {rec['ranks']} stops {stops} usable so far {n_usable} {rec['seconds']}", flush=True)
    pool.close()
    pool.join()
    print(f"run stopped: chunks {len(done)}, usable {n_usable}")


def stage_finish() -> None:
    R = json.loads(cache("ranked.json").read_text())
    chunks = sorted((json.loads(x) for x in cache("checkpoint.jsonl").read_text().splitlines()), key=lambda c: c["chunk"])
    est = [e for c in chunks for e in c["established"]]
    est.sort(key=lambda e: e["rank"])
    seen, controls, other = set(), [], []
    last_rank = None
    for e in est:
        g = e["gaia"]
        if g.get("usable") and g["gaia_source_id"] not in seen and len(controls) < TARGET:
            seen.add(g["gaia_source_id"])
            controls.append(e)
            if len(controls) == TARGET:
                last_rank = e["rank"]
    screened_total = sum(c["n"] for c in chunks)
    n_screened = last_rank if last_rank is not None else screened_total
    cut = [e for e in est if e["rank"] <= n_screened]
    stops = {}
    for c in chunks:
        for k_, v in c["stops"].items():
            stops[k_] = stops.get(k_, 0) + v
    reasons = {}
    for e in cut:
        r = "control" if e in controls else (e["gaia"].get("reason") or ("duplicate_gaia_source" if e["gaia"].get("usable") else "?"))
        reasons[r] = reasons.get(r, 0) + 1
    hdr = {"credit": "ZTF (Caltech/IPAC); ESA/Gaia/DPAC",
           "definition": __doc__, "n_pool": R["n_pool"], "n_excluded_near_candidates": R["n_excluded_near_candidates"],
           "n_screened": n_screened, "stop_reason": "target reached" if last_rank else "pool or 200,000 screened exhausted",
           "n_established": len(cut), "n_controls": len(controls), "established_outcomes": reasons,
           "stage_stops_over_all_chunks_processed": stops, "screened_in_processed_chunks": screened_total,
           "fields": "ZTF-derived values and ids; gaia block holds only the source id, separation, counts and flags"}
    lines = [json.dumps({"header": hdr})]
    for e in cut:
        e = dict(e)
        e["is_control"] = e in controls
        lines.append(json.dumps(e))
    (EVIDENCE / "controls.jsonl").write_text("\n".join(lines) + "\n")
    print(json.dumps({k: v for k, v in hdr.items() if k != "definition"}, indent=1))


if __name__ == "__main__":
    EVIDENCE.mkdir(exist_ok=True)
    st = sys.argv[1]
    if st == "rank":
        stage_rank()
    elif st == "run":
        stage_run(int(sys.argv[2]) if len(sys.argv) > 2 else None)
    elif st == "finish":
        stage_finish()
    else:
        raise SystemExit("stage: rank | run [max_chunks] | finish")
