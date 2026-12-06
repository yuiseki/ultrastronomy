#!/usr/bin/env python3
"""Run the single planned Gaia DR3 variability-flag cross-check."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ENDPOINT = "https://gea.esac.esa.int/tap-server/tap/sync"
SOURCE_IDS = [
    "4408556953212027520",
    "4408609661049194368",
    "4408522284236062592",
    "4409349323138564352",
    "4281707018268524928",
    "2828937044813337216",
]
QUERY = (
    "SELECT source_id, phot_variable_flag FROM gaiadr3.gaia_source "
    "WHERE source_id IN (" + ",".join(SOURCE_IDS) + ")"
)
TIMEOUT_SECONDS = 45
LIMIT_BYTES = 1024 * 1024
OUT = Path(__file__).parent / "evidence" / "gaia-crosscheck.json"


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"Refusing to repeat the one-shot Gaia query: {OUT}")
    params = urllib.parse.urlencode({
        "REQUEST": "doQuery",
        "LANG": "ADQL",
        "FORMAT": "csv",
        "QUERY": QUERY,
    }).encode("ascii")
    record: dict[str, object] = {
        "requested_at_utc": datetime.now(timezone.utc).isoformat(),
        "endpoint": ENDPOINT,
        "source_ids": SOURCE_IDS,
        "query_sha256": hashlib.sha256(QUERY.encode("ascii")).hexdigest(),
        "timeout_seconds": TIMEOUT_SECONDS,
        "max_response_bytes": LIMIT_BYTES,
        "retry_count": 0,
    }
    started = time.monotonic()
    body = b""
    status: int | None = None
    error_class: str | None = None
    try:
        req = urllib.request.Request(
            ENDPOINT,
            data=params,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": "ultrastronomy-research/1.0",
            },
        )
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as response:
            status = response.status
            body = response.read(LIMIT_BYTES + 1)
    except urllib.error.HTTPError as exc:
        status = exc.code
        body = exc.read(LIMIT_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        error_class = type(exc).__name__

    too_large = len(body) > LIMIT_BYTES
    rows: list[dict[str, str]] = []
    parse_ok = False
    if body and not too_large:
        try:
            reader = csv.DictReader(io.StringIO(body.decode("utf-8-sig")))
            if reader.fieldnames and {"source_id", "phot_variable_flag"}.issubset(reader.fieldnames):
                for row in reader:
                    rows.append({
                        "source_id": row["source_id"].strip(),
                        "phot_variable_flag": row["phot_variable_flag"].strip(),
                    })
                parse_ok = True
        except (UnicodeDecodeError, csv.Error, TypeError):
            pass

    returned_ids = [row["source_id"] for row in rows]
    allowed_flags = {"VARIABLE", "NOT_AVAILABLE"}
    complete = (
        status == 200 and not error_class and not too_large and parse_ok
        and len(rows) == len(SOURCE_IDS)
        and set(returned_ids) == set(SOURCE_IDS)
        and len(set(returned_ids)) == len(SOURCE_IDS)
        and all(row["phot_variable_flag"] in allowed_flags for row in rows)
    )
    record.update({
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "http_status": status,
        "response_bytes": len(body),
        "response_sha256": hashlib.sha256(body).hexdigest() if body else None,
        "response_limit_exceeded": too_large,
        "csv_parse_ok": parse_ok,
        "rows": sorted(rows, key=lambda row: row["source_id"]),
        "complete_under_preregistered_rule": complete,
        "error_class": error_class,
    })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: record[key] for key in (
        "http_status", "response_bytes", "response_sha256", "csv_parse_ok",
        "rows", "complete_under_preregistered_rule", "error_class",
    )}, indent=2, sort_keys=True))
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
