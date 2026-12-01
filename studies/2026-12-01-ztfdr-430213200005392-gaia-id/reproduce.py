#!/usr/bin/env python3
"""Executable reproduction script for Gaia DR3 identification & physical study of ZTFDR-430213200005392.

Queries Gaia DR3 (`I/355/gaiadr3`, `I/355/paramp`) and Bailer-Jones (2021)
(`I/352/gedr3dis`) via VizieR mirrors, checks offline ZTF DR24 Objects HATS
neighbours, generates a Finding Chart SVG and a Gaia CMD SVG, and writes
structured evidence files and `candidates.json`.
"""

from __future__ import annotations

import hashlib
import json
import math
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from ultrastronomy import candidates as C, hats_store as HS, resilience as R
from ultrastronomy.mission_periods import _arcsec

STUDY_DIR = Path(__file__).resolve().parent
EVIDENCE_DIR = STUDY_DIR / "evidence"
PLOTS_DIR = STUDY_DIR / "plots"

R_OID = 430213200005392
G_OID = 430113200003532
R_RA, R_DEC = 244.12347412109375, 0.6744053959846497
G_RA, G_DEC = 244.12347412109375, 0.6744059920310974
OBJ_PARTITION = (4, 0, 1957)


def _f(val) -> float | None:
    if val is None:
        return None
    s = str(val).strip()
    if not s or s in ("---", "null", "nan", "NaN"):
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def query_vizier(source: str, ra: float, dec: float, radius_arcsec: float, out_cols: str | None = None,
                 extra_params: dict | None = None, out_max: int = 200) -> dict:
    def _do(mirror: str):
        params = {
            "-source": source,
            "-c": f"{ra:.6f} {dec:+.6f}",
            "-c.rs": str(radius_arcsec),
            "-out.max": str(out_max),
            "-out.add": "_r",
            "-sort": "_r",
        }
        if out_cols:
            params["-out"] = out_cols
        if extra_params:
            params.update(extra_params)
        url = f"{mirror}/viz-bin/asu-tsv?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"User-Agent": "ultrastronomy-gaia-study/0.1"})
        with urllib.request.urlopen(req, timeout=45) as resp:
            body = resp.read()
        return url, body

    url, body = R.with_mirrors(R.VIZIER_MIRRORS, _do, max_attempts_per_mirror=2, base_delay=1.0)
    sha = hashlib.sha256(body).hexdigest()
    lines = [ln for ln in body.decode("utf-8", errors="replace").splitlines()
             if ln.strip() and not ln.startswith("#") and not ln.startswith("-")]
    if len(lines) < 3:
        return {"url": url, "sha256": sha, "n_rows": 0, "rows": []}
    header = [h.strip() for h in lines[0].split("\t")]
    rows = []
    for ln in lines[2:]:
        parts = [p.strip() for p in ln.split("\t")]
        if len(parts) == len(header):
            rows.append(dict(zip(header, parts)))
    return {"url": url, "sha256": sha, "n_rows": len(rows), "rows": rows}


def propagate_linear(ra_deg: float, dec_deg: float, pmra_mas_yr: float | None, pmde_mas_yr: float | None,
                     dt_years: float) -> tuple[float, float]:
    if pmra_mas_yr is None or pmde_mas_yr is None:
        return ra_deg, dec_deg
    cos_dec = max(math.cos(math.radians(dec_deg)), 1e-6)
    dra_deg = (pmra_mas_yr * dt_years) / (3600000.0 * cos_dec)
    ddec_deg = (pmde_mas_yr * dt_years) / 3600000.0
    return ra_deg + dra_deg, dec_deg + ddec_deg


