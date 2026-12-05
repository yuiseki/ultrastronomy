#!/usr/bin/env python3
"""One-shot, metadata-only TAPVizieR schema capability check."""

from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path


ENDPOINT = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
QUERY = "SELECT table_name, column_name FROM TAP_SCHEMA.columns WHERE UPPER(column_name) LIKE '%RA%' OR UPPER(column_name) LIKE '%DEC%'"
MAXREC = "20000"
OUT = Path(__file__).with_name("evidence") / "schema-attempt.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def main() -> int:
    fields = {
        "REQUEST": "doQuery",
        "LANG": "ADQL",
        "FORMAT": "votable",
        "MAXREC": MAXREC,
        "QUERY": QUERY,
    }
    payload = urllib.parse.urlencode(fields).encode("ascii")
    request_hash = hashlib.sha256(payload).hexdigest()
    req = urllib.request.Request(
        ENDPOINT,
        data=payload,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "ultrastronomy-schema-feasibility/1.0",
        },
        method="POST",
    )
    started_at = utc_now()
    start = time.monotonic()
    status: int | None = None
    body = b""
    error: str | None = None
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            status = response.status
            body = response.read()
    except urllib.error.HTTPError as exc:
        status = exc.code
        body = exc.read()
        error = f"HTTPError {exc.code}"
    except Exception as exc:  # single attempt: record and stop
        error = f"{type(exc).__name__}: {exc}"

    ended_at = utc_now()
    elapsed = time.monotonic() - start
    digest = hashlib.sha256(body).hexdigest() if body else None
    result: dict[str, object] = {
        "endpoint": ENDPOINT,
        "request_method": "POST",
        "request_sha256": request_hash,
        "requested_at": started_at,
        "completed_at": ended_at,
        "elapsed_seconds": round(elapsed, 3),
        "request_count": 1,
        "http_status": status,
        "response_bytes": len(body),
        "response_sha256": digest,
        "error": error,
        "tap_status": None,
        "votable_complete": False,
        "row_count": None,
        "coordinate_like_table_count": None,
        "row_limit": int(MAXREC),
    }

    if status is not None and 200 <= status < 300 and body:
        try:
            root = ET.fromstring(body)
            infos = [el for el in root.iter() if local_name(el.tag) == "INFO"]
            tap_statuses = [el.attrib.get("value", "").upper() for el in infos if el.attrib.get("name", "").upper() == "QUERY_STATUS"]
            result["tap_status"] = tap_statuses[-1] if tap_statuses else "missing"
            # A VOTable that parsed fully and did not report OVERFLOW is required.
            if "OVERFLOW" in tap_statuses:
                result["error"] = "TAP reported row overflow"
            else:
                fields_by_index: list[str] = []
                for el in root.iter():
                    if local_name(el.tag) == "FIELD":
                        fields_by_index.append(el.attrib.get("name", "").lower())
                table_i = fields_by_index.index("table_name")
                column_i = fields_by_index.index("column_name")
                table_columns: dict[str, set[str]] = {}
                row_count = 0
                for tr in (el for el in root.iter() if local_name(el.tag) == "TR"):
                    cells = [el.text or "" for el in tr if local_name(el.tag) == "TD"]
                    if max(table_i, column_i) < len(cells):
                        table = cells[table_i]
                        column = cells[column_i].upper()
                        table_columns.setdefault(table, set()).add(column)
                        row_count += 1
                ra_names = {"RA", "RAJ2000", "RA_ICRS", "RA2000", "ALPHA", "ALPHA_J2000"}
                dec_names = {"DEC", "DEJ2000", "DE_ICRS", "DEC2000", "DELTA", "DELTA_J2000"}
                both = sum(
                    bool(cols & ra_names) and bool(cols & dec_names)
                    for cols in table_columns.values()
                )
                result["votable_complete"] = bool(tap_statuses and tap_statuses[-1] == "OK")
                result["row_count"] = row_count
                result["coordinate_like_table_count"] = both
                if not result["votable_complete"]:
                    result["error"] = "VOTable lacks final QUERY_STATUS=OK"
        except Exception as exc:
            result["error"] = f"VOTable parse failure: {type(exc).__name__}: {exc}"

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
