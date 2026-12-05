#!/usr/bin/env python3
"""Perform the single bounded TESSCut sector metadata query in plan.md."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


URL = (
    "https://mast.stsci.edu/tesscut/api/v0.1/sector"
    "?ra=71.2705841&dec=43.6400909"
)
OUT = Path(__file__).parent / "evidence" / "sector-query.json"


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"Refusing to repeat the planned one-shot query: {OUT} already exists")
    result: dict[str, object] = {
        "target": "Gaia DR3 204779784365334528",
        "tic_id": 391490272,
        "coordinates_deg_j2000": {"ra": 71.2705841, "dec": 43.6400909},
        "endpoint": "https://mast.stsci.edu/tesscut/api/v0.1/sector",
        "query_parameters": {"ra": "71.2705841", "dec": "43.6400909"},
        "timeout_seconds": 30,
        "retry_count": 0,
        "queried_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    request = Request(URL, headers={"Accept": "application/json"})
    try:
        with urlopen(request, timeout=30) as response:
            body = response.read()
            result["http_status"] = response.status
    except HTTPError as error:
        body = error.read()
        result["http_status"] = error.code
    except (TimeoutError, URLError) as error:
        result["service_error"] = type(error).__name__
        result["error_detail"] = str(error)[:240]
        body = b""

    result["response_bytes"] = len(body)
    result["response_sha256"] = hashlib.sha256(body).hexdigest()
    if result.get("http_status") == 200:
        try:
            payload = json.loads(body)
            rows = payload.get("results", payload) if isinstance(payload, dict) else payload
            if not isinstance(rows, list):
                raise ValueError("expected a list of sector rows")
            result["sectors"] = [
                {
                    key: row.get(key)
                    for key in ("sectorName", "sector", "camera", "ccd")
                    if key in row
                }
                for row in rows
                if isinstance(row, dict)
            ]
            result["parse_status"] = "ok"
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError, AttributeError) as error:
            result["parse_status"] = "malformed"
            result["parse_error"] = type(error).__name__

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result.get("http_status") == 200 and result.get("parse_status") == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
