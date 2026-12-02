"""Unrestricted VizieR all-catalogue 5" cone search for three objects.

Implements studies/2026-12-02-vizier-allcatalogue-recheck/plan.md. Standard library only.
Read-only GET requests to public VizieR mirrors, sequential. Outputs are written relative
to this file's directory. Raw responses go to raw/ (not to be committed).

    python reproduce.py   # stage 1 and stage 2 for all objects, writes raw/
    python summarize.py   # writes evidence/vizier-allcatalogue.json from raw/
"""
from __future__ import annotations

import json
import math
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

STUDY_DIR = Path(__file__).resolve().parent
EVIDENCE = STUDY_DIR / "evidence"
RAW = STUDY_DIR / "raw"
EVIDENCE.mkdir(exist_ok=True)
RAW.mkdir(exist_ok=True)

USER_AGENT = "ultrastronomy-vizier-recheck/1.0 (https://github.com/yuiseki/ultrastronomy)"

# Positions copied from each novelty study's evidence/novelty-validation.json, key j2000
# (Gaia DR3 epoch-2016.0 position propagated to epoch 2000.0 with proper motion).
OBJECTS = [
    {"label": "HQ-003", "gaia_dr3": "4408522284236062592", "ztf_r_oid": "430213100004619",
     "ra": 244.89825842, "dec": 0.71305731,
     "source_record": "studies/2026-12-01-ztfdr-430213100004619-novelty-validation/evidence/novelty-validation.json"},
    {"label": None, "gaia_dr3": "4409339564973024000", "ztf_r_oid": "430212200004571",
     "ra": 238.40151603, "dec": -1.2445891,
     "source_record": "studies/2026-12-01-ztfdr-430212200004571-novelty-validation/evidence/novelty-validation.json"},
    {"label": None, "gaia_dr3": "4409202744493607168", "ztf_r_oid": "430211200007048",
     "ra": 240.25379219, "dec": -1.36213421,
     "source_record": "studies/2026-12-01-ztfdr-430211200007048-novelty-validation/evidence/novelty-validation.json"},
]

MIRRORS = ["vizier.cds.unistra.fr", "vizier.cfa.harvard.edu", "vizier.iucaa.in",
           "vizier.china-vo.org", "vizier.idia.ac.za", "vizier.nao.ac.jp"]
ATTEMPT_LIMIT_S = 300
PAUSE_BETWEEN_ATTEMPTS_S = 15
PAUSE_BETWEEN_ROUNDS_S = 120
ROUNDS = 3
STAGE2_ATTEMPTS = 3

BAD_INFO = re.compile(r"timeout|time limit|truncat|overflow|too many|incomplete|error|aborted", re.I)
VAR_PAT = re.compile(r"variab|variable|period|light ?curve|amplitude|flare|rotation|eclips|rr ?lyr|cepheid|"
                     r"\bmira\b|pulsat|var_flg|varflag|src\.var|time\.period", re.I)
VAR_BY_NAME = re.compile(r"^(I/358/|B/vsx/|B/gcvs/)")


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fetch(url: str, limit_s: int) -> dict:
    """GET with a total wall-clock limit. Returns status, body bytes or error."""
    out: dict = {"status": None, "body": None, "error": None}

    def run() -> None:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=limit_s) as r:
                out["status"] = r.status
                chunks = []
                while True:
                    c = r.read(65536)
                    if not c:
                        break
                    chunks.append(c)
                out["body"] = b"".join(chunks)
        except urllib.error.HTTPError as e:
            out["status"] = e.code
            out["error"] = f"HTTPError {e.code} {e.reason}"
        except Exception as e:  # noqa: BLE001 - recorded, not hidden
            out["error"] = f"{type(e).__name__}: {e}"

    t0 = time.monotonic()
    th = threading.Thread(target=run, daemon=True)
    th.start()
    th.join(limit_s)
    out["elapsed_s"] = round(time.monotonic() - t0, 1)
    if th.is_alive():
        out["error"] = f"wall-clock limit {limit_s} s exceeded"
        out["body"] = None
        out["status"] = None
    return out


def strip_ns(root: ET.Element) -> None:
    for el in root.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]


