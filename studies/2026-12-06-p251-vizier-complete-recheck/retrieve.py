#!/usr/bin/env python3
"""Run the single preregistered VizieR search and retain only compact provenance."""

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


ENDPOINT = "https://vizier.cds.unistra.fr/viz-bin/votable"
PARAMS = {"-c": "344.4611511+16.5542278", "-c.rs": "5.0", "-out.max": "10000", "-out.add": "_r"}
TIMEOUT_S = 60
MAX_BYTES = 20 * 1024 * 1024
VARIABLE_CATALOGUES = {
    "B/vsx/vsx",
    "B_vsx_vsx",
    "B/gcvs/gcvs_cat",
    "B_gcvs_gcvs_cat",
    "II/366/catv2021",
    "II_366_catv2021",
    "I/358/varisum",
    "I_358_varisum",
    "I/358/vrmod",
    "I_358_vrmod",
}
OUT = Path(__file__).parent / "evidence" / "recheck.json"


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def main() -> None:
    url = ENDPOINT + "?" + urllib.parse.urlencode(PARAMS)
    requested_at = datetime.now(timezone.utc).isoformat()
    started = time.monotonic()
    body = b""
    status: int | None = None
    error: str | None = None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ultrastronomy-research/1.0"})
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as response:
            status = response.status
            body = response.read(MAX_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        error = f"{type(exc).__name__}: {exc}"

    overflow = len(body) > MAX_BYTES
    parse_ok = False
    query_statuses: list[str] = []
    examined: int | None = None
    variable_catalogue_match = False
    error_markers = False
    if body and not overflow:
        try:
            root = ET.fromstring(body)
            parse_ok = True
            for element in root.iter():
                if local_name(element.tag) == "INFO":
                    name = element.attrib.get("name", "").upper()
                    value = element.attrib.get("value", "")
                    if name == "QUERY_STATUS":
                        query_statuses.append(value.upper())
                    if name == "CATALOGSEXAMINED":
                        try:
                            examined = int(value)
                        except ValueError:
                            pass
                    if name in {"ERROR", "OVERFLOW"} or value.upper() in {"ERROR", "OVERFLOW"}:
                        error_markers = True
                if local_name(element.tag) == "RESOURCE":
                    names = {element.attrib.get("name", ""), element.attrib.get("ID", "")}
                    table_names = {
                        item.attrib.get("name", "")
                        for item in element.iter()
                        if local_name(item.tag) == "TABLE"
                    }
                    if (names | table_names) & VARIABLE_CATALOGUES:
                        variable_catalogue_match = True
        except ET.ParseError:
            pass

    complete = (
        status == 200
        and not error
        and not overflow
        and parse_ok
        and bool(query_statuses)
        and all(value == "OK" for value in query_statuses)
        and not error_markers
        and examined is not None
    )
    record = {
        "requested_at": requested_at,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "endpoint": ENDPOINT,
        "parameters": PARAMS,
        "timeout_seconds": TIMEOUT_S,
        "max_response_bytes": MAX_BYTES,
        "http_status": status,
        "response_bytes": len(body),
        "response_sha256": hashlib.sha256(body).hexdigest() if body else None,
        "response_limit_exceeded": overflow,
        "votable_parsed": parse_ok,
        "query_statuses": query_statuses,
        "catalogues_examined": examined,
        "variable_catalogue_match_present": variable_catalogue_match,
        "error_or_overflow_marker": error_markers,
        "complete_under_preregistered_rule": complete,
        "error": error,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    # Do not persist or print the catalogue response or its contents.
    print(json.dumps({key: record[key] for key in (
        "http_status", "response_bytes", "response_sha256", "votable_parsed",
        "query_statuses", "catalogues_examined", "variable_catalogue_match_present",
        "error_or_overflow_marker", "complete_under_preregistered_rule", "error",
    )}, indent=2))


if __name__ == "__main__":
    main()
