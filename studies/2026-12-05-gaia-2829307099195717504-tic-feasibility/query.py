#!/usr/bin/env python3
"""Query a small TESS Input Catalog cone for feasibility metadata only."""

from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
ENDPOINT = "https://mast.stsci.edu/api/v0/invoke"
REQUEST = {
    "service": "Mast.Catalogs.Filtered.Tic.Position",
    "params": {
        "ra": 344.67254593,
        "dec": 17.70355166,
        "radius": 0.01,
        "columns": "c.*",
        "filters": [],
    },
    "format": "json",
    "pagesize": 1000,
    "removenullcolumns": True,
    "timeout": 60,
}
KEEP = {
    "ID", "GAIA", "GAIADR2", "GAIADR3", "ra", "dec", "Tmag", "tmag",
    "contratio", "disposition", "objType", "objtype", "version",
}


def main() -> None:
    started = datetime.now(timezone.utc).isoformat()
    raw = b""
    status = None
    error = None
    payload: dict = {}
    t0 = time.monotonic()
    body = json.dumps(REQUEST, separators=(",", ":")).encode()
    req = Request(ENDPOINT, data=body, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(req, timeout=75) as response:
            status = response.status
            raw = response.read(2_000_001)
            if len(raw) > 2_000_000:
                raise ValueError("Response exceeded the 2 MB metadata limit")
            payload = json.loads(raw)
    except Exception as exc:  # Record one bounded attempt; the committed plan forbids retry.
        error = f"{type(exc).__name__}: {str(exc)[:500]}"
        if hasattr(exc, "code"):
            status = exc.code
            try:
                raw = exc.read(2_000_001)
            except Exception:
                pass

    rows = payload.get("data", []) if isinstance(payload, dict) else []
    compact = {
        "schema": "ultrastronomy.tic-feasibility.v1",
        "target_gaia_dr3": "2829307099195717504",
        "endpoint": ENDPOINT,
        "request": REQUEST,
        "retrieved_at_utc": started,
        "elapsed_seconds": round(time.monotonic() - t0, 3),
        "http_status": status,
        "response_bytes": len(raw),
        "response_sha256": hashlib.sha256(raw).hexdigest() if raw else None,
        "error": error,
        "service_status": payload.get("status") if isinstance(payload, dict) else None,
        "service_message": str(payload.get("msg", ""))[:500] if isinstance(payload, dict) else "",
        "columns": sorted({k for row in rows if isinstance(row, dict) for k in row}),
        "n_rows": len(rows),
        "sources": [
            {k: row.get(k) for k in KEEP if k in row}
            for row in rows
            if isinstance(row, dict)
        ],
    }
    out = ROOT / "evidence" / "tic-cone.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(compact, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: compact[k] for k in ("http_status", "service_status", "service_message", "error", "response_bytes", "response_sha256", "n_rows", "columns", "sources")}, indent=2))
    if status != 200 or error or compact["service_status"] != "COMPLETE":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
