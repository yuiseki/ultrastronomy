#!/usr/bin/env python3
"""Perform the single TESSCut request frozen in plan.md."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile
from ultrastronomy.data_paths import data_dir

ROOT = Path(__file__).parent
URL = (
    "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
    "?ra=145.1585388&dec=68.5988312&y=11&x=11&units=px&sector=14"
)
DATA_DIR = (data_dir() / "tesscut")
RAW_FILE = DATA_DIR / "p599-sector0014-11px.zip"
MANIFEST = ROOT / "evidence" / "retrieval.json"
MAX_BYTES = 128 * 1024 * 1024


def main() -> int:
    if RAW_FILE.exists() or MANIFEST.exists():
        raise SystemExit("Refusing to repeat this one-shot request")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    result: dict[str, object] = {
        "target": "TIC 159504711 / ZTFDR-841207100005896",
        "tic_id": 159504711,
        "endpoint": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut",
        "parameters": {"ra": "145.1585388", "dec": "68.5988312", "x": "11", "y": "11", "units": "px", "sector": "14"},
        "requested_at_utc": datetime.now(timezone.utc).isoformat(),
        "timeout_seconds": 120,
        "max_response_bytes": MAX_BYTES,
        "retry_count": 0,
    }
    request = Request(URL, headers={"Accept": "application/zip, application/json"})
    body = b""
    try:
        with urlopen(request, timeout=120) as response:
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
        result["result"] = "aborted_response_over_128_MiB"
    elif result.get("http_status") == 200:
        try:
            with ZipFile(BytesIO(body)) as archive:
                members = archive.namelist()
                if not members or any(not name.lower().endswith(".fits") for name in members):
                    raise BadZipFile("expected FITS-only cutout ZIP")
                result["archive_members"] = members
                result["archive_uncompressed_bytes"] = sum(item.file_size for item in archive.infolist())
            RAW_FILE.write_bytes(body)
            result["result"] = "saved_outside_git"
        except BadZipFile as exc:
            result["result"] = "not_a_fits_cutout_zip"
            result["format_error"] = str(exc)[:200]
    else:
        result["result"] = "request_failed"
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True, indent=2))
    return 0 if result.get("result") == "saved_outside_git" else 1


if __name__ == "__main__":
    raise SystemExit(main())
