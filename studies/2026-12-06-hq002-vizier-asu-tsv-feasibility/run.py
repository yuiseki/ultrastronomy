"""Make the single bounded ASU-TSV feasibility request in plan.md."""
from __future__ import annotations

import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
ENDPOINT = "https://vizier.cds.unistra.fr/viz-bin/asu-tsv"
CAP = 32 * 1024 * 1024
TIMEOUT = 75
PARAMS = {
    "-c": "245.35913871+0.81249434",
    "-c.rs": "5",
    "-out.max": "9999",
    "-out.add": "_r",
}


def summarize(body: bytes, status: int | None, content_type: str, elapsed: float,
              ended_at_eof: bool, hit_cap: bool, error_class: str | None) -> dict:
    text = body.decode("utf-8", errors="replace")
    comments = "\n".join(line for line in text.splitlines() if line.lstrip().startswith("#"))
    status_markers = re.findall(r"(?i)QUERY_STATUS\s*[:=]\s*[\"']?([A-Z]+)", comments)
    overflow = bool(re.search(r"(?i)\bOVERFLOW\b|\btruncated(?:\s+result)?\b|maxtup", comments))
    service_error = bool(re.search(r"(?i)\bERROR\b|service.{0,40}(?:unavailable|error)", comments))
    is_html = bool(re.search(r"(?is)^\s*<!doctype\s+html|^\s*<html", text[:2048]))
    table_sections = len(re.findall(r"(?im)^\s*#\s*(?:table|resource)\b", text))
    complete = (
        status == 200 and bool(body) and ended_at_eof and not hit_cap
        and not is_html and not overflow and not service_error
        and all(x == "OK" for x in status_markers)
    )
    return {
        "http_status": status,
        "content_type": content_type,
        "elapsed_seconds": round(elapsed, 3),
        "captured_bytes": len(body),
        "response_sha256": hashlib.sha256(body).hexdigest(),
        "ended_at_eof": ended_at_eof,
        "hit_32_mib_cap": hit_cap,
        "html_error_page": is_html,
        "query_status_marker_counts": {x: status_markers.count(x) for x in sorted(set(status_markers))},
        "error_marker_present": service_error,
        "overflow_or_truncation_marker_present": overflow,
        "generic_table_section_count": table_sections,
        "transport_error_class": error_class,
        "response_intact_under_plan_rule": complete,
    }


def main() -> None:
    query = urlencode(PARAMS)
    query_hash = hashlib.sha256(query.encode("ascii")).hexdigest()
    request = Request(
        ENDPOINT + "?" + query,
        headers={"User-Agent": "ultrastronomy-research/1.0 (bounded one-request feasibility check)"},
    )
    started = time.monotonic()
    requested_at = datetime.now(timezone.utc).isoformat()
    body = bytearray()
    status = None
    content_type = ""
    ended_at_eof = False
    hit_cap = False
    error_class = None
    try:
        with urlopen(request, timeout=TIMEOUT) as response:
            status = response.status
            content_type = response.headers.get("Content-Type", "")
            while len(body) <= CAP:
                chunk = response.read(min(1024 * 1024, CAP + 1 - len(body)))
                if not chunk:
                    ended_at_eof = True
                    break
                body.extend(chunk)
            hit_cap = len(body) > CAP
            if hit_cap:
                del body[CAP:]
    except HTTPError as exc:
        status = exc.code
        content_type = exc.headers.get("Content-Type", "") if exc.headers else ""
        error_class = "HTTPError"
    except (TimeoutError, URLError, OSError) as exc:
        error_class = type(exc).__name__
    result = {
        "target_gaia_dr3_id": "4408609661049194368",
        "endpoint_path": "/viz-bin/asu-tsv",
        "request_utc": requested_at,
        "query_sha256": query_hash,
        "parameters_policy": {"global_position_search": True, "radius_arcsec": 5,
                               "per_table_row_limit": 9999, "response_cap_mib": 32,
                               "timeout_seconds": TIMEOUT},
        **summarize(bytes(body), status, content_type, time.monotonic() - started,
                    ended_at_eof, hit_cap, error_class),
    }
    output = ROOT / "studies/2026-12-06-hq002-vizier-asu-tsv-feasibility/evidence"
    output.mkdir(parents=True, exist_ok=True)
    (output / "attempt.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "response_sha256"}, indent=2))


if __name__ == "__main__":
    main()
