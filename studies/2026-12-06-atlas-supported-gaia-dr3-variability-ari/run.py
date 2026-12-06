from __future__ import annotations

import csv
import hashlib
import io
import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


ENDPOINT = "https://gaia.ari.uni-heidelberg.de/tap/sync"
SOURCE_IDS = [
    "4408556953212027520",
    "4408609661049194368",
    "4408522284236062592",
    "4409349323138564352",
    "4281707018268524928",
    "2828937044813337216",
]
MAX_BYTES = 1024 * 1024
TIMEOUT_SECONDS = 45
QUERY = (
    "SELECT source_id, phot_variable_flag FROM gaiadr3.gaia_source WHERE source_id IN ("
    + ",".join(SOURCE_IDS)
    + ")"
)


def main() -> None:
    started = datetime.now(timezone.utc).isoformat()
    body = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": QUERY}
    ).encode("ascii")
    metadata: dict[str, object] = {
        "endpoint": ENDPOINT,
        "requested_at_utc": started,
        "query_sha256": hashlib.sha256(QUERY.encode("ascii")).hexdigest(),
        "source_ids": SOURCE_IDS,
        "timeout_seconds": TIMEOUT_SECONDS,
        "max_response_bytes": MAX_BYTES,
        "http_status": None,
        "response_bytes": 0,
        "response_sha256": None,
        "response_limit_exceeded": False,
        "error_class": None,
        "csv_parse_ok": False,
        "complete_under_preregistered_rule": False,
        "rows": [],
        "retry_count": 0,
    }
    request = urllib.request.Request(
        ENDPOINT,
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded", "User-Agent": "ultrastronomy/1"},
    )
    response = b""
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as result:
            metadata["http_status"] = result.status
            response = result.read(MAX_BYTES + 1)
    except urllib.error.HTTPError as error:
        metadata["http_status"] = error.code
        response = error.read(MAX_BYTES + 1)
    except Exception as error:  # record only the exception type, never its text/body
        metadata["error_class"] = type(error).__name__

    metadata["response_limit_exceeded"] = len(response) > MAX_BYTES
    if len(response) > MAX_BYTES:
        response = response[:MAX_BYTES]
    metadata["response_bytes"] = len(response)
    metadata["response_sha256"] = hashlib.sha256(response).hexdigest() if response else None

    if metadata["http_status"] == 200 and response and not metadata["response_limit_exceeded"]:
        try:
            rows = list(csv.DictReader(io.StringIO(response.decode("utf-8-sig"))))
            expected_fields = {"source_id", "phot_variable_flag"}
            headers = set(rows[0].keys()) if rows else set()
            if not headers:
                decoded = response.decode("utf-8-sig")
                headers = set(next(csv.reader(io.StringIO(decoded)), []))
            metadata["csv_parse_ok"] = expected_fields.issubset(headers)
            normalized = [
                {"source_id": row.get("source_id", "").strip(),
                 "phot_variable_flag": row.get("phot_variable_flag", "").strip()}
                for row in rows
            ]
            counts = {source_id: 0 for source_id in SOURCE_IDS}
            for row in normalized:
                if row["source_id"] in counts:
                    counts[row["source_id"]] += 1
            complete = (
                metadata["csv_parse_ok"] is True
                and len(normalized) == len(SOURCE_IDS)
                and set(row["source_id"] for row in normalized) == set(SOURCE_IDS)
                and all(counts[source_id] == 1 for source_id in SOURCE_IDS)
            )
            metadata["complete_under_preregistered_rule"] = complete
            if complete:
                metadata["rows"] = normalized
        except (UnicodeDecodeError, csv.Error):
            metadata["csv_parse_ok"] = False

    out = Path(__file__).parent / "evidence" / "ari-gaia-crosscheck.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: metadata[key] for key in (
        "http_status", "response_bytes", "response_sha256", "error_class",
        "csv_parse_ok", "complete_under_preregistered_rule", "retry_count",
    )}, indent=2))


if __name__ == "__main__":
    main()
