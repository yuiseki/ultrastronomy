#!/usr/bin/env python3
"""Autonomous Exploratory Discovery pipeline for Patch hats-n5-4319-p404.

Implements P2-P4 efficiencies:
  - Reuses local ZTF DR24 HATS Parquet (zero download) with strict catflags == 0
  - Bounded CPU parallelization (ProcessPoolExecutor, 4 workers) with resume checkpoints
  - Cheap zero-network triage (alias, local neighbour blend, local ZTF g-band) before external calls
  - Batched/cached unrestricted live VSX, SIMBAD CfA TAP, VizieR targeted + 5" all-catalogue inventory,
    Gaia DR3 astrometry/neighbours, and anonymous Pan-STARRS1 DR2 epoch photometry check

Environment:
  ULTRA_STUDY_OUT_DIR  write evidence/, candidates.json, exploration-registry.json and
                       EXPLORATION_LEDGER.md under this directory instead of over the
                       committed records (the registry is read from the repository and copied).
  ULTRA_OFFLINE=1      refuse any external request not already in evidence/external-cache.json.
"""

from __future__ import annotations

import concurrent.futures
import hashlib
import json
import math
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

from ultrastronomy import mission_discovery as MD, periods2
from ultrastronomy.exploration_registry import (
    ExplorationRegistry,
    PatchRecord,
    alpha_spending_log10_fap_threshold,
    angular_sep_deg,
    bonferroni_log10_fap_threshold,
)

from ultrastronomy import data_paths

STUDY_DIR = Path(__file__).resolve().parent
REPO_ROOT = STUDY_DIR.parents[1]
STUDY_REL = f"studies/{STUDY_DIR.name}"  # how records name this study
_OUT = os.environ.get("ULTRA_STUDY_OUT_DIR", "").strip()
OUT_DIR = Path(_OUT) if _OUT else STUDY_DIR
REGISTRY_IN = REPO_ROOT / "studies" / "exploration-registry.json"
REGISTRY_OUT = OUT_DIR / "exploration-registry.json" if _OUT else REGISTRY_IN
LEDGER_OUT = OUT_DIR / "EXPLORATION_LEDGER.md" if _OUT else REPO_ROOT / "studies" / "EXPLORATION_LEDGER.md"
OFFLINE = os.environ.get("ULTRA_OFFLINE", "") == "1"
EVIDENCE_DIR = OUT_DIR / "evidence"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
CHECKPOINT_PATH = data_paths.study_untracked_file(EVIDENCE_DIR, "checkpoint.json")
CACHE_PATH = data_paths.study_untracked_file(EVIDENCE_DIR, "external-cache.json")

PATCH_ID = "hats-n5-4319-p404"
PARTITION = [5, 0, 4319]
RA_CENTER = 6.046110
DEC_CENTER = -6.694200
RADIUS_DEG = 0.08
UNTIL_HMJD = 61041.0
MIN_POINTS = 100
MAG_MIN = 15.5
MAG_MAX = 18.2
MAX_WORKERS = 4

