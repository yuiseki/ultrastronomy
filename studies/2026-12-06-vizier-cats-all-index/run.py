#!/usr/bin/env python3
"""Single bounded request for the CDS static cats.all index; retain aggregates only."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


URL = "https://cdsarc.cds.unistra.fr/ftp/cats/cats.all"
OUT = Path(__file__).parent / "evidence" / "index-attempt.json"
MAX_BYTES = 16 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"Refusing to repeat one-shot catalogue-index request: {OUT}")
    result: dict[str, object] = {
        "endpoint": URL,
        "requested_at_utc": datetime.now(timezone.utc).isoformat(),
        "timeout_seconds": 60,
        "max_response_bytes": MAX_BYTES,
        "retry_count": 0,
        "redirect_followup": False,
    }
    body = b""
    request = Request(URL, headers={"Accept": "text/plain, application/octet-stream"})
    opener = build_opener(NoRedirect)
    try:
        with opener.open(request, timeout=60) as response:
            result["http_status"] = response.status
            result["content_type"] = response.headers.get("Content-Type")
            body = response.read(MAX_BYTES + 1)
    except HTTPError as error:
        result["http_status"] = error.code
        result["content_type"] = error.headers.get("Content-Type")
        body = error.read(MAX_BYTES + 1)
    except (TimeoutError, URLError) as error:
        result["service_error"] = type(error).__name__
        result["error_detail"] = str(error)[:240]

    result["response_bytes"] = len(body)
    result["response_sha256"] = hashlib.sha256(body).hexdigest()
    if len(body) > MAX_BYTES:
        result["parse_status"] = "stopped_over_size_cap"
    elif result.get("http_status") == 200:
        try:
            text = body.decode("ascii")
            lines = text.splitlines()
            data_rows = [line for line in lines if line.strip() and not line.lstrip().startswith(("#", "!"))]
            result["parse_status"] = "ok"
            result["line_count"] = len(lines)
            result["nonempty_noncomment_line_count"] = len(data_rows)
            result["catalogue_identifier_format_line_count"] = sum(
                bool(re.match(r"^[IVX]+/[0-9]+(?:/|\s|$)", line.strip()))
                for line in data_rows
            )
        except UnicodeDecodeError:
            result["parse_status"] = "non_ascii_or_binary"
    else:
        result["parse_status"] = "not_attempted_non_200"

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result.get("http_status") == 200 and result.get("parse_status") == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
