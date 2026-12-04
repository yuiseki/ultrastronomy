#!/usr/bin/env python3
"""Recheck unrestricted 5-arcsec VizieR catalogue inventories for three candidates."""
from __future__ import annotations
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent / "evidence"
OUT.mkdir(parents=True, exist_ok=True)
OBJECTS = [
    {"gaia_dr3": "4409202744493607168", "ztf_id": "ZTFDR-430211200007048", "ra": 240.25375483, "dec": -1.36211883},
    {"gaia_dr3": "4409339564973024000", "ztf_id": "ZTFDR-430212200004571", "ra": 238.40140650, "dec": -1.24458460},
    {"gaia_dr3": "4408522284236062592", "ztf_id": "ZTFDR-430213100004619", "ra": 244.89825842, "dec": 0.71305731},
]
HOSTS = ["vizier.cfa.harvard.edu", "vizier.cds.unistra.fr"]
UA = "ultrastronomy-novelty-recheck/1.0 (https://github.com/yuiseki/ultrastronomy)"

def parse(body: bytes) -> tuple[bool, list[dict[str, str]], str | None]:
    try:
        root = ET.fromstring(body)
    except ET.ParseError as e:
        return False, [], f"invalid XML: {e}"
    for el in root.iter():
        if "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    if root.tag != "VOTABLE":
        return False, [], f"root element is {root.tag}, not VOTABLE"
    status = root.find(".//INFO[@name='QUERY_STATUS']")
    if status is not None and status.attrib.get("value", "").upper() == "ERROR":
        return False, [], (status.text or "VizieR QUERY_STATUS=ERROR").strip()
    tables = []
    for resource in root.findall(".//RESOURCE"):
        description = (resource.findtext("DESCRIPTION") or "").strip()
        for table in resource.findall("TABLE"):
            rows = table.findall(".//TR")
            if rows:
                tables.append({"table": table.attrib.get("name", ""), "description": description, "rows": str(len(rows))})
    return True, tables, None

def main() -> None:
    results = []
    for obj in OBJECTS:
        params = urllib.parse.urlencode({"-c": f"{obj['ra']:.8f}{obj['dec']:+.8f}", "-c.rs": "5.0", "-out.max": "3", "-out.add": "_r"})
        item = {**obj, "checked_at": datetime.now(timezone.utc).isoformat(), "attempts": []}
        for host in HOSTS:
            url = f"https://{host}/viz-bin/votable?{params}"
            request = urllib.request.Request(url, headers={"User-Agent": UA})
            attempt = {"url": url}
            try:
                with urllib.request.urlopen(request, timeout=75) as response:
                    body = response.read()
                    attempt["http_status"] = response.status
                complete, tables, error = parse(body)
                attempt.update({"complete": complete, "bytes": len(body), "n_tables": len(tables), "tables": tables, "error": error})
                if complete:
                    raw = OUT / f"vizier-{obj['gaia_dr3']}.xml"
                    raw.write_bytes(body)
                    attempt["saved_response"] = raw.name
                    item["attempts"].append(attempt)
                    item["complete"] = True
                    break
            except Exception as exc:
                attempt.update({"complete": False, "error": f"{type(exc).__name__}: {exc}"})
            item["attempts"].append(attempt)
            time.sleep(1)
        else:
            item["complete"] = False
        results.append(item)
        print(f"{obj['gaia_dr3']}: complete={item['complete']} attempts={len(item['attempts'])}", flush=True)
    out = {"study": "2026-12-04-novelty-vizier-recheck", "completed_at": datetime.now(timezone.utc).isoformat(), "results": results}
    (OUT / "inventory-results.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
