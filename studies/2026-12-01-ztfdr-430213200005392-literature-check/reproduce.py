#!/usr/bin/env python3
"""Reproducible pre-VSX literature and existing-catalogue check for Gaia DR3 4408556953212027520.

Queries:
  1. Proper-motion propagation across survey epochs (2000.0 .. 2026.9)
  2. VizieR Cross-ID catalogues (Gaia DR3, Gaia DR2, TIC v8.2, 2MASS, AllWISE, PS1 DR2, SDSS DR16)
  3. Unrestricted live AAVSO VSX API (cone 60", 180", and 360" sanity check; no max_oid cutoff + direct identifier lookup)
  4. SIMBAD TAP via CfA/CDS mirrors (by identifier and by cone 15" / 60")
  5. VizieR targeted variability/rotation catalogues (15" - 60")
  6. VizieR unrestricted all-catalogue inventory within 5" of the target
  7. Detailed row extraction for key VizieR hits (Arevalo+ 2026 J/A+A/705/A247, El-Badry+ 2021, Hwang+ 2022, TIC v8.2, PS1 DR2)
  8. NASA ADS API reachability test + public arXiv / OpenAlex literature search
"""

from __future__ import annotations

import json
import math
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

STUDY_DIR = Path(__file__).resolve().parent
EVIDENCE_DIR = STUDY_DIR / "evidence"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

# Confirmed Gaia DR3 astrometry (from studies/2026-12-01-ztfdr-430213200005392-gaia-id)
GAIA_DR3_ID = "4408556953212027520"
ZTF_R_OID = "430213200005392"
ZTF_G_OID = "430113200003532"
PS1_OBJID = "108802441234759712"

RA_2016 = 244.12348458  # deg, ICRS Epoch 2016.0
DEC_2016 = 0.67438674   # deg, ICRS Epoch 2016.0
PM_RA = -8.706          # mas/yr (mu_alpha * cos(delta))
PM_DEC = -5.671         # mas/yr
EPOCH_REF = 2016.0

VIZIER_BASE_URLS = [
    "https://vizier.cfa.harvard.edu/viz-bin",
    "https://vizier.cds.unistra.fr/viz-bin",
]

SIMBAD_TAP_URLS = [
    "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync",
    "https://simbad.cds.unistra.fr/simbad/sim-tap/sync",
    "https://simbad.u-strasbg.fr/simbad/sim-tap/sync",
]

USER_AGENT = "ultrastronomy-literature-check/1.0 (https://github.com/yuiseki/ultrastronomy)"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def propagate_position(epoch: float) -> dict[str, Any]:
    dt = epoch - EPOCH_REF
    cos_dec = math.cos(math.radians(DEC_2016))
    dra_arcsec = (PM_RA * dt) / 1000.0
    ddec_arcsec = (PM_DEC * dt) / 1000.0
    ra = RA_2016 + (dra_arcsec / 3600.0) / cos_dec
    dec = DEC_2016 + (ddec_arcsec / 3600.0)
    shift_arcsec = math.hypot(dra_arcsec, ddec_arcsec)

    ra_h = ra / 15.0
    rh = int(ra_h)
    rm = int((ra_h - rh) * 60.0)
    rs = ((ra_h - rh) * 60.0 - rm) * 60.0
    dec_sign = "+" if dec >= 0 else "-"
    dec_abs = abs(dec)
    dd = int(dec_abs)
    dm = int((dec_abs - dd) * 60.0)
    ds = ((dec_abs - dd) * 60.0 - dm) * 60.0

    return {
        "epoch": epoch,
        "dt_from_2016_yr": round(dt, 2),
        "ra_deg": round(ra, 8),
        "dec_deg": round(dec, 8),
        "ra_hms": f"{rh:02d} {rm:02d} {rs:06.3f}",
        "dec_dms": f"{dec_sign}{dd:02d} {dm:02d} {ds:05.2f}",
        "shift_from_2016_arcsec": round(shift_arcsec, 4),
    }


