"""Compare local ZTF point-source periods with a cached Gaia blend neighbour."""
from __future__ import annotations

import hashlib
import io
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import numpy as np
from astropy.io.votable import parse_single_table

from ultrastronomy.periods2 import best_period

ROOT = Path(__file__).resolve().parents[2]
TARGET_GAIA = 4281707018268524928
TARGET_ZTF = 488212400034592
TARGET_PERIOD = 0.312283
PARTITION = (5, 0, 7605)
RADIUS_ARCSEC = 15.0
MATCH_ARCSEC = 2.0
PERIOD_TOLERANCE = 0.01
MIN_POINTS = 100


def angular_sep_arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    r1, d1, r2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    a = math.sin((d2 - d1) / 2) ** 2 + math.cos(d1) * math.cos(d2) * math.sin((r2 - r1) / 2) ** 2
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(max(0.0, a))))) * 3600


def gaia_rows(cache_path: Path) -> tuple[dict[str, float], dict[str, float], str]:
    cache = json.loads(cache_path.read_text(encoding="utf-8"))
    key = f"viz:I/355/gaiadr3@30:{TARGET_ZTF}"
    entry = cache[key]
    if not entry.get("ok") or entry.get("status") != 200:
        raise RuntimeError("cached targeted Gaia query is not recorded as successful")
    body = entry.get("body")
    if not isinstance(body, str) or not body:
        raise RuntimeError("cached targeted Gaia response has no parseable body")
    table = parse_single_table(io.BytesIO(body.encode("utf-8")), pedantic=False)
    data = table.array
    names = {name.lower(): name for name in (data.dtype.names or ())}
    def field(*choices: str) -> str:
        for choice in choices:
            if choice.lower() in names:
                return names[choice.lower()]
        raise RuntimeError(f"cached Gaia response is missing a required column: {choices[0]}")
    source_col = field("Source", "source_id")
    ra_col = field("RA_ICRS", "RAJ2000", "ra")
    dec_col = field("DE_ICRS", "DEJ2000", "dec")
    g_col = names.get("gmag") or names.get("phot_g_mean_mag")
    sources = []
    for row in data:
        source_id = int(row[source_col])
        ra, dec = float(row[ra_col]), float(row[dec_col])
        gmag = float(row[g_col]) if g_col and row[g_col] is not np.ma.masked else None
        sources.append({"source_id": source_id, "ra_deg": ra, "dec_deg": dec, "g_mag": gmag})
    target = next((s for s in sources if s["source_id"] == TARGET_GAIA), None)
    if target is None:
        raise RuntimeError("target Gaia DR3 source is absent from cached query")
    others = [s for s in sources if s["source_id"] != TARGET_GAIA]
    for source in others:
        source["separation_arcsec"] = angular_sep_arcsec(target["ra_deg"], target["dec_deg"], source["ra_deg"], source["dec_deg"])
    neighbours = sorted((s for s in others if s["separation_arcsec"] <= 10.0), key=lambda s: s["separation_arcsec"])
    if not neighbours:
        raise RuntimeError("no distinct Gaia neighbour within the predeclared 10-arcsec search radius")
    return target, neighbours[0], hashlib.sha256(body.encode("utf-8")).hexdigest()


