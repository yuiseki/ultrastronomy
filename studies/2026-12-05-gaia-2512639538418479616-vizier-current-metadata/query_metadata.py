#!/usr/bin/env python3
"""One bounded, metadata-only query using the current VizieR UI route."""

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
ENDPOINT = "https://vizier.cds.unistra.fr/cgi-bin/VizieR"
MAX_BYTES = 25 * 1024 * 1024
TIMEOUT_SEC = 60


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_limited(stream: object) -> tuple[bytes, bool]:
    chunks: list[bytes] = []
    size = 0
    while size <= MAX_BYTES:
        chunk = stream.read(min(64 * 1024, MAX_BYTES + 1 - size))  # type: ignore[attr-defined]
        if not chunk:
            return b"".join(chunks), False
        chunks.append(chunk)
        size += len(chunk)
    return b"".join(chunks), True


def main() -> None:
    data_root = os.environ.get("ULTRA_DATA_DIR")
    if not data_root:
        raise RuntimeError("Set ULTRA_DATA_DIR to the approved external-data directory")

    params = {
        "-c": f"{RA:.7f}{DEC:+.7f}",
        "-c.rs": str(RADIUS_ARCSEC),
        "-meta.max": "10000",
        "-out.max": "0",
        "-mime": "votable",
    }
    url = f"{ENDPOINT}?{urllib.parse.urlencode(params)}&-meta"
    out_dir = Path(data_root) / "vizier" / "gaia-2512639538418479616-p403"
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_path = out_dir / "cds-current-metadata-5arcsec.vot"
    manifest_path = out_dir / "cds-current-metadata-5arcsec.json"
    tables_path = out_dir / "cds-current-metadata-5arcsec-tables.json"

    started = utc_now()
    status: int | None = None
    final_url: str | None = None
    error: str | None = None
    body = b""
    over_cap = False
    try:
        request = urllib.request.Request(
            url, headers={"User-Agent": "ultrastronomy/0.1 research metadata query"}
        )
        with urllib.request.urlopen(request, timeout=TIMEOUT_SEC) as response:
            status = response.status
            final_url = response.geturl()
            body, over_cap = read_limited(response)
    except urllib.error.HTTPError as exc:
        status = exc.code
        final_url = exc.geturl()
        body, over_cap = read_limited(exc)
        error = f"HTTPError {exc.code}"
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"

    if body:
        raw_path.write_bytes(body)
    statuses: list[str] = []
    table_names: list[str] = []
    votable_ok = False
    if body and not over_cap:
        try:
            root = ET.fromstring(body)
            root_tag = root.tag.rsplit("}", 1)[-1]
            statuses = [
                item.attrib.get("value", "").upper()
                for item in root.iter()
                if item.tag.rsplit("}", 1)[-1] == "INFO"
                and item.attrib.get("name", "").upper() == "QUERY_STATUS"
            ]
            table_names = [
                item.attrib.get("name", "")
                for item in root.iter()
                if item.tag.rsplit("}", 1)[-1] == "TABLE" and item.attrib.get("name")
            ]
            votable_ok = root_tag == "VOTABLE" and bool(table_names) and not any(
                status_value in {"ERROR", "OVERFLOW"} for status_value in statuses
            )
        except ET.ParseError as exc:
            error = f"XMLParseError: {exc}"
    if over_cap:
        error = f"response exceeded {MAX_BYTES} byte cap"
    if table_names:
        tables_path.write_text(json.dumps(table_names, indent=2) + "\n", encoding="utf-8")

    result = {
        "target_gaia_dr3": "2512639538418479616",
        "coordinates_deg": {"ra": RA, "dec": DEC},
        "radius_arcsec": RADIUS_ARCSEC,
        "requested_url": url,
        "final_url": final_url,
        "parameters": {**params, "-meta": True},
        "started_at": started,
        "finished_at": utc_now(),
        "http_status": status,
        "captured_body_bytes": len(body),
        "response_body_sha256": hashlib.sha256(body).hexdigest() if body else None,
        "response_body_saved_outside_git": bool(body),
        "response_exceeded_cap": over_cap,
        "votable_query_status": statuses,
        "table_count": len(table_names),
        "table_names_saved_outside_git": bool(table_names),
        "inventory_stage_complete": votable_ok,
        "error": error,
    }
    manifest_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if not votable_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
