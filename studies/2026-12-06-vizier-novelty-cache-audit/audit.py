"""Summarize completion metadata for fixed, already-cached VizieR inventory responses."""
from __future__ import annotations

import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from ultrastronomy import data_paths

ROOT = Path(__file__).resolve().parents[2]
STUDIES = (
    "2026-12-01-hats-n5-7831-p004",
    "2026-12-01-hats-n5-7831-p006",
    "2026-12-01-hats-n5-7831-p007",
    "2026-12-01-hats-n5-7832-p010",
    "2026-12-01-hats-n5-7832-p011",
    "2026-12-01-hats-n5-7832-p013",
    "2026-12-04-hats-n5-7605-p135",
    "2026-12-04-hats-n5-7605-p146",
    "2026-12-05-hats-n5-5025-p238",
    "2026-12-05-hats-n5-5025-p251",
)


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def audit_one(study: str) -> dict:
    path = data_paths.study_untracked_file(ROOT / "studies" / study / "evidence", "external-cache.json")
    result = {"study": study, "cache_present": path.is_file(), "responses": []}
    if not path.is_file():
        return result
    cache = json.loads(path.read_text(encoding="utf-8"))
    entries = [(k, v) for k, v in cache.items() if k.startswith("vizinv5:")]
    for ordinal, (_key, value) in enumerate(entries, start=1):
        body = value.get("body") or ""
        encoded = body.encode("utf-8")
        item = {
            "ordinal": ordinal,
            "http_status": value.get("status"),
            "body_bytes": len(encoded),
            "body_sha256": hashlib.sha256(encoded).hexdigest(),
            "xml_parsed": False,
            "query_statuses": [],
            "error_info_present": False,
            "truncation_marker_present": bool(re.search(r"truncated result|maxtup", body, re.I)),
            "complete": False,
        }
        if body:
            try:
                root = ET.fromstring(body)
                item["xml_parsed"] = True
                for node in root.iter():
                    if local_name(node.tag).upper() == "INFO":
                        name = node.attrib.get("name", "")
                        value_text = node.attrib.get("value", "")
                        if name.upper() == "QUERY_STATUS":
                            item["query_statuses"].append(value_text.upper())
                        if name.upper() == "ERROR":
                            item["error_info_present"] = True
            except ET.ParseError:
                pass
        statuses = item["query_statuses"]
        item["complete"] = (
            item["http_status"] == 200
            and item["xml_parsed"]
            and bool(statuses)
            and all(status == "OK" for status in statuses)
            and not item["error_info_present"]
            and not item["truncation_marker_present"]
        )
        result["responses"].append(item)
    result["complete"] = bool(result["responses"]) and all(x["complete"] for x in result["responses"])
    return result


def main() -> None:
    results = [audit_one(study) for study in STUDIES]
    out = ROOT / "studies/2026-12-06-vizier-novelty-cache-audit/evidence"
    out.mkdir(parents=True, exist_ok=True)
    payload = {
        "mode": "post-hoc local cache audit",
        "study_count": len(results),
        "cache_present_count": sum(x["cache_present"] for x in results),
        "studies_with_inventory_response": sum(bool(x["responses"]) for x in results),
        "responses": sum(len(x["responses"]) for x in results),
        "complete_responses": sum(sum(y["complete"] for y in x["responses"]) for x in results),
        "complete_studies": sum(x.get("complete", False) for x in results),
        "studies": results,
    }
    (out / "completion-audit.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in payload.items() if k != "studies"}, indent=2))


if __name__ == "__main__":
    main()
