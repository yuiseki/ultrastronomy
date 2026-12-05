#!/usr/bin/env python3
"""Fetch the preregistered VizieR query; persist provenance, never the response."""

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

ENDPOINT = "https://vizier.cfa.harvard.edu/viz-bin/votable"
PARAMETERS = {
    "-c": "344.4611511+16.5542278",
    "-c.rs": "5.0",
    "-out.max": "10000",
    "-out.add": "_r",
}
LIMIT_BYTES = 20 * 1024 * 1024
TIMEOUT_SECONDS = 60
VARIABLE_TABLES = {
    "B_vsx_vsx",
    "B_gcvs_gcvs_cat",
    "II_366_catv2021",
    "I_358_varisum",
    "I_358_vrmod",
}
OUT = Path(__file__).parent / "evidence" / "recheck.json"


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def main() -> None:
    url = ENDPOINT + "?" + urllib.parse.urlencode(PARAMETERS)
    started = time.monotonic()
    record: dict[str, object] = {
        "requested_at": datetime.now(timezone.utc).isoformat(),
        "endpoint": ENDPOINT,
        "parameters": PARAMETERS,
        "timeout_seconds": TIMEOUT_SECONDS,
        "max_response_bytes": LIMIT_BYTES,
    }
    body = b""
    http_status: int | None = None
    error: str | None = None
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "ultrastronomy-research/1.0"})
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            http_status = response.status
            body = response.read(LIMIT_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        error = f"{type(exc).__name__}: {exc}"

    too_large = len(body) > LIMIT_BYTES
    parsed = False
    statuses: list[str] = []
    catalogs_examined: int | None = None
    variable_match = False
    error_marker = False
    if body and not too_large:
        try:
            root = ET.fromstring(body)
            parsed = True
            for element in root.iter():
                if local(element.tag) == "INFO":
                    name = element.attrib.get("name", "").upper()
                    value = element.attrib.get("value", "")
                    if name == "QUERY_STATUS":
                        statuses.append(value.upper())
                    elif name == "CATALOGSEXAMINED":
                        try:
                            catalogs_examined = int(value)
                        except ValueError:
                            pass
                    if name in {"ERROR", "OVERFLOW"} or value.upper() in {"ERROR", "OVERFLOW"}:
                        error_marker = True
                elif local(element.tag) == "TABLE":
                    variable_match |= element.attrib.get("name", "") in VARIABLE_TABLES
        except ET.ParseError:
            pass

    complete = (
        http_status == 200
        and error is None
        and not too_large
        and parsed
        and bool(statuses)
        and all(value == "OK" for value in statuses)
        and not error_marker
        and catalogs_examined is not None
    )
    record.update({
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "http_status": http_status,
        "response_bytes": len(body),
        "response_sha256": hashlib.sha256(body).hexdigest() if body else None,
        "response_limit_exceeded": too_large,
        "votable_parsed": parsed,
        "query_statuses": statuses,
        "catalogues_examined": catalogs_examined,
        "variable_catalogue_match_present": variable_match,
        "error_or_overflow_marker": error_marker,
        "complete_under_preregistered_rule": complete,
        "error": error,
    })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: record[key] for key in (
        "http_status", "response_bytes", "response_sha256", "votable_parsed",
        "query_statuses", "catalogues_examined", "variable_catalogue_match_present",
        "error_or_overflow_marker", "complete_under_preregistered_rule", "error",
    )}, indent=2))


if __name__ == "__main__":
    main()
