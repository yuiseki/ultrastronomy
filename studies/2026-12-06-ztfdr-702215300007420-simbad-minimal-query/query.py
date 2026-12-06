"""One corrected, bounded SIMBAD TAP query for the p663 candidate."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RA, DEC = 69.8189545, 43.1639099
TARGET = "ZTFDR-702215300007420"
OUT = Path(__file__).parent / "evidence" / "simbad-query.json"
UA = "ultrastronomy-research/1.0 (https://github.com/yuiseki/ultrastronomy)"
MAX_BYTES = 1_000_000


def separation_arcsec(ra: float, dec: float) -> float:
    a, b, c, d = map(math.radians, (RA, DEC, ra, dec))
    x = math.sin((d - b) / 2) ** 2 + math.cos(b) * math.cos(d) * math.sin((c - a) / 2) ** 2
    return math.degrees(2 * math.asin(math.sqrt(min(1.0, max(0.0, x))))) * 3600


def query() -> dict:
    adql = ("SELECT TOP 50 main_id, ra, dec, otype FROM basic "
            f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{15/3600}))")
    url = "https://simbad.idia.ac.za/simbad/sim-tap/sync?" + urllib.parse.urlencode({
        "request": "doQuery", "lang": "adql", "format": "csv", "query": adql})
    retrieved = datetime.now(timezone.utc).isoformat()
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    out: dict = {"target": TARGET, "ra_deg": RA, "dec_deg": DEC,
                 "request_count": 1, "retrieved_at_utc": retrieved}
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read(MAX_BYTES + 1)
            out["http_status"] = response.status
    except urllib.error.HTTPError as exc:
        body = exc.read(MAX_BYTES + 1)
        out["http_status"] = exc.code
        out["error"] = f"HTTPError {exc.code}"
    except Exception as exc:
        out["http_status"] = None
        out["error"] = f"{type(exc).__name__}: {str(exc)[:240]}"
        out["response_sha256"] = None
        return out
    out["response_sha256"] = hashlib.sha256(body).hexdigest()
    if len(body) > MAX_BYTES:
        out["error"] = "response exceeded 1 MB cap"
        return out
    if out["http_status"] == 200:
        try:
            rows = list(csv.DictReader(io.StringIO(body.decode("utf-8", "replace"))))
            out["match_count"] = len(rows)
            out["matches"] = [{"main_id": row.get("main_id"),
                               "offset_arcsec": round(separation_arcsec(float(row["ra"]), float(row["dec"])), 3),
                               "otype": row.get("otype")} for row in rows[:20]]
        except Exception as exc:
            out["parse_error"] = type(exc).__name__
    return out


if __name__ == "__main__":
    result = query()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
