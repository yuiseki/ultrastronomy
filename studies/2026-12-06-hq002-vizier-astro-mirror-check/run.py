"""Run one capped VizieR mirror route check fixed in plan.md."""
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
ENDPOINT = "https://vizier.astro.unistra.fr/viz-bin/VizieR"
CAP = 32 * 1024 * 1024
PARAMS = {"-c": "245.35913871+0.81249434", "-c.rs": "5", "-out.max": "9999", "-out.add": "_r"}


def main() -> None:
    query = urlencode(PARAMS)
    started = time.monotonic()
    requested_at = datetime.now(timezone.utc).isoformat()
    body = bytearray()
    status = None
    content_type = ""
    eof = False
    cap_hit = False
    error_class = None
    req = Request(ENDPOINT + "?" + query, headers={"User-Agent": "ultrastronomy-research/1.0 (bounded route check)"})
    try:
        with urlopen(req, timeout=75) as response:
            status = response.status
            content_type = response.headers.get("Content-Type", "")
            while len(body) <= CAP:
                chunk = response.read(min(1024 * 1024, CAP + 1 - len(body)))
                if not chunk:
                    eof = True
                    break
                body.extend(chunk)
            cap_hit = len(body) > CAP
            if cap_hit:
                del body[CAP:]
    except HTTPError as exc:
        status = exc.code
        content_type = exc.headers.get("Content-Type", "") if exc.headers else ""
        try:
            while len(body) <= CAP:
                chunk = exc.read(min(1024 * 1024, CAP + 1 - len(body)))
                if not chunk:
                    eof = True
                    break
                body.extend(chunk)
            cap_hit = len(body) > CAP
            if cap_hit:
                del body[CAP:]
        except OSError:
            pass
        error_class = "HTTPError"
    except (TimeoutError, URLError, OSError) as exc:
        error_class = type(exc).__name__

    text = body.decode("utf-8", errors="replace")
    terminated = bool(re.search(r"(?is)</html>\s*$", text))
    error_marker = bool(re.search(r"(?i)(?:QUERY_STATUS\s*[=:]\s*['\"]?ERROR|ADQL.{0,80}(?:unavailable|error)|query.{0,40}(?:failed|error))", text))
    truncation_marker = bool(re.search(r"(?i)(?:QUERY_STATUS\s*[=:]\s*['\"]?OVERFLOW|truncated result|maxtup)", text))
    intact = status == 200 and "html" in content_type.lower() and eof and not cap_hit and terminated and not error_marker and not truncation_marker
    result = {
        "target_gaia_dr3_id": "4408609661049194368",
        "endpoint_path": "/viz-bin/VizieR",
        "request_utc": requested_at,
        "query_sha256": hashlib.sha256(query.encode("ascii")).hexdigest(),
        "request_policy": {"global_position_search": True, "radius_arcsec": 5, "per_table_row_limit": 9999, "response_cap_mib": 32, "timeout_seconds": 75},
        "http_status": status,
        "content_type": content_type,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "captured_bytes": len(body),
        "captured_body_sha256": hashlib.sha256(body).hexdigest() if eof else None,
        "ended_at_eof": eof,
        "hit_cap": cap_hit,
        "html_document_terminated": terminated,
        "service_error_marker_present": error_marker,
        "truncation_marker_present": truncation_marker,
        "transport_error_class": error_class,
        "intact_html_route_response": intact,
    }
    output = ROOT / "studies/2026-12-06-hq002-vizier-astro-mirror-check/evidence/attempt.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "captured_body_sha256"}, indent=2))


if __name__ == "__main__":
    main()
