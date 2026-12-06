#!/usr/bin/env python3
"""Execute the single frozen Sector 19 TESSCut request in plan.md."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile
from io import BytesIO
from ultrastronomy.data_paths import data_dir


URL = (
    "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
    "?ra=71.2705841&dec=43.6400909&y=11&x=11&units=px&sector=19"
)
DATA_DIR = (data_dir() / "tesscut")
RAW_FILE = DATA_DIR / "p490-sector0019-11px.zip"
MANIFEST = Path(__file__).parent / "evidence" / "retrieval.json"
MAX_BYTES = 128 * 1024 * 1024


def main() -> int:
    if RAW_FILE.exists() or MANIFEST.exists():
        raise SystemExit("Refusing to repeat the one-shot TESSCut request")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    result: dict[str, object] = {
        "target": "Gaia DR3 204779784365334528",
        "tic_id": 391490272,
        "endpoint": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut",
        "parameters": {
            "ra": "71.2705841",
            "dec": "43.6400909",
            "y": "11",
            "x": "11",
            "units": "px",
            "sector": "19",
        },
        "timeout_seconds": 120,
        "max_response_bytes": MAX_BYTES,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "retry_count": 0,
    }
    request = Request(URL, headers={"Accept": "application/zip, application/json"})
    response_bytes = b""
    try:
        with urlopen(request, timeout=120) as response:
            result["http_status"] = response.status
            response_bytes = response.read(MAX_BYTES + 1)
            result["content_type"] = response.headers.get("Content-Type")
    except HTTPError as error:
        result["http_status"] = error.code
        result["content_type"] = error.headers.get("Content-Type")
        response_bytes = error.read(MAX_BYTES + 1)
    except (TimeoutError, URLError) as error:
        result["service_error"] = type(error).__name__
        result["error_detail"] = str(error)[:240]

    result["response_bytes"] = len(response_bytes)
    result["response_sha256"] = hashlib.sha256(response_bytes).hexdigest()
    if len(response_bytes) > MAX_BYTES:
        result["result"] = "aborted_response_over_128_MiB"
    elif result.get("http_status") == 200:
        try:
            with ZipFile(BytesIO(response_bytes)) as archive:
                members = archive.namelist()
                if not members or any(not name.lower().endswith(".fits") for name in members):
                    raise BadZipFile("expected FITS-only cutout ZIP")
                result["archive_members"] = members
                result["archive_uncompressed_bytes"] = sum(
                    info.file_size for info in archive.infolist()
                )
            RAW_FILE.write_bytes(response_bytes)
            result["result"] = "saved_outside_git"
            result["raw_file_location"] = str(RAW_FILE)
        except BadZipFile as error:
            result["result"] = "not_a_fits_cutout_zip"
            result["format_error"] = str(error)[:200]
    else:
        result["result"] = "request_failed"

    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result.get("result") == "saved_outside_git" else 1


if __name__ == "__main__":
    raise SystemExit(main())
