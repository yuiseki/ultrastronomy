"""Single-attempt VSX XML and Gaia metadata pre-screen for p663."""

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

RA, DEC = 69.8189545, 43.1639099
TARGET = "ZTFDR-702215300007420"
OUT = Path(__file__).parent / "evidence" / "catalogue-prescreen.json"
UA = "ultrastronomy-research/1.0 (https://github.com/yuiseki/ultrastronomy)"
MAX_BYTES = 2_000_000


def sep_arcsec(ra: float, dec: float) -> float:
    a, b, c, d = map(math.radians, (RA, DEC, ra, dec))
    x = math.sin((d - b) / 2) ** 2 + math.cos(b) * math.cos(d) * math.sin((c - a) / 2) ** 2
    return math.degrees(2 * math.asin(math.sqrt(min(1.0, max(0.0, x))))) * 3600


def get(url: str, timeout: int) -> dict:
    retrieved = datetime.now(timezone.utc).isoformat()
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                return {"retrieved_at_utc": retrieved, "http_status": response.status,
                        "sha256": hashlib.sha256(body).hexdigest(), "error": "response exceeded 2 MB cap"}
            return {"retrieved_at_utc": retrieved, "http_status": response.status,
                    "sha256": hashlib.sha256(body).hexdigest(), "body": body.decode("utf-8", "replace")}
    except urllib.error.HTTPError as exc:
        body = exc.read(MAX_BYTES + 1)
        return {"retrieved_at_utc": retrieved, "http_status": exc.code,
                "sha256": hashlib.sha256(body).hexdigest(), "error": f"HTTPError {exc.code}"}
    except Exception as exc:
        return {"retrieved_at_utc": retrieved, "http_status": None,
                "error": f"{type(exc).__name__}: {str(exc)[:240]}"}


def compact(response: dict) -> dict:
    return {key: value for key, value in response.items() if key != "body"}


def xml_text(element: ET.Element, name: str) -> str | None:
    for child in element.iter():
        if child.tag.rsplit("}", 1)[-1] == name:
            return child.text
    return None


def run() -> dict:
    output: dict = {"target": TARGET, "ra_deg": RA, "dec_deg": DEC,
                    "locked_ztf_period_days": 4.430529, "one_attempt_per_endpoint": True}
    vsx_url = "https://www.aavso.org/vsx/index.php?" + urllib.parse.urlencode({
        "view": "api.list", "ra": f"{RA:.7f}", "dec": f"{DEC:.7f}",
        "radius": f"{60/3600:.7f}", "format": "xml"})
    vsx = get(vsx_url, 20)
    vsx_summary = compact(vsx)
    if "body" in vsx:
        try:
            root = ET.fromstring(vsx["body"])
            objects = [el for el in root.iter() if el.tag.rsplit("}", 1)[-1] == "VSXObject"]
            matches = []
            for obj in objects:
                try:
                    ra, dec = float(xml_text(obj, "RA2000")), float(xml_text(obj, "Declination2000"))
                    matches.append({"name": xml_text(obj, "Name"), "offset_arcsec": round(sep_arcsec(ra, dec), 3),
                                    "variability_type": xml_text(obj, "VariabilityType"),
                                    "period_days": xml_text(obj, "Period")})
                except (TypeError, ValueError):
                    continue
            vsx_summary.update({"xml_root": root.tag.rsplit("}", 1)[-1], "match_count": len(objects), "matches": matches[:20]})
        except Exception as exc:
            vsx_summary["parse_error"] = type(exc).__name__
    output["vsx_60arcsec"] = vsx_summary

    adql = ("SELECT source_id,ra,dec,phot_variable_flag,has_epoch_photometry,phot_g_mean_mag,ruwe "
            f"FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{5/3600}))")
    gaia_url = "https://gea.esac.esa.int/tap-server/tap/sync?" + urllib.parse.urlencode({
        "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql})
    gaia = get(gaia_url, 45)
    gaia_summary = compact(gaia)
    if "body" in gaia:
        try:
            rows = list(csv.DictReader(io.StringIO(gaia["body"])))
            matches = [{"source_id": row.get("source_id"),
                        "offset_arcsec": round(sep_arcsec(float(row["ra"]), float(row["dec"])), 3),
                        "phot_variable_flag": row.get("phot_variable_flag"),
                        "has_epoch_photometry": row.get("has_epoch_photometry"),
                        "phot_g_mean_mag": row.get("phot_g_mean_mag"), "ruwe": row.get("ruwe")}
                       for row in rows[:20]]
            gaia_summary.update({"match_count": len(rows), "matches": matches})
        except Exception as exc:
            gaia_summary["parse_error"] = type(exc).__name__
    output["gaia_dr3_5arcsec_metadata"] = gaia_summary
    return output


if __name__ == "__main__":
    result = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
