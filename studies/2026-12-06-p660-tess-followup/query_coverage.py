#!/usr/bin/env python3
"""Bounded, metadata-only MAST TESS coverage query for the preregistered p660 targets."""
from __future__ import annotations
import hashlib, json, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

TARGETS = {
    "A": {"ra": 70.11562, "dec": 42.70620, "ztf_period_days": 0.15448},
    "B": {"ra": 70.04070, "dec": 42.62114, "ztf_period_days": 0.161547},
}
URL = "https://mast.stsci.edu/api/v0/invoke"
RADIUS_DEG = 5 / 3600
OUT = Path(__file__).resolve().parent / "evidence" / "mast-coverage.json"

results = {}
for label, target in TARGETS.items():
    request_obj = {
        "service": "Mast.Caom.Cone",
        "params": {"ra": target["ra"], "dec": target["dec"], "radius": RADIUS_DEG},
        "format": "json", "pagesize": 10000, "removenullcolumns": True,
    }
    body = urlencode({"request": json.dumps(request_obj, separators=(",", ":"))}).encode()
    req = Request(URL, data=body, headers={"Content-Type": "application/x-www-form-urlencoded", "User-Agent": "ultrastronomy-p660-tess/1.0"})
    started = datetime.now(timezone.utc).isoformat()
    with urlopen(req, timeout=90) as response:
        raw = response.read()
        http_status = response.status
    payload = json.loads(raw)
    if payload.get("status") not in ("COMPLETE", "EXECUTING"):
        raise RuntimeError(f"MAST query status for {label}: {payload.get('status')}")
    data = payload.get("data", [])
    tess = [x for x in data if str(x.get("obs_collection", "")).upper() == "TESS"]
    # Keep only the metadata needed to assess coverage; do not save the response body.
    fields = ["obs_collection", "obs_id", "target_name", "instrument_name", "filters", "t_exptime", "s_ra", "s_dec", "dataproduct_type"]
    observations = [{k: x.get(k) for k in fields if k in x} for x in tess]
    results[label] = {
        "target": target, "radius_arcsec": 5, "query_url": URL,
        "retrieved_at_utc": started, "http_status": http_status,
        "response_sha256": hashlib.sha256(raw).hexdigest(),
        "mast_query_status": payload.get("status"), "total_rows": len(data),
        "tess_rows": len(tess), "tess_observations": observations,
        "returned_columns": payload.get("fields", []),
    }
    time.sleep(0.2)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps({"source": "MAST CAOM Cone API", "targets": results}, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k: {"tess_rows": v["tess_rows"], "observations": v["tess_observations"]} for k, v in results.items()}, indent=2))
