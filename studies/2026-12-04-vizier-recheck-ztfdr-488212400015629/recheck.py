#!/usr/bin/env python3
"""Run one bounded all-catalogue VizieR retry and preserve the response."""

import hashlib
import json
import subprocess
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "https://vizier.nao.ac.jp/viz-bin/votable"
PARAMS = urllib.parse.urlencode({
    "-c": "285.7524109+4.7695036",
    "-c.rs": "5.0",
    "-out.max": "3",
    "-out.add": "_r",
})


def main() -> int:
    evidence = HERE / "evidence"
    evidence.mkdir(exist_ok=True)
    body_path = evidence / "vizier-all-catalogues.vot"
    url = f"{BASE}?{PARAMS}"
    started = datetime.now(timezone.utc).isoformat()
    result = subprocess.run(
        ["curl", "--location", "--compressed", "--silent", "--show-error", "--fail",
         "--connect-timeout", "15", "--max-time", "60", "--user-agent",
         "ultrastronomy-research/1.0", "--output", str(body_path),
         "--write-out", "%{http_code}", url],
        check=False, capture_output=True, text=True, timeout=65,
    )
    body = body_path.read_bytes() if body_path.exists() else b""
    try:
        status = int(result.stdout.strip())
    except ValueError:
        status = None
    query_status = None
    tables = []
    error = result.stderr.strip() if result.returncode else None
    try:
        root = ET.fromstring(body)
        if root.tag.rsplit("}", 1)[-1] != "VOTABLE":
            error = "response root is not VOTABLE"
        for element in root.iter():
            name = element.tag.rsplit("}", 1)[-1]
            if name == "INFO" and element.attrib.get("name") == "QUERY_STATUS":
                query_status = element.attrib.get("value")
            if name == "RESOURCE":
                description = ""
                for child in element:
                    if child.tag.rsplit("}", 1)[-1] == "DESCRIPTION" and child.text:
                        description = child.text.strip()
                    if child.tag.rsplit("}", 1)[-1] == "TABLE":
                        rows = sum(1 for row in child.iter() if row.tag.rsplit("}", 1)[-1] == "TR")
                        if rows:
                            tables.append({"table": child.attrib.get("name", ""), "description": description})
    except ET.ParseError as exc:
        error = f"XML parse error: {exc}"
    complete = status == 200 and bool(body) and query_status == "OK" and not error
    report = {
        "target": "ZTFDR-488212400015629",
        "position_deg": {"ra": 285.7524109, "dec": 4.7695036},
        "radius_arcsec": 5.0,
        "query_url": url,
        "mirror": "NAOJ VizieR",
        "started_at": started,
        "completed_at": datetime.now(timezone.utc).isoformat(),
        "http_status": status,
        "curl_exit": result.returncode,
        "bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
        "query_status": query_status,
        "complete": complete,
        "n_tables_with_rows": len(tables),
        "tables": tables,
        "error": error,
    }
    (evidence / "vizier-recheck.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return 0 if complete else 2


if __name__ == "__main__":
    raise SystemExit(main())