def render_finding_chart(target_ra: float, target_dec: float, gaia_rows: list[dict], out_path: Path) -> None:
    """Render ±35 arcsec Finding Chart (North up, East left) with survey contamination circles."""
    size = 560
    pad = 55
    box = size - 2 * pad
    half_arcsec = 35.0
    cos_dec = math.cos(math.radians(target_dec))

    def to_xy(ra: float, dec: float) -> tuple[float, float]:
        # East is LEFT (+dRA -> smaller x), North is UP (+dDec -> smaller y)
        dx_arcsec = (ra - target_ra) * cos_dec * 3600.0
        dy_arcsec = (dec - target_dec) * 3600.0
        px = pad + box * (0.5 - dx_arcsec / (2.0 * half_arcsec))
        py = pad + box * (0.5 - dy_arcsec / (2.0 * half_arcsec))
        return px, py

    def r_px(arcsec: float) -> float:
        return (arcsec / (2.0 * half_arcsec)) * box

    cx, cy = to_xy(target_ra, target_dec)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size + 30}" viewBox="0 0 {size} {size + 30}">',
        '<style>text{font-family:monospace,sans-serif;fill:#111827}.t{font-size:13px;font-weight:bold}.lbl{font-size:10px;fill:#374151}.leg{font-size:10px;fill:#1f2937}</style>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="16" y="24" class="t">Finding Chart: ZTFDR-430213200005392 (Gaia DR3, +-35 arcsec)</text>',
        f'<rect x="{pad}" y="{pad}" width="{box}" height="{box}" fill="#f8fafc" stroke="#334155" stroke-width="1.2"/>',
    ]

    # Coordinate grid every 10 arcsec
    for offset in (-30, -20, -10, 0, 10, 20, 30):
        gx = pad + box * (0.5 - offset / (2.0 * half_arcsec))
        gy = pad + box * (0.5 - offset / (2.0 * half_arcsec))
        svg.append(f'<line x1="{gx:.1f}" y1="{pad}" x2="{gx:.1f}" y2="{pad+box}" stroke="#e2e8f0" stroke-dasharray="2,3"/>')
        svg.append(f'<line x1="{pad}" y1="{gy:.1f}" x2="{pad+box}" y2="{gy:.1f}" stroke="#e2e8f0" stroke-dasharray="2,3"/>')
        svg.append(f'<text x="{gx:.1f}" y="{pad+box+14}" text-anchor="middle" class="lbl">{offset:+d}"</text>')
        svg.append(f'<text x="{pad-6}" y="{gy+3:.1f}" text-anchor="end" class="lbl">{offset:+d}"</text>')

    svg.append(f'<text x="{pad+box/2:.1f}" y="{pad+box+30}" text-anchor="middle" class="lbl">Delta RA cos(Dec) [arcsec]  (East &lt;-- )</text>')
    svg.append(f'<text x="14" y="{pad+box/2:.1f}" text-anchor="middle" class="lbl" transform="rotate(-90 14 {pad+box/2:.1f})">Delta Dec [arcsec]  (North --&gt;)</text>')

    # Contamination circles: ZTF 2", ATLAS 7", ASAS-SN 17"
    for rad, col, dash, name in [
        (2.0, "#dc2626", "2,2", 'ZTF 2"'),
        (7.0, "#2563eb", "4,3", 'ATLAS 7"'),
        (17.0, "#d97706", "6,4", 'ASAS-SN 17"'),
    ]:
        rr = r_px(rad)
        svg.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr:.1f}" fill="none" stroke="{col}" stroke-width="1.2" stroke-dasharray="{dash}"/>')
        svg.append(f'<text x="{cx + rr * 0.72:.1f}" y="{cy - rr * 0.72:.1f}" class="lbl" fill="{col}">{name}</text>')

    # Gaia DR3 sources
    for i, row in enumerate(gaia_rows):
        ra = _f(row.get("RA_ICRS"))
        dec = _f(row.get("DE_ICRS"))
        gmag = _f(row.get("Gmag"))
        if ra is None or dec is None:
            continue
        px, py = to_xy(ra, dec)
        if not (pad <= px <= pad + box and pad <= py <= pad + box):
            continue
        rad = max(2.2, min(8.5, 11.0 - 0.42 * (gmag if gmag is not None else 20.5)))
        is_target = (i == 0)
        fill = "#dc2626" if is_target else "#0f172a"
        svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rad:.1f}" fill="{fill}" fill-opacity="0.85"/>')
        if is_target:
            # Crosshair ticks around target
            svg.append(f'<line x1="{px-14:.1f}" y1="{py:.1f}" x2="{px-7:.1f}" y2="{py:.1f}" stroke="#dc2626" stroke-width="1.5"/>')
            svg.append(f'<line x1="{px+7:.1f}" y1="{py:.1f}" x2="{px+14:.1f}" y2="{py:.1f}" stroke="#dc2626" stroke-width="1.5"/>')
            svg.append(f'<line x1="{px:.1f}" y1="{py-14:.1f}" x2="{px:.1f}" y2="{py-7:.1f}" stroke="#dc2626" stroke-width="1.5"/>')
            svg.append(f'<line x1="{px:.1f}" y1="{py+7:.1f}" x2="{px:.1f}" y2="{py+14:.1f}" stroke="#dc2626" stroke-width="1.5"/>')
        if gmag is not None and (is_target or gmag < 19.8):
            sep = _f(row.get("_r")) or 0.0
            tag = f"Target G={gmag:.2f}" if is_target else f"G={gmag:.2f} ({sep:.1f}\")"
            svg.append(f'<text x="{px + rad + 3:.1f}" y="{py - 3:.1f}" class="lbl">{tag}</text>')

    # Compass (N up, E left) & 10" scale bar
    nx, ny = pad + box - 36, pad + 36
    svg.append(f'<line x1="{nx}" y1="{ny}" x2="{nx}" y2="{ny-22}" stroke="#111827" stroke-width="1.5"/>')
    svg.append(f'<text x="{nx}" y="{ny-25}" text-anchor="middle" class="lbl">N</text>')
    svg.append(f'<line x1="{nx}" y1="{ny}" x2="{nx-22}" y2="{ny}" stroke="#111827" stroke-width="1.5"/>')
    svg.append(f'<text x="{nx-26}" y="{ny+3}" text-anchor="end" class="lbl">E</text>')

    sb = r_px(10.0)
    sx0, sy0 = pad + 18, pad + box - 18
    svg.append(f'<line x1="{sx0:.1f}" y1="{sy0:.1f}" x2="{sx0+sb:.1f}" y2="{sy0:.1f}" stroke="#111827" stroke-width="2.5"/>')
    svg.append(f'<text x="{sx0+sb/2:.1f}" y="{sy0-5:.1f}" text-anchor="middle" class="lbl">10"</text>')

    svg.append(f'<text x="{pad}" y="{size+16}" class="leg">Target ZTF r/g positions overlap within 0.002" of centre; Gaia DR3 epoch 2016.0 shown.</text>')
    svg.append("</svg>\n")
    out_path.write_text("\n".join(svg), encoding="utf-8")


