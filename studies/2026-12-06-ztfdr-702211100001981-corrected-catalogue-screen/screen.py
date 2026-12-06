"""One corrected VSX XML and minimal SIMBAD query for p662."""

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

RA, DEC = 70.7872314, 42.2868805
TARGET = "ZTFDR-702211100001981"
OUT = Path(__file__).parent / "evidence" / "corrected-screen.json"
UA = "ultrastronomy-research/1.0 (https://github.com/yuiseki/ultrastronomy)"
MAX_BYTES = 2_000_000


def separation_arcsec(ra: float, dec: float) -> float:
    a, b, c, d = map(math.radians, (RA, DEC, ra, dec))
    x = math.sin((d - b) / 2) ** 2 + math.cos(b) * math.cos(d) * math.sin((c - a) / 2) ** 2
    return math.degrees(2 * math.asin(math.sqrt(min(1.0, max(0.0, x))))) * 3600


def get(url: str, timeout: int) -> dict:
    at = datetime.now(timezone.utc).isoformat()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            body = response.read(MAX_BYTES + 1)
            status = response.status
    except urllib.error.HTTPError as exc:
        body, status = exc.read(MAX_BYTES + 1), exc.code
    except Exception as exc:
        return {"retrieved_at_utc": at, "http_status": None,
                "error": f"{type(exc).__name__}: {str(exc)[:240]}"}
    result = {"retrieved_at_utc": at, "http_status": status, "response_sha256": hashlib.sha256(body).hexdigest()}
    if len(body) > MAX_BYTES:
        result["error"] = "response exceeded 2 MB cap"
    else:
        result["body"] = body.decode("utf-8", "replace")
        if status != 200:
            result["error"] = f"HTTPError {status}"
    return result


def xml_value(parent: ET.Element, field: str) -> str | None:
    for element in parent.iter():
        if element.tag.rsplit("}", 1)[-1] == field:
            return element.text
    return None


def run() -> dict:
    out: dict = {"target": TARGET, "ra_deg": RA, "dec_deg": DEC,
                 "locked_ztf_period_days": 23.823994, "one_attempt_each": True}
    vsx_url = "https://www.aavso.org/vsx/index.php?" + urllib.parse.urlencode({
        "view": "api.list", "ra": f"{RA:.7f}", "dec": f"{DEC:.7f}",
        "radius": f"{60/3600:.7f}", "format": "xml"})
    vsx = get(vsx_url, 20)
    vsx_out = {k: v for k, v in vsx.items() if k != "body"}
    if vsx.get("http_status") == 200 and "body" in vsx:
        try:
            root = ET.fromstring(vsx["body"])
            objects = [x for x in root.iter() if x.tag.rsplit("}", 1)[-1] == "VSXObject"]
            matches = []
            for item in objects:
                try:
                    ra, dec = float(xml_value(item, "RA2000")), float(xml_value(item, "Declination2000"))
                    matches.append({"name": xml_value(item, "Name"), "offset_arcsec": round(separation_arcsec(ra, dec), 3),
                                    "variability_type": xml_value(item, "VariabilityType"),
                                    "period_days": xml_value(item, "Period")})
                except (TypeError, ValueError):
                    continue
            vsx_out.update({"match_count": len(objects), "matches": matches[:20]})
        except Exception as exc:
            vsx_out["parse_error"] = type(exc).__name__
    out["vsx_60arcsec_xml"] = vsx_out

    adql = ("SELECT TOP 50 main_id,ra,dec,otype FROM basic "
            f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{15/3600}))")
    sim_url = "https://simbad.idia.ac.za/simbad/sim-tap/sync?" + urllib.parse.urlencode({
        "request": "doQuery", "lang": "adql", "format": "csv", "query": adql})
    sim = get(sim_url, 30)
    sim_out = {k: v for k, v in sim.items() if k != "body"}
    if sim.get("http_status") == 200 and "body" in sim:
        try:
            rows = list(csv.DictReader(io.StringIO(sim["body"])))
            sim_out.update({"match_count": len(rows), "matches": [
                {"main_id": x.get("main_id"), "offset_arcsec": round(separation_arcsec(float(x["ra"]), float(x["dec"])), 3),
                 "otype": x.get("otype")} for x in rows[:20]]})
        except Exception as exc:
            sim_out["parse_error"] = type(exc).__name__
    out["simbad_idia_15arcsec"] = sim_out
    return out


if __name__ == "__main__":
    result = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
