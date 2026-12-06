#!/usr/bin/env python3
"""Execute the one Gaia DR3 and bounded MAST retrieval plan in plan.md."""
from __future__ import annotations

import csv
import hashlib
import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from io import BytesIO, StringIO
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from ultrastronomy import data_paths

ROOT = Path(__file__).parent
EVIDENCE = ROOT / "evidence" / "retrieval.json"
DATA_DIR = data_paths.data_dir() / "tesscut" / "p663-ZTFDR-702215300007420"
RA, DEC = 69.8189545, 43.1639099
GAIA_ENDPOINT = "https://gea.esac.esa.int/tap-server/tap/sync"
SECTOR_ENDPOINT = "https://mast.stsci.edu/tesscut/api/v0.1/sector"
CUTOUT_ENDPOINT = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
MAX_METADATA_BYTES = 2 * 1024 * 1024
MAX_CUTOUT_BYTES = 128 * 1024 * 1024
TIMEOUT_SECONDS = 120
USER_AGENT = "ultrastronomy-independent-validation/1.0"


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def request_bytes(url: str, *, limit: int) -> dict:
    result = {"url": url, "requested_at_utc": now(), "timeout_seconds": TIMEOUT_SECONDS}
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json,text/csv,application/zip"})
    body = b""
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as response:
            result["http_status"] = response.status
            result["content_type"] = response.headers.get("Content-Type")
            body = response.read(limit + 1)
    except urllib.error.HTTPError as exc:
        result["http_status"] = exc.code
        result["content_type"] = exc.headers.get("Content-Type")
        body = exc.read(limit + 1)
    except Exception as exc:  # preserve bounded error metadata and continue independent requests
        result["service_error"] = type(exc).__name__
        result["error_detail"] = str(exc)[:240]
    result["response_bytes"] = len(body)
    result["response_sha256"] = hashlib.sha256(body).hexdigest()
    if len(body) > limit:
        result["oversize"] = True
        body = b""
    return result | {"_body": body}


def main() -> int:
    if EVIDENCE.exists():
        raise SystemExit(f"Refusing to repeat one-shot retrieval: {EVIDENCE}")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    record: dict = {
        "target_ztf_id": "ZTFDR-702215300007420",
        "ra_deg": RA,
        "dec_deg": DEC,
        "gaia_query": {},
        "tess_sector_query": {},
        "tess_cutouts": [],
        "raw_data_committed": False,
    }

    adql = f"""SELECT TOP 100 source_id, ra, dec,
DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {RA}, {DEC})) AS separation_deg,
phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, ruwe, phot_variable_flag
FROM gaiadr3.gaia_source
WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {RA}, {DEC}, 0.0166666666667))
ORDER BY separation_deg ASC"""
    gaia_params = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql})
    gaia = request_bytes(f"{GAIA_ENDPOINT}?{gaia_params}", limit=MAX_METADATA_BYTES)
    gaia_body = gaia.pop("_body")
    gaia["query"] = adql
    gaia["matches"] = []
    gaia["response_row_count"] = None
    if gaia.get("http_status") == 200 and not gaia.get("oversize"):
        try:
            relevant_ids = {"204707384100581888", "204707452820081408"}
            response_rows = list(csv.DictReader(StringIO(gaia_body.decode("utf-8", errors="replace"))))
            gaia["response_row_count"] = len(response_rows)
            for row in response_rows:
                if row.get("source_id") in relevant_ids:
                    gaia["matches"].append({key: row.get(key) for key in (
                        "source_id", "ra", "dec", "separation_deg", "phot_g_mean_mag",
                        "ruwe", "phot_variable_flag"
                    )})
        except Exception as exc:
            gaia["parse_error"] = type(exc).__name__
    record["gaia_query"] = gaia

    sector_url = f"{SECTOR_ENDPOINT}?{urllib.parse.urlencode({'ra': RA, 'dec': DEC})}"
    sectors = request_bytes(sector_url, limit=MAX_METADATA_BYTES)
    sector_body = sectors.pop("_body")
    sectors["available_sectors"] = []
    if sectors.get("http_status") == 200 and not sectors.get("oversize"):
        try:
            payload = json.loads(sector_body.decode("utf-8"))
            sector_rows = payload.get("results", [])
            sectors["available_sectors"] = sector_rows
        except Exception as exc:
            sectors["parse_error"] = type(exc).__name__
    record["tess_sector_query"] = sectors

    sector_ids = sorted({int(x["sector"]) for x in sectors["available_sectors"] if x.get("sector") is not None})
    selected = sorted(set((sector_ids[0], sector_ids[-1]))) if sector_ids else []
    record["selected_sector_ids"] = selected
    for sector in selected:
        url = f"{CUTOUT_ENDPOINT}?{urllib.parse.urlencode({'ra': RA, 'dec': DEC, 'x': 11, 'y': 11, 'units': 'px', 'sector': sector})}"
        item = request_bytes(url, limit=MAX_CUTOUT_BYTES)
        body = item.pop("_body")
        item.update({"sector": sector, "result": "request_failed"})
        if item.get("http_status") == 200 and not item.get("oversize"):
            try:
                with ZipFile(BytesIO(body)) as archive:
                    members = [x.filename for x in archive.infolist()]
                    if not members or any(not x.lower().endswith(".fits") for x in members):
                        raise BadZipFile("expected FITS-only cutout ZIP")
                    item["archive_members"] = members
                    item["archive_uncompressed_bytes"] = sum(x.file_size for x in archive.infolist())
                raw_path = DATA_DIR / f"sector-{sector:04d}-11px.zip"
                if raw_path.exists():
                    raise FileExistsError(raw_path)
                raw_path.write_bytes(body)
                item["local_path_relative_to_ultra_data_dir"] = str(raw_path.relative_to(data_paths.data_dir()))
                item["result"] = "saved_outside_git"
            except (BadZipFile, FileExistsError) as exc:
                item["format_or_path_error"] = str(exc)[:240]
                item["result"] = "not_saved"
        record["tess_cutouts"].append(item)

    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.write_text(json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "gaia_http_status": gaia.get("http_status"),
        "gaia_response_row_count": gaia.get("response_row_count"),
        "gaia_retained_match_count": len(gaia.get("matches", [])),
        "tess_sector_status": sectors.get("http_status"),
        "available_sector_count": len(sectors.get("available_sectors", [])),
        "selected_sector_ids": selected,
        "cutouts": [{k: v for k, v in x.items() if k not in {"url"}} for x in record["tess_cutouts"]],
        "evidence": str(EVIDENCE),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