HATS_PARQUET = Path(
    os.environ.get(
        "ULTRA_ZTF_PARQUET",
        str(data_paths.hats_partition("lc", *PARTITION)),
    )
)
DUCKDB_PY = os.environ.get("ULTRA_DUCKDB_PYTHON", sys.executable)
USER_AGENT = "ultrastronomy-autonomous/1.0 (https://github.com/yuiseki/ultrastronomy)"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def record_input_manifest() -> None:
    """Record a content hash and dataset-relative location, never a machine path."""
    if not HATS_PARQUET.is_file():
        raise FileNotFoundError(f"planned local HATS partition is absent: {HATS_PARQUET.name}")
    digest = hashlib.sha256()
    with HATS_PARQUET.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    relative = f"lc/dataset/Norder={PARTITION[0]}/Dir={PARTITION[1]}/Npix={PARTITION[2]}/part0.snappy.parquet"
    (EVIDENCE_DIR / "input-manifest.json").write_text(
        json.dumps(
            {
                "recorded_at": utc_now(),
                "dataset": "ZTF DR24 light curves",
                "doi": "10.26131/IRSA598",
                "store_configuration": "ULTRA_HATS_DIR",
                "partition_relative_path": relative,
                "size_bytes": HATS_PARQUET.stat().st_size,
                "sha256": digest.hexdigest(),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def load_patch_from_parquet() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Query local HATS Parquet once via DuckDB for all r-band and g-band sources in the cone (+10\" margin)."""
    cos_dec = math.cos(math.radians(DEC_CENTER))
    d_dec = RADIUS_DEG + 0.005
    d_ra = (RADIUS_DEG + 0.005) / max(cos_dec, 0.1)

    py_code = r"""
import duckdb, json, math, sys
pq, ra0, dec0, rad, dra, ddec, until_hmjd = (
    sys.argv[1], float(sys.argv[2]), float(sys.argv[3]),
    float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7])
)
con = duckdb.connect(":memory:")
con.execute("SET threads=4; SET memory_limit='4GB';")
sql = f'''
SELECT objectid, filterid, objra, objdec,
       lightcurve.hmjd AS hmjd, lightcurve.mag AS mag,
       lightcurve.magerr AS magerr, lightcurve.catflags AS catflags
FROM read_parquet('{pq}')
WHERE objra BETWEEN {ra0 - dra} AND {ra0 + dra}
  AND objdec BETWEEN {dec0 - ddec} AND {dec0 + ddec}
  AND filterid IN (1, 2)
'''
r_stars = []
g_stars = []
for oid, fid, ra, dec, hmjd, mag, magerr, cf in con.execute(sql).fetchall():
    # exact great-circle filter
    r1, d1, r2, d2 = math.radians(ra0), math.radians(dec0), math.radians(ra), math.radians(dec)
    a = math.sin(0.5*(d2-d1))**2 + math.cos(d1)*math.cos(d2)*math.sin(0.5*(r2-r1))**2
    sep = math.degrees(2.0 * math.asin(min(1.0, math.sqrt(max(0.0, a)))))
    if sep > rad + (0.003 if fid == 1 else 0.0):
        continue
    ts, ms, es = [], [], []
    for t, m, e, c in zip(hmjd, mag, magerr, cf):
        if t is None or m is None or e is None or c is None:
            continue
        if int(c) != 0:
            continue
        tf, mf, ef = float(t), float(m), float(e)
        if tf >= until_hmjd or not (math.isfinite(tf) and math.isfinite(mf) and math.isfinite(ef)):
            continue
        ts.append(tf); ms.append(mf); es.append(ef)
    if len(ts) < 20:
        continue
    ms_sorted = sorted(ms)
    med = ms_sorted[len(ms_sorted)//2]
    rec = {
        "objectid": int(oid),
        "filterid": int(fid),
        "ra": float(ra),
        "dec": float(dec),
        "n_points": len(ts),
        "med_mag": float(med),
    }
    if fid == 2:
        if len(ts) >= 100 and 15.5 <= med <= 18.2:
            rec["t"] = ts; rec["m"] = ms; rec["e"] = es
        r_stars.append(rec)
    else:
        if med <= 19.8:
            rec["t"] = ts; rec["m"] = ms; rec["e"] = es
            g_stars.append(rec)
print(json.dumps({"r": r_stars, "g": g_stars}))
"""
    proc = subprocess.run(
        [
            DUCKDB_PY,
            "-c",
            py_code,
            str(HATS_PARQUET),
            str(RA_CENTER),
            str(DEC_CENTER),
            str(RADIUS_DEG),
            str(d_ra),
            str(d_dec),
            str(UNTIL_HMJD),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(proc.stdout.strip().splitlines()[-1])
    return payload["r"], payload["g"]


def run_periods2_worker(item: tuple[int, list[float], list[float], list[float]]) -> dict[str, Any]:
    oid, t, m, _e = item
    res = periods2.best_period(t, m)
    if res is None:
        return {"objectid": oid, "period": 0.0, "log10_fap": 0.0}
    return {
        "objectid": oid,
        "period": float(res["period"]),
        "log10_fap": float(res["log10_fap"]),
    }


def http_get_cached(cache: dict[str, Any], key: str, url: str, timeout: int = 30) -> dict[str, Any]:
    if key in cache:
        return cache[key]
    if OFFLINE:
        raise RuntimeError(f"ULTRA_OFFLINE=1 and no cached response for {key}")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    ts = utc_now()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            res = {"ok": True, "status": resp.status, "url": url, "checked_at": ts, "body": body, "error": None}
    except urllib.error.HTTPError as e:
        res = {"ok": False, "status": e.code, "url": url, "checked_at": ts, "body": "", "error": f"HTTPError {e.code}"}
    except Exception as e:
        res = {"ok": False, "status": None, "url": url, "checked_at": ts, "body": "", "error": f"{type(e).__name__}: {e}"}
    cache[key] = res
    time.sleep(0.15)
    return res


def vizier_tsv_error(text: str) -> str | None:
    lines = text.splitlines()
    if any(line.strip().lower().startswith("content-type: application/x-votable+xml") for line in lines[:5]):
        return "VizieR returned a VOTable error response instead of TSV"
    if any("#INFO" in line and "Error=" in line for line in lines):
        return "VizieR reported a query/database error"
    return None


def parse_vizier_tsv(text: str) -> list[dict[str, str]]:
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]
    if len(lines) < 3:
        return []
    header = [h.strip() for h in lines[0].split("\t")]
    start_idx = 3 if len(lines) >= 3 and set(lines[2].replace("\t", "").strip()) <= {"-"} else 1
    rows = []
    for ln in lines[start_idx:]:
        if ln.startswith("#") or not ln.strip():
            continue
        parts = [p.strip() for p in ln.split("\t")]
        if len(parts) < len(header):
            parts.extend([""] * (len(header) - len(parts)))
        rows.append(dict(zip(header, parts[: len(header)])))
    return rows


def check_external_catalogues(cache: dict[str, Any], ra: float, dec: float, oid: int) -> dict[str, Any]:
    coord = f"{ra:.7f}{dec:+.7f}"
    # 1. Unrestricted live VSX (60") — short-circuit if already in VSX within 10"
    vsx_url = f"https://vsx.aavso.org/index.php?view=api.list&ra={ra:.6f}&dec={dec:.6f}&radius={60.0/3600.0:.6f}&format=json"
    vsx_r = http_get_cached(cache, f"vsx60:{oid}", vsx_url, timeout=15)
    vsx_matches: list[dict[str, Any]] = []
    vsx_close: list[dict[str, Any]] = []
    if vsx_r["ok"]:
        try:
            d = json.loads(vsx_r["body"])
            vo = d.get("VSXObjects")
            if isinstance(vo, dict):
                items = vo.get("VSXObject", [])
                vsx_matches = [items] if isinstance(items, dict) else list(items)
            for m in vsx_matches:
                try:
                    sep = angular_sep_deg(ra, dec, float(m["RA2000"]), float(m["Declination2000"])) * 3600.0
                    m["sep_arcsec"] = round(sep, 3)
                    if sep <= 15.0:
                        vsx_close.append(m)
                except Exception:
                    pass
        except Exception:
            pass

    if vsx_close:
        return {
            "vsx_60": {"ok": vsx_r["ok"], "n": len(vsx_matches), "n_close_15": len(vsx_close), "matches": vsx_close[:3]},
            "simbad_15": {"ok": True, "n": 0, "matches": [], "skipped": "short_circuit_vsx_hit"},
            "vizier": {},
            "vizier_inventory_5arcsec": {"ok": True, "n_tables": 0, "tables": [], "skipped": "short_circuit_vsx_hit"},
        }

    # 2. SIMBAD CfA TAP (15")
    adql = (
        f"SELECT main_id, ra, dec, otype, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra:.7f}, {dec:.7f})) * 3600.0 AS sep_arcsec "
        f"FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.7f}, {dec:.7f}, {15.0/3600.0:.7f})) = 1 "
        f"ORDER BY sep_arcsec ASC"
    )
    simbad_url = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync?" + urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql}
    )
    sim_r = http_get_cached(cache, f"simbad15:{oid}", simbad_url)
    sim_rows: list[dict[str, Any]] = []
    if sim_r["ok"]:
        try:
            sd = json.loads(sim_r["body"])
            cols = [m["name"] for m in sd.get("metadata", [])]
            sim_rows = [dict(zip(cols, row)) for row in sd.get("data", [])]
        except Exception:
            pass

    # 3. VizieR targeted variability & Gaia catalogues
    viz_targets = [
        ("B/vsx/vsx", 30.0, "**"),
        ("B/gcvs/gcvs_cat", 30.0, "**"),
        ("J/ApJS/249/18/table2", 10.0, "**"),
        ("J/AJ/156/241/table4", 10.0, "**"),
        ("II/366/catv2021", 20.0, "**"),
        ("I/358/varisum", 10.0, "**"),
        ("I/358/vrmod", 10.0, "**"),
        ("J/AJ/164/251/table1", 10.0, "**"),
        ("J/A+A/705/A247/catalog", 10.0, "**"),
        ("I/355/gaiadr3", 5.0, "Source,RA_ICRS,DE_ICRS,Plx,e_Plx,pmRA,pmDE,Gmag,BP-RP,RUWE,VarFlag,Teff"),
        ("I/355/gaiadr3", 30.0, "Source,Gmag,BP-RP"),
        ("I/352/gedr3dis", 5.0, "Source,rgeo,rpgeo"),
        ("IV/39/tic82", 5.0, "TIC,2MASS,WISEA,GAIA,Tmag"),
    ]
    viz_res: dict[str, Any] = {}
    for cat, rad, cols in viz_targets:
        k = f"{cat}@{int(rad)}"
        params = urllib.parse.urlencode(
            {"-source": cat, "-c": coord, "-c.rs": f"{rad}", "-out.max": "20", "-out.add": "_r", "-out": cols}
        )
        url = f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?{params}"
        r = http_get_cached(cache, f"viz:{k}:{oid}", url)
        parse_error = vizier_tsv_error(r["body"]) if r["ok"] else None
        rows = parse_vizier_tsv(r["body"]) if r["ok"] and parse_error is None else []
        viz_res[k] = {
            "ok": bool(r["ok"] and parse_error is None),
            "n": len(rows),
            "rows": rows[:5],
            "error": parse_error or r["error"],
        }

    # 4. Unrestricted VizieR 5" all-catalogue inventory
    inv_params = urllib.parse.urlencode({"-c": coord, "-c.rs": "5.0", "-out.max": "3", "-out.add": "_r"})
    inv_url = f"https://vizier.cfa.harvard.edu/viz-bin/votable?{inv_params}"
    inv_r = http_get_cached(cache, f"vizinv5:{oid}", inv_url, timeout=60)
    inv_tables: list[dict[str, str]] = []
    inv_complete = False
    if inv_r["ok"] and "<VOTABLE" in inv_r["body"]:
        try:
            root = ET.fromstring(inv_r["body"])
            for el in root.iter():
                if "}" in el.tag:
                    el.tag = el.tag.split("}", 1)[1]
            query_status = root.find(".//INFO[@name='QUERY_STATUS']")
            inv_complete = root.tag == "VOTABLE" and not (
                query_status is not None and query_status.attrib.get("value", "").upper() == "ERROR"
            )
            for res_el in root.findall(".//RESOURCE"):
                rdesc = (res_el.findtext("DESCRIPTION") or "").strip()
                for t_el in res_el.findall("TABLE"):
                    if len(t_el.findall(".//TR")) > 0:
                        inv_tables.append({"table": t_el.attrib.get("name", ""), "description": rdesc})
        except Exception:
            pass

    return {
        "vsx_60": {"ok": vsx_r["ok"], "n": len(vsx_matches), "matches": vsx_matches[:3]},
        "simbad_15": {"ok": sim_r["ok"], "n": len(sim_rows), "matches": sim_rows[:3]},
        "vizier": viz_res,
        "vizier_inventory_5arcsec": {
            "ok": inv_r["ok"], "complete": inv_complete, "n_tables": len(inv_tables), "tables": inv_tables
        },
    }


def check_ps1_dr2_anonymous(cache: dict[str, Any], ra: float, dec: float, oid: int) -> dict[str, Any]:
    """Anonymous MAST Pan-STARRS1 DR2 detection check (lightweight summary)."""
    url = (
        f"https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.json?"
        f"ra={ra:.6f}&dec={dec:.6f}&radius=0.001&columns=[objID,nDetections,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag]"
    )
    r = http_get_cached(cache, f"ps1mean:{oid}", url, timeout=20)
    if not r["ok"]:
        return {"ok": False, "error": r["error"], "n_detections": None}
    try:
        d = json.loads(r["body"])
        if isinstance(d, list):
            rows = d
        else:
            raw_rows = d.get("data", [])
            columns = [c.get("name") for c in d.get("info", []) if isinstance(c, dict)]
            rows = [
                row if isinstance(row, dict) else dict(zip(columns, row))
                for row in raw_rows
            ]
        if not rows:
            return {"ok": True, "n_detections": 0, "objID": None}
        return {"ok": True, "objID": str(rows[0].get("objID")), "n_detections": rows[0].get("nDetections"), "row": rows[0]}
    except Exception as e:
        return {"ok": False, "error": str(e), "n_detections": None}


def main() -> None:
    t0 = time.time()
    print(f"[{utc_now()}] Starting autonomous discovery on {PATCH_ID} (RA={RA_CENTER}, Dec={DEC_CENTER}, r={RADIUS_DEG}°)")

    # Verify non-overlap with exploration registry
    if REGISTRY_OUT != REGISTRY_IN:
        REGISTRY_OUT.parent.mkdir(parents=True, exist_ok=True)
        REGISTRY_OUT.write_text(REGISTRY_IN.read_text(encoding="utf-8"), encoding="utf-8")
    reg = ExplorationRegistry(REGISTRY_OUT)
    overlaps = [o for o in reg.check_overlap(RA_CENTER, DEC_CENTER, RADIUS_DEG) if o["patch_id"] != PATCH_ID]
    if overlaps:
        raise RuntimeError(f"Patch {PATCH_ID} overlaps existing patch: {overlaps}")
    prior_cum_n = sum(int(p["n_searched"]) for p in reg.patches if p["patch_id"] != PATCH_ID)

    # 1. Load local Parquet (zero download)
    record_input_manifest()
    r_all, g_all = load_patch_from_parquet()
    eligible = [s for s in r_all if s["n_points"] >= MIN_POINTS and MAG_MIN <= s["med_mag"] <= MAG_MAX]
    eligible.sort(key=lambda s: s["objectid"])
    n_patch = len(eligible)
    # Use this patch's registry index in the pre-registered sequential rule.
    patch_index = reg.patch_index(PATCH_ID)
    patch_thr = alpha_spending_log10_fap_threshold(patch_index, n_patch)
    cum_n = prior_cum_n + n_patch
    cum_thr = bonferroni_log10_fap_threshold(cum_n)
    print(f"  Loaded local Parquet in {time.time()-t0:.1f}s: r_all={len(r_all)}, g_all={len(g_all)}, eligible={n_patch}")
    print(f"  Thresholds: patch log10_fap < {patch_thr:.1f} (N={n_patch}), cumulative < {cum_thr:.1f} (N={cum_n})")

    # 2. Resume or run parallel periods2 with checkpointing
    done_map: dict[str, dict[str, Any]] = {}
    if CHECKPOINT_PATH.exists():
        ck = json.loads(CHECKPOINT_PATH.read_text(encoding="utf-8"))
        done_map = ck.get("results", {})
        print(f"  Resumed checkpoint: {len(done_map)}/{n_patch} already computed")

    todo = [(s["objectid"], s["t"], s["m"], s["e"]) for s in eligible if str(s["objectid"]) not in done_map]
    if todo:
        t_ls = time.time()
        with concurrent.futures.ProcessPoolExecutor(max_workers=MAX_WORKERS) as ex:
            for idx, res in enumerate(ex.map(run_periods2_worker, todo, chunksize=4), 1):
                done_map[str(res["objectid"])] = res
                if idx % 50 == 0 or idx == len(todo):
                    CHECKPOINT_PATH.write_text(
                        json.dumps({"patch_id": PATCH_ID, "updated_at": utc_now(), "n_done": len(done_map), "results": done_map}),
                        encoding="utf-8",
                    )
                    print(f"    periods2 progress: {len(done_map)}/{n_patch} ({time.time()-t_ls:.1f}s)", flush=True)

    # 3. Flag and run cheap local triage first
    flagged_records: list[dict[str, Any]] = []
    for s in eligible:
        res = done_map[str(s["objectid"])]
        if res["log10_fap"] < patch_thr:
            flagged_records.append({**s, **res})
    flagged_records.sort(key=lambda x: x["log10_fap"])
    print(f"  Flagged (log10_fap < {patch_thr:.1f}): {len(flagged_records)} stars")

    cache: dict[str, Any] = json.loads(CACHE_PATH.read_text(encoding="utf-8")) if CACHE_PATH.exists() else {}
    triage_out: list[dict[str, Any]] = []

    for f in flagged_records:
        oid = f["objectid"]
        cid = f"ZTFDR-{oid}"
        period = f["period"]
        ra, dec = f["ra"], f["dec"]
        reasons: list[str] = []

        # Cheap check 1: alias (unpack (bool, reason) tuple!)
        is_alias, _alias_detail = MD.near_alias_2pct(period)
        if is_alias:
            reasons.append("alias_or_schedule")

        # Cheap check 2: brighter ZTF DR24 neighbour within 1.0" < sep <= 5.0" in local Parquet
        # (sep <= 1.0" corresponds to duplicate ZTF field/rcid entries of the same physical star)
        brighter_nb = [
            nb for nb in r_all
            if nb["objectid"] != oid
            and nb["med_mag"] < f["med_mag"]
            and 1.0 < angular_sep_deg(ra, dec, nb["ra"], nb["dec"]) * 3600.0 <= 5.0
        ]
        if brighter_nb:
            reasons.append("neighbour_or_blend")

        # Cheap check 3: local ZTF g-band catflags == 0 match
        g_matches = [
            g for g in g_all
            if angular_sep_deg(ra, dec, g["ra"], g["dec"]) * 3600.0 <= 5.0
        ]
        g_info: dict[str, Any] = {"found": False}
        if g_matches:
            g_best = max(g_matches, key=lambda x: x["n_points"])
            g_res = periods2.best_periods(g_best["t"], [g_best["m"]])[0]
            if g_res is not None:
                gp = float(g_res["period"])
                ratio = gp / period if period > 0 else 0.0
                harmonic_match = any(abs(ratio - target) <= 0.01 * target for target in (0.5, 1.0, 2.0))
                g_info = {
                    "found": True,
                    "g_objectid": f"ZTFDR-{g_best['objectid']}",
                    "n_points": g_best["n_points"],
                    "med_mag": round(g_best["med_mag"], 4),
                    "period": round(gp, 6),
                    "log10_fap": round(float(g_res["log10_fap"]), 3),
                    "harmonic_match": harmonic_match,
                }
        if not g_info.get("found") or not g_info.get("harmonic_match"):
            reasons.append("g_band_missing_or_period_mismatch")

        entry: dict[str, Any] = {
            "id": cid,
            "objectid": oid,
            "ra": round(ra, 7),
            "dec": round(dec, 7),
            "n_points_r": f["n_points"],
            "r_med": round(f["med_mag"], 4),
            "period_r": round(period, 6),
            "log10_fap_r": round(f["log10_fap"], 3),
            "passes_cumulative_threshold": f["log10_fap"] < cum_thr,
            "local_triage_reasons": reasons,
            "g_band": g_info,
            "external": None,
            "ps1": None,
            "final_state": None,
            "prior_literature_status": "not_checked_local_rejected",
            "external_registration_status": "not_checked_local_rejected",
        }

        if reasons:
            entry["final_state"] = "rejected"
        else:
            # Passed cheap local checks -> run external catalogue & Gaia & PS1 validation
            print(f"    External validation for {cid} (r={f['med_mag']:.2f}, P={period:.6f} d, log10FAP={f['log10_fap']:.2f})...")
            ext = check_external_catalogues(cache, ra, dec, oid)
            ps1 = check_ps1_dr2_anonymous(cache, ra, dec, oid)
            entry["external"] = ext
            entry["ps1"] = ps1

            # Determine catalogue / prior literature status
            viz = ext.get("vizier", {})
            known_var_cats = [
                ("VSX_live_15", ext["vsx_60"].get("n_close_15", 0)),
                ("B/vsx/vsx", viz.get("B/vsx/vsx@30", {}).get("n", 0)),
                ("B/gcvs/gcvs_cat", viz.get("B/gcvs/gcvs_cat@30", {}).get("n", 0)),
                ("Chen+2020_ZTF", viz.get("J/ApJS/249/18/table2@10", {}).get("n", 0)),
                ("Heinze+2018_ATLAS", viz.get("J/AJ/156/241/table4@10", {}).get("n", 0)),
                ("ASAS-SN_v2.1", viz.get("II/366/catv2021@20", {}).get("n", 0)),
                ("GaiaDR3_varisum", viz.get("I/358/varisum@10", {}).get("n", 0)),
                ("GaiaDR3_vrmod", viz.get("I/358/vrmod@10", {}).get("n", 0)),
                ("Lu+2022_ZTF", viz.get("J/AJ/164/251/table1@10", {}).get("n", 0)),
            ]
            hit_known = [name for name, cnt in known_var_cats if cnt and cnt > 0]
            ar_rows = viz.get("J/A+A/705/A247/catalog@10", {}).get("rows", [])
            hit_arevalo = any(
                (r.get("predInitClass", "").strip().lower() == "variable")
                or (r.get("predVarClass", "").strip() not in ("", "None"))
                for r in ar_rows
            )

            if hit_known:
                entry["final_state"] = "rejected"
                entry["local_triage_reasons"].append(f"catalogued:{','.join(hit_known)}")
                entry["prior_literature_status"] = f"prior_period_or_catalogue:{','.join(hit_known)}"
                entry["external_registration_status"] = "registered_in_vsx" if ext["vsx_60"]["n"] > 0 else "in_variability_catalogue"
            else:
                entry["final_state"] = "unresolved"
                entry["external_registration_status"] = (
                    "registered_in_simbad_not_vsx" if ext["simbad_15"]["n"] > 0 else "not_registered_in_vsx_simbad"
                )
                inventory_complete = bool(ext.get("vizier_inventory_5arcsec", {}).get("complete", False))
                if hit_arevalo:
                    entry["prior_literature_status"] = "prior_automated_classification:Arevalo+2026"
                elif inventory_complete:
                    entry["prior_literature_status"] = "not_found_in_searched_catalogues"
                else:
                    entry["prior_literature_status"] = "insufficiently_checked"

        triage_out.append(entry)

    CACHE_PATH.write_text(json.dumps(cache, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 4. Write summary evidence, candidates.json, and update exploration registry
    surviving = [e for e in triage_out if e["final_state"] == "unresolved"]
    rejected = [e for e in triage_out if e["final_state"] == "rejected"]

    summary = {
        "patch_id": PATCH_ID,
        "completed_at": utc_now(),
        "elapsed_sec": round(time.time() - t0, 2),
        "partition": PARTITION,
        "ra_center": RA_CENTER,
        "dec_center": DEC_CENTER,
        "radius_deg": RADIUS_DEG,
        "quality_filter": "catflags == 0, r=[15.5,18.2]",
        "n_r_in_cone": len(r_all),
        "n_g_in_cone": len(g_all),
        "n_eligible_searched": n_patch,
        "patch_log10_fap_threshold": patch_thr,
        "cumulative_n_searched": cum_n,
        "cumulative_log10_fap_threshold": cum_thr,
        "n_flagged": len(flagged_records),
        "n_surviving_unresolved": len(surviving),
        "n_rejected": len(rejected),
        "flagged_objects": triage_out,
    }
    (EVIDENCE_DIR / "discovery-summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # Build candidates.json conforming to ultrastronomy/candidates.py
    now = utc_now()
    cand_list = []
    for e in triage_out:
        hist = [
            {
                "state": "flagged",
                "at": now,
                "recorded_by": "agent",
                "evidence": [
                    {
                        "kind": "computed",
                        "source": f"{STUDY_REL}/evidence/discovery-summary.json: ZTF DR24 catflags==0 r-band P={e['period_r']} d, log10_fap={e['log10_fap_r']}",
                    }
                ],
            }
        ]
        if e["final_state"] == "rejected":
            raw_r = e["local_triage_reasons"][0] if e["local_triage_reasons"] else "other_explained"
            if raw_r.startswith("catalogued"):
                std_reason = "catalogued"
            elif raw_r == "alias_or_schedule":
                std_reason = "alias_or_schedule"
            elif raw_r == "neighbour_or_blend":
                std_reason = "neighbour_or_blend"
            elif raw_r == "g_band_missing_or_period_mismatch":
                std_reason = "insufficient_data"
            else:
                std_reason = "other_explained"
            hist.append(
                {
                    "state": "rejected",
                    "at": now,
                    "recorded_by": "agent",
                    "reason": std_reason,
                    "evidence": [
                        {
                            "kind": "computed",
                            "source": f"{STUDY_REL}/evidence/discovery-summary.json: rejected ({'; '.join(e['local_triage_reasons'])})",
                        }
                    ],
                }
            )
        else:
            hist.append(
                {
                    "state": "candidate",
                    "at": now,
                    "recorded_by": "agent",
                    "evidence": [
                        {
                            "kind": "computed",
                        "source": f"{STUDY_REL}/evidence/discovery-summary.json: passed local triage; novelty check status is {e['prior_literature_status']}",
                        }
                    ],
                }
            )
            hist.append(
                {
                    "state": "unresolved",
                    "at": now,
                    "recorded_by": "agent",
                    "evidence": [
                        {
                            "kind": "computed",
                        "source": f"{STUDY_REL}/evidence/discovery-summary.json: awaiting independent non-ZTF time-series period recovery; no ATLAS request while novelty is insufficiently checked",
                        }
                    ],
                }
            )
        cand_list.append(
            {
                "id": e["id"],
                "origin": STUDY_REL,
                "exploratory": True,
                "history": hist,
            }
        )
    (OUT_DIR / "candidates.json").write_text(
        json.dumps(cand_list, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # Update persistent exploration registry & ledger
    novelty_ids = [
        e["id"]
        for e in surviving
        if e["prior_literature_status"] == "not_found_in_searched_catalogues"
    ]
    prior_ids = [
        e["id"]
        for e in surviving
        if e["prior_literature_status"].startswith("prior_")
    ]
    reg.add_or_update_patch(
        PatchRecord(
            patch_id=PATCH_ID,
            study_dir=STUDY_REL,
            partition=PARTITION,
            ra_deg=RA_CENTER,
            dec_deg=DEC_CENTER,
            radius_deg=RADIUS_DEG,
            algorithm="periods2",
            quality_filter="catflags == 0, r=[15.5,18.2]",
            n_searched=n_patch,
            patch_log10_fap_threshold=patch_thr,
            cumulative_n_searched=cum_n,
            cumulative_log10_fap_threshold=cum_thr,
            n_flagged=len(flagged_records),
            n_candidates=len(surviving),
            n_rejected=len(rejected),
            surviving_ids=[e["id"] for e in surviving],
            novelty_candidate_ids=novelty_ids,
            prior_reported_ids=prior_ids,
            status="completed",
            checkpoint={"n_done": n_patch, "elapsed_sec": round(time.time() - t0, 2)},
        )
    )
    reg.save()
    LEDGER_OUT.write_text(
        reg.render_ledger_markdown(), encoding="utf-8"
    )

    print(f"\n=== PATCH {PATCH_ID} SUMMARY ===")
    print(f"Eligible searched: {n_patch} (cumulative: {cum_n}, cum_thr: {cum_thr})")
    print(f"Flagged: {len(flagged_records)} | Rejected: {len(rejected)} | Surviving unresolved: {len(surviving)}")
    for s in surviving:
        g_s = s["g_band"]
        print(
            f"  SURVIVOR {s['id']}: RA={s['ra']} Dec={s['dec']} r={s['r_med']} P={s['period_r']} d "
            f"log10FAP={s['log10_fap_r']} g_match={g_s.get('harmonic_match')} "
            f"prior={s['prior_literature_status']} ext={s['external_registration_status']}"
        )
    print(f"[{utc_now()}] Completed in {time.time()-t0:.1f}s.")


if __name__ == "__main__":
    main()
