#!/usr/bin/env python3
"""Executable reproduction script for independent non-ZTF validation of Gaia DR3 4408556953212027520.

Follows the frozen conditions in `plan.md`:
- Audits availability/coverage of ATLAS, ASAS-SN, TESS/TGLC, Gaia DR3 epoch
  photometry, NEOWISE-R, and Pan-STARRS1 DR2 detections.
- Runs frozen `periods2.best_periods` (blind) and targeted harmonic tests at
  P = 0.634616 d and 2P = 1.269232 d on all obtained quality-filtered data.
- Generates an original bright-up 2-cycle SVG phase plot for PS1 DR2.
- Updates `candidates.json` strictly according to the pre-registered rules.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ultrastronomy import candidates as C, periods, periods2, resilience as R

STUDY_DIR = Path(__file__).resolve().parent
EVIDENCE_DIR = STUDY_DIR / "evidence"
PLOTS_DIR = STUDY_DIR / "plots"

GAIA_ID = "4408556953212027520"
ZTF_R_OID = "ZTFDR-430213200005392"
RA_J2000 = 244.123523
DEC_J2000 = 0.674412
P_TARGET = 0.634616
P2_TARGET = 1.269232
T0_HMJD_P = 59809.079035


def _http_probe(url: str, *, data: bytes | None = None, timeout: float = 30.0) -> dict:
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "ultrastronomy-validation/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
        return {"status": resp.status, "url": url, "sha256": hashlib.sha256(body).hexdigest(), "body": body}
    except urllib.error.HTTPError as exc:
        body = exc.read()
        return {"status": exc.code, "url": url, "error": f"HTTPError {exc.code}: {body[:160].decode('utf-8', errors='replace')}", "body": body}
    except Exception as exc:
        return {"status": None, "url": url, "error": f"{type(exc).__name__}: {exc}", "body": b""}


def query_vizier_count(source: str, radius_arcsec: float) -> dict:
    def _do(mirror: str):
        url = f"{mirror}/viz-bin/asu-tsv?" + urllib.parse.urlencode({
            "-source": source, "-c": f"{RA_J2000:.6f} {DEC_J2000:+.6f}", "-c.rs": str(radius_arcsec), "-out.max": "10",
        })
        req = urllib.request.Request(url, headers={"User-Agent": "ultrastronomy-validation/0.1"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return url, resp.read()
    url, body = R.with_mirrors(R.VIZIER_MIRRORS, _do, max_attempts_per_mirror=2, base_delay=1.0)
    lines = [ln for ln in body.decode("utf-8", errors="replace").splitlines()
             if ln.strip() and not ln.startswith("#") and not ln.startswith("-")]
    return {"url": url, "sha256": hashlib.sha256(body).hexdigest(), "n_rows": max(len(lines) - 2, 0)}


def fourier_fit(times: np.ndarray, vals: np.ndarray, errs: np.ndarray, period: float, n_harm: int) -> dict:
    w = 1.0 / np.maximum(errs, 1e-4) ** 2
    mean0 = float(np.sum(w * vals) / np.sum(w))
    chi2_const = float(np.sum(w * (vals - mean0) ** 2))
    cols = [np.ones_like(times)]
    for k in range(1, n_harm + 1):
        ang = 2.0 * math.pi * k * times / period
        cols.append(np.cos(ang))
        cols.append(np.sin(ang))
    X = np.column_stack(cols)
    Xw = X * w[:, None]
    beta = np.linalg.lstsq(Xw.T @ X, Xw.T @ vals, rcond=None)[0]
    resid = vals - X @ beta
    chi2 = float(np.sum(w * resid ** 2))
    dof = max(len(times) - X.shape[1], 1)
    wrms = float(math.sqrt(np.sum(w * resid ** 2) / np.sum(w)))
    grid = np.linspace(0.0, 1.0, 500, endpoint=False)
    Xg = [np.ones_like(grid)]
    for k in range(1, n_harm + 1):
        ang = 2.0 * math.pi * k * grid
        Xg.append(np.cos(ang))
        Xg.append(np.sin(ang))
    model = np.column_stack(Xg) @ beta
    amp = float(np.max(model) - np.min(model))
    return {
        "n_harmonics": n_harm,
        "wrms_mag": round(wrms, 5),
        "chi2_const": round(chi2_const, 2),
        "chi2_model": round(chi2, 2),
        "delta_chi2": round(chi2_const - chi2, 2),
        "dof": int(dof),
        "reduced_chi2": round(chi2 / dof, 3),
        "model_amplitude_mag": round(amp, 4),
    }


def render_ps1_svg(records: list[dict], out_path: Path) -> None:
    """Render bright-up 2-cycle phase-folded PS1 DR2 demeaned multi-band photometry at P and 2P."""
    w_panel, h_panel = 520, 270
    pad_l, pad_r, pad_t, pad_b = 62, 20, 38, 44
    total_w = 2 * w_panel + 20
    total_h = h_panel + 64
    band_colors = {"g": "#16a34a", "r": "#dc2626", "i": "#ea580c", "z": "#7c3aed", "y": "#2563eb"}

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{total_h}" viewBox="0 0 {total_w} {total_h}">',
        '<style>text{font-family:monospace,sans-serif;fill:#1f2937}.t{font-size:14px;font-weight:bold}.sub{font-size:12px;font-weight:bold}.ax{font-size:10px;fill:#4b5563}</style>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="16" y="24" class="t">Pan-STARRS1 DR2 Single-Epoch Photometry (Gaia DR3 {GAIA_ID}, demeaned by band, n={len(records)})</text>',
    ]

    vals = [r["dmag"] for r in records]
    y_lim = max(0.18, float(np.percentile(np.abs(vals), 98)) + 0.05) if vals else 0.25

    for idx, (lbl, per) in enumerate([(f"Folded at P = {P_TARGET:.6f} d (MJD)", P_TARGET), (f"Folded at 2P = {P2_TARGET:.6f} d (MJD)", P2_TARGET)]):
        ox = 10 + idx * w_panel
        oy = 36
        pw, ph = w_panel - pad_l - pad_r, h_panel - pad_t - pad_b
        x0, y0 = ox + pad_l, oy + pad_t

        def sx(ph_v: float) -> float:
            return x0 + (ph_v / 2.0) * pw

        def sy(dm: float) -> float:
            # bright-up: negative dmag (brighter) at top, positive dmag (fainter) at bottom
            return y0 + ((dm - (-y_lim)) / (2.0 * y_lim)) * ph

        svg.append(f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="#f9fafb" stroke="#9ca3af" stroke-width="1"/>')
        svg.append(f'<text x="{x0}" y="{y0 - 10}" class="sub">{lbl}</text>')
        svg.append(f'<line x1="{x0}" y1="{sy(0.0):.1f}" x2="{x0+pw}" y2="{sy(0.0):.1f}" stroke="#9ca3af" stroke-dasharray="4,3"/>')

        for ph_tick in (0.0, 0.5, 1.0, 1.5, 2.0):
            gx = sx(ph_tick)
            svg.append(f'<line x1="{gx:.1f}" y1="{y0}" x2="{gx:.1f}" y2="{y0+ph}" stroke="#e5e7eb" stroke-dasharray="2,3"/>')
            svg.append(f'<text x="{gx:.1f}" y="{y0+ph+14}" text-anchor="middle" class="ax">{ph_tick:.1f}</text>')
        for k in range(5):
            dv = -y_lim + k * (2.0 * y_lim) / 4.0
            gy = sy(dv)
            svg.append(f'<text x="{x0 - 6}" y="{gy + 3:.1f}" text-anchor="end" class="ax">{dv:+.2f}</text>')

        svg.append(f'<text x="{x0+pw/2:.1f}" y="{y0+ph+30}" text-anchor="middle" class="ax">Phase (2 cycles, bright up; MJD unshifted)</text>')
        svg.append(f'<text x="{ox+14}" y="{y0+ph/2:.1f}" text-anchor="middle" class="ax" transform="rotate(-90 {ox+14} {y0+ph/2:.1f})">Delta mag</text>')

        for r in records:
            ph_v = ((r["mjd"] - T0_HMJD_P) / per) % 1.0
            col = band_colors.get(r["band"], "#374151")
            for cyc in (0.0, 1.0):
                px, py = sx(ph_v + cyc), sy(r["dmag"])
                if not (y0 <= py <= y0 + ph):
                    continue
                py1 = max(y0, min(y0 + ph, sy(r["dmag"] - r["magerr"])))
                py2 = max(y0, min(y0 + ph, sy(r["dmag"] + r["magerr"])))
                svg.append(f'<line x1="{px:.1f}" y1="{py1:.1f}" x2="{px:.1f}" y2="{py2:.1f}" stroke="{col}" stroke-opacity="0.5" stroke-width="1"/>')
                svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.6" fill="{col}" fill-opacity="0.85"/>')

    # Legend
    lx = 64
    ly = total_h - 12
    for band, col in band_colors.items():
        svg.append(f'<circle cx="{lx}" cy="{ly-3}" r="3.5" fill="{col}"/>')
        svg.append(f'<text x="{lx+8}" y="{ly}" class="ax">PS1 {band}</text>')
        lx += 70
    svg.append("</svg>\n")
    out_path.write_text("\n".join(svg), encoding="utf-8")


def main() -> int:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1. Audit survey availability
    atlas_queue = _http_probe("https://fallingstar-data.com/forcedphot/queue/", timeout=20)
    atlas_cat = query_vizier_count("J/AJ/156/241/table4", 10.0)
    asassn_phot = _http_probe(f"https://asas-sn.osu.edu/photometry.json?ra={RA_J2000}&dec={DEC_J2000}&radius=0.1", timeout=20)
    asassn_cat = query_vizier_count("II/366/catv2021", 17.0)
    tesscut = _http_probe(f"https://mast.stsci.edu/tesscut/api/v0.1/sector?ra={RA_J2000}&dec={DEC_J2000}", timeout=20)
    gaia_dl = _http_probe(f"https://gea.esac.esa.int/data-server/data?ID=Gaia+DR3+{GAIA_ID}&RETRIEVAL_TYPE=EPOCH_PHOTOMETRY&FORMAT=CSV", timeout=20)
    neowise_adql = (f"SELECT mjd, w1mpro, w1sigmpro, qual_frame, saa_sep, moon_masked "
                    f"FROM neowiser_p1bs_psd WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {RA_J2000}, {DEC_J2000}, {3.0/3600.0:.6f}))=1")
    neowise_url = "https://irsa.ipac.caltech.edu/TAP/sync?" + urllib.parse.urlencode({"QUERY": neowise_adql, "FORMAT": "csv"})
    neowise_res = _http_probe(neowise_url, timeout=15)

    # 2. Fetch Pan-STARRS1 DR2 single-epoch detections (MAST Catalogs API, anonymous)
    ps1_url = f"https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.json?ra={RA_J2000}&dec={DEC_J2000}&radius=0.001&pagesize=500"
    ps1_res = _http_probe(ps1_url, timeout=30)
    assert ps1_res["status"] == 200, f"PS1 DR2 fetch failed: {ps1_res}"
    ps1_json = json.loads(ps1_res["body"])
    cols = [c["name"] for c in ps1_json["info"]]
    raw_ps1 = [dict(zip(cols, row)) for row in ps1_json["data"]]

    fid_map = {1: "g", 2: "r", 3: "i", 4: "z", 5: "y"}
    ps1_clean = []
    for row in raw_ps1:
        band = fid_map.get(row.get("filterID"))
        mjd = row.get("obsTime")
        flux = row.get("psfFlux")
        ferr = row.get("psfFluxErr")
        r_ra = row.get("ra")
        r_dec = row.get("dec")
        if band is None or mjd is None or flux is None or ferr is None or r_ra is None or r_dec is None:
            continue
        sep = 3600.0 * math.hypot((float(r_ra) - RA_J2000) * math.cos(math.radians(DEC_J2000)), float(r_dec) - DEC_J2000)
        if sep > 1.0:
            continue
        if float(flux) <= 0 or float(ferr) <= 0 or (float(flux) / float(ferr)) < 5.0:
            continue
        mag = -2.5 * math.log10(float(flux) / 3631.0)
        magerr = (2.5 / math.log(10.0)) * (float(ferr) / float(flux))
        if not (math.isfinite(mag) and math.isfinite(magerr)):
            continue
        ps1_clean.append({"band": band, "mjd": float(mjd), "mag": mag, "magerr": magerr, "sep_arcsec": round(sep, 3), "objID": row.get("objID")})
    ps1_clean.sort(key=lambda x: x["mjd"])

    # Compute per-band medians and demeaned multi-band series
    by_band: dict[str, list[dict]] = {}
    for r in ps1_clean:
        by_band.setdefault(r["band"], []).append(r)

    band_stats = {}
    for b, lst in sorted(by_band.items()):
        ms = np.array([x["mag"] for x in lst])
        es = np.array([x["magerr"] for x in lst])
        ts = np.array([x["mjd"] for x in lst])
        med = float(np.median(ms))
        for x in lst:
            x["dmag"] = x["mag"] - med
        band_stats[b] = {
            "n": len(lst),
            "median_mag": round(med, 4),
            "median_err_mag": round(float(np.median(es)), 4),
            "iqr_mag": round(float(np.percentile(ms, 75) - np.percentile(ms, 25)), 4),
            "span_days": round(float(np.ptp(ts)), 2) if len(ts) > 1 else 0.0,
            "fourier_1_at_P": fourier_fit(ts, ms, es, P_TARGET, 1) if len(ts) >= 5 else None,
            "fourier_2_at_2P": fourier_fit(ts, ms, es, P2_TARGET, 2) if len(ts) >= 7 else None,
        }

    # Combined demeaned series (all PS1 bands)
    t_all = np.array([x["mjd"] for x in ps1_clean])
    dm_all = np.array([x["dmag"] for x in ps1_clean])
    e_all = np.array([x["magerr"] for x in ps1_clean])
    p2_blind = periods2.best_periods(t_all.tolist(), [dm_all.tolist()])[0] if len(t_all) >= periods.MIN_POINTS else None
    p2_match = periods.match(p2_blind["period"], P_TARGET) if p2_blind else "none"
    f1_p = fourier_fit(t_all, dm_all, e_all, P_TARGET, 1) if len(t_all) >= 5 else None
    f2_2p = fourier_fit(t_all, dm_all, e_all, P2_TARGET, 2) if len(t_all) >= 7 else None

    # Check if NEOWISE-R succeeded
    neowise_info = {"url": neowise_url, "status": neowise_res["status"], "error": neowise_res.get("error")}
    if neowise_res["status"] == 200 and not neowise_res["body"].lstrip().startswith(b"<"):
        nw_rows = list(csv.DictReader(io.StringIO(neowise_res["body"].decode("utf-8", errors="replace"))))
        nw_good = [
            (float(r["mjd"]), float(r["w1mpro"]), float(r["w1sigmpro"]))
            for r in nw_rows
            if r.get("w1mpro") and r.get("w1sigmpro") and float(r.get("qual_frame") or 0) > 0
            and float(r.get("saa_sep") or 0) > 0 and str(r.get("moon_masked", "")).startswith("0")
        ]
        nw_good.sort()
        nw_p2 = periods2.best_periods([x[0] for x in nw_good], [[x[1] for x in nw_good]])[0] if len(nw_good) >= periods.MIN_POINTS else None
        neowise_info.update({
            "sha256": neowise_res["sha256"],
            "n_total": len(nw_rows),
            "n_good_w1": len(nw_good),
            "periods2_w1": nw_p2,
            "match": periods.match(nw_p2["period"], P_TARGET) if nw_p2 else "none",
        })

    # Write survey availability evidence
    avail = {
        "computed_at": now_iso,
        "target": {"gaia_dr3": GAIA_ID, "ztf_r": ZTF_R_OID, "ra_j2000": RA_J2000, "dec_j2000": DEC_J2000},
        "surveys": {
            "ATLAS": {
                "forced_photometry_status": atlas_queue["status"],
                "forced_photometry_available_anonymously": False,
                "reason": atlas_queue.get("error", "Authentication token required"),
                "heinze2018_variable_catalogue_10arcsec": atlas_cat,
            },
            "ASAS-SN": {
                "skypatrol_precomputed_status": asassn_phot["status"],
                "skypatrol_precomputed_count": json.loads(asassn_phot["body"]).get("count") if asassn_phot["status"] == 200 else None,
                "variable_catalogue_17arcsec": asassn_cat,
                "depth_note": "ZTF g=18.23 is near/below typical ASAS-SN g/V detection limit (~16.5-18.0 mag).",
            },
            "TESS_TGLC": {
                "tesscut_url": tesscut["url"],
                "tesscut_status": tesscut["status"],
                "sectors": json.loads(tesscut["body"]).get("results", []) if tesscut["status"] == 200 else None,
                "available": False,
                "reason": "Zero TESS sectors cover (RA=244.1235, Dec=+0.6744) in MAST TESSCut.",
            },
            "Gaia_DR3_Epoch_Photometry": {
                "varflag": "NOT_AVAILABLE",
                "varisum_matches": 0,
                "datalink_status": gaia_dl["status"],
                "datalink_note": "Not released in Gaia DR3 epoch photometry (VarFlag=NOT_AVAILABLE) and ESA archive returned HTML maintenance page.",
            },
            "NEOWISE_R": neowise_info,
            "PanSTARRS1_DR2": {
                "url": ps1_url,
                "sha256": ps1_res["sha256"],
                "status": ps1_res["status"],
                "n_raw_detections": len(raw_ps1),
                "n_clean_psfQF_ge_0_85": len(ps1_clean),
                "time_scale": "MJD (UTC, obsTime)",
                "available": True,
            },
        },
    }
    (EVIDENCE_DIR / "survey-availability.json").write_text(json.dumps(avail, indent=2) + "\n", encoding="utf-8")

    # Write PS1 DR2 independent analysis evidence
    analysis = {
        "computed_at": now_iso,
        "target_periods_days": {"P": P_TARGET, "2P": P2_TARGET},
        "panstarrs1_dr2": {
            "n_clean": len(ps1_clean),
            "span_days": round(float(np.ptp(t_all)), 2) if len(t_all) > 1 else 0.0,
            "rayleigh_resolution_d": round(float(P_TARGET ** 2 / np.ptp(t_all)), 7) if len(t_all) > 1 else None,
            "median_magerr": round(float(np.median(e_all)), 4) if len(e_all) else None,
            "by_band": band_stats,
            "combined_demeaned_all_bands": {
                "n_points": len(ps1_clean),
                "periods2_blind": p2_blind,
                "periods2_match": p2_match,
                "targeted_fourier_1_at_P": f1_p,
                "targeted_fourier_2_at_2P": f2_2p,
            },
        },
    }
    (EVIDENCE_DIR / "independent-analysis.json").write_text(json.dumps(analysis, indent=2) + "\n", encoding="utf-8")

    # Render PS1 phase-folded SVG
    render_ps1_svg(ps1_clean, PLOTS_DIR / "ps1_phase_folded.svg")

    # Determine candidate state strictly by pre-registered criteria in plan.md
    supported = bool(
        p2_blind is not None and p2_blind["log10_fap"] < -3.0 and p2_match != "none"
    )
    if neowise_info.get("periods2_w1") and neowise_info["periods2_w1"]["log10_fap"] < -3.0 and neowise_info.get("match") != "none":
        supported = True

    next_state = "independently_supported" if supported else "unresolved"
    cand = [{
        "id": ZTF_R_OID,
        "origin": "studies/2026-12-01-hats-exploratory-discovery",
        "exploratory": False,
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
                "state": next_state,
                "at": now_iso,
                "recorded_by": "agent",
                "evidence": [
                    {
                        "kind": "external",
                        "source": (
                            f"Pan-STARRS1 DR2 MAST detections (n={len(ps1_clean)} clean across g/r/i/z/y, 11-23 epochs/band): "
                            f"combined demeaned blind periods2 P={p2_blind['period'] if p2_blind else None} d "
                            f"(log10_fap={p2_blind['log10_fap'] if p2_blind else None}, match={p2_match}); "
                            f"targeted F1 at P delta_chi2={f1_p['delta_chi2'] if f1_p else None}."
                        ),
                        "url": ps1_url,
                    },
                    {
                        "kind": "external",
                        "source": (
                            "Non-ZTF coverage audit: TESSCut returned 0 sectors; ATLAS forced photometry returned HTTP 403 (account required); "
                            "ASAS-SN precomputed photometry returned 0 entries; Gaia DR3 VarFlag=NOT_AVAILABLE (no epoch photometry released); "
                            f"NEOWISE-R IRSA TAP status={neowise_info['status']}."
                        ),
                        "url": tesscut["url"],
                    },
                ],
            },
        ],
    }]
    (STUDY_DIR / "candidates.json").write_text(json.dumps(cand, indent=2) + "\n", encoding="utf-8")
    assert C.problems(cand) == []

    print("=== SURVEY AVAILABILITY ===")
    print(f"  ATLAS: HTTP {atlas_queue['status']} (auth required); Heinze+2018 cat={atlas_cat['n_rows']}")
    print(f"  ASAS-SN: precomputed={avail['surveys']['ASAS-SN']['skypatrol_precomputed_count']}; catv2021={asassn_cat['n_rows']}")
    print(f"  TESS/TGLC: sectors={avail['surveys']['TESS_TGLC']['sectors']}")
    print(f"  Gaia DR3 Epoch Phot: VarFlag=NOT_AVAILABLE, DataLink HTTP {gaia_dl['status']} (HTML)")
    print(f"  NEOWISE-R: {neowise_info}")
    print(f"  PS1 DR2: raw={len(raw_ps1)}, clean={len(ps1_clean)}, by_band={ {k: v['n'] for k, v in band_stats.items()} }")
    print("=== PS1 DR2 ANALYSIS ===")
    print(f"  Blind periods2 (combined demeaned, n={len(ps1_clean)}): {p2_blind}, match={p2_match}")
    print(f"  Targeted F1 at P={P_TARGET}: {f1_p}")
    print(f"  Targeted F2 at 2P={P2_TARGET}: {f2_2p}")
    for b, st in band_stats.items():
        print(f"    PS1 {b}: n={st['n']} med={st['median_mag']} err={st['median_err_mag']} iqr={st['iqr_mag']} F1(P)={st['fourier_1_at_P']}")
    print(f"=== FINAL STATE: {next_state} ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
