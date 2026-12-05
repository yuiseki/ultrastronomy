#!/usr/bin/env python3
"""One bounded MAST observation metadata request for the p500 target."""
from __future__ import annotations

import hashlib
import json
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

URL = "https://mast.stsci.edu/api/v0/invoke"
REQUEST = {
    "service": "Mast.Caom.Cone",
    "params": {"ra": 71.1240845, "dec": 42.9878769, "radius": 1.0 / 3600.0},
    "format": "json", "pagesize": 200, "page": 1, "removecache": True,
    "timeout": 30,
}
MAX_BYTES = 5 * 1024 * 1024
OUT = Path(__file__).with_name("evidence") / "coverage.json"


def main() -> None:
    body = urllib.parse.urlencode({"request": json.dumps(REQUEST, separators=(",", ":"))}).encode()
    record: dict[str, object] = {
        "endpoint": URL, "requested_at": datetime.now(timezone.utc).isoformat(),
        "request_sha256": hashlib.sha256(body).hexdigest(), "request_count": 1,
        "target": "ZTFDR-702215400013147", "radius_arcsec": 1,
    }
    start = time.monotonic()
    try:
        req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/x-www-form-urlencoded"})
        with urllib.request.urlopen(req, timeout=45) as response:
            data = response.read(MAX_BYTES + 1)
            record["http_status"] = response.status
            record["response_bytes"] = len(data)
            record["response_sha256"] = hashlib.sha256(data).hexdigest()
            if len(data) > MAX_BYTES:
                record["error"] = "response_exceeded_5_MiB_cap"
            else:
                result = json.loads(data)
                record["service_status"] = result.get("status")
                record["service_message"] = result.get("msg")
                rows = result.get("data", [])
                record["returned_rows_page_1"] = len(rows)
                paging = result.get("paging")
                if isinstance(paging, list):
                    paging = paging[0] if paging else {}
                record["paging_total_rows"] = paging.get("totalRows") if isinstance(paging, dict) else None
                tess = [r for r in rows if str(r.get("obs_collection", "")).upper() == "TESS"]
                record["tess_rows_page_1"] = len(tess)
                record["tess_observations"] = [{k: r.get(k) for k in (
                    "obsid", "obs_id", "dataproduct_type", "instrument_name", "t_min", "t_max", "t_exptime",
                )} for r in tess]
    except Exception as exc:
        record["error"] = f"{type(exc).__name__}: {exc}"
    record["completed_at"] = datetime.now(timezone.utc).isoformat()
    record["elapsed_seconds"] = round(time.monotonic() - start, 3)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in record.items() if k != "tess_observations"}, indent=2))


if __name__ == "__main__":
    main()