def http_get(url: str, timeout: int = 30, accept: str | None = None) -> dict[str, Any]:
    headers = {"User-Agent": USER_AGENT}
    if accept:
        headers["Accept"] = accept
    req = urllib.request.Request(url, headers=headers)
    ts = utc_now()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return {
                "ok": True,
                "status": resp.status,
                "url": url,
                "checked_at": ts,
                "body": raw,
                "error": None,
            }
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode("utf-8", errors="replace")[:1000]
        except Exception:
            pass
        return {
            "ok": False,
            "status": e.code,
            "url": url,
            "checked_at": ts,
            "body": body,
            "error": f"HTTPError {e.code}: {e.reason}",
        }
    except Exception as e:
        return {
            "ok": False,
            "status": None,
            "url": url,
            "checked_at": ts,
            "body": "",
            "error": f"{type(e).__name__}: {e}",
        }


def parse_vizier_tsv(text: str) -> list[dict[str, str]]:
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]
    if len(lines) < 3:
        return []
    header = [h.strip() for h in lines[0].split("\t")]
    rows: list[dict[str, str]] = []
    start_idx = 3 if len(lines) >= 3 and set(lines[2].replace("\t", "").strip()) <= {"-"} else 1
    for ln in lines[start_idx:]:
        if ln.startswith("#") or not ln.strip():
            continue
        parts = [p.strip() for p in ln.split("\t")]
        if len(parts) < len(header):
            parts.extend([""] * (len(header) - len(parts)))
        rows.append(dict(zip(header, parts[: len(header)])))
    return rows


def query_vizier_table(
    source: str,
    ra: float,
    dec: float,
    radius_arcsec: float,
    out_cols: str = "**",
    out_max: int = 50,
    timeout: int = 30,
) -> dict[str, Any]:
    coord = f"{ra:.7f}{dec:+.7f}"
    params = urllib.parse.urlencode(
        {
            "-source": source,
            "-c": coord,
            "-c.rs": f"{radius_arcsec}",
            "-out.max": str(out_max),
            "-out.add": "_r",
            "-out": out_cols,
        }
    )
    last_err = None
    for base in VIZIER_BASE_URLS:
        url = f"{base}/asu-tsv?{params}"
        res = http_get(url, timeout=timeout)
        if res["ok"]:
            rows = parse_vizier_tsv(res["body"])
            return {
                "catalogue": source,
                "query_ra_deg": ra,
                "query_dec_deg": dec,
                "radius_arcsec": radius_arcsec,
                "url": url,
                "checked_at": res["checked_at"],
                "ok": True,
                "n_matches": len(rows),
                "rows": rows,
                "error": None,
            }
        last_err = res["error"]
    return {
        "catalogue": source,
        "query_ra_deg": ra,
        "query_dec_deg": dec,
        "radius_arcsec": radius_arcsec,
        "url": f"{VIZIER_BASE_URLS[0]}/asu-tsv?{params}",
        "checked_at": utc_now(),
        "ok": False,
        "n_matches": None,
        "rows": [],
        "error": last_err,
    }


