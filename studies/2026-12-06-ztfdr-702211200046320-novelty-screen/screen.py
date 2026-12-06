"""One-shot catalogue metadata screen for the single p661 survivor."""

from __future__ import annotations

import hashlib
import json
import math
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

from ultrastronomy.vizier_response import votable_query_complete


RA, DEC = 70.3076935, 42.1845245
OUT = Path(__file__).parent / "evidence" / "catalogue-screen.json"
UA = "ultrastronomy-research/1.0 (https://github.com/yuiseki/ultrastronomy)"


def sep_arcsec(ra: float, dec: float) -> float:
    a, b, c, d = map(math.radians, (RA, DEC, ra, dec))
    x = math.sin((d - b) / 2) ** 2 + math.cos(b) * math.cos(d) * math.sin((c - a) / 2) ** 2
    return math.degrees(2 * math.asin(math.sqrt(min(1.0, max(0.0, x))))) * 3600


def get(url: str, timeout: int) -> dict:
    retrieved = datetime.now(timezone.utc).isoformat()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            body = response.read(2_000_001)
            if len(body) > 2_000_000:
                raise ValueError("response exceeded 2 MB cap")
            return {"retrieved_at_utc": retrieved, "http_status": response.status,
                    "response_sha256": hashlib.sha256(body).hexdigest(), "body": body.decode("utf-8", "replace")}
    except urllib.error.HTTPError as exc:
        body = exc.read(2_000_001)
        return {"retrieved_at_utc": retrieved, "http_status": exc.code,
                "response_sha256": hashlib.sha256(body).hexdigest(), "error": f"HTTPError {exc.code}"}
    except Exception as exc:
        return {"retrieved_at_utc": retrieved, "http_status": None,
                "error": f"{type(exc).__name__}: {str(exc)[:240]}"}


def run() -> dict:
    coord = f"{RA:.7f}{DEC:+.7f}"
    result = {"target": "ZTFDR-702211200046320", "ra_deg": RA, "dec_deg": DEC,
              "locked_ztf_period_days": 0.888228, "one_attempt_per_endpoint": True}

    vsx_url = "https://vsx.aavso.org/index.php?" + urllib.parse.urlencode({
        "view": "api.list", "ra": f"{RA:.7f}", "dec": f"{DEC:.7f}", "radius": f"{60/3600:.7f}", "format": "json"})
    vsx = get(vsx_url, 20)
    vsx_summary = {k: vsx[k] for k in vsx if k != "body"}
    if "body" in vsx:
        try:
            payload = json.loads(vsx["body"])
            records = payload.get("VSXObjects", {}).get("VSXObject", [])
            records = [records] if isinstance(records, dict) else records
            matches = []
            for row in records:
                try:
                    offset = sep_arcsec(float(row["RA2000"]), float(row["Declination2000"]))
                    matches.append({"name": row.get("Name"), "offset_arcsec": round(offset, 3),
                                    "variability_type": row.get("VariabilityType")})
                except Exception:
                    continue
            vsx_summary["match_count"] = len(matches)
            vsx_summary["matches"] = matches[:10]
        except Exception as exc:
            vsx_summary["parse_error"] = type(exc).__name__
    result["vsx_60arcsec"] = vsx_summary

    sim_adql = ("SELECT TOP 50 main_id,ra,dec,otype,bibcode "
                f"FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{15/3600}))")
    sim_url = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync?" + urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sim_adql})
    sim = get(sim_url, 30)
    sim_summary = {k: sim[k] for k in sim if k != "body"}
    if "body" in sim:
        try:
            payload = json.loads(sim["body"])
            columns = [m["name"] for m in payload.get("metadata", [])]
            rows = [dict(zip(columns, row)) for row in payload.get("data", [])]
            sim_summary["match_count"] = len(rows)
            sim_summary["matches"] = rows[:10]
        except Exception as exc:
            sim_summary["parse_error"] = type(exc).__name__
    result["simbad_15arcsec"] = sim_summary

    viz_url = "https://vizier.cfa.harvard.edu/viz-bin/votable?" + urllib.parse.urlencode(
        {"-c": coord, "-c.rs": "5.0", "-out.max": "3", "-out.add": "_r"})
    viz = get(viz_url, 60)
    viz_summary = {k: viz[k] for k in viz if k != "body"}
    if "body" in viz:
        try:
            root = ET.fromstring(viz["body"])
            complete = votable_query_complete(root)
            rows = []
            for resource in root.iter():
                if resource.tag.split("}")[-1] != "RESOURCE":
                    continue
                description = "".join((child.text or "") for child in resource if child.tag.split("}")[-1] == "DESCRIPTION").strip()
                for table in [x for x in resource if x.tag.split("}")[-1] == "TABLE"]:
                    data = next((x for x in table if x.tag.split("}")[-1] == "DATA"), None)
                    nrows = sum(1 for x in data.iter() if x.tag.split("}")[-1] in ("TR", "TR") ) if data is not None else 0
                    if nrows:
                        rows.append({"table": table.attrib.get("name", ""), "description": description[:240], "returned_rows_capped": nrows})
            viz_summary.update({"query_complete_flag": bool(complete), "tables_with_returned_rows": rows})
        except Exception as exc:
            viz_summary["parse_error"] = type(exc).__name__
    result["vizier_cfa_harvard_5arcsec"] = viz_summary

    gaia_adql = ("SELECT source_id,ra,dec,phot_variable_flag,has_epoch_photometry,phot_g_mean_mag,ruwe "
                 f"FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{5/3600}))")
    gaia_url = "https://gea.esac.esa.int/tap-server/tap/sync?" + urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": gaia_adql})
    gaia = get(gaia_url, 45)
    gaia_summary = {k: gaia[k] for k in gaia if k != "body"}
    if "body" in gaia:
        gaia_summary["csv_header_and_rows"] = gaia["body"].splitlines()[:11]
    result["gaia_dr3_5arcsec_metadata"] = gaia_summary
    return result


if __name__ == "__main__":
    payload = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload, indent=2))
