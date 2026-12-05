#!/usr/bin/env python3
"""One bounded metadata-only VizieR all-catalogue query for the fixed p403 target."""

from __future__ import annotations

import hashlib
import json
import os
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path


RA = 28.9827328
DEC = 3.4770718
RADIUS_ARCSEC = 5.0
ENDPOINT = "https://vizier.cds.unistra.fr/viz-bin/votable"
MAX_BYTES = 25 * 1024 * 1024
TIMEOUT_SEC = 60


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main() -> None:
    data_root = os.environ.get("ULTRA_DATA_DIR")
    if not data_root:
        raise RuntimeError("Set ULTRA_DATA_DIR to the approved external-data directory")

    params = {
        "-c": f"{RA:.7f}{DEC:+.7f}",
        "-c.rs": str(RADIUS_ARCSEC),
        "-out.max": "0",
        "-meta": "all",
    }
    url = f"{ENDPOINT}?{urllib.parse.urlencode(params)}"
    out_dir = Path(data_root) / "vizier" / "gaia-2512639538418479616-p403"
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_path = out_dir / "cds-metadata-all-5arcsec.vot"
    manifest_path = out_dir / "cds-metadata-all-5arcsec.json"

    started = utc_now()
    status: int | None = None
    error: str | None = None
    body = b""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ultrastronomy/0.1 research metadata query"})
        with urllib.request.urlopen(req, timeout=TIMEOUT_SEC) as response:
            status = response.status
            chunks: list[bytes] = []
            size = 0
            while True:
                chunk = response.read(min(64 * 1024, MAX_BYTES + 1 - size))
                if not chunk:
                    break
                chunks.append(chunk)
                size += len(chunk)
                if size > MAX_BYTES:
                    error = f"response exceeded {MAX_BYTES} byte cap"
                    break
            body = b"".join(chunks)
    except urllib.error.HTTPError as exc:
        status = exc.code
        error = f"HTTPError {exc.code}"
    except Exception as exc:  # transport and timeout details are evidence
        error = f"{type(exc).__name__}: {exc}"

    if body:
        raw_path.write_bytes(body)
    digest = hashlib.sha256(body).hexdigest()
    votable_ok = False
    query_statuses: list[str] = []
    table_count = 0
    if body and error is None:
        try:
            root = ET.fromstring(body)
            tag = root.tag.rsplit("}", 1)[-1]
            query_statuses = [
                info.attrib.get("value", "").upper()
                for info in root.iter()
                if info.tag.rsplit("}", 1)[-1] == "INFO"
                and info.attrib.get("name", "").upper() == "QUERY_STATUS"
            ]
            table_count = sum(1 for item in root.iter() if item.tag.rsplit("}", 1)[-1] == "TABLE")
            votable_ok = tag == "VOTABLE" and table_count > 0 and not any(
                value in {"ERROR", "OVERFLOW"} for value in query_statuses
            )
        except ET.ParseError as exc:
            error = f"XMLParseError: {exc}"

    result = {
        "target_gaia_dr3": "2512639538418479616",
        "coordinates_deg": {"ra": RA, "dec": DEC},
        "radius_arcsec": RADIUS_ARCSEC,
        "endpoint": ENDPOINT,
        "parameters": params,
        "started_at": started,
        "finished_at": utc_now(),
        "http_status": status,
        "response_bytes": len(body),
        "response_sha256": digest,
        "raw_response_saved_outside_git": bool(body),
        "votable_query_status": query_statuses,
        "table_count": table_count,
        "inventory_stage_complete": votable_ok,
        "error": error,
    }
    manifest_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if not votable_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