def query_vizier_all_catalogues_inventory(ra: float, dec: float, radius_arcsec: float = 5.0) -> dict[str, Any]:
    coord = f"{ra:.7f}{dec:+.7f}"
    params = urllib.parse.urlencode(
        {
            "-c": coord,
            "-c.rs": f"{radius_arcsec}",
            "-out.max": "5",
            "-out.add": "_r",
        }
    )
    last_err = None
    for base in VIZIER_BASE_URLS:
        url = f"{base}/votable?{params}"
        res = http_get(url, timeout=60)
        if res["ok"] and "<VOTABLE" in res["body"]:
            tables: list[dict[str, Any]] = []
            try:
                root = ET.fromstring(res["body"])
                for elem in root.iter():
                    if "}" in elem.tag:
                        elem.tag = elem.tag.split("}", 1)[1]
                for resource in root.findall(".//RESOURCE"):
                    res_name = resource.attrib.get("name", "")
                    res_desc_el = resource.find("DESCRIPTION")
                    res_desc = (res_desc_el.text or "").strip() if res_desc_el is not None else ""
                    for table in resource.findall("TABLE"):
                        tname = table.attrib.get("name", "")
                        tdesc_el = table.find("DESCRIPTION")
                        tdesc = (tdesc_el.text or "").strip() if tdesc_el is not None else ""
                        nrows = len(table.findall(".//TR"))
                        if nrows > 0:
                            tables.append(
                                {
                                    "resource": res_name,
                                    "table": tname,
                                    "resource_description": res_desc,
                                    "table_description": tdesc,
                                    "n_rows_returned": nrows,
                                }
                            )
            except Exception as e:
                return {
                    "ok": False,
                    "url": url,
                    "checked_at": res["checked_at"],
                    "radius_arcsec": radius_arcsec,
                    "error": f"XML parse error: {e}",
                    "tables": [],
                }
            return {
                "ok": True,
                "url": url,
                "checked_at": res["checked_at"],
                "radius_arcsec": radius_arcsec,
                "n_tables_with_matches": len(tables),
                "tables": tables,
                "error": None,
            }
        last_err = res["error"] or "No VOTABLE in response"
    return {
        "ok": False,
        "url": f"{VIZIER_BASE_URLS[0]}/votable?{params}",
        "checked_at": utc_now(),
        "radius_arcsec": radius_arcsec,
        "n_tables_with_matches": None,
        "tables": [],
        "error": last_err,
    }


def parse_vsx_list_response(body: str) -> tuple[int, list[dict[str, Any]]]:
    data = json.loads(body)
    vobjs = data.get("VSXObjects")
    if isinstance(vobjs, list):
        return len(vobjs), vobjs
    if isinstance(vobjs, dict):
        items = vobjs.get("VSXObject", [])
        if isinstance(items, dict):
            items = [items]
        return len(items), items
    return 0, []


def query_vsx_cone(ra_j2000: float, dec_j2000: float, radius_arcsec: float) -> dict[str, Any]:
    radius_deg = radius_arcsec / 3600.0
    url = (
        f"https://vsx.aavso.org/index.php?view=api.list"
        f"&ra={ra_j2000:.6f}&dec={dec_j2000:.6f}&radius={radius_deg:.6f}&format=json"
    )
    res = http_get(url, timeout=30)
    n_matches: int | None = None
    items: list[dict[str, Any]] = []
    if res["ok"]:
        try:
            n_matches, items = parse_vsx_list_response(res["body"])
        except Exception as e:
            return {
                "radius_arcsec": radius_arcsec,
                "radius_deg": round(radius_deg, 6),
                "max_oid_cutoff": None,
                "url": url,
                "checked_at": res["checked_at"],
                "ok": False,
                "n_matches": None,
                "objects": [],
                "error": f"JSON parse error: {e}",
            }
    return {
        "radius_arcsec": radius_arcsec,
        "radius_deg": round(radius_deg, 6),
        "max_oid_cutoff": None,
        "url": url,
        "checked_at": res["checked_at"],
        "ok": res["ok"],
        "n_matches": n_matches,
        "objects": items,
        "error": res["error"],
    }


def query_vsx_unrestricted(ra_j2000: float, dec_j2000: float, idents: list[str]) -> dict[str, Any]:
    cone_60 = query_vsx_cone(ra_j2000, dec_j2000, 60.0)
    cone_180 = query_vsx_cone(ra_j2000, dec_j2000, 180.0)
    cone_360 = query_vsx_cone(ra_j2000, dec_j2000, 360.0)  # 0.1 deg sanity check

    ident_results = []
    for ident in idents:
        ident_url = (
            f"https://vsx.aavso.org/index.php?view=api.object"
            f"&ident={urllib.parse.quote(ident)}&format=json"
        )
        r = http_get(ident_url, timeout=30)
        parsed: Any = None
        found = False
        if r["ok"]:
            try:
                parsed = json.loads(r["body"])
                obj = parsed.get("VSXObject", {})
                found = isinstance(obj, dict) and bool(obj.get("Name"))
            except Exception as e:
                parsed = {"parse_error": str(e), "raw_snippet": r["body"][:300]}
        ident_results.append(
            {
                "ident": ident,
                "url": ident_url,
                "checked_at": r["checked_at"],
                "ok": r["ok"],
                "found": found,
                "response": parsed,
                "error": r["error"],
            }
        )

    return {
        "cone_60arcsec": cone_60,
        "cone_180arcsec": cone_180,
        "cone_360arcsec_sanity": cone_360,
        "identifier_lookups": ident_results,
    }


