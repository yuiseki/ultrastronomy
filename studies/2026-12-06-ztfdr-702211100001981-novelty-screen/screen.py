"""Fixed one-attempt catalogue screen for the p662 survivor."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

from ultrastronomy.vizier_response import votable_query_complete

RA, DEC = 70.7872314, 42.2868805
TARGET = "ZTFDR-702211100001981"
OUT = Path(__file__).parent / "evidence" / "catalogue-screen.json"
UA = "ultrastronomy-research/1.0 (https://github.com/yuiseki/ultrastronomy)"
MAX_BYTES = 2_000_000


def sep_arcsec(ra: float, dec: float) -> float:
    a, b, c, d = map(math.radians, (RA, DEC, ra, dec))
    x = math.sin((d - b) / 2) ** 2 + math.cos(b) * math.cos(d) * math.sin((c - a) / 2) ** 2
    return math.degrees(2 * math.asin(math.sqrt(min(1.0, max(0.0, x))))) * 3600


def get(url: str, timeout: int) -> dict:
    started = datetime.now(timezone.utc).isoformat()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            body = response.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                return {"retrieved_at_utc": started, "http_status": response.status,
                        "response_sha256": hashlib.sha256(body).hexdigest(), "error": "response exceeded 2 MB cap"}
            return {"retrieved_at_utc": started, "http_status": response.status,
                    "response_sha256": hashlib.sha256(body).hexdigest(), "body": body.decode("utf-8", "replace")}
    except urllib.error.HTTPError as exc:
        body = exc.read(MAX_BYTES + 1)
        return {"retrieved_at_utc": started, "http_status": exc.code,
                "response_sha256": hashlib.sha256(body).hexdigest(), "error": f"HTTPError {exc.code}"}
    except Exception as exc:
        return {"retrieved_at_utc": started, "http_status": None,
                "error": f"{type(exc).__name__}: {str(exc)[:240]}"}


def public_summary(response: dict) -> dict:
    return {key: value for key, value in response.items() if key != "body"}


def run() -> dict:
    result: dict = {"target": TARGET, "ra_deg": RA, "dec_deg": DEC,
                    "locked_ztf_period_days": 23.823994, "one_attempt_per_endpoint": True}

    vsx_url = "https://vsx.aavso.org/index.php?" + urllib.parse.urlencode({
        "view": "api.list", "ra": f"{RA:.7f}", "dec": f"{DEC:.7f}",
        "radius": f"{60 / 3600:.7f}", "format": "json"})
    vsx = get(vsx_url, 20)
    vsx_out = public_summary(vsx)
    if "body" in vsx:
        try:
            payload = json.loads(vsx["body"])
            rows = payload.get("VSXObjects", {}).get("VSXObject", [])
            rows = [rows] if isinstance(rows, dict) else rows
            matches = []
            for row in rows:
                try:
                    matches.append({"name": row.get("Name"),
                                    "offset_arcsec": round(sep_arcsec(float(row["RA2000"]), float(row["Declination2000"])), 3),
                                    "variability_type": row.get("VariabilityType"),
                                    "period_days": row.get("Period")})
                except (KeyError, TypeError, ValueError):
                    continue
            vsx_out.update({"match_count": len(matches), "matches": matches[:20]})
        except Exception as exc:
            vsx_out["parse_error"] = type(exc).__name__
    result["vsx_60arcsec"] = vsx_out

    sim_adql = ("SELECT TOP 50 main_id, ra, dec, otype, bibcode "
                f"FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{15/3600}))")
    sim_base = "https://simbad.idia.ac.za/simbad/sim-tap/sync?"
    sim_url = sim_base + urllib.parse.urlencode({"request": "doQuery", "lang": "adql", "format": "csv", "query": sim_adql})
    sim = get(sim_url, 30)
    sim_out = public_summary(sim)
    if "body" in sim:
        try:
            rows = list(csv.DictReader(io.StringIO(sim["body"])))
            compact = []
            for row in rows:
                try:
                    compact.append({"main_id": row.get("main_id"),
                                    "offset_arcsec": round(sep_arcsec(float(row["ra"]), float(row["dec"])), 3),
                                    "otype": row.get("otype"), "bibcode": row.get("bibcode")})
                except (KeyError, TypeError, ValueError):
                    continue
            sim_out.update({"match_count": len(rows), "matches": compact[:20]})
        except Exception as exc:
            sim_out["parse_error"] = type(exc).__name__
    result["simbad_idia_15arcsec"] = sim_out

    coord = f"{RA:.7f}{DEC:+.7f}"
    viz_url = "https://vizier.idia.ac.za/viz-bin/votable?" + urllib.parse.urlencode({
        "-c": coord, "-c.rs": "5.0", "-out.max": "3", "-out.add": "_r"})
    viz = get(viz_url, 90)
    viz_out = public_summary(viz)
    if "body" in viz:
        try:
            root = ET.fromstring(viz["body"])
            complete = votable_query_complete(root)
            resources = []
            for resource in root.iter():
                if resource.tag.rsplit("}", 1)[-1].upper() != "RESOURCE":
                    continue
                for table in (x for x in resource if x.tag.rsplit("}", 1)[-1].upper() == "TABLE"):
                    data = next((x for x in table if x.tag.rsplit("}", 1)[-1].upper() == "DATA"), None)
                    nrows = sum(1 for x in data.iter() if x.tag.rsplit("}", 1)[-1].upper() == "TR") if data is not None else 0
                    if nrows:
                        resources.append({"table": table.attrib.get("name", ""), "rows_returned_capped": nrows})
            viz_out.update({"query_complete_flag": complete, "tables_with_rows": resources[:100]})
        except Exception as exc:
            viz_out["parse_error"] = type(exc).__name__
    result["vizier_idia_5arcsec_unrestricted"] = viz_out

    gaia_adql = ("SELECT source_id,ra,dec,phot_variable_flag,has_epoch_photometry,phot_g_mean_mag,ruwe "
                 f"FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{5/3600}))")
    gaia_url = "https://gea.esac.esa.int/tap-server/tap/sync?" + urllib.parse.urlencode({
        "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": gaia_adql})
    gaia = get(gaia_url, 45)
    gaia_out = public_summary(gaia)
    if "body" in gaia:
        try:
            rows = list(csv.DictReader(io.StringIO(gaia["body"])))
            matches = []
            for row in rows[:20]:
                matches.append({"source_id": row.get("source_id"),
                                "offset_arcsec": round(sep_arcsec(float(row["ra"]), float(row["dec"])), 3),
                                "phot_variable_flag": row.get("phot_variable_flag"),
                                "has_epoch_photometry": row.get("has_epoch_photometry"),
                                "phot_g_mean_mag": row.get("phot_g_mean_mag"), "ruwe": row.get("ruwe")})
            gaia_out.update({"match_count": len(rows), "matches": matches})
        except Exception as exc:
            gaia_out["parse_error"] = type(exc).__name__
    result["gaia_dr3_5arcsec_metadata"] = gaia_out
    return result


if __name__ == "__main__":
    output = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))
