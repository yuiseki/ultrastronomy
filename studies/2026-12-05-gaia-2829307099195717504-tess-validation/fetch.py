#!/usr/bin/env python3
"""Fetch only the two preplanned 5x5-pixel TESSCut sector files."""

from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from ultrastronomy.data_paths import data_dir

ROOT = Path(__file__).resolve().parent
BASE = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
RA, DEC = 344.67254593, 17.70355166
MAX_BYTES = 150_000_000
SECTORS = (56, 83)


def digest(path: Path) -> tuple[int, str]:
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            size += len(chunk)
            h.update(chunk)
    return size, h.hexdigest()


def main() -> None:
    raw_dir = data_dir() / "tess" / "gaia-2829307099195717504"
    raw_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    for idx, sector in enumerate(SECTORS):
        if idx:
            time.sleep(1.0)
        path = raw_dir / f"sector{sector:04d}-5x5.zip"
        params = {"ra": RA, "dec": DEC, "x": 5, "y": 5, "units": "px", "sector": sector}
        url = f"{BASE}?{urlencode(params)}"
        retrieved_at = datetime.now(timezone.utc).isoformat()
        entry = {
            "sector": sector,
            "url": url,
            "parameters": params,
            "retrieved_at_utc": retrieved_at,
            "storage_relative_to_ULTRA_DATA_DIR": f"tess/gaia-2829307099195717504/{path.name}",
        }
        if path.exists():
            size, sha = digest(path)
            entry.update({"reused_existing_file": True, "http_status": None, "bytes": size, "sha256": sha})
            entries.append(entry)
            continue
        req = Request(url, headers={"User-Agent": "ultrastronomy/tess-independent-validation"})
        try:
            with urlopen(req, timeout=120) as response:
                body = response.read(MAX_BYTES + 1)
                status = response.status
                content_type = response.headers.get("Content-Type", "")
            if len(body) > MAX_BYTES:
                raise ValueError("Cutout exceeded the 150 MB per-sector limit")
            if status != 200 or "zip" not in content_type.lower():
                raise ValueError(f"Unexpected response status/content type: {status} {content_type}")
            path.write_bytes(body)
            entry.update({
                "reused_existing_file": False,
                "http_status": status,
                "content_type": content_type,
                "bytes": len(body),
                "sha256": hashlib.sha256(body).hexdigest(),
            })
        except HTTPError as exc:
            body = exc.read(2_000_001)
            entry.update({"http_status": exc.code, "error": f"HTTPError {exc.code}", "error_body_bytes": len(body), "error_body_sha256": hashlib.sha256(body).hexdigest()})
        except Exception as exc:
            entry.update({"error": f"{type(exc).__name__}: {str(exc)[:500]}"})
        entries.append(entry)

    manifest = {
        "schema": "ultrastronomy.tesscut-input.v1",
        "target_gaia_dr3": "2829307099195717504",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "raw_directory": "under ULTRA_DATA_DIR/tess/gaia-2829307099195717504",
        "sectors": entries,
    }
    out = ROOT / "evidence" / "tesscut-manifest.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(entries, indent=2))
    if any("error" in x for x in entries):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
