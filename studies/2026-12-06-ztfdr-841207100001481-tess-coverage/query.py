#!/usr/bin/env python3
"""Fetch the single frozen TESSCut sector-metadata response for this candidate."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen


RA = 144.2073364
DEC = 69.1180801
URL = f"https://mast.stsci.edu/tesscut/api/v0.1/sector?ra={RA}&dec={DEC}"
OUTPUT = Path(__file__).parent / "evidence" / "sector-response.json"


def main() -> None:
    with urlopen(URL, timeout=60) as response:
        body = response.read(1_000_001)
        if len(body) > 1_000_000:
            raise RuntimeError("sector metadata exceeded the 1 MB response limit")
        status = response.status
    parsed = json.loads(body)
    result = {
        "query_utc": datetime.now(timezone.utc).isoformat(),
        "url": URL,
        "http_status": status,
        "response_bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
        "results": parsed.get("results", []),
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "url"}, indent=2))


if __name__ == "__main__":
    main()