def query_simbad_tap(adql: str, timeout: int = 30) -> dict[str, Any]:
    params = urllib.parse.urlencode(
        {
            "REQUEST": "doQuery",
            "LANG": "ADQL",
            "FORMAT": "json",
            "QUERY": adql,
        }
    )
    last_err = None
    for base in SIMBAD_TAP_URLS:
        url = f"{base}?{params}"
        res = http_get(url, timeout=timeout)
        if res["ok"]:
            try:
                data = json.loads(res["body"])
                cols = [m.get("name") for m in data.get("metadata", [])]
                rows = [dict(zip(cols, row)) for row in data.get("data", [])]
                return {
                    "ok": True,
                    "url": base,
                    "adql": adql,
                    "checked_at": res["checked_at"],
                    "n_matches": len(rows),
                    "rows": rows,
                    "error": None,
                }
            except Exception as e:
                last_err = f"JSON parse error: {e}"
        else:
            last_err = res["error"]
    return {
        "ok": False,
        "url": SIMBAD_TAP_URLS[0],
        "adql": adql,
        "checked_at": utc_now(),
        "n_matches": None,
        "rows": [],
        "error": last_err,
    }


def query_literature_apis(identifiers: list[str]) -> dict[str, Any]:
    ads_url = (
        "https://api.adsabs.harvard.edu/v1/search/query?"
        + urllib.parse.urlencode({"q": f'"{GAIA_DR3_ID}"', "fl": "bibcode,title,year"})
    )
    ads_res = http_get(ads_url, timeout=20)
    ads_entry = {
        "service": "NASA ADS API v1 (unauthenticated)",
        "url": ads_url,
        "checked_at": ads_res["checked_at"],
        "ok": ads_res["ok"],
        "http_status": ads_res["status"],
        "error": ads_res["error"],
        "note": (
            "ADS API requires a personal Bearer token; unauthenticated query recorded honestly as unavailable."
            if not ads_res["ok"]
            else "Accessible without token."
        ),
    }

    arxiv_results = []
    for term in identifiers:
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": f'all:"{term}"', "max_results": "5"}
        )
        r = http_get(url, timeout=20)
        n_entries: int | None = None
        titles: list[str] = []
        if r["ok"]:
            try:
                root = ET.fromstring(r["body"])
                ns = {"a": "http://www.w3.org/2005/Atom"}
                entries = root.findall("a:entry", ns)
                n_entries = len(entries)
                for e in entries:
                    t = e.find("a:title", ns)
                    if t is not None and t.text:
                        titles.append(re.sub(r"\s+", " ", t.text.strip()))
            except Exception as exc:
                r["error"] = f"XML parse error: {exc}"
        arxiv_results.append(
            {
                "term": term,
                "url": url,
                "checked_at": r["checked_at"],
                "ok": r["ok"],
                "n_matches": n_entries,
                "titles": titles,
                "error": r["error"],
            }
        )

    openalex_results = []
    for term in identifiers:
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
            {"search": term, "per-page": "5"}
        )
        r = http_get(url, timeout=20)
        count: int | None = None
        titles: list[str] = []
        if r["ok"]:
            try:
                d = json.loads(r["body"])
                count = d.get("meta", {}).get("count", 0)
                titles = [w.get("title") for w in d.get("results", []) if w.get("title")]
            except Exception as exc:
                r["error"] = f"JSON parse error: {exc}"
        openalex_results.append(
            {
                "term": term,
                "url": url,
                "checked_at": r["checked_at"],
                "ok": r["ok"],
                "n_matches": count,
                "titles": titles,
                "error": r["error"],
            }
        )

    return {
        "nasa_ads_api": ads_entry,
        "arxiv_api": arxiv_results,
        "openalex_api": openalex_results,
    }


