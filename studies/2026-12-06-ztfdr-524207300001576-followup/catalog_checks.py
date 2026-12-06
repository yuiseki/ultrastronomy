#!/usr/bin/env python3
"""Run the four bounded, one-shot catalogue/coverage requests in plan.md.

Only compact parsed summaries and response hashes are written; service bodies
are held in memory and discarded.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RA, DEC = 178.2987976, 10.6622038
OUT = Path(__file__).parent / "evidence" / "catalog-checks.json"
UA = "ultrastronomy-research/1.0 (https://github.com/yuiseki/ultrastronomy)"


def request(url: str, *, data: bytes | None = None, cap: int = 1_048_576) -> tuple[dict, bytes]:
    record = {
        "endpoint": url.split("?", 1)[0],
        "requested_at_utc": datetime.now(timezone.utc).isoformat(),
        "timeout_seconds": 45,
        "max_response_bytes": cap,
        "retry_count": 0,
    }
    headers = {"User-Agent": UA}
    if data is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=data, headers=headers)
    started = time.monotonic()
    body = b""
    status = None
    error = None
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            status = resp.status
            body = resp.read(cap + 1)
    except urllib.error.HTTPError as exc:
        status = exc.code
        body = exc.read(cap + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        error = type(exc).__name__
    record.update({
        "http_status": status,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "response_bytes": len(body),
        "response_sha256": hashlib.sha256(body).hexdigest() if body else None,
        "response_limit_exceeded": len(body) > cap,
        "error_class": error,
    })
    return record, body


def separation_arcsec(ra: float, dec: float) -> float:
    r1, d1, r2, d2 = map(math.radians, (RA, DEC, ra, dec))
    a = math.sin((d2 - d1) / 2) ** 2 + math.cos(d1) * math.cos(d2) * math.sin((r2 - r1) / 2) ** 2
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(max(0.0, a))))) * 3600


def run() -> dict:
    result: dict[str, object] = {"target_ztf": "ZTFDR-524207300001576"}

    vsx_params = {"view": "api.list", "ra": f"{RA:.6f}", "dec": f"{DEC:.6f}", "radius": f"{60/3600:.6f}", "format": "json"}
    vsx_url = "https://vsx.aavso.org/index.php?" + urllib.parse.urlencode(vsx_params)
    vsx, body = request(vsx_url, cap=524_288)
    try:
        parsed = json.loads(body) if vsx["http_status"] == 200 and not vsx["response_limit_exceeded"] else {}
        container = parsed.get("VSXObjects", {})
        rows = container.get("VSXObject", []) if isinstance(container, dict) else []
        rows = [rows] if isinstance(rows, dict) else list(rows)
        nearby = []
        for row in rows:
            try:
                sep = separation_arcsec(float(row["RA2000"]), float(row["Declination2000"]))
                if sep <= 15:
                    nearby.append({"separation_arcsec": round(sep, 3), "identifier": row.get("OID") or row.get("AUID")})
            except (KeyError, TypeError, ValueError):
                continue
        vsx["parse_ok"] = isinstance(container, dict)
        vsx["match_count_60_arcsec"] = len(rows)
        vsx["match_count_15_arcsec"] = len(nearby)
        vsx["nearest_match_minimal"] = min(nearby, key=lambda x: x["separation_arcsec"]) if nearby else None
    except (UnicodeDecodeError, json.JSONDecodeError, AttributeError, TypeError):
        vsx.update({"parse_ok": False, "match_count_60_arcsec": None, "match_count_15_arcsec": None})
    result["vsx"] = vsx

    adql = (
        "SELECT main_id, ra, dec, otype, "
        f"DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{RA:.7f},{DEC:.7f}))*3600 AS sep_arcsec "
        "FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec), "
        f"CIRCLE('ICRS',{RA:.7f},{DEC:.7f},{15/3600:.7f}))=1 ORDER BY sep_arcsec"
    )
    sim_url = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync?" + urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql}
    )
    simbad, body = request(sim_url, cap=262_144)
    try:
        parsed = json.loads(body) if simbad["http_status"] == 200 and not simbad["response_limit_exceeded"] else {}
        cols = [x["name"] for x in parsed.get("metadata", [])]
        rows = [dict(zip(cols, row)) for row in parsed.get("data", [])]
        simbad.update({"parse_ok": bool(cols), "match_count_15_arcsec": len(rows),
                       "matches_minimal": [{"main_id": r.get("main_id"), "otype": r.get("otype"),
                                            "separation_arcsec": r.get("sep_arcsec")} for r in rows[:5]]})
    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError):
        simbad.update({"parse_ok": False, "match_count_15_arcsec": None})
    simbad["query_sha256"] = hashlib.sha256(adql.encode()).hexdigest()
    result["simbad"] = simbad

    gaia_adql = (
        "SELECT TOP 200 source_id,ra,dec,parallax,pmra,pmdec,phot_g_mean_mag,ruwe,phot_variable_flag, "
        f"DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{RA:.7f},{DEC:.7f}))*3600 AS sep_arcsec "
        "FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec), "
        f"CIRCLE('ICRS',{RA:.7f},{DEC:.7f},{30/3600:.8f}))=1 ORDER BY sep_arcsec"
    )
    gaia_data = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": gaia_adql}).encode()
    gaia, body = request("https://gea.esac.esa.int/tap-server/tap/sync", data=gaia_data)
    gaia["query_sha256"] = hashlib.sha256(gaia_adql.encode()).hexdigest()
    try:
        rows = list(csv.DictReader(io.StringIO(body.decode("utf-8-sig")))) if gaia["http_status"] == 200 and not gaia["response_limit_exceeded"] else []
        close = []
        for row in rows:
            try:
                sep = float(row["sep_arcsec"])
                if sep <= 5:
                    close.append({k: row.get(k, "") for k in ("source_id", "sep_arcsec", "phot_g_mean_mag", "parallax", "pmra", "pmdec", "ruwe", "phot_variable_flag")})
            except (KeyError, ValueError):
                continue
        gaia.update({"parse_ok": bool(rows) or body.startswith(b"source_id"), "rows_within_30_arcsec": len(rows),
                     "rows_within_5_arcsec": close, "top_limit_reached": len(rows) == 200})
    except (UnicodeDecodeError, csv.Error):
        gaia.update({"parse_ok": False, "rows_within_30_arcsec": None, "rows_within_5_arcsec": []})
    result["gaia_dr3"] = gaia

    mast_url = "https://mast.stsci.edu/tesscut/api/v0.1/sector?" + urllib.parse.urlencode({"ra": RA, "dec": DEC})
    mast, body = request(mast_url, cap=262_144)
    try:
        sectors = json.loads(body) if mast["http_status"] == 200 and not mast["response_limit_exceeded"] else []
        mast["parse_ok"] = isinstance(sectors, list)
        mast["sectors"] = sectors if isinstance(sectors, list) else None
    except (UnicodeDecodeError, json.JSONDecodeError):
        mast.update({"parse_ok": False, "sectors": None})
    result["mast_tesscut_sector_metadata"] = mast

    result["requested_at_utc"] = datetime.now(timezone.utc).isoformat()
    result["raw_response_bodies_retained"] = False
    return result


if __name__ == "__main__":
    output = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2, sort_keys=True))