def parse_votable(body: bytes) -> dict:
    root = ET.fromstring(body)
    strip_ns(root)
    infos = []
    for info in root.iter("INFO"):
        infos.append({"name": info.get("name"), "value": info.get("value"),
                      "text": (info.text or "").strip()})
    tables = []
    for res in root.iter("RESOURCE"):
        res_desc_el = res.find("DESCRIPTION")
        res_desc = (res_desc_el.text or "").strip() if res_desc_el is not None else ""
        for tab in res.findall("TABLE"):
            tdesc_el = tab.find("DESCRIPTION")
            fields = []
            for f in tab.findall("FIELD"):
                d = f.find("DESCRIPTION")
                fields.append({"name": f.get("name"), "ucd": f.get("ucd"), "unit": f.get("unit"),
                               "description": (d.text or "").strip() if d is not None else ""})
            rows = []
            td = tab.find("DATA/TABLEDATA")
            if td is not None:
                for tr in td.findall("TR"):
                    rows.append([(c.text or "").strip() for c in tr.findall("TD")])
            tables.append({"table": tab.get("name"), "resource": res.get("name"),
                           "resource_description": res_desc,
                           "table_description": (tdesc_el.text or "").strip() if tdesc_el is not None else "",
                           "fields": fields, "rows": rows})
    return {"infos": infos, "tables": tables}


def completion_check(status, body: bytes | None, gaia_id: str) -> tuple[bool, list[str], dict | None]:
    reasons = []
    if status != 200 or body is None:
        return False, [f"HTTP status {status}"], None
    if not body.rstrip().endswith(b"</VOTABLE>"):
        reasons.append("body does not end with </VOTABLE>")
    try:
        vt = parse_votable(body)
    except ET.ParseError as e:
        return False, reasons + [f"XML parse error: {e}"], None
    for i in vt["infos"]:
        if (i["name"] or "").upper() == "QUERY_STATUS" and (i["value"] or "").upper() in ("ERROR", "OVERFLOW"):
            reasons.append(f"INFO QUERY_STATUS={i['value']}: {i['text'][:300]}")
        blob = " ".join(x for x in (i["value"], i["text"]) if x)
        if BAD_INFO.search(blob):
            reasons.append(f"INFO text matches failure pattern: name={i['name']} value={i['value']} text={i['text'][:300]}")
    gaia_ok = False
    for t in vt["tables"]:
        if t["table"] in ("I/355/gaiadr3",):
            names = [f["name"] for f in t["fields"]]
            if "Source" in names:
                k = names.index("Source")
                gaia_ok = any(r[k] == gaia_id for r in t["rows"])
    if not gaia_ok:
        reasons.append("I/355/gaiadr3 row with the object's Source id not in response")
    return (not reasons), reasons, vt


def table_flagged(t: dict) -> list[str]:
    hits = []
    if VAR_BY_NAME.search(t["table"] or ""):
        hits.append(f"name:{t['table']}")
    for k in ("resource_description", "table_description"):
        m = VAR_PAT.search(t.get(k) or "")
        if m:
            hits.append(f"{k}:{m.group(0)}")
    for f in t["fields"]:
        for k in ("name", "ucd", "description"):
            m = VAR_PAT.search(f.get(k) or "")
            if m:
                hits.append(f"field {f['name']} {k}:{m.group(0)}")
    return hits


def sep_of(t: dict) -> list[float | None]:
    names = [f["name"] for f in t["fields"]]
    if "_r" not in names:
        return [None] * len(t["rows"])
    k = names.index("_r")
    out = []
    for r in t["rows"]:
        try:
            out.append(float(r[k]))
        except (ValueError, IndexError):
            out.append(None)
    return out


def url_for(mirror: str, params: list[tuple[str, str]]) -> str:
    return f"https://{mirror}/viz-bin/votable?" + urllib.parse.urlencode(params, quote_via=urllib.parse.quote)


def stage1_params(obj: dict) -> list[tuple[str, str]]:
    return [("-c", f"{obj['ra']:.8f} {obj['dec']:+.8f}"), ("-c.eq", "J2000"), ("-c.r", "5"), ("-c.u", "arcsec"),
            ("-out.add", "_r"), ("-out.max", "unlimited"), ("-sort", "_r"), ("-oc.form", "d")]


def stage2_params(obj: dict, table: str) -> list[tuple[str, str]]:
    return [("-source", table), ("-c", f"{obj['ra']:.8f} {obj['dec']:+.8f}"), ("-c.eq", "J2000"), ("-c.r", "5"),
            ("-c.u", "arcsec"), ("-out.all", ""), ("-out.add", "_r"), ("-out.max", "unlimited"), ("-sort", "_r"),
            ("-oc.form", "d")]


