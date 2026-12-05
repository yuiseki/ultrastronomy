#!/usr/bin/env python3
"""One-shot bounded VizieR ALLSTANDARD metadata feasibility check."""
from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

URL = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/tables/ALLSTANDARD"
MAX_BYTES = 5 * 1024 * 1024
TIMEOUT_SECONDS = 60
OUT = Path(__file__).with_name("evidence") / "attempt.json"


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def aggregate(body: bytes) -> tuple[int, int]:
    root = ET.fromstring(body)
    table_count = 0
    coordinate_table_count = 0
    for table in root.iter():
        if local(table.tag) != "table":
            continue
        table_count += 1
        ra = dec = False
        for item in table.iter():
            attrs = {k.lower(): str(v).lower() for k, v in item.attrib.items()}
            name = attrs.get("name", "")
            ucd = attrs.get("ucd", "")
            role = attrs.get("role", "")
            ra |= name in {"ra", "raj2000", "ra_icrs", "_raj2000"} or "pos.eq.ra" in ucd or role in {"ra", "raj2000"}
            dec |= name in {"de", "dec", "dej2000", "dec_icrs", "_dej2000"} or "pos.eq.dec" in ucd or role in {"dec", "dej2000"}
        if ra and dec:
            coordinate_table_count += 1
    return table_count, coordinate_table_count


def main() -> None:
    started_at = datetime.now(timezone.utc).isoformat()
    start = time.monotonic()
    record: dict[str, object] = {
        "url": URL, "requested_at": started_at, "timeout_seconds": TIMEOUT_SECONDS,
        "max_bytes": MAX_BYTES, "request_count": 1,
    }
    try:
        req = urllib.request.Request(URL, headers={"User-Agent": "ultrastronomy-research/1.0"})
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as response:
            record["http_status"] = response.status
            record["content_type"] = response.headers.get("Content-Type")
            data = bytearray()
            while len(data) <= MAX_BYTES:
                chunk = response.read(min(65536, MAX_BYTES + 1 - len(data)))
                if not chunk:
                    break
                data.extend(chunk)
            record["response_bytes"] = len(data)
            record["response_sha256"] = hashlib.sha256(data).hexdigest()
            record["complete_under_limit"] = len(data) <= MAX_BYTES
            if len(data) > MAX_BYTES:
                record["error"] = "response_exceeded_5_MiB_cap"
            else:
                tables, coord_tables = aggregate(bytes(data))
                record["xml_parsed"] = True
                record["table_element_count"] = tables
                record["tables_with_coordinate_like_ra_dec"] = coord_tables
    except urllib.error.HTTPError as exc:
        record.update(http_status=exc.code, error=f"HTTPError: {exc.code}")
    except (urllib.error.URLError, TimeoutError) as exc:
        record["error"] = f"{type(exc).__name__}: {exc}"
    except ET.ParseError as exc:
        record["xml_parsed"] = False
        record["error"] = f"ParseError: {exc}"
    except Exception as exc:
        record["error"] = f"{type(exc).__name__}: {exc}"
    record["completed_at"] = datetime.now(timezone.utc).isoformat()
    record["elapsed_seconds"] = round(time.monotonic() - start, 3)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