def main() -> None:
    data_root = Path(os.environ["ULTRA_DATA_DIR"]).expanduser()
    partition = data_root / "hats/ztf_dr24/lc/dataset" / f"Norder={PARTITION[0]}" / f"Dir={PARTITION[1]}" / f"Npix={PARTITION[2]}" / "part0.snappy.parquet"
    if not partition.is_file():
        raise FileNotFoundError(f"pre-existing HATS partition unavailable: {partition.parent}")
    cache_path = ROOT / "studies/2026-12-04-hats-n5-7605-p146/evidence/external-cache.json"
    target, neighbour, cache_hash = gaia_rows(cache_path)
    ra0, dec0 = target["ra_deg"], target["dec_deg"]
    dra = (RADIUS_ARCSEC / 3600) / max(math.cos(math.radians(dec0)), 0.1)
    ddec = RADIUS_ARCSEC / 3600
    con = duckdb.connect(":memory:")
    con.execute("SET threads=4; SET memory_limit='5GB'")
    query = f"""
      SELECT objectid, objra, objdec, filterid,
             lightcurve.hmjd AS hmjd, lightcurve.mag AS mag,
             lightcurve.magerr AS magerr, lightcurve.catflags AS catflags
      FROM read_parquet('{partition}')
      WHERE filterid IN (1,2)
        AND objra BETWEEN {ra0-dra} AND {ra0+dra}
        AND objdec BETWEEN {dec0-ddec} AND {dec0+ddec}
    """
    rows = con.execute(query).fetchall()
    con.close()
    sources = []
    for objectid, ra, dec, filterid, times, mags, errors, flags in rows:
        separation = angular_sep_arcsec(ra0, dec0, float(ra), float(dec))
        if separation > RADIUS_ARCSEC:
            continue
        points = [(float(t), float(m), float(e)) for t,m,e,f in zip(times,mags,errors,flags)
                  if t is not None and m is not None and e is not None and f is not None
                  and int(f) == 0 and float(t) < 61041.0
                  and math.isfinite(float(t)) and math.isfinite(float(m))
                  and math.isfinite(float(e)) and float(e) > 0]
        if len(points) < MIN_POINTS:
            continue
        points.sort()
        ts, ms, _ = map(np.asarray, zip(*points))
        period_result = best_period(ts, ms)
        if period_result is None:
            continue
        sep_target = angular_sep_arcsec(float(ra), float(dec), target["ra_deg"], target["dec_deg"])
        sep_neighbor = angular_sep_arcsec(float(ra), float(dec), neighbour["ra_deg"], neighbour["dec_deg"])
        sources.append({
            "ztf_objectid": int(objectid), "band": "g" if int(filterid)==1 else "r",
            "ra_deg": float(ra), "dec_deg": float(dec), "separation_from_gaia_target_arcsec": round(sep_target, 4),
            "separation_from_nearest_gaia_neighbour_arcsec": round(sep_neighbor, 4),
            "n_clean_epochs": len(points), "period_days": period_result["period"],
            "log10_fap_nominal": period_result["log10_fap"],
            "matches_target_period_within_1pct": abs(float(period_result["period"])/TARGET_PERIOD-1) <= PERIOD_TOLERANCE,
            "within_2arcsec_of_gaia_target": sep_target <= MATCH_ARCSEC,
            "within_2arcsec_of_nearest_gaia_neighbour": sep_neighbor <= MATCH_ARCSEC,
        })
    sources.sort(key=lambda s: (s["separation_from_gaia_target_arcsec"], s["band"], s["ztf_objectid"]))
    result = {
        "study": "studies/2026-12-06-gaia-4281707018268524928-ztf-neighbor-attribution",
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "target_gaia": target,
        "nearest_gaia_neighbour_within_10arcsec": neighbour,
        "reported_previous_separation_arcsec": 4.618,
        "cached_gaia_body_sha256": cache_hash,
        "ztf_partition": f"hats/ztf_dr24/lc/dataset/Norder={PARTITION[0]}/Dir={PARTITION[1]}/Npix={PARTITION[2]}/part0.snappy.parquet",
        "search_radius_arcsec": RADIUS_ARCSEC,
        "minimum_clean_epochs_per_band": MIN_POINTS,
        "fixed_target_period_days": TARGET_PERIOD,
        "period_search": "frozen periods2.best_period; nominal white-noise FAP is descriptive, not calibrated here",
        "eligible_local_ztf_sources": len(sources),
        "sources": sources,
        "interpretation_limit": "A ZTF source match does not provide ATLAS pixel-level attribution; no source is not evidence of absence below ZTF sensitivity; exploratory and no candidate state transition.",
    }
    out = ROOT / "studies/2026-12-06-gaia-4281707018268524928-ztf-neighbor-attribution/evidence/local-ztf-neighbours.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"candidate_count": len(sources), "target": target, "nearest_neighbor": neighbour, "sources": sources}, indent=2))


if __name__ == "__main__":
    main()
