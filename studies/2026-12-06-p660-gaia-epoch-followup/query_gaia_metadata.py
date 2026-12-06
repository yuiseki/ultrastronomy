"""One bounded Gaia DR3 metadata query for the two locked p660 positions."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


TARGETS = {
    "A": (70.11562, 42.70620),
    "B": (70.04070, 42.62114),
}
ENDPOINT = "https://gea.esac.esa.int/tap-server/tap/sync"
OUT = Path(__file__).parent / "evidence" / "gaia-metadata-status.json"


def separation_arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    """Spherical separation in arcseconds."""
    ra1, dec1, ra2, dec2 = map(math.radians, (ra1, dec1, ra2, dec2))
    cosine = math.sin(dec1) * math.sin(dec2) + math.cos(dec1) * math.cos(dec2) * math.cos(ra1 - ra2)
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine)))) * 3600


def main() -> None:
    cone_terms = [
        f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},0.0013888888889))"
        for ra, dec in TARGETS.values()
    ]
    query = (
        "SELECT source_id,ra,dec,phot_variable_flag,has_epoch_photometry,"
        "phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag "
        "FROM gaiadr3.gaia_source WHERE " + " OR ".join(f"({term})" for term in cone_terms)
    )
    body = urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}).encode()
    request = Request(ENDPOINT, data=body, headers={"Content-Type": "application/x-www-form-urlencoded"})
    retrieved_at = datetime.now(timezone.utc).isoformat()
    try:
        with urlopen(request, timeout=45) as response:
            raw = response.read(2_000_001)
            if len(raw) > 2_000_000:
                raise ValueError("response exceeded 2 MB cap")
            status_code = response.status
    except Exception as exc:  # retain only a sanitized failure class and message
        result = {
            "retrieved_at_utc": retrieved_at,
            "endpoint": ENDPOINT,
            "query_scope": "two fixed 5-arcsec cones; Gaia DR3 source metadata only",
            "status": "request_failed",
            "failure_class": type(exc).__name__,
            "failure_detail": str(exc)[:300],
            "retry": "not_attempted",
        }
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
        return

    digest = hashlib.sha256(raw).hexdigest()
    try:
        rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
        derived = []
        for label, (target_ra, target_dec) in TARGETS.items():
            matches = []
            for row in rows:
                ra, dec = float(row["ra"]), float(row["dec"])
                sep = separation_arcsec(target_ra, target_dec, ra, dec)
                if sep <= 5:
                    matches.append({
                        "source_id": row["source_id"],
                        "separation_arcsec": round(sep, 4),
                        "phot_variable_flag": row.get("phot_variable_flag"),
                        "has_epoch_photometry": row.get("has_epoch_photometry"),
                        "phot_g_mean_mag": row.get("phot_g_mean_mag"),
                        "phot_bp_mean_mag": row.get("phot_bp_mean_mag"),
                        "phot_rp_mean_mag": row.get("phot_rp_mean_mag"),
                    })
            derived.append({"target": label, "matches_within_5_arcsec": sorted(matches, key=lambda x: x["separation_arcsec"])})
        result = {
            "retrieved_at_utc": retrieved_at,
            "endpoint": ENDPOINT,
            "query_scope": "two fixed 5-arcsec cones; Gaia DR3 source metadata only",
            "http_status": status_code,
            "response_sha256": digest,
            "raw_response_bytes": len(raw),
            "status": "success",
            "targets": derived,
            "epoch_products_requested": False,
            "note": "This is a metadata cross-match only; no epoch photometry was retrieved.",
        }
    except Exception as exc:
        result = {
            "retrieved_at_utc": retrieved_at,
            "endpoint": ENDPOINT,
            "query_scope": "two fixed 5-arcsec cones; Gaia DR3 source metadata only",
            "http_status": status_code,
            "response_sha256": digest,
            "raw_response_bytes": len(raw),
            "status": "parse_failed",
            "failure_class": type(exc).__name__,
            "failure_detail": str(exc)[:300],
            "retry": "not_attempted",
        }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
