#!/usr/bin/env python3
"""Probe IDIA VizieR response viability; does not assess candidate novelty."""
from __future__ import annotations
import hashlib, json, os, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidence" / "probe.json"
CACHE = Path.home() / ".cache/ultrastronomy/vizier-idia-p071-probe"
BASE = "https://vizier.idia.ac.za/viz-bin/votable?"
TARGET = [("-c", "71.434761 +44.1631851"), ("-c.rs", "5"), ("-c.eq", "J2000")]
CASES = {
    "cone_outmax1_r_only": TARGET + [("-out.max", "1"), ("-out", "_r"), ("-out.add", "_r")],
    "metadata_all_unlimited": [("-meta", "all"), ("-meta.max", "unlimited")] + TARGET,
}

def probe(name: str, params: list[tuple[str, str]]) -> dict:
    url = BASE + urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
    req = urllib.request.Request(url, headers={"User-Agent": "ultrastronomy-idia-probe/1.0", "Accept": "application/x-votable+xml"})
    record = {"url": url, "checked_at": datetime.now(timezone.utc).isoformat(), "http_status": None}
    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            body = response.read()
            record["http_status"] = response.status
        record["bytes"] = len(body)
        record["sha256"] = hashlib.sha256(body).hexdigest()
        CACHE.mkdir(parents=True, exist_ok=True)
        raw = CACHE / f"{record['sha256']}.vot"
        raw.write_bytes(body)
        record["raw_cache_id"] = raw.name
        record["closed_votable"] = body.rstrip().endswith(b"</VOTABLE>")
        root = ET.fromstring(body)
        record["xml_parses"] = True
        record["root_tag"] = root.tag.rsplit("}", 1)[-1]
        record["query_status"] = [{"value": e.get("value"), "text": (e.text or "").strip()[:200]} for e in root.iter() if e.tag.rsplit("}", 1)[-1] == "INFO" and e.get("name") == "QUERY_STATUS"]
        record["n_resources"] = sum(e.tag.rsplit("}", 1)[-1] == "RESOURCE" for e in root.iter())
        record["n_tables"] = sum(e.tag.rsplit("}", 1)[-1] == "TABLE" for e in root.iter())
        record["n_rows"] = sum(e.tag.rsplit("}", 1)[-1] == "TR" for e in root.iter())
        record["overflow_or_error"] = any((x.get("value") or "").upper() in {"ERROR", "OVERFLOW"} for x in root.iter() if x.tag.rsplit("}", 1)[-1] == "INFO" and x.get("name") == "QUERY_STATUS")
    except Exception as exc:
        record["error"] = f"{type(exc).__name__}: {exc}"
    return record

def main() -> None:
    results = {"plan": "studies/2026-12-04-vizier-idia-p071-probe/plan.md", "mirror": "vizier.idia.ac.za", "queries": {}}
    for name, params in CASES.items():
        print(f"starting {name}", flush=True)
        results["queries"][name] = probe(name, params)
        print(json.dumps({"case": name, **results["queries"][name]}, ensure_ascii=False), flush=True)
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        time.sleep(1)

if __name__ == "__main__":
    main()
