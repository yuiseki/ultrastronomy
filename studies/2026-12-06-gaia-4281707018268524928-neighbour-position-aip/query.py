"""One bounded Gaia@AIP DR3 query for the pre-registered target and neighbour."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
URL = "https://gaia.aip.de/tap/sync"
TARGET = "4281707018268524928"
NEIGHBOUR = "4281707018265731072"
MAX_BYTES = 16 * 1024
TIMEOUT_SECONDS = 60
QUERY = f"""SELECT source_id, ra, dec, pmra, pmdec,
phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag,
ruwe, ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, duplicated_source
FROM gaiadr3.gaia_source WHERE source_id IN ({TARGET}, {NEIGHBOUR})"""
ZTF_NEIGHBOUR = {
    "ztf_objectid": 488212400046505,
    "ra_deg": 285.88116455078125,
    "dec_deg": 5.4312663078308105,
}


def separation_pa(ra1: float, dec1: float, ra2: float, dec2: float) -> tuple[float, float]:
    a1, d1, a2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    dra = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    y = math.sin(dra) * math.cos(d2)
    x = math.cos(d1) * math.sin(d2) - math.sin(d1) * math.cos(d2) * math.cos(dra)
    pa = (math.degrees(math.atan2(y, x)) + 360) % 360
    cos_sep = math.sin(d1) * math.sin(d2) + math.cos(d1) * math.cos(d2) * math.cos(dra)
    sep = math.degrees(math.acos(max(-1.0, min(1.0, cos_sep)))) * 3600
    return sep, pa


def main() -> None:
    metadata: dict[str, object] = {
        "study": STUDY.relative_to(ROOT).as_posix(),
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "service_url": URL,
        "requested_source_ids": [TARGET, NEIGHBOUR],
        "request_count": 1,
        "retry_count": 0,
        "http_status": None,
        "response_bytes": 0,
        "response_sha256": None,
        "response_limit_exceeded": False,
        "csv_parse_ok": False,
        "complete_under_plan": False,
        "rows": [],
    }
    body = b""
    request = Request(
        URL,
        data=urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": QUERY}).encode(),
        headers={"Content-Type": "application/x-www-form-urlencoded", "User-Agent": "ultrastronomy/gaia-neighbour-check"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            metadata["http_status"] = response.status
            body = response.read(MAX_BYTES + 1)
            metadata["final_url"] = response.geturl()
    except HTTPError as error:
        metadata["http_status"] = error.code
        body = error.read(MAX_BYTES + 1)
    except (TimeoutError, URLError, OSError) as error:
        # Record only the class, never the exception text or URL credentials.
        metadata["error_class"] = type(error).__name__
    metadata["response_limit_exceeded"] = len(body) > MAX_BYTES
    body = body[:MAX_BYTES]
    metadata["response_bytes"] = len(body)
    metadata["response_sha256"] = hashlib.sha256(body).hexdigest() if body else None
    if metadata["http_status"] == 200 and body and not metadata["response_limit_exceeded"]:
        try:
            parsed = list(csv.DictReader(io.StringIO(body.decode("utf-8-sig"))))
            rows = [{(key or "").strip().lower(): value for key, value in row.items()} for row in parsed]
            expected = {TARGET, NEIGHBOUR}
            if rows and {row.get("source_id", "").strip() for row in rows} == expected and len(rows) == 2:
                metadata["csv_parse_ok"] = True
                typed: list[dict[str, object]] = []
                for row in rows:
                    item: dict[str, object] = {"source_id": row["source_id"].strip()}
                    for key, value in row.items():
                        if key == "source_id":
                            continue
                        v = (value or "").strip()
                        item[key] = None if not v or v.lower() in {"null", "nan"} else v
                    typed.append(item)
                by_id = {str(row["source_id"]): row for row in typed}
                target, neighbour = by_id[TARGET], by_id[NEIGHBOUR]
                sep, pa = separation_pa(float(target["ra"]), float(target["dec"]), float(neighbour["ra"]), float(neighbour["dec"]))
                ztf_sep, ztf_pa = separation_pa(float(target["ra"]), float(target["dec"]), ZTF_NEIGHBOUR["ra_deg"], ZTF_NEIGHBOUR["dec_deg"])
                ng_sep, _ = separation_pa(float(neighbour["ra"]), float(neighbour["dec"]), ZTF_NEIGHBOUR["ra_deg"], ZTF_NEIGHBOUR["dec_deg"])
                metadata["target_neighbour_separation_arcsec"] = round(sep, 4)
                metadata["target_to_neighbour_position_angle_deg"] = round(pa, 3)
                metadata["target_to_ztf_neighbour_position_angle_deg"] = round(ztf_pa, 3)
                metadata["gaia_neighbour_to_ztf_source_separation_arcsec"] = round(ng_sep, 4)
                metadata["ztf_comparison_source"] = ZTF_NEIGHBOUR
                metadata["rows"] = typed
                metadata["complete_under_plan"] = True
        except (UnicodeDecodeError, csv.Error, KeyError, TypeError, ValueError):
            metadata["csv_parse_ok"] = False
    out = STUDY / "evidence" / "gaia-neighbour-query.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: metadata.get(k) for k in (
        "http_status", "response_bytes", "response_sha256", "error_class",
        "response_limit_exceeded", "csv_parse_ok", "complete_under_plan",
        "target_neighbour_separation_arcsec", "target_to_neighbour_position_angle_deg",
        "gaia_neighbour_to_ztf_source_separation_arcsec", "retry_count",
    )}, indent=2))


if __name__ == "__main__":
    main()