def render_cmd(field_stars: list[tuple[float, float]], target_points: list[dict], out_path: Path) -> None:
    """Render Gaia DR3 Colour-Magnitude Diagram (M_G vs BP-RP, bright up)."""
    w, h = 560, 480
    pad_l, pad_r, pad_t, pad_b = 64, 24, 42, 54
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b
    x_min, x_max = 0.0, 3.6
    y_bright, y_faint = -1.5, 13.5

    def sx(bprp: float) -> float:
        return pad_l + ((bprp - x_min) / (x_max - x_min)) * pw

    def sy(mg: float) -> float:
        return pad_t + ((mg - y_bright) / (y_faint - y_bright)) * ph

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<style>text{font-family:monospace,sans-serif;fill:#111827}.t{font-size:13px;font-weight:bold}.ax{font-size:10px;fill:#374151}</style>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="16" y="24" class="t">Gaia DR3 Colour-Magnitude Diagram (local 15\' field, Plx/e_Plx &gt; 10)</text>',
        f'<rect x="{pad_l}" y="{pad_t}" width="{pw}" height="{ph}" fill="#f8fafc" stroke="#334155" stroke-width="1.2"/>',
    ]

    for xv in (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5):
        gx = sx(xv)
        svg.append(f'<line x1="{gx:.1f}" y1="{pad_t}" x2="{gx:.1f}" y2="{pad_t+ph}" stroke="#e2e8f0" stroke-dasharray="2,3"/>')
        svg.append(f'<text x="{gx:.1f}" y="{pad_t+ph+15}" text-anchor="middle" class="ax">{xv:.1f}</text>')
    for yv in (0, 2, 4, 6, 8, 10, 12):
        gy = sy(yv)
        svg.append(f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{pad_l+pw}" y2="{gy:.1f}" stroke="#e2e8f0" stroke-dasharray="2,3"/>')
        svg.append(f'<text x="{pad_l-8}" y="{gy+3:.1f}" text-anchor="end" class="ax">{yv:d}</text>')

    svg.append(f'<text x="{pad_l+pw/2:.1f}" y="{pad_t+ph+34}" text-anchor="middle" class="ax">Gaia DR3 BP - RP [mag]</text>')
    svg.append(f'<text x="16" y="{pad_t+ph/2:.1f}" text-anchor="middle" class="ax" transform="rotate(-90 16 {pad_t+ph/2:.1f})">Absolute Magnitude M_G [mag] (bright up)</text>')

    # Field stars
    for bprp, mg in field_stars:
        if x_min <= bprp <= x_max and y_bright <= mg <= y_faint:
            svg.append(f'<circle cx="{sx(bprp):.1f}" cy="{sy(mg):.1f}" r="2.0" fill="#64748b" fill-opacity="0.45"/>')

    # Target point(s) with error bars
    for tp in target_points:
        px, py = sx(tp["bprp"]), sy(tp["mg"])
        col = tp["color"]
        if tp.get("mg_lo") is not None and tp.get("mg_hi") is not None:
            y1 = max(pad_t, min(pad_t + ph, sy(tp["mg_lo"])))
            y2 = max(pad_t, min(pad_t + ph, sy(tp["mg_hi"])))
            svg.append(f'<line x1="{px:.1f}" y1="{y1:.1f}" x2="{px:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="2"/>')
        svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5.5" fill="{col}" stroke="#ffffff" stroke-width="1.5"/>')
        svg.append(f'<text x="{px + 9:.1f}" y="{py + 4:.1f}" class="ax" fill="{col}">{tp["label"]}</text>')

    svg.append("</svg>\n")
    out_path.write_text("\n".join(svg), encoding="utf-8")


def main() -> int:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1. Gaia DR3 main table within 30 arcsec
    gaia_cols = (
        "Source,RA_ICRS,DE_ICRS,Plx,e_Plx,PM,pmRA,e_pmRA,pmDE,e_pmDE,RUWE,"
        "Gmag,e_Gmag,BPmag,e_BPmag,RPmag,e_RPmag,BP-RP,VarFlag,NSS,IPDfmp,"
        "Teff,logg,[Fe/H],Dist,AG,E(BP-RP)"
    )
    gaia_30 = query_vizier("I/355/gaiadr3", R_RA, R_DEC, 30.0, out_cols=gaia_cols, out_max=100)
    assert gaia_30["n_rows"] >= 1, "No Gaia DR3 source found within 30 arcsec"
    primary = gaia_30["rows"][0]
    src_id = primary["Source"]

    # 2. Gaia DR3 astrophysical parameters (I/355/paramp) within 3 arcsec
    paramp = query_vizier(
        "I/355/paramp", R_RA, R_DEC, 3.0,
        out_cols="Source,Teff,b_Teff,B_Teff,logg,b_logg,B_logg,[Fe/H],Dist,AG,E(BP-RP),Rad,Lum-Flame,Mass-Flame,Age-Flame",
        out_max=5,
    )

    # 3. Bailer-Jones et al. (2021) distances (I/352/gedr3dis) within 3 arcsec
    bj21 = query_vizier(
        "I/352/gedr3dis", R_RA, R_DEC, 3.0,
        out_cols="Source,rgeo,b_rgeo,B_rgeo,rpgeo,b_rpgeo,B_rpgeo,Flag",
        out_max=5,
    )

    # 4. Local Gaia DR3 field stars within 15 arcmin for CMD background (Plx/e_Plx > 10)
    cmd_field_q = query_vizier(
        "I/355/gaiadr3", R_RA, R_DEC, 900.0,
        out_cols="Source,Plx,e_Plx,Gmag,BP-RP,RUWE",
        extra_params={"Plx": ">0.5", "RUWE": "<1.4"},
        out_max=500,
    )

    # 5. Offline ZTF DR24 Objects HATS within 30 arcsec (0 network requests)
    store = HS.default_store_dir()
    obj_pq = HS.partition_path(store, "objects", *OBJ_PARTITION)
    ztf_objs_30 = HS.query_cone_objects(obj_pq, R_RA, R_DEC, 30.0 / 3600.0, filtercode=None, limit=500)

    # Compute astrometry & propagation
    g_ra = _f(primary["RA_ICRS"])
    g_dec = _f(primary["DE_ICRS"])
    pmra = _f(primary["pmRA"])
    pmde = _f(primary["pmDE"])
    plx = _f(primary["Plx"])
    e_plx = _f(primary["e_Plx"])
    plx_snr = (plx / e_plx) if (plx is not None and e_plx is not None and e_plx > 0) else None
    gmag = _f(primary["Gmag"])
    bpmag = _f(primary["BPmag"])
    rpmag = _f(primary["RPmag"])
    bprp = _f(primary["BP-RP"])
    ruwe = _f(primary["RUWE"])

    ra_j2000, dec_j2000 = propagate_linear(g_ra, g_dec, pmra, pmde, -16.0)
    ra_2021_5, dec_2021_5 = propagate_linear(g_ra, g_dec, pmra, pmde, +5.5)

    sep_r_2016 = _arcsec(R_RA, R_DEC, g_ra, g_dec)
    sep_g_2016 = _arcsec(G_RA, G_DEC, g_ra, g_dec)
    sep_r_2021 = _arcsec(R_RA, R_DEC, ra_2021_5, dec_2021_5)
    sep_g_2021 = _arcsec(G_RA, G_DEC, ra_2021_5, dec_2021_5)
    sep_r_g = _arcsec(R_RA, R_DEC, G_RA, G_DEC)

    # Distance & M_G calculations (respecting parallax S/N and Bailer-Jones 2021)
    bj_row = next((r for r in bj21["rows"] if r.get("Source") == src_id), bj21["rows"][0] if bj21["rows"] else None)
    rgeo = _f(bj_row["rgeo"]) if bj_row else None
    rgeo_lo = _f(bj_row["b_rgeo"]) if bj_row else None
    rgeo_hi = _f(bj_row["B_rgeo"]) if bj_row else None
    rpgeo = _f(bj_row["rpgeo"]) if bj_row else None
    rpgeo_lo = _f(bj_row["b_rpgeo"]) if bj_row else None
    rpgeo_hi = _f(bj_row["B_rpgeo"]) if bj_row else None

    def dist_to_mg(g_val: float | None, d_pc: float | None, ag_val: float = 0.0) -> float | None:
        if g_val is None or d_pc is None or d_pc <= 0:
            return None
        return g_val - 5.0 * (math.log10(d_pc) - 1.0) - ag_val

    ag = _f(primary.get("AG"))
    ebprp = _f(primary.get("E(BP-RP)"))
    if ag is None and paramp["rows"]:
        ag = _f(paramp["rows"][0].get("AG"))
        ebprp = _f(paramp["rows"][0].get("E(BP-RP)"))

    d_inv_plx = (1000.0 / plx) if (plx is not None and plx > 0) else None
    mg_raw_bj = dist_to_mg(gmag, rpgeo or rgeo or d_inv_plx, 0.0)
    mg_lo_bj = dist_to_mg(gmag, rpgeo_hi or rgeo_hi, 0.0)  # larger distance -> brighter (smaller M_G)
    mg_hi_bj = dist_to_mg(gmag, rpgeo_lo or rgeo_lo, 0.0)  # smaller distance -> fainter (larger M_G)
    mg_dered = dist_to_mg(gmag, rpgeo or rgeo or d_inv_plx, ag) if ag is not None else None
    bprp_dered = (bprp - ebprp) if (bprp is not None and ebprp is not None) else None

    # Neighbour & blend analysis
    neighbours = []
    for row in gaia_30["rows"][1:]:
        sep = _f(row.get("_r"))
        ng = _f(row.get("Gmag"))
        dmag = (ng - gmag) if (ng is not None and gmag is not None) else None
        flux_ratio = (10.0 ** (-0.4 * dmag)) if dmag is not None else None
        neighbours.append({
            "source_id": row.get("Source"),
            "sep_arcsec": round(sep, 3) if sep is not None else None,
            "Gmag": ng,
            "BP_RP": _f(row.get("BP-RP")),
            "delta_G_mag": round(dmag, 3) if dmag is not None else None,
            "flux_ratio_neighbour_to_target": round(flux_ratio, 4) if flux_ratio is not None else None,
            "within_ztf_2arcsec": bool(sep is not None and sep <= 2.0),
            "within_atlas_7arcsec": bool(sep is not None and sep <= 7.0),
            "within_asassn_17arcsec": bool(sep is not None and sep <= 17.0),
        })

    ztf_nbrs = []
    for z in ztf_objs_30:
        sep = _arcsec(R_RA, R_DEC, float(z["ra"]), float(z["dec"]))
        ztf_nbrs.append({
            "oid": f"ZTFDR-{z['oid']}",
            "filtercode": z["filtercode"],
            "sep_arcsec": round(sep, 3),
            "medianmag": round(float(z["medianmag"]), 3) if z.get("medianmag") is not None else None,
            "ngoodobs": int(z["ngoodobs"]) if z.get("ngoodobs") is not None else None,
        })
    ztf_nbrs.sort(key=lambda x: x["sep_arcsec"])

    # Write evidence files
    gaia_summary = {
        "computed_at": now_iso,
        "query_url": gaia_30["url"],
        "query_sha256": gaia_30["sha256"],
        "primary_source_id": src_id,
        "raw_primary_row": primary,
        "astrometry": {
            "epoch_gaia": 2016.0,
            "ra_icrs_2016": g_ra,
            "dec_icrs_2016": g_dec,
            "ra_j2000_linear": round(ra_j2000, 7),
            "dec_j2000_linear": round(dec_j2000, 7),
            "pmra_mas_yr": pmra,
            "pmde_mas_yr": pmde,
            "plx_mas": plx,
            "e_plx_mas": e_plx,
            "plx_snr": round(plx_snr, 2) if plx_snr is not None else None,
            "ruwe": ruwe,
            "nss": primary.get("NSS"),
            "ipdfmp": primary.get("IPDfmp"),
            "varflag": primary.get("VarFlag"),
        },
        "photometry": {"Gmag": gmag, "BPmag": bpmag, "RPmag": rpmag, "BP_RP": bprp},
        "ztf_crossmatch": {
            "ztf_r_oid": f"ZTFDR-{R_OID}",
            "ztf_g_oid": f"ZTFDR-{G_OID}",
            "sep_ztf_r_to_g_arcsec": round(sep_r_g, 4),
            "sep_ztf_r_to_gaia_2016_arcsec": round(sep_r_2016, 4),
            "sep_ztf_g_to_gaia_2016_arcsec": round(sep_g_2016, 4),
            "sep_ztf_r_to_gaia_2021_5_arcsec": round(sep_r_2021, 4),
            "sep_ztf_g_to_gaia_2021_5_arcsec": round(sep_g_2021, 4),
        },
    }
    (EVIDENCE_DIR / "gaia-dr3.json").write_text(json.dumps(gaia_summary, indent=2) + "\n", encoding="utf-8")

    astro_summary = {
        "computed_at": now_iso,
        "paramp_url": paramp["url"],
        "paramp_sha256": paramp["sha256"],
        "paramp_rows": paramp["rows"],
        "bailer_jones_2021_url": bj21["url"],
        "bailer_jones_2021_sha256": bj21["sha256"],
        "bailer_jones_2021_row": bj_row,
        "derived_distance_and_cmd": {
            "naive_inv_plx_pc": round(d_inv_plx, 1) if d_inv_plx else None,
            "bj21_rgeo_pc": rgeo,
            "bj21_rgeo_68pct_pc": [rgeo_lo, rgeo_hi],
            "bj21_rpgeo_pc": rpgeo,
            "bj21_rpgeo_68pct_pc": [rpgeo_lo, rpgeo_hi],
            "M_G_observed": round(mg_raw_bj, 3) if mg_raw_bj is not None else None,
            "M_G_observed_68pct": [round(mg_lo_bj, 3), round(mg_hi_bj, 3)] if (mg_lo_bj is not None and mg_hi_bj is not None) else None,
            "AG_gspphot": ag,
            "E_BPRP_gspphot": ebprp,
            "M_G_dereddened_gspphot": round(mg_dered, 3) if mg_dered is not None else None,
            "BP_RP_dereddened_gspphot": round(bprp_dered, 3) if bprp_dered is not None else None,
        },
    }
    (EVIDENCE_DIR / "astrophysical-params.json").write_text(json.dumps(astro_summary, indent=2) + "\n", encoding="utf-8")

    blend_summary = {
        "computed_at": now_iso,
        "gaia_30arcsec_total": gaia_30["n_rows"],
        "gaia_neighbours": neighbours,
        "counts_by_radius": {
            "gaia_within_2arcsec": sum(1 for n in neighbours if n["within_ztf_2arcsec"]),
            "gaia_within_7arcsec": sum(1 for n in neighbours if n["within_atlas_7arcsec"]),
            "gaia_within_17arcsec": sum(1 for n in neighbours if n["within_asassn_17arcsec"]),
        },
        "ztf_dr24_objects_30arcsec": ztf_nbrs,
    }
    (EVIDENCE_DIR / "neighbours-and-blend.json").write_text(json.dumps(blend_summary, indent=2) + "\n", encoding="utf-8")

    # Render Finding Chart & CMD
    render_finding_chart(R_RA, R_DEC, gaia_30["rows"], PLOTS_DIR / "finding_chart.svg")

    field_pts = []
    for row in cmd_field_q["rows"]:
        fp, fe, fg, fc = _f(row.get("Plx")), _f(row.get("e_Plx")), _f(row.get("Gmag")), _f(row.get("BP-RP"))
        if fp and fe and fe > 0 and fp / fe > 10.0 and fg is not None and fc is not None:
            fmg = fg - 5.0 * (math.log10(1000.0 / fp) - 1.0)
            field_pts.append((fc, fmg))

    target_cmd_pts = []
    if bprp is not None and mg_raw_bj is not None:
        target_cmd_pts.append({
            "bprp": bprp,
            "mg": mg_raw_bj,
            "mg_lo": mg_lo_bj,
            "mg_hi": mg_hi_bj,
            "color": "#dc2626",
            "label": f"Observed (BP-RP={bprp:.2f}, M_G={mg_raw_bj:.2f})",
        })
    if bprp_dered is not None and mg_dered is not None:
        target_cmd_pts.append({
            "bprp": bprp_dered,
            "mg": mg_dered,
            "mg_lo": None,
            "mg_hi": None,
            "color": "#2563eb",
            "label": f"Dereddened GSP-Phot ({bprp_dered:.2f}, {mg_dered:.2f})",
        })
    render_cmd(field_pts, target_cmd_pts, PLOTS_DIR / "gaia_cmd.svg")

    # Candidate file (still `unresolved` pending non-ZTF epoch photometry)
    cand = [{
        "id": f"ZTFDR-{R_OID}",
        "origin": "studies/2026-12-01-hats-exploratory-discovery",
        "exploratory": True,
        "history": [
            {
                "state": "flagged",
                "at": "2026-12-01T08:02:42Z",
                "recorded_by": "agent",
                "evidence": [{"kind": "computed", "source": "studies/2026-12-01-hats-exploratory-discovery/evidence/discovery_summary.json: r-band P=0.634616 d, log10_fap=-47.226"}],
            },
            {
                "state": "candidate",
                "at": "2026-12-01T08:02:42Z",
                "recorded_by": "agent",
                "evidence": [{"kind": "computed", "source": "studies/2026-12-01-hats-exploratory-discovery/candidates.json: passed pre-registered automatic checks"}],
            },
            {
                "state": "unresolved",
                "at": now_iso,
                "recorded_by": "agent",
                "evidence": [{
                    "kind": "external",
                    "source": (
                        f"Gaia DR3 {src_id}: G={gmag}, BP-RP={bprp}, Plx={plx}+/-{e_plx} mas (S/N={round(plx_snr,1) if plx_snr else None}), "
                        f"RUWE={ruwe}, sep(ZTF r/g -> Gaia 2021.5)={round(sep_r_2021,3)}\"/{round(sep_g_2021,3)}\", "
                        f"Gaia neighbours <=2\": {blend_summary['counts_by_radius']['gaia_within_2arcsec']}. "
                        "Remains unresolved pending non-ZTF epoch photometry."
                    ),
                    "url": gaia_30["url"],
                }],
            },
        ],
    }]
    (STUDY_DIR / "candidates.json").write_text(json.dumps(cand, indent=2) + "\n", encoding="utf-8")
    assert C.problems(cand) == []

    print(f"=== GAIA DR3 PRIMARY MATCH ===")
    print(f"Source={src_id} RA2016={g_ra} DE2016={g_dec} J2000=({ra_j2000:.6f}, {dec_j2000:.6f})")
    print(f"Plx={plx}+/-{e_plx} mas (S/N={plx_snr:.2f} if plx_snr else None) PM=({pmra}, {pmde}) mas/yr RUWE={ruwe} NSS={primary.get('NSS')} IPDfmp={primary.get('IPDfmp')} VarFlag={primary.get('VarFlag')}")
    print(f"G={gmag} BP={bpmag} RP={rpmag} BP-RP={bprp}")
    print(f"ZTF sep: r-g={sep_r_g:.4f}\" r-Gaia(2016)={sep_r_2016:.4f}\" r-Gaia(2021.5)={sep_r_2021:.4f}\"")
    print(f"GSP-Phot primary: Teff={primary.get('Teff')} logg={primary.get('logg')} [Fe/H]={primary.get('[Fe/H]')} Dist={primary.get('Dist')} AG={ag} E(BP-RP)={ebprp}")
    print(f"Paramp rows: {paramp['rows']}")
    print(f"BJ21: rgeo={rgeo} [{rgeo_lo}, {rgeo_hi}] pc, rpgeo={rpgeo} [{rpgeo_lo}, {rpgeo_hi}] pc")
    print(f"CMD: M_G(obs)={mg_raw_bj} [{mg_lo_bj}, {mg_hi_bj}], M_G(dered)={mg_dered}, BP-RP(dered)={bprp_dered}, field_stars={len(field_pts)}")
    print(f"Neighbours: <=2\"={blend_summary['counts_by_radius']['gaia_within_2arcsec']}, <=7\"={blend_summary['counts_by_radius']['gaia_within_7arcsec']}, <=17\"={blend_summary['counts_by_radius']['gaia_within_17arcsec']}, total<=30\"={len(neighbours)}")
    for n in neighbours[:5]:
        print("  nbr:", n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