def main() -> None:
    run_started = utc_now()
    print(f"[{run_started}] Starting pre-VSX literature and catalogue check for Gaia DR3 {GAIA_DR3_ID}")

    epochs = {
        "J2000_2MASS": propagate_position(2000.0),
        "AllWISE_2010.5": propagate_position(2010.5),
        "PS1_2012.0": propagate_position(2012.0),
        "Gaia_DR3_2016.0": propagate_position(2016.0),
        "ZTF_mid_2021.5": propagate_position(2021.5),
        "Current_2026.9": propagate_position(2026.9),
    }
    ra_j2000 = epochs["J2000_2MASS"]["ra_deg"]
    dec_j2000 = epochs["J2000_2MASS"]["dec_deg"]

    # 2. Cross-ID enumeration via VizieR
    crossid_specs = [
        ("I/355/gaiadr3", "Gaia DR3", "Gaia_DR3_2016.0", "Source,RA_ICRS,DE_ICRS,Gmag,BP-RP,VarFlag,RUWE"),
        ("I/347/gaia2dis", "Gaia DR2 Distances (Bailer-Jones+ 2018)", "Gaia_DR3_2016.0", "**"),
        ("IV/39/tic82", "TESS Input Catalog v8.2", "J2000_2MASS", "TIC,RAJ2000,DEJ2000,2MASS,WISEA,GAIA,objID,Tmag,Teff,Rad,Mass"),
        ("II/246/out", "2MASS Point Source Catalogue", "J2000_2MASS", "2MASS,RAJ2000,DEJ2000,Jmag,Hmag,Kmag"),
        ("II/328/allwise", "AllWISE", "AllWISE_2010.5", "AllWISE,RAJ2000,DEJ2000,W1mag,W2mag,var"),
        ("II/389/ps1_dr2", "Pan-STARRS1 DR2", "PS1_2012.0", "objID,RAJ2000,DEJ2000,gmag,rmag,imag,zmag"),
        ("V/154/sdss16", "SDSS DR16", "J2000_2MASS", "objID,RA_ICRS,DE_ICRS,umag,gmag,rmag,imag,zmag"),
    ]
    crossids: dict[str, Any] = {}
    discovered_aliases: list[str] = [
        f"Gaia DR3 {GAIA_DR3_ID}",
        f"Gaia DR2 {GAIA_DR3_ID}",
        GAIA_DR3_ID,
    ]
    for cat, label, ep_key, cols in crossid_specs:
        ep = epochs[ep_key]
        print(f"  Cross-ID: {cat} ({label}) at epoch {ep['epoch']}...")
        res = query_vizier_table(cat, ep["ra_deg"], ep["dec_deg"], 5.0, out_cols=cols, out_max=10)
        res["label"] = label
        res["epoch_used"] = ep["epoch"]
        crossids[cat] = res
        if res["ok"] and res["rows"]:
            row0 = res["rows"][0]
            if cat == "IV/39/tic82" and row0.get("TIC"):
                discovered_aliases.append(f"TIC {row0['TIC']}")
            elif cat == "II/246/out" and row0.get("2MASS"):
                discovered_aliases.append(f"2MASS J{row0['2MASS']}")
            elif cat == "II/328/allwise" and row0.get("AllWISE"):
                discovered_aliases.append(f"AllWISE {row0['AllWISE']}")
            elif cat == "II/389/ps1_dr2" and row0.get("objID"):
                discovered_aliases.append(f"PSO {row0['objID']}")
            elif cat == "V/154/sdss16" and row0.get("objID"):
                discovered_aliases.append(f"SDSS {row0['objID']}")

    seen: set[str] = set()
    unique_aliases: list[str] = []
    for a in discovered_aliases:
        if a not in seen:
            seen.add(a)
            unique_aliases.append(a)
    print(f"  Discovered aliases: {unique_aliases}")

    # 3. Unrestricted Live VSX search
    print("  Querying live AAVSO VSX (unrestricted, 60\" / 180\" / 360\" sanity + aliases)...")
    vsx_data = query_vsx_unrestricted(ra_j2000, dec_j2000, unique_aliases)
    (EVIDENCE_DIR / "vsx-unrestricted.json").write_text(
        json.dumps(vsx_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # 4. SIMBAD TAP search (CfA mirror first)
    print("  Querying SIMBAD TAP (by identifiers and cones 15\" / 60\")...")
    simbad_idents_sql = ", ".join(f"'{a}'" for a in unique_aliases)
    simbad_by_id = query_simbad_tap(
        f"SELECT b.main_id, b.ra, b.dec, b.otype, i.id "
        f"FROM basic AS b JOIN ident AS i ON b.oid = i.oidref "
        f"WHERE i.id IN ({simbad_idents_sql})"
    )
    simbad_cone_15 = query_simbad_tap(
        f"SELECT main_id, ra, dec, otype, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra_j2000:.7f}, {dec_j2000:.7f})) * 3600.0 AS sep_arcsec "
        f"FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_j2000:.7f}, {dec_j2000:.7f}, {15.0/3600.0:.7f})) = 1 "
        f"ORDER BY sep_arcsec ASC"
    )
    simbad_cone_60 = query_simbad_tap(
        f"SELECT main_id, ra, dec, otype, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra_j2000:.7f}, {dec_j2000:.7f})) * 3600.0 AS sep_arcsec "
        f"FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_j2000:.7f}, {dec_j2000:.7f}, {60.0/3600.0:.7f})) = 1 "
        f"ORDER BY sep_arcsec ASC"
    )
    simbad_crossid_payload = {
        "epochs": epochs,
        "discovered_aliases": unique_aliases,
        "vizier_crossids": crossids,
        "simbad": {
            "by_identifier": simbad_by_id,
            "cone_15arcsec": simbad_cone_15,
            "cone_60arcsec": simbad_cone_60,
        },
    }
    (EVIDENCE_DIR / "simbad-and-crossids.json").write_text(
        json.dumps(simbad_crossid_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # 5. VizieR targeted variability & rotation catalogues
    var_specs = [
        ("B/vsx/vsx", "AAVSO VSX (VizieR mirror)", 60.0),
        ("B/gcvs/gcvs_cat", "GCVS v5.1", 60.0),
        ("J/ApJS/249/18/table2", "Chen et al. (2020) ZTF Periodic Variables", 15.0),
        ("J/ApJS/249/18/table3", "Chen et al. (2020) ZTF Suspected Variables", 15.0),
        ("J/AJ/156/241/table4", "Heinze et al. (2018) ATLAS Variable Stars", 15.0),
        ("II/366/catv2021", "ASAS-SN Variable Stars v2.1", 30.0),
        ("I/358/varisum", "Gaia DR3 Variability Summary", 15.0),
        ("I/358/vclassre", "Gaia DR3 Variability Classification", 15.0),
        ("I/358/vrmod", "Gaia DR3 Rotation Modulation", 15.0),
        ("I/358/veb", "Gaia DR3 Eclipsing Binaries", 15.0),
        ("J/AJ/164/251/table1", "Lu et al. (2022) ZTF Rotation Periods", 15.0),
        ("J/A+A/705/A247/catalog", "Arevalo et al. (2026) Custom ZTF photometry for classification", 15.0),
    ]
    var_results: dict[str, Any] = {}
    for cat, label, rad in var_specs:
        print(f"  VizieR variability catalogue: {cat} ({rad}\")...")
        r = query_vizier_table(cat, ra_j2000, dec_j2000, rad, out_cols="**", out_max=20)
        r["label"] = label
        var_results[cat] = r

    # 6. Unrestricted VizieR all-catalogue inventory within 5"
    print("  VizieR unrestricted all-catalogue inventory within 5\"...")
    inventory = query_vizier_all_catalogues_inventory(ra_j2000, dec_j2000, radius_arcsec=5.0)

    # 7. Detailed extraction of key non-standard VizieR hits (wide binaries, stellar params)
    key_hits_specs = [
        ("J/A+A/705/A247/catalog", "Arevalo et al. (2026) ZTF classification", 5.0),
        ("J/MNRAS/506/2269/catalog", "El-Badry et al. (2021) Gaia EDR3 wide binaries", 5.0),
        ("J/MNRAS/512/3383/table2", "Hwang et al. (2022) wide binary eccentricities", 5.0),
        ("J/ApJ/984/58/table1", "Huson et al. (2025) XP stellar parameters", 5.0),
        ("J/A+A/684/A29/extend", "Verberne et al. (2024) Gaia BP/RP RVs", 5.0),
        ("J/A+A/700/A195/catalog", "Turchi et al. (2025) SoS DR2 stellar parameters", 5.0),
    ]
    key_hits: dict[str, Any] = {}
    for cat, label, rad in key_hits_specs:
        print(f"  Key hit details: {cat}...")
        r = query_vizier_table(cat, ra_j2000, dec_j2000, rad, out_cols="**", out_max=5)
        r["label"] = label
        key_hits[cat] = r

    vizier_payload = {
        "targeted_variability_catalogues": var_results,
        "all_vizier_catalogues_within_5arcsec": inventory,
        "key_hit_details": key_hits,
    }
    (EVIDENCE_DIR / "vizier-variability-catalogues.json").write_text(
        json.dumps(vizier_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # 8. Literature APIs (NASA ADS reachability + arXiv + OpenAlex)
    lit_terms = [GAIA_DR3_ID, ZTF_R_OID, PS1_OBJID, "1424_000430_zg_c13_q2"]
    for a in unique_aliases:
        if a.startswith("2MASS J") or a.startswith("AllWISE ") or a.startswith("TIC "):
            lit_terms.append(a)
    print(f"  Querying literature APIs for terms: {lit_terms}...")
    lit_data = query_literature_apis(lit_terms)
    (EVIDENCE_DIR / "literature-apis.json").write_text(
        json.dumps(lit_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    print("\n=== SUMMARY ===")
    print(f"VSX live 60\" matches: {vsx_data['cone_60arcsec']['n_matches']} (ok={vsx_data['cone_60arcsec']['ok']})")
    print(f"VSX live 180\" matches: {vsx_data['cone_180arcsec']['n_matches']} (ok={vsx_data['cone_180arcsec']['ok']})")
    print(f"VSX live 360\" sanity matches: {vsx_data['cone_360arcsec_sanity']['n_matches']} (ok={vsx_data['cone_360arcsec_sanity']['ok']})")
    print(f"SIMBAD by ID matches: {simbad_by_id['n_matches']} (ok={simbad_by_id['ok']}, url={simbad_by_id['url']})")
    print(f"SIMBAD 15\" matches: {simbad_cone_15['n_matches']} (ok={simbad_cone_15['ok']})")
    print(f"SIMBAD 60\" matches: {simbad_cone_60['n_matches']} (ok={simbad_cone_60['ok']})")
    print(f"VizieR all-catalogue inventory (5\"): {inventory.get('n_tables_with_matches')} tables (ok={inventory['ok']})")
    for cat, r in var_results.items():
        print(f"  {cat}: ok={r['ok']} n={r['n_matches']} err={r['error']}")
    print(f"NASA ADS API (unauth): ok={lit_data['nasa_ads_api']['ok']} status={lit_data['nasa_ads_api']['http_status']}")
    print(f"[{utc_now()}] Done.")


if __name__ == "__main__":
    main()
