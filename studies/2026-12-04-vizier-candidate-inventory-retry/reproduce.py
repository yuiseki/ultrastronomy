#!/usr/bin/env python3
"""Complete per-object VizieR inventories using metadata then named-table queries.

The service responses are retained outside the repository. The committed evidence is a
compact catalogue index, response hashes, schemas, and rows requiring scientific review.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

STUDY = Path(__file__).resolve().parent
EVIDENCE = STUDY / "evidence" / "vizier-inventory.json"
CACHE = Path(os.environ.get(
    "ULTRA_VIZIER_CACHE_DIR",
    str(Path.home() / ".cache/ultrastronomy/vizier-candidate-inventory-retry-2026-12-04"),
))
RAW = CACHE / "raw"
STATE = CACHE / "progress.json"
MIRROR = "vizier.cfa.harvard.edu"
BASE = f"https://{MIRROR}/viz-bin/votable?"
USER_AGENT = "ultrastronomy-vizier-candidate-inventory-retry/1.0 (https://github.com/yuiseki/ultrastronomy)"
ATTEMPTS = 3
TIMEOUT_S = 60
PAUSE_S = 1
RETRY_PAUSE_S = 10

# Gaia DR3 epoch-2016 coordinates and proper motions, copied from the completed local
# I/355/gaiadr3 matches in the source patch summaries and propagated to epoch 2000.0.
OBJECTS: list[dict[str, Any]] = [
    {"ztf_id": "ZTFDR-702214200019481", "gaia_id": "204616262074387840", "ra": 71.81675619, "dec": 43.72944265,
     "period_days": 11.194365, "source": "studies/2026-12-03-hats-n5-363-p052/evidence/discovery-summary.json"},
    {"ztf_id": "ZTFDR-702214200014820", "gaia_id": "204621111089336704", "ra": 71.78515928, "dec": 43.85428498,
     "period_days": 0.773554, "source": "studies/2026-12-03-hats-n5-363-p052/evidence/discovery-summary.json"},
    {"ztf_id": "ZTFDR-702215100020399", "gaia_id": "204697213614757376", "ra": 70.90312531, "dec": 43.58093664,
     "period_days": 0.132115, "source": "studies/2026-12-03-hats-n5-363-p053/evidence/discovery-summary.json"},
    {"ztf_id": "ZTFDR-702215100019016", "gaia_id": "204697080473927168", "ra": 71.03229710, "dec": 43.62390124,
     "period_days": 0.475300, "source": "studies/2026-12-03-hats-n5-363-p053/evidence/discovery-summary.json"},
    {"ztf_id": "ZTFDR-702215100032110", "gaia_id": "204790912623927296", "ra": 71.04854426, "dec": 43.64537486,
     "period_days": 3.188404, "source": "studies/2026-12-03-hats-n5-363-p053/evidence/discovery-summary.json"},
    {"ztf_id": "ZTFDR-702215100018803", "gaia_id": "204744526976104192", "ra": 70.49937665, "dec": 43.62502286,
     "period_days": 0.909559, "source": "studies/2026-12-03-hats-n5-363-p054/evidence/discovery-summary.json"},
]

CATALOG_ID = re.compile(r"^[A-Z][A-Z0-9]*/(?:[^/\s]+/)*[^/\s]+$")
VAR_PATTERN = re.compile(
    r"variab|variable|period|light ?curve|amplitude|flare|rotation|eclips|rr ?lyr|"
    r"cepheid|\bmira\b|pulsat|var_flg|varflag|src\.var|time\.period", re.I,
)
VAR_CATALOG = re.compile(r"^(?:I/358/|B/vsx/|B/gcvs/)", re.I)
FAIL_INFO = re.compile(r"timeout|time limit|truncat|overflow|too many|incomplete|error|aborted", re.I)


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def strip_ns(root: ET.Element) -> None:
    for el in root.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]


def parse_votable(body: bytes) -> dict[str, Any]:
    if not body.rstrip().endswith(b"</VOTABLE>"):
        raise ValueError("response does not end with </VOTABLE>")
    root = ET.fromstring(body)
    strip_ns(root)
    infos = [{"name": el.get("name"), "value": el.get("value"), "text": (el.text or "").strip()}
             for el in root.iter("INFO")]
    tables = []
    catalog_ids: set[str] = set()
    for el in root.iter():
        for attr in ("name", "ID", "value"):
            value = el.get(attr)
            if value and CATALOG_ID.match(value.strip()):
                catalog_ids.add(value.strip())
    for res in root.iter("RESOURCE"):
        rname = res.get("name") or ""
        rdesc_el = res.find("DESCRIPTION")
        rdesc = (rdesc_el.text or "").strip() if rdesc_el is not None else ""
        if CATALOG_ID.match(rname):
            catalog_ids.add(rname)
        for table in res.findall("TABLE"):
            tname = table.get("name") or ""
            if CATALOG_ID.match(tname):
                catalog_ids.add(tname)
            tdesc_el = table.find("DESCRIPTION")
            fields = []
            for f in table.findall("FIELD"):
                d = f.find("DESCRIPTION")
                fields.append({"name": f.get("name"), "ucd": f.get("ucd"),
                               "description": (d.text or "").strip() if d is not None else ""})
            rows = []
            td = table.find("DATA/TABLEDATA")
            if td is not None:
                for tr in td.findall("TR"):
                    rows.append([(c.text or "").strip() for c in tr.findall("TD")])
            tables.append({"name": tname, "resource": rname, "resource_description": rdesc,
                           "description": (tdesc_el.text or "").strip() if tdesc_el is not None else "",
                           "fields": fields, "rows": rows})
    return {"infos": infos, "tables": tables, "catalog_ids": sorted(catalog_ids)}


def failures(vt: dict[str, Any]) -> list[str]:
    out = []
    for info in vt["infos"]:
        name, value = (info.get("name") or "").upper(), (info.get("value") or "").upper()
        text = info.get("text") or ""
        if name == "QUERY_STATUS" and value in {"ERROR", "OVERFLOW"}:
            out.append(f"QUERY_STATUS={value}: {text[:240]}")
        blob = " ".join([value, text])
        if FAIL_INFO.search(blob):
            out.append(f"failure INFO {name}: {text[:240]}")
    return out


def params_for(obj: dict[str, Any], *, meta: bool = False, table: str | None = None) -> list[tuple[str, str]]:
    params: list[tuple[str, str]] = []
    if meta:
        params.extend([("-meta", ""), ("-meta.max", "unlimited")])
    if table:
        params.append(("-source", table))
    params.extend([
        ("-c", f"{obj['ra']:.8f} {obj['dec']:+.8f}"), ("-c.eq", "J2000"),
        ("-c.r", "5"), ("-c.u", "arcsec"), ("-out.add", "_r"),
        ("-out.max", "unlimited"),
    ])
    if table:
        params.append(("-out.all", ""))
    return params


def url(params: list[tuple[str, str]]) -> str:
    # VizieR treats -meta as a flag; keep it bare instead of emitting -meta=.
    parts = [urllib.parse.quote(k) if v == "" else
             f"{urllib.parse.quote(k)}={urllib.parse.quote(v)}" for k, v in params]
    return BASE + "&".join(parts)


def get_votable(request_url: str) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    last: dict[str, Any] = {}
    attempt_records: list[dict[str, Any]] = []
    for attempt in range(1, ATTEMPTS + 1):
        started = now()
        try:
            req = urllib.request.Request(request_url, headers={"User-Agent": USER_AGENT, "Accept": "application/x-votable+xml"})
            with urllib.request.urlopen(req, timeout=TIMEOUT_S) as response:
                body = response.read()
                status = response.status
            digest = hashlib.sha256(body).hexdigest()
            raw_path = RAW / f"{digest}.vot"
            if not raw_path.exists():
                raw_path.write_bytes(body)
            vt = parse_votable(body)
            errs = failures(vt)
            detail = {"attempt": attempt, "requested_at": started, "http_status": status,
                      "bytes": len(body), "sha256": digest, "raw_cache": str(raw_path),
                      "infos": vt["infos"], "failure_reasons": errs}
            last = detail
            if status == 200 and not errs:
                detail["attempt_history"] = attempt_records + [detail.copy()]
                return vt, detail
        except urllib.error.HTTPError as e:
            last = {"attempt": attempt, "requested_at": started, "http_status": e.code,
                    "error": f"HTTPError {e.code} {e.reason}"}
        except Exception as e:  # recorded for reproducibility; retry is bounded
            last = {"attempt": attempt, "requested_at": started, "http_status": None,
                    "error": f"{type(e).__name__}: {e}"}
        attempt_records.append(last.copy())
        if attempt < ATTEMPTS:
            time.sleep(RETRY_PAUSE_S)
    last["attempt_history"] = attempt_records
    return None, last


def needs_variability_review(table: dict[str, Any], catalog: str) -> bool:
    if VAR_CATALOG.search(catalog) or catalog.startswith("J/"):
        return True
    text = " ".join([table.get("resource_description", ""), table.get("description", "")])
    for f in table["fields"]:
        text += " " + " ".join(str(f.get(k) or "") for k in ("name", "ucd", "description"))
    return bool(VAR_PATTERN.search(text))


def table_record(vt: dict[str, Any], catalog: str, digest: str) -> dict[str, Any]:
    selected = [t for t in vt["tables"] if catalog in {t.get("name"), t.get("resource")}]
    if not selected:
        # Some VizieR responses omit the catalogue id on TABLE but preserve it on RESOURCE.
        selected = vt["tables"]
    review = needs_variability_review(
        {"resource_description": " ".join(t.get("resource_description", "") for t in selected),
         "description": " ".join(t.get("description", "") for t in selected),
         "fields": [f for t in selected for f in t["fields"]]}, catalog,
    )
    fields = [f for t in selected for f in t["fields"]]
    row_count = sum(len(t["rows"]) for t in selected)
    out: dict[str, Any] = {
        "catalogue": catalog, "response_sha256": digest, "n_tables": len(selected), "n_rows": row_count,
        "table_names": [t.get("name") for t in selected],
        "descriptions": [{"resource": t.get("resource"), "resource_description": t.get("resource_description"),
                          "table": t.get("name"), "description": t.get("description")} for t in selected],
        "fields": fields, "needs_variability_review": review,
    }
    if review:
        out["rows"] = [{"table": t.get("name"), "resource": t.get("resource"),
                        "values": [dict(zip([f.get("name") for f in t["fields"]], row)) for row in t["rows"]]}
                       for t in selected]
    return out


def save(state: dict[str, Any]) -> None:
    state["updated_at"] = now()
    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    if STATE.exists():
        state = json.loads(STATE.read_text(encoding="utf-8"))
    elif EVIDENCE.exists():
        state = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    else:
        state = {"plan": "studies/2026-12-04-vizier-candidate-inventory-retry/plan.md",
                 "mirror": MIRROR, "started_at": now(), "objects": []}
    done = {o["object"]["ztf_id"]: o for o in state.get("objects", [])}
    for obj in OBJECTS:
        oid = obj["ztf_id"]
        rec = done.get(oid)
        if rec is None:
            rec = {"object": obj.copy(), "position_note": "Gaia DR3 epoch-2016 position propagated to epoch 2000.0; J2000 equinox, 5 arcsec cone",
                   "metadata": {"completed": False, "attempts": []}, "catalogues": [], "completed": False}
            state.setdefault("objects", []).append(rec)
            done[oid] = rec
        if not rec["metadata"].get("completed"):
            request_url = url(params_for(obj, meta=True))
            print(f"[{oid}] compact catalogue metadata inventory", flush=True)
            vt, detail = get_votable(request_url)
            rec["metadata"]["attempts"].append({"url": request_url, **detail})
            if vt is None:
                rec["metadata"]["failure"] = detail
                rec["completed"] = False
                save(state)
                continue
            names = sorted(set(vt["catalog_ids"]))
            rec["metadata"].update(completed=True, catalogues=names, response_sha256=detail["sha256"],
                                    infos=vt["infos"], n_catalogues=len(names))
            if "I/355/gaiadr3" not in names:
                rec["metadata"]["failure"] = "I/355/gaiadr3 absent from metadata inventory"
                rec["metadata"]["completed"] = False
            save(state)
        if not rec["metadata"].get("completed"):
            continue
        recorded = {c["catalogue"]: c for c in rec["catalogues"]}
        for catalog in rec["metadata"]["catalogues"]:
            if catalog in recorded and recorded[catalog].get("completed"):
                continue
            request_url = url(params_for(obj, table=catalog))
            print(f"[{oid}] {catalog}", flush=True)
            vt, detail = get_votable(request_url)
            time.sleep(PAUSE_S)
            entry: dict[str, Any] = {"catalogue": catalog, "url": request_url, "attempt": detail,
                                     "completed": vt is not None}
            if vt is not None:
                entry.update(table_record(vt, catalog, detail["sha256"]))
                has_expected_table = catalog in vt["catalog_ids"] or any(
                    catalog in {t.get("name"), t.get("resource")} for t in vt["tables"]
                )
                if not has_expected_table:
                    entry["completed"] = False
                    entry["failure"] = f"response did not identify requested catalogue {catalog}"
                if catalog == "I/355/gaiadr3":
                    source_fields = [f.get("name") for t in vt["tables"] for f in t["fields"]]
                    source_col = "Source" if "Source" in source_fields else None
                    source_rows = []
                    for t in vt["tables"]:
                        names_fields = [f.get("name") for f in t["fields"]]
                        if "Source" in names_fields:
                            idx = names_fields.index("Source")
                            source_rows.extend(row[idx] for row in t["rows"] if len(row) > idx)
                    entry["target_gaia_id_present"] = obj["gaia_id"] in source_rows if source_col else False
                else:
                    entry["target_gaia_id_present"] = None
            else:
                entry["failure"] = detail
            recorded[catalog] = entry
            rec["catalogues"] = sorted(recorded.values(), key=lambda x: x["catalogue"])
            save(state)
        completed_names = {c["catalogue"] for c in rec["catalogues"] if c.get("completed")}
        gaia_ok = any(c["catalogue"] == "I/355/gaiadr3" and c.get("target_gaia_id_present")
                      for c in rec["catalogues"])
        rec["completed"] = (completed_names == set(rec["metadata"]["catalogues"]) and gaia_ok)
        if not gaia_ok:
            rec["completion_failure"] = "named I/355/gaiadr3 response did not contain target Gaia source id"
        save(state)
        print(f"[{oid}] completed={rec['completed']} tables={len(rec['catalogues'])}/{rec['metadata']['n_catalogues']}", flush=True)
    state["finished_at"] = now() if all(o.get("completed") for o in state["objects"]) else None
    save(state)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
