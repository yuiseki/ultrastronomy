#!/usr/bin/env python3
"""One bounded MAST Gaia DR3 cone query for a fixed neighbour-attribution check."""
from __future__ import annotations

import hashlib
import json
import math
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

from astropy.io.votable import parse_single_table

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
SOURCE_EVIDENCE = ROOT / "studies/2026-12-06-gaia-4281707018268524928-ztf-neighbor-attribution/evidence/ztf-neighbor-attribution.json"
ENDPOINT = "https://mast.stsci.edu/vo-conesearch/api/v0.1/gaiadr3"
TARGET_ID = "4281707018268524928"
NEIGHBOUR_ID = "4281707018265731072"
TIMEOUT_SEC = 30
MAX_BYTES = 256 * 1024
RADIUS_DEG = 0.003


def sep_pa(ra1: float, dec1: float, ra2: float, dec2: float) -> tuple[float, float]:
    r1, d1, r2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    dra = r2 - r1
    y = math.sin(dra) * math.cos(d2)
    x = math.cos(d1) * math.sin(d2) - math.sin(d1) * math.cos(d2) * math.cos(dra)
    pa = (math.degrees(math.atan2(y, x)) + 360.0) % 360.0
    h = math.sin((d2 - d1) / 2) ** 2 + math.cos(d1) * math.cos(d2) * math.sin(dra / 2) ** 2
    sep = math.degrees(2 * math.asin(min(1.0, math.sqrt(max(0.0, h))))) * 3600
    return sep, pa


def get_value(row: dict[str, object], *names: str) -> object | None:
    lower = {str(k).lower(): v for k, v in row.items()}
    for name in names:
        if name.lower() in lower:
            return lower[name.lower()]
    return None


def query() -> tuple[dict[str, object], list[dict[str, object]]]:
    prior = json.loads(SOURCE_EVIDENCE.read_text(encoding="utf-8"))
    center = prior["target_gaia"]
    ztf_neighbour = next(x for x in prior["sources"] if x["ztf_objectid"] == 488212400046505)
    params = {
        "RA": f"{center['ra_deg']:.7f}",
        "DEC": f"{center['dec_deg']:.7f}",
        "SR": f"{RADIUS_DEG:.6f}",
        "format": "votable",
    }
    url = ENDPOINT + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": "ultrastronomy-neighbour-check/1.0"})
    started = datetime.now(timezone.utc).isoformat()
    status: int | None = None
    body = b""
    error_class: str | None = None
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SEC) as response:
            status = int(response.status)
            body = response.read(MAX_BYTES + 1)
    except urllib.error.HTTPError as exc:
        status = int(exc.code)
        body = exc.read(MAX_BYTES + 1)
    except Exception as exc:  # one request, bounded metadata only
        error_class = type(exc).__name__

    oversized = len(body) > MAX_BYTES
    body_hash = hashlib.sha256(body).hexdigest() if body else None
    rows: list[dict[str, object]] = []
    parse_error: str | None = None
    if status == 200 and body and not oversized:
        try:
            table = parse_single_table(BytesIO(body)).to_table(use_names_over_ids=True)
            for source in table:
                row = {str(name): source[name].item() if hasattr(source[name], "item") else source[name] for name in table.colnames}
                sid = str(get_value(row, "source_id", "id_main", "sourceid", "id"))
                if sid not in (TARGET_ID, NEIGHBOUR_ID):
                    continue
                ra = get_value(row, "ra", "ra_deg", "pos_eq_ra_main")
                dec = get_value(row, "dec", "dec_deg", "pos_eq_dec_main")
                gmag = get_value(row, "phot_g_mean_mag", "gmag", "g_mean_mag")
                if ra is None or dec is None:
                    continue
                rows.append({"source_id": sid, "ra_deg": float(ra), "dec_deg": float(dec),
                             "phot_g_mean_mag": float(gmag) if gmag is not None else None})
        except Exception as exc:
            parse_error = type(exc).__name__

    unique_rows = {str(r["source_id"]): r for r in rows}
    complete = status == 200 and not oversized and parse_error is None and set(unique_rows) == {TARGET_ID, NEIGHBOUR_ID}
    metrics: dict[str, object] = {
        "endpoint": ENDPOINT,
        "requested_at_utc": started,
        "query_parameters": params,
        "query_sha256": hashlib.sha256(url.encode()).hexdigest(),
        "http_status": status,
        "timeout_seconds": TIMEOUT_SEC,
        "response_cap_bytes": MAX_BYTES,
        "response_bytes": len(body),
        "response_sha256": body_hash,
        "oversized": oversized,
        "error_class": error_class,
        "parse_error": parse_error,
        "returned_rows": len(rows),
        "complete_for_fixed_ids": complete,
        "retry_count": 0,
    }
    if complete:
        target = unique_rows[TARGET_ID]
        gaia_neighbour = unique_rows[NEIGHBOUR_ID]
        gaia_sep, gaia_pa = sep_pa(float(target["ra_deg"]), float(target["dec_deg"]),
                                   float(gaia_neighbour["ra_deg"]), float(gaia_neighbour["dec_deg"]))
        ztf_sep, ztf_pa = sep_pa(float(center["ra_deg"]), float(center["dec_deg"]),
                                 float(ztf_neighbour["ra_deg"]), float(ztf_neighbour["dec_deg"]))
        cross_sep, cross_pa = sep_pa(float(gaia_neighbour["ra_deg"]), float(gaia_neighbour["dec_deg"]),
                                     float(ztf_neighbour["ra_deg"]), float(ztf_neighbour["dec_deg"]))
        pa_delta = (ztf_pa - gaia_pa + 180.0) % 360.0 - 180.0
        metrics["gaia_target_to_neighbour"] = {"separation_arcsec": gaia_sep, "position_angle_deg": gaia_pa}
        metrics["ztf_target_to_neighbour"] = {"separation_arcsec": ztf_sep, "position_angle_deg": ztf_pa}
        metrics["gaia_neighbour_to_ztf_neighbour"] = {"separation_arcsec": cross_sep, "position_angle_deg": cross_pa}
        metrics["wrapped_position_angle_difference_deg"] = pa_delta
        metrics["gaia_rows_used"] = [unique_rows[TARGET_ID], unique_rows[NEIGHBOUR_ID]]
        metrics["interpretation_limit"] = "Unpropagated Gaia epoch positions; astrometric alignment alone does not establish which source varies or ATLAS-aperture contribution."
    out = STUDY / "evidence" / "mast-query.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        raise FileExistsError(f"refusing to overwrite {out}")
    out.write_text(json.dumps(metrics, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    return metrics, list(unique_rows.values())


if __name__ == "__main__":
    result, _ = query()
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
