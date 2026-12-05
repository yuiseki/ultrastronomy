#!/usr/bin/env python3
"""Fetch only TESSCut sector metadata for the committed target and cone."""

from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
ENDPOINT = "https://mast.stsci.edu/tesscut/api/v0.1/sector"
PARAMS = {"ra": "344.67254593", "dec": "17.70355166", "radius": "0.02"}


def main() -> None:
    started = datetime.now(timezone.utc).isoformat()
    request = Request(
        f"{ENDPOINT}?{urlencode(PARAMS)}",
        headers={"User-Agent": "ultrastronomy/coverage-check (research feasibility)"},
    )
    t0 = time.monotonic()
    status = None
    payload: dict = {}
    raw = b""
    error = None
    try:
        with urlopen(request, timeout=60) as response:
            status = response.status
            raw = response.read(2_000_001)
            if len(raw) > 2_000_000:
                raise ValueError("Response exceeded the 2 MB metadata limit")
            payload = json.loads(raw)
    except HTTPError as exc:
        status = exc.code
        raw = exc.read(2_000_001)
        error = f"HTTPError {exc.code}"
    except (URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        error = f"{type(exc).__name__}: {str(exc)[:500]}"

    results = payload.get("results", []) if isinstance(payload, dict) else []
    compact = {
        "schema": "ultrastronomy.tesscut-coverage.v1",
        "target_gaia_dr3": "2829307099195717504",
        "endpoint": ENDPOINT,
        "parameters": PARAMS,
        "retrieved_at_utc": started,
        "elapsed_seconds": round(time.monotonic() - t0, 3),
        "http_status": status,
        "response_bytes": len(raw),
        "response_sha256": hashlib.sha256(raw).hexdigest() if raw else None,
        "error": error,
        "service_status": payload.get("status") if isinstance(payload, dict) else None,
        "service_message": str(payload.get("msg", ""))[:500] if isinstance(payload, dict) else "",
        "sectors": [
            {
                k: row.get(k)
                for k in ("sector", "sectorName", "camera", "ccd", "date_obs", "date_end")
                if k in row
            }
            for row in results
            if isinstance(row, dict)
        ],
    }
    out = ROOT / "evidence" / "coverage.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(compact, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: compact[k] for k in ("http_status", "error", "response_bytes", "response_sha256", "sectors")}, indent=2))
    if status != 200 or error:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
