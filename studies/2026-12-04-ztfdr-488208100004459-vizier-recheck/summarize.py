"""Build evidence/vizier-allcatalogue.json from the run of reproduce.py.

Reads raw/run-summary.json and the raw VOTable bodies in raw/ (not committed) and writes a
compact per-object summary. For attempts that returned a truncated body, the tables that
arrived before the cut are listed as partial information: they do not make the search
complete (plan.md, "What counts as completed").
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import reproduce as rp

STUDY_DIR = Path(__file__).resolve().parent
RAW = STUDY_DIR / "raw"


def parse_truncated(body: bytes) -> dict:
    """Parse the complete RESOURCE elements of a VOTable cut mid-stream."""
    text = body.decode("utf-8", errors="replace")
    cut = text.rfind("</RESOURCE>")
    head_end = text.find("<RESOURCE")
    if cut < 0 or head_end < 0:
        return {"tables": [], "infos": [], "last_table_started": None}
    closed = text[: cut + len("</RESOURCE>")] + "\n</VOTABLE>\n"
    vt = rp.parse_votable(closed.encode("utf-8"))
    started = re.findall(r'<TABLE [^>]*name="([^"]*)"', text)
    vt["last_table_started"] = started[-1] if started else None
    vt["n_tables_started"] = len(started)
    return vt


def compact_tables(vt: dict) -> list[dict]:
    out = []
    for t in vt["tables"]:
        seps = [s for s in rp.sep_of(t) if s is not None]
        flags = rp.table_flagged(t)
        item = {"table": t["table"], "n_rows": len(t["rows"]),
                "min_sep_arcsec": min(seps) if seps else None}
        if flags and t["rows"]:
            item["variability_flag_hits"] = sorted(set(flags))
            item["rows"] = [dict(zip([f["name"] for f in t["fields"]], r)) for r in t["rows"]]
        out.append(item)
    return out


def main() -> None:
    run = json.loads((RAW / "run-summary.json").read_text())
    objects = []
    for rec in run["objects"]:
        gid = rec["object"]["gaia_dr3"]
        o = {"object": rec["object"], "position_note": rec["position_note"],
             "query": {"endpoint": "https://<mirror>/viz-bin/votable", "params": rec["stage1"]["params"]},
             "completed": rec["stage1"]["completed"], "attempts": []}
        for a in rec["stage1"]["attempts"]:
            o["attempts"].append({k: a.get(k) for k in ("round", "mirror", "url", "started_utc", "elapsed_s",
                                                         "http_status", "bytes", "completed", "failure_reasons")})
        if rec["stage1"]["completed"]:
            o["mirror"] = rec["stage1"]["mirror"]
            o["tables"] = [{k: t[k] for k in ("table", "n_rows", "min_sep_arcsec", "variability_flag_hits")}
                           for t in rec["stage1"]["tables"]]
            o["stage2"] = rec.get("stage2")
            o["gaia_dr3_sources_in_cone"] = rec.get("gaia_dr3_sources_in_cone")
        # partial information from truncated bodies
        partial = []
        for f in sorted(RAW.glob(f"{gid}-stage1-*.vot")):
            body = f.read_bytes()
            try:
                vt = parse_truncated(body)
            except ET.ParseError as e:
                partial.append({"file": f.name, "parse_error": str(e)})
                continue
            infos = {i["name"]: i["value"] for i in vt.get("infos", []) if i["name"] in ("CatalogsExamined", "request_date")}
            tabs = compact_tables(vt)
            partial.append({"file": f.name, "bytes": len(body), "infos": infos,
                            "n_tables_complete_before_cut": len(tabs),
                            "last_table_started": vt.get("last_table_started"),
                            "tables_with_rows": [t for t in tabs if t["n_rows"]]})
        o["partial_responses_not_counted"] = partial
        objects.append(o)
    out = {"plan": run["plan"], "started_utc": run["started_utc"], "finished_utc": run.get("finished_utc"),
           "mirrors_in_order": run["mirrors_in_order"], "attempt_limit_s": run["attempt_limit_s"],
           "rounds": run["rounds"], "objects": objects}
    (STUDY_DIR / "evidence" / "vizier-allcatalogue.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
