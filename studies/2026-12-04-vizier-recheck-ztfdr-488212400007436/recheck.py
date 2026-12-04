#!/usr/bin/env python3
"""Retry the planned unrestricted 5-arcsec VizieR inventory on official mirrors."""

from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from http.client import IncompleteRead
from pathlib import Path

HERE = Path(__file__).resolve().parent
RA, DEC = 286.0047607, 5.1626534
PARAMS = urllib.parse.urlencode({
    "-c": f"{RA:.7f}{DEC:+.7f}",
    "-c.rs": "5.0",
    "-out.max": "3",
    "-out.add": "_r",
})
MIRRORS = (
    "https://vizier.cds.unistra.fr/viz-bin/votable",
    "https://vizier.idia.ac.za/viz-bin/votable",
    "https://vizier.cfa.harvard.edu/viz-bin/votable",
)


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def main() -> int:
    evidence = HERE / "evidence"
    evidence.mkdir(exist_ok=True)
    attempts: list[dict[str, object]] = []
    final_complete = False
    for base in MIRRORS:
        url = f"{base}?{PARAMS}"
        started = datetime.now(timezone.utc).isoformat()
        body = b""
        status: int | None = None
        error: str | None = None
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ultrastronomy-research/1.0"})
            with urllib.request.urlopen(req, timeout=90) as response:
                status = response.status
                body = response.read()
        except IncompleteRead as exc:
            body = exc.partial or b""
            error = f"IncompleteRead: received {len(body)} bytes"
        except urllib.error.HTTPError as exc:
            status = exc.code
            error = f"HTTPError: {exc.code}"
            try:
                body = exc.read()
            except Exception:
                body = b""
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"

        host = urllib.parse.urlsplit(base).hostname or "mirror"
        result_path = evidence / f"vizier-inventory-{host}.vot"
        result_path.write_bytes(body)
        complete = False
        query_status: str | None = None
        tables: list[dict[str, str]] = []
        try:
            root = ET.fromstring(body)
            complete = local(root.tag) == "VOTABLE"
            for element in root.iter():
                if local(element.tag) == "INFO" and element.attrib.get("name") == "QUERY_STATUS":
                    query_status = element.attrib.get("value")
                    if query_status and query_status.upper() != "OK":
                        complete = False
                if local(element.tag) == "RESOURCE":
                    description = ""
                    for child in element:
                        if local(child.tag) == "DESCRIPTION" and child.text:
                            description = child.text.strip()
                        if local(child.tag) == "TABLE":
                            rows = sum(1 for x in child.iter() if local(x.tag) == "TR")
                            if rows:
                                tables.append({"table": child.attrib.get("name", ""),
                                               "description": description})
        except ET.ParseError as exc:
            error = error or f"XMLParseError: {exc}"

        entry = {
            "url": url,
            "started_at": started,
            "http_status": status,
            "bytes_received": len(body),
            "sha256": hashlib.sha256(body).hexdigest(),
            "response_file": str(result_path.relative_to(HERE)),
            "error": error,
            "complete_votable": complete,
            "query_status": query_status,
            "n_tables_with_rows": len(tables),
            "tables": tables,
        }
        attempts.append(entry)
        if complete:
            final_complete = True
            break
        time.sleep(1.0)

    report = {
        "target": "ZTFDR-488212400007436",
        "gaia_dr3_source_id": "4281506529206418944",
        "ra_deg": RA,
        "dec_deg": DEC,
        "radius_arcsec": 5.0,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "complete": final_complete,
        "attempts": attempts,
    }
    (evidence / "vizier-inventory-recheck.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if final_complete else 2


if __name__ == "__main__":
    raise SystemExit(main())
