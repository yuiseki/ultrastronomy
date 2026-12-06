#!/usr/bin/env python3
"""Run the single preregistered, bounded HQ-002 China-VO VizieR query."""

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

ENDPOINT = "https://vizier.china-vo.org/viz-bin/votable"
PARAMETERS = {
    "-c": "245.359139+0.812494",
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
    "I_358_vari_summary",
    "I_358_vari_agn",
    "I_358_vari_classifier_result",
    "I_358_vari_eclipsing_binary",
    "I_358_vari_rotation_modulation",
    "I_358_vari_rrlyrae",
    "I_358_vari_cepheid",
    "I_358_vari_long_period_variable",
    "I_358_vari_planetary_transit",
}
OUT = Path(__file__).parent / "evidence" / "attempt.json"


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"Refusing to repeat the one-shot request: {OUT}")
    url = ENDPOINT + "?" + urllib.parse.urlencode(PARAMETERS)
    started = time.monotonic()
    record: dict[str, object] = {
        "requested_at_utc": datetime.now(timezone.utc).isoformat(),
        "endpoint": ENDPOINT,
        "parameters": PARAMETERS,
        "timeout_seconds": TIMEOUT_SECONDS,
        "max_response_bytes": LIMIT_BYTES,
        "retry_count": 0,
        "redirect_followup": False,
    }
    body = b""
    status: int | None = None
    error: str | None = None
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "ultrastronomy-research/1.0"})
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            status = response.status
            body = response.read(LIMIT_BYTES + 1)
    except urllib.error.HTTPError as exc:
        status = exc.code
        body = exc.read(LIMIT_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        error = type(exc).__name__

    too_large = len(body) > LIMIT_BYTES
    parsed = False
    query_statuses: list[str] = []
    catalogues_examined: int | None = None
    relevant_match = False
    error_marker = False
    if body and not too_large:
        try:
            root = ET.fromstring(body)
            parsed = True
            for element in root.iter():
                tag = local(element.tag)
                if tag == "INFO":
                    name = element.attrib.get("name", "").upper()
                    value = element.attrib.get("value", "")
                    if name == "QUERY_STATUS":
                        query_statuses.append(value.upper())
                    elif name == "CATALOGSEXAMINED":
                        try:
                            catalogues_examined = int(value)
                        except ValueError:
                            pass
                    if name in {"ERROR", "OVERFLOW"} or value.upper() in {"ERROR", "OVERFLOW"}:
                        error_marker = True
                elif tag == "TABLE":
                    relevant_match |= element.attrib.get("name", "") in VARIABLE_TABLES
        except ET.ParseError:
            pass

    complete = (
        status == 200 and error is None and not too_large and parsed
        and bool(query_statuses) and all(item == "OK" for item in query_statuses)
        and not error_marker and catalogues_examined is not None
    )
    record.update({
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "http_status": status,
        "response_bytes": len(body),
        "response_sha256": hashlib.sha256(body).hexdigest() if body else None,
        "response_limit_exceeded": too_large,
        "votable_parsed": parsed,
        "query_statuses": query_statuses,
        "catalogues_examined": catalogues_examined,
        "known_variable_catalogue_match_present": relevant_match,
        "error_or_overflow_marker": error_marker,
        "complete_under_preregistered_rule": complete,
        "error_class": error,
    })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: record[key] for key in (
        "http_status", "response_bytes", "response_sha256", "votable_parsed",
        "query_statuses", "catalogues_examined", "known_variable_catalogue_match_present",
        "complete_under_preregistered_rule", "error_class",
    )}, indent=2, sort_keys=True))
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
