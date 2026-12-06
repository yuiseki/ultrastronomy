#!/usr/bin/env python3
"""Make the single PS1 DR2 detection request frozen in plan.md."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from ultrastronomy.data_paths import data_dir

ROOT = Path(__file__).parent
RAW = (data_dir() / "panstarrs/p555-detection.json")
MANIFEST = ROOT / "evidence" / "retrieval.json"
BASE = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.json"
PARAMS = {"ra": "144.8022614", "dec": "69.0230637", "radius": "0.001", "pagesize": "500"}
URL = BASE + "?" + urlencode(PARAMS)
MAX_BYTES = 10_000_000


def main() -> int:
    if RAW.exists() or MANIFEST.exists():
        raise SystemExit("Refusing to repeat the one-shot PS1 request")
    RAW.parent.mkdir(parents=True, exist_ok=True)
    result: dict[str, object] = {
        "target": "Gaia DR3 1070847187841357696",
        "position_selection": "rows within 1 arcsec of fixed target coordinate",
        "endpoint": BASE,
        "parameters": PARAMS,
        "requested_at_utc": datetime.now(timezone.utc).isoformat(),
        "timeout_seconds": 30,
        "max_response_bytes": MAX_BYTES,
        "retry_count": 0,
    }
    body = b""
    try:
        request = Request(URL, headers={"Accept": "application/json"})
        with urlopen(request, timeout=30) as response:
            result["http_status"] = response.status
            result["content_type"] = response.headers.get("Content-Type")
            body = response.read(MAX_BYTES + 1)
    except HTTPError as exc:
        result["http_status"] = exc.code
        result["content_type"] = exc.headers.get("Content-Type")
        body = exc.read(MAX_BYTES + 1)
    except (TimeoutError, URLError) as exc:
        result["service_error"] = type(exc).__name__
        result["error_detail"] = str(exc)[:240]
    result["response_bytes"] = len(body)
    result["response_sha256"] = hashlib.sha256(body).hexdigest()
    if len(body) > MAX_BYTES:
        result["result"] = "aborted_response_over_10_MB"
    elif result.get("http_status") == 200:
        try:
            parsed = json.loads(body)
            result["n_api_rows"] = len(parsed.get("data", []))
            result["columns"] = [item.get("name") for item in parsed.get("info", [])]
            RAW.write_bytes(body)
            result["result"] = "saved_outside_git"
        except (json.JSONDecodeError, TypeError) as exc:
            result["result"] = "invalid_json"
            result["format_error"] = str(exc)[:240]
    else:
        result["result"] = "request_failed"
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result.get("result") == "saved_outside_git" else 1


if __name__ == "__main__":
    raise SystemExit(main())