def run_object(obj: dict) -> dict:
    gid = obj["gaia_dr3"]
    rec: dict = {"object": {k: obj[k] for k in ("label", "gaia_dr3", "ztf_r_oid", "ra", "dec", "source_record")},
                 "position_note": "epoch-2000 position from the novelty study (Gaia DR3 2016.0 propagated with PM), equinox J2000",
                 "stage1": {"params": stage1_params(obj), "attempts": [], "completed": False}}
    vt = None
    used_mirror = None
    for rnd in range(1, ROUNDS + 1):
        for mirror in MIRRORS:
            url = url_for(mirror, stage1_params(obj))
            started = utc_now()
            print(f"[{gid}] round {rnd} {mirror} ...", flush=True)
            r = fetch(url, ATTEMPT_LIMIT_S)
            ok, reasons, parsed = (False, [r["error"]], None) if r["error"] else completion_check(r["status"], r["body"], gid)
            if r["body"] is not None:
                (RAW / f"{gid}-stage1-r{rnd}-{mirror}.vot").write_bytes(r["body"])
            att = {"round": rnd, "mirror": mirror, "url": url, "started_utc": started, "elapsed_s": r["elapsed_s"],
                   "http_status": r["status"], "bytes": len(r["body"]) if r["body"] is not None else None,
                   "completed": ok, "failure_reasons": [x for x in reasons if x]}
            if parsed is not None:
                att["infos"] = parsed["infos"]
                att["n_tables"] = len(parsed["tables"])
            rec["stage1"]["attempts"].append(att)
            print(f"[{gid}]   -> completed={ok} status={r['status']} {r['elapsed_s']}s {att['failure_reasons'][:2]}", flush=True)
            if ok:
                vt, used_mirror = parsed, mirror
                break
            time.sleep(PAUSE_BETWEEN_ATTEMPTS_S)
        if vt is not None:
            break
        if rnd < ROUNDS:
            time.sleep(PAUSE_BETWEEN_ROUNDS_S)
    if vt is None:
        rec["novelty_status_vizier_component"] = "insufficiently_checked"
        return rec

    rec["stage1"]["completed"] = True
    rec["stage1"]["mirror"] = used_mirror
    tables = []
    for t in vt["tables"]:
        seps = sep_of(t)
        valid = [s for s in seps if s is not None]
        flags = table_flagged(t)
        tables.append({"table": t["table"], "table_description": t["table_description"],
                       "resource_description": t["resource_description"], "n_rows": len(t["rows"]),
                       "min_sep_arcsec": min(valid) if valid else None,
                       "seps_arcsec": seps, "variability_flag_hits": flags,
                       "default_columns_rows": [dict(zip([f["name"] for f in t["fields"]], row)) for row in t["rows"]] if flags else None})
    rec["stage1"]["n_tables"] = len(tables)
    rec["stage1"]["tables"] = tables
    # Gaia neighbours in the cone, for attribution
    for t in vt["tables"]:
        if t["table"] == "I/355/gaiadr3":
            names = [f["name"] for f in t["fields"]]
            rec["gaia_dr3_sources_in_cone"] = [{"Source": r[names.index("Source")], "_r": r[names.index("_r")]}
                                               for r in t["rows"]]

    # stage 2
    rec["stage2"] = []
    for t in tables:
        if not t["variability_flag_hits"]:
            continue
        params = stage2_params(obj, t["table"])
        url = url_for(used_mirror, params)
        entry = {"table": t["table"], "url": url, "attempts": []}
        for a in range(1, STAGE2_ATTEMPTS + 1):
            time.sleep(PAUSE_BETWEEN_ATTEMPTS_S)
            started = utc_now()
            r = fetch(url, ATTEMPT_LIMIT_S)
            att = {"attempt": a, "started_utc": started, "elapsed_s": r["elapsed_s"], "http_status": r["status"],
                   "error": r["error"]}
            entry["attempts"].append(att)
            if r["error"] or r["body"] is None:
                continue
            safe = t["table"].replace("/", "_")
            (RAW / f"{obj['gaia_dr3']}-stage2-{safe}.vot").write_bytes(r["body"])
            try:
                p = parse_votable(r["body"])
            except ET.ParseError as e:
                att["error"] = f"XML parse error: {e}"
                continue
            entry["infos"] = p["infos"]
            entry["rows"] = []
            for pt in p["tables"]:
                names = [f["name"] for f in pt["fields"]]
                for row in pt["rows"]:
                    entry["rows"].append({"subtable": pt["table"], **dict(zip(names, row))})
                entry.setdefault("fields", {})[pt["table"]] = pt["fields"]
            entry["ok"] = True
            break
        else:
            entry["ok"] = False
        rec["stage2"].append(entry)
        print(f"[{gid}] stage2 {t['table']} ok={entry.get('ok')} rows={len(entry.get('rows', []))}", flush=True)
    return rec


def main() -> int:
    out = {"plan": "studies/2026-12-02-vizier-allcatalogue-recheck/plan.md", "started_utc": utc_now(),
           "mirrors_in_order": MIRRORS, "attempt_limit_s": ATTEMPT_LIMIT_S, "rounds": ROUNDS, "objects": []}
    for obj in OBJECTS:
        out["objects"].append(run_object(obj))
        (RAW / "run-summary.json").write_text(json.dumps(out, indent=1))
    out["finished_utc"] = utc_now()
    (RAW / "run-summary.json").write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
