#!/usr/bin/env python3
"""Retry the timed-out unrestricted VizieR 5-arcsecond checks from HATS p157."""
from __future__ import annotations

import hashlib
import http.client
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).parent / "evidence" / "vizier-recheck.json"
from ultrastronomy import data_paths
CHECKPOINT = data_paths.study_untracked_file(Path(__file__).parent / "evidence", "vizier-recheck-checkpoint.json")
TARGETS = [
    {"ztf_id": "ZTFDR-702214200021219", "gaia_dr3": "204601453027026944", "ra": 72.0820465, "dec": 43.6828423},
    {"ztf_id": "ZTFDR-702214200020124", "gaia_dr3": "204607397261868288", "ra": 72.1367874, "dec": 43.7117500},
    {"ztf_id": "ZTFDR-702214200045702", "gaia_dr3": "204604030007302784", "ra": 71.9790192, "dec": 43.6504211},
    {"ztf_id": "ZTFDR-702214200024944", "gaia_dr3": "204599773696610560", "ra": 72.0556564, "dec": 43.5829086},
    {"ztf_id": "ZTFDR-702214200019983", "gaia_dr3": "204604511043834368", "ra": 72.0890427, "dec": 43.7157822},
    {"ztf_id": "ZTFDR-702214200023186", "gaia_dr3": "204600357812133376", "ra": 72.1016846, "dec": 43.6295471},
]
HOSTS = ("vizier.cfa.harvard.edu", "vizier.u-strasbg.fr")
USER_AGENT = "ultrastronomy/novelty-recheck (public catalogue query)"


def inspect_votable(body: bytes) -> tuple[bool, list[dict[str, str]], str | None]:
    try:
        root = ET.fromstring(body)
    except ET.ParseError as exc:
        return False, [], f"invalid XML: {exc}"
    tag = root.tag.rsplit("}", 1)[-1]
    if tag != "VOTABLE":
        return False, [], f"root element is {tag}, not VOTABLE"
    statuses = [el.attrib.get("value", "").upper() for el in root.iter() if el.tag.rsplit("}", 1)[-1] == "INFO" and el.attrib.get("name") == "QUERY_STATUS"]
    if any(value in {"ERROR", "OVERFLOW"} for value in statuses):
        return False, [], f"QUERY_STATUS={','.join(statuses)}"
    tables: list[dict[str, str]] = []
    for resource in (el for el in root.iter() if el.tag.rsplit("}", 1)[-1] == "RESOURCE"):
        desc = next(((el.text or "").strip() for el in resource if el.tag.rsplit("}", 1)[-1] == "DESCRIPTION"), "")
        for table in (el for el in resource if el.tag.rsplit("}", 1)[-1] == "TABLE"):
            n_rows = sum(1 for el in table.iter() if el.tag.rsplit("}", 1)[-1] == "TR")
            tables.append({"table": table.attrib.get("name", ""), "description": desc, "n_rows": n_rows})
    return True, tables, None


def request(host: str, target: dict[str, object]) -> dict[str, object]:
    params = urllib.parse.urlencode({
        "-c": f"{target['ra']:.7f}{float(target['dec']):+.7f}",
        "-c.rs": "5.0", "-out.max": "3", "-out.add": "_r",
    })
    url = f"https://{host}/viz-bin/votable?{params}"
    result: dict[str, object] = {
        "host": host, "url": url,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
    }
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            body = response.read()
            result["http_status"] = response.status
        complete, tables, error = inspect_votable(body)
        result.update({
            "complete": complete, "tables": tables,
            "response_sha256": hashlib.sha256(body).hexdigest(),
            "response_bytes": len(body), "error": error,
        })
    except http.client.IncompleteRead as exc:
        partial = bytes(exc.partial)
        result.update({
            "complete": False, "tables": [],
            "response_sha256": hashlib.sha256(partial).hexdigest(),
            "response_bytes": len(partial),
            "error": f"IncompleteRead: response ended early ({len(partial)} partial bytes)",
        })
    except Exception as exc:
        result.update({"complete": False, "tables": [], "response_sha256": None, "response_bytes": 0, "error": f"{type(exc).__name__}: {exc}"})
    return result


def main() -> None:
    CHECKPOINT.parent.mkdir(parents=True, exist_ok=True)
    prior = json.loads(CHECKPOINT.read_text(encoding="utf-8")) if CHECKPOINT.exists() else {"results": []}
    results = list(prior.get("results", []))
    processed = {item["ztf_id"] for item in results}
    for target in TARGETS:
        if target["ztf_id"] in processed:
            continue
        attempts = []
        for host in HOSTS:
            result = request(host, target)
            attempts.append(result)
            if result["complete"]:
                break
            time.sleep(0.5)
        results.append({**target, "attempts": attempts, "complete": bool(attempts and attempts[-1]["complete"])})
        checkpoint = {
            "study": OUT.parent.parent.name,
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "results": results,
        }
        tmp = CHECKPOINT.with_suffix(".tmp")
        tmp.write_text(json.dumps(checkpoint, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.replace(tmp, CHECKPOINT)
        print(f"{target['ztf_id']}: complete={results[-1]['complete']} attempts={len(attempts)} tables={len(attempts[-1]['tables'])}", flush=True)
    OUT.write_text(json.dumps({"study": OUT.parent.parent.name, "retrieved_at": datetime.now(timezone.utc).isoformat(), "results": results}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}", flush=True)


if __name__ == "__main__":
    main()
