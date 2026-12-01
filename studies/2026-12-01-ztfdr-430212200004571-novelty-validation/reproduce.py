#!/usr/bin/env python3
"""Deep validation script for zero-prior novelty candidate Gaia DR3 4409339564973024000 (ZTFDR-430212200004571)."""

from __future__ import annotations

import hashlib
import io
import json
import math
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

# Import periods2 from repo src
import sys
REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))
from ultrastronomy import periods2

STUDY_DIR = Path(__file__).resolve().parent
EVIDENCE_DIR = STUDY_DIR / "evidence"
PLOTS_DIR = STUDY_DIR / "plots"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
PLOTS_DIR.mkdir(parents=True, exist_ok=True)

GAIA_ID = "4409339564973024000"
R_OID = 430212200004571
G_OID = 430112200003160
RA_2016 = 238.40140650
DEC_2016 = -1.24458460
PM_RA = -24.639
PM_DEC = 1.012
UNTIL_HMJD = 61041.0
HMJD_TO_HJD = 2400000.5

HATS_PARQUET = Path(
    os.environ.get(
        "ULTRA_ZTF_PARQUET",
        "/home/yuiseki/Workspaces/data/ultrastronomy/hats/ztf_dr24/lc/dataset/Norder=5/Dir=0/Npix=7832/part0.snappy.parquet",
    )
)
USER_AGENT = "ultrastronomy-novelty-validation/1.0 (https://github.com/yuiseki/ultrastronomy)"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def propagate_j2000() -> dict[str, Any]:
    dt = 2000.0 - 2016.0
    cos_dec = math.cos(math.radians(DEC_2016))
    dra_as = (PM_RA * dt) / 1000.0
    ddec_as = (PM_DEC * dt) / 1000.0
    ra = RA_2016 + (dra_as / 3600.0) / cos_dec
    dec = DEC_2016 + (ddec_as / 3600.0)
    ra_h = ra / 15.0
    rh = int(ra_h); rm = int((ra_h - rh) * 60); rs = ((ra_h - rh) * 60 - rm) * 60
    sign = "+" if dec >= 0 else "-"
    da = abs(dec); dd = int(da); dm = int((da - dd) * 60); ds = ((da - dd) * 60 - dm) * 60
    return {
        "ra_deg": round(ra, 8),
        "dec_deg": round(dec, 8),
        "ra_hms": f"{rh:02d} {rm:02d} {rs:06.3f}",
        "dec_dms": f"{sign}{dd:02d} {dm:02d} {ds:05.2f}",
        "shift_arcsec": round(math.hypot(dra_as, ddec_as), 4),
    }


def http_get(url: str, timeout: int = 30) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    ts = utc_now()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return {"ok": True, "status": r.status, "url": url, "checked_at": ts, "body": r.read().decode("utf-8", errors="replace"), "error": None}
    except urllib.error.HTTPError as e:
        return {"ok": False, "status": e.code, "url": url, "checked_at": ts, "body": "", "error": f"HTTPError {e.code}"}
    except Exception as e:
        return {"ok": False, "status": None, "url": url, "checked_at": ts, "body": "", "error": f"{type(e).__name__}: {e}"}


def parse_vizier_tsv(text: str) -> list[dict[str, str]]:
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]
    if len(lines) < 3:
        return []
    header = [h.strip() for h in lines[0].split("\t")]
    start_idx = 3 if len(lines) >= 3 and set(lines[2].replace("\t", "").strip()) <= {"-"} else 1
    rows = []
    for ln in lines[start_idx:]:
        if ln.startswith("#") or not ln.strip():
            continue
        parts = [p.strip() for p in ln.split("\t")]
        if len(parts) < len(header):
            parts.extend([""] * (len(header) - len(parts)))
        rows.append(dict(zip(header, parts[: len(header)])))
    return rows


def vizier_query(source: str, ra: float, dec: float, rad: float, cols: str = "**") -> dict[str, Any]:
    params = urllib.parse.urlencode({"-source": source, "-c": f"{ra:.7f}{dec:+.7f}", "-c.rs": f"{rad}", "-out.max": "20", "-out.add": "_r", "-out": cols})
    url = f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?{params}"
    r = http_get(url, timeout=30)
    rows = parse_vizier_tsv(r["body"]) if r["ok"] else []
    return {"catalogue": source, "radius_arcsec": rad, "ok": r["ok"], "checked_at": r["checked_at"], "n": len(rows), "rows": rows[:10], "error": r["error"], "url": url}


def load_ztf_and_comparisons() -> tuple[dict[str, dict[str, np.ndarray]], list[dict[str, Any]]]:
    con = duckdb.connect(":memory:")
    con.execute("SET threads=4; SET memory_limit='4GB';")
    # Target r & g
    rows = con.execute(
        f"SELECT objectid, lightcurve.hmjd, lightcurve.mag, lightcurve.magerr, lightcurve.catflags "
        f"FROM read_parquet('{HATS_PARQUET}') WHERE objectid IN ({R_OID}, {G_OID})"
    ).fetchall()
    target: dict[str, dict[str, np.ndarray]] = {}
    for oid, hmjd, mag, magerr, cf in rows:
        band = "r" if int(oid) == R_OID else "g"
        ts, ms, es = [], [], []
        for t, m, e, c in zip(hmjd, mag, magerr, cf):
            if t is None or m is None or e is None or c is None or int(c) != 0:
                continue
            tf, mf, ef = float(t), float(m), float(e)
            if tf < UNTIL_HMJD and math.isfinite(tf) and math.isfinite(mf) and math.isfinite(ef):
                ts.append(tf); ms.append(mf); es.append(ef)
        idx = np.argsort(ts)
        target[band] = {"hmjd": np.array(ts)[idx], "hjd": np.array(ts)[idx] + HMJD_TO_HJD, "mag": np.array(ms)[idx], "err": np.array(es)[idx]}

    # 5 nearby same-field comparison stars (r in 16.6..17.8, n >= 350, 30" < sep < 5')
    comp_rows = con.execute(
        f"SELECT objectid, objra, objdec, lightcurve.hmjd, lightcurve.mag, lightcurve.magerr, lightcurve.catflags "
        f"FROM read_parquet('{HATS_PARQUET}') "
        f"WHERE filterid = 2 AND objectid != {R_OID} AND nepochs >= 350 "
        f"AND objra BETWEEN {RA_2016 - 0.08} AND {RA_2016 + 0.08} "
        f"AND objdec BETWEEN {DEC_2016 - 0.08} AND {DEC_2016 + 0.08} "
        f"LIMIT 80"
    ).fetchall()
    comps = []
    for oid, ra, dec, hmjd, mag, magerr, cf in comp_rows:
        sep = math.hypot((ra - RA_2016) * math.cos(math.radians(DEC_2016)), dec - DEC_2016) * 3600.0
        if sep < 30.0:
            continue
        ts, ms, es = [], [], []
        for t, m, e, c in zip(hmjd, mag, magerr, cf):
            if t is None or m is None or e is None or c is None or int(c) != 0:
                continue
            tf, mf, ef = float(t), float(m), float(e)
            if tf < UNTIL_HMJD and math.isfinite(tf) and math.isfinite(mf) and math.isfinite(ef):
                ts.append(tf); ms.append(mf); es.append(ef)
        if len(ts) < 350:
            continue
        med = float(np.median(ms))
        if not (16.6 <= med <= 17.8):
            continue
        comps.append({"oid": int(oid), "ra": float(ra), "dec": float(dec), "sep_arcsec": round(sep, 1), "n": len(ts), "med": round(med, 4), "hmjd": np.array(ts), "mag": np.array(ms), "err": np.array(es)})
        if len(comps) >= 5:
            break
    return target, comps


def fit_fourier(t: np.ndarray, m: np.ndarray, e: np.ndarray, period: float, t_ref: float, n_harm: int = 2) -> dict[str, Any]:
    w = 1.0 / np.maximum(e, 0.005) ** 2
    dt = t - t_ref
    cols = [np.ones_like(dt)]
    for k in range(1, n_harm + 1):
        ang = 2.0 * math.pi * k * dt / period
        cols.extend([np.cos(ang), np.sin(ang)])
    X = np.column_stack(cols)
    beta = np.linalg.lstsq(X * w[:, None], m * w, rcond=None)[0]
    pred = X @ beta
    chi2 = float(np.sum(((m - pred) / np.maximum(e, 0.005)) ** 2))
    dof = max(len(m) - len(beta), 1)
    grid = np.linspace(0.0, 1.0, 2001, endpoint=False)
    G = [np.ones_like(grid)]
    for k in range(1, n_harm + 1):
        ang = 2.0 * math.pi * k * grid
        G.extend([np.cos(ang), np.sin(ang)])
    mg = np.column_stack(G) @ beta
    i_min = int(np.argmax(mg))
    i_max = int(np.argmin(mg))
    return {
        "mean": round(float(beta[0]), 4),
        "mag_max_bright": round(float(mg[i_max]), 4),
        "mag_min_faint": round(float(mg[i_min]), 4),
        "ptp_amp": round(float(mg[i_min] - mg[i_max]), 4),
        "ph_min": float(grid[i_min]),
        "t0_min": float(t_ref + grid[i_min] * period),
        "chi2_red": round(chi2 / dof, 3),
        "grid": grid,
        "model": mg,
    }


def fetch_cutouts_and_render_fc(ra_j2000: float, dec_j2000: float) -> dict[str, Any]:
    ls_url = f"https://www.legacysurvey.org/viewer/jpeg-cutout?ra={ra_j2000:.6f}&dec={dec_j2000:.6f}&size=360&layer=ls-dr10&pixscale=0.5"
    ls_b = urllib.request.urlopen(urllib.request.Request(ls_url, headers={"User-Agent": USER_AGENT}), timeout=30).read()
    ls_img = Image.open(io.BytesIO(ls_b)).convert("RGB")

    fn_url = f"https://ps1images.stsci.edu/cgi-bin/ps1filenames.py?ra={ra_j2000:.6f}&dec={dec_j2000:.6f}&filters=gri"
    fn_txt = urllib.request.urlopen(urllib.request.Request(fn_url, headers={"User-Agent": USER_AGENT}), timeout=30).read().decode()
    ff = {ln.split()[4]: ln.split()[7] for ln in fn_txt.splitlines()[1:] if len(ln.split()) >= 8}
    ps1_url = "https://ps1images.stsci.edu/cgi-bin/fitscut.cgi?" + urllib.parse.urlencode(
        {"ra": f"{ra_j2000:.6f}", "dec": f"{dec_j2000:.6f}", "size": "240", "format": "jpg", "red": ff["i"], "green": ff["r"], "blue": ff["g"]}
    )
    ps1_b = urllib.request.urlopen(urllib.request.Request(ps1_url, headers={"User-Agent": USER_AGENT}), timeout=30).read()
    ps1_img = Image.open(io.BytesIO(ps1_b)).convert("RGB")

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 6.2), dpi=180)
    fig.patch.set_facecolor("white")

    # Left: Legacy DR10 3'x3'
    ax0 = axes[0]
    ax0.imshow(ls_img, origin="upper")
    cx, cy = 180.0, 180.0
    for d1, d2, e1, e2 in [(8, 22, 0, 0), (-22, -8, 0, 0), (0, 0, 8, 22), (0, 0, -22, -8)]:
        ax0.plot([cx + d1, cx + d2], [cy + e1, cy + e2], color="#00ff88", lw=1.6)
    ax0.text(cx + 14, cy - 16, f"Target\nGaia DR3\n{GAIA_ID}", color="#00ff88", fontsize=8.5, fontweight="bold",
             bbox=dict(facecolor="black", alpha=0.6, edgecolor="none", pad=2))
    ax0.plot([25, 85], [335, 335], color="white", lw=2.5)
    ax0.text(55, 326, '30"', color="white", fontsize=9, ha="center", fontweight="bold")
    ax0.annotate("", xy=(325, 290), xytext=(325, 335), arrowprops=dict(arrowstyle="->", color="white", lw=1.8))
    ax0.text(325, 282, "N", color="white", fontsize=9.5, ha="center", fontweight="bold")
    ax0.annotate("", xy=(280, 335), xytext=(325, 335), arrowprops=dict(arrowstyle="->", color="white", lw=1.8))
    ax0.text(272, 338, "E", color="white", fontsize=9.5, ha="right", fontweight="bold")
    ax0.set_title("DESI Legacy Surveys DR10 (3' × 3', 0.5\"/px)", fontsize=11, fontweight="bold")
    ax0.set_xticks([]); ax0.set_yticks([])

    # Right: PS1 gri 1'x1'
    ax1 = axes[1]
    ax1.imshow(ps1_img, origin="upper")
    cx1, cy1 = 120.0, 120.0
    for d1, d2, e1, e2 in [(10, 26, 0, 0), (-26, -10, 0, 0), (0, 0, 10, 26), (0, 0, -26, -10)]:
        ax1.plot([cx1 + d1, cx1 + d2], [cy1 + e1, cy1 + e2], color="#00ff88", lw=1.6)
    ax1.add_patch(plt.Circle((cx1, cy1), 2.0 / 0.25, fill=False, edgecolor="#00ff88", lw=1.2, label='ZTF 2" radius'))
    ax1.add_patch(plt.Circle((cx1, cy1), 7.0 / 0.25, fill=False, edgecolor="#ff9f1c", lw=1.4, ls="--", label='ATLAS 7" radius'))
    ax1.add_patch(plt.Circle((cx1, cy1), 15.9 / 0.25, fill=False, edgecolor="#66d9ff", lw=1.1, ls=":", label='15.9" (nearest Gaia G=20.93)'))
    ax1.plot([18, 58], [222, 222], color="white", lw=2.5)
    ax1.text(38, 215, '10"', color="white", fontsize=9, ha="center", fontweight="bold")
    ax1.annotate("", xy=(215, 190), xytext=(215, 222), arrowprops=dict(arrowstyle="->", color="white", lw=1.8))
    ax1.text(215, 184, "N", color="white", fontsize=9.5, ha="center", fontweight="bold")
    ax1.annotate("", xy=(183, 222), xytext=(215, 222), arrowprops=dict(arrowstyle="->", color="white", lw=1.8))
    ax1.text(177, 224, "E", color="white", fontsize=9.5, ha="right", fontweight="bold")
    ax1.legend(loc="upper left", fontsize=8.5, facecolor="black", edgecolor="white", labelcolor="white", framealpha=0.65)
    ax1.set_title("Pan-STARRS1 gri Zoom (1' × 1', 0.25\"/px)", fontsize=11, fontweight="bold")
    ax1.set_xticks([]); ax1.set_yticks([])

    fig.suptitle(f"Archival Finding Chart: Gaia DR3 {GAIA_ID} (Zero-Prior Novelty Candidate)", fontsize=12, fontweight="bold", y=0.98)
    plt.tight_layout(rect=[0, 0.02, 1, 0.94])
    fig.savefig(PLOTS_DIR / "finding-chart-archival.png", dpi=180)
    plt.close(fig)
    return {
        "legacy_dr10": {"url": ls_url, "sha256": hashlib.sha256(ls_b).hexdigest(), "bytes": len(ls_b)},
        "ps1_gri": {"url": ps1_url, "sha256": hashlib.sha256(ps1_b).hexdigest(), "bytes": len(ps1_b)},
    }


def render_phase_and_seasonal_plots(target: dict[str, dict[str, np.ndarray]], period: float, t0_hjd: float, seasons: list[dict[str, Any]]) -> None:
    # 1. Phase-folded ZTF r & g at P and 2P
    fig, axes = plt.subplots(3, 1, figsize=(10.2, 9.2), sharex=True, dpi=180)
    fig.patch.set_facecolor("white")

    for ax, band, col, lbl in [
        (axes[0], "g", "#1f77b4", "ZTF DR24 g (catflags==0)"),
        (axes[1], "r", "#d62728", "ZTF DR24 r (catflags==0)"),
    ]:
        d = target[band]
        ph = ((d["hjd"] - t0_hjd) / period) % 1.0
        ax.errorbar(np.concatenate([ph, ph + 1]), np.concatenate([d["mag"], d["mag"]]),
                    yerr=np.concatenate([d["err"], d["err"]]), fmt=".", ms=3.5, color=col, alpha=0.35, elinewidth=0.5)
        edges = np.linspace(0, 1, 21)
        bp, bm, be = [], [], []
        for i in range(20):
            s = (ph >= edges[i]) & (ph < edges[i + 1])
            if np.sum(s) >= 3:
                bp.append(0.5 * (edges[i] + edges[i + 1]))
                med = float(np.median(d["mag"][s]))
                bm.append(med)
                be.append(1.4826 * float(np.median(np.abs(d["mag"][s] - med))) / math.sqrt(int(np.sum(s))))
        if bp:
            ax.errorbar(np.array(bp + [x + 1 for x in bp]), np.array(bm + bm), yerr=np.array(be + be),
                        fmt="o", ms=4.5, color="black", mfc="white", mew=1.2, zorder=3, label="Phase-binned median")
        f2 = fit_fourier(d["hjd"], d["mag"], d["err"], period, t0_hjd, n_harm=2)
        ax.plot(np.concatenate([f2["grid"], f2["grid"] + 1]), np.concatenate([f2["model"], f2["model"]]),
                color="black", lw=1.6, zorder=4, label=f"2-harm fit (amp={f2['ptp_amp']:.3f} mag)")
        ax.invert_yaxis()
        ax.axvline(0, color="gray", ls=":", lw=0.9); ax.axvline(1, color="gray", ls=":", lw=0.9)
        ax.set_ylabel("Mag (bright up)")
        ax.set_title(f"{lbl}  |  n={len(d['hjd'])}  |  Range: {f2['mag_max_bright']:.3f}–{f2['mag_min_faint']:.3f} mag", loc="left", fontsize=10, fontweight="bold")
        ax.legend(loc="upper right", fontsize=8.5)
        ax.grid(True, alpha=0.25)

    # Bottom: ZTF r folded at 2P
    ax2 = axes[2]
    dr = target["r"]
    p2 = 2.0 * period
    ph2 = ((dr["hjd"] - t0_hjd) / p2) % 1.0
    ax2.errorbar(np.concatenate([ph2, ph2 + 1]), np.concatenate([dr["mag"], dr["mag"]]),
                 yerr=np.concatenate([dr["err"], dr["err"]]), fmt=".", ms=3.2, color="#d62728", alpha=0.35, elinewidth=0.5)
    f2p = fit_fourier(dr["hjd"], dr["mag"], dr["err"], p2, t0_hjd, n_harm=4)
    ax2.plot(np.concatenate([f2p["grid"], f2p["grid"] + 1]), np.concatenate([f2p["model"], f2p["model"]]),
             color="black", lw=1.6, label=f"4-harm fit at 2P={p2:.6f} d")
    ax2.invert_yaxis()
    ax2.set_ylabel("ZTF r (bright up)")
    ax2.set_xlabel(f"Phase (P={period:.6f} d for top/mid; 2P={p2:.6f} d for bottom; Epoch Min=HJD {t0_hjd:.5f})", fontweight="bold")
    ax2.set_title(f"ZTF r Folded at 2P = {p2:.6f} d (Compare ROT/BY vs ELL/EW)", loc="left", fontsize=10, fontweight="bold")
    ax2.legend(loc="upper right", fontsize=8.5)
    ax2.set_xlim(0, 2)
    ax2.grid(True, alpha=0.25)

    fig.suptitle(f"Gaia DR3 {GAIA_ID} ({R_OID}) — ZTF DR24 catflags==0 Phase-Folded Light Curves", fontsize=11.5, fontweight="bold", y=0.99)
    plt.tight_layout(rect=[0, 0, 1, 0.965])
    fig.savefig(PLOTS_DIR / "phase-folded-ztf-rg.png", dpi=180)
    plt.close(fig)

    # 2. Seasonal stability plot
    if seasons:
        yrs = [s["year"] for s in seasons]
        amps = [s["ptp_amp"] for s in seasons]
        phs = [s["ph_min_rel"] for s in seasons]
        means = [s["mean"] for s in seasons]
        fig, (ax_a, ax_p, ax_m) = plt.subplots(3, 1, figsize=(9.0, 7.5), sharex=True, dpi=180)
        fig.patch.set_facecolor("white")
        ax_a.plot(yrs, amps, "o-", color="#d62728", lw=1.8)
        ax_a.set_ylabel("Peak-to-Peak Amp (mag)")
        ax_a.set_title(f"Gaia DR3 {GAIA_ID} — Seasonal Stability (ZTF r, P={period:.6f} d)", fontweight="bold")
        ax_a.grid(True, alpha=0.3)
        ax_p.plot(yrs, phs, "s-", color="#1f77b4", lw=1.8)
        ax_p.set_ylabel("Phase of Min (cycles)")
        ax_p.set_ylim(-0.5, 0.5)
        ax_p.grid(True, alpha=0.3)
        ax_m.plot(yrs, means, "^-", color="#2ca02c", lw=1.8)
        ax_m.invert_yaxis()
        ax_m.set_ylabel("Mean r (mag, bright up)")
        ax_m.set_xlabel("Observing Year")
        ax_m.grid(True, alpha=0.3)
        plt.tight_layout()
        fig.savefig(PLOTS_DIR / "seasonal-stability.png", dpi=180)
        plt.close(fig)


def main() -> None:
    print(f"[{utc_now()}] Deep novelty validation for Gaia DR3 {GAIA_ID} (ZTFDR-{R_OID})")
    j2000 = propagate_j2000()
    ra0, dec0 = j2000["ra_deg"], j2000["dec_deg"]

    # 1. Cross-IDs & Gaia DR3 & distances
    crossids = {
        "gaiadr3": vizier_query("I/355/gaiadr3", RA_2016, DEC_2016, 5.0, "Source,RA_ICRS,DE_ICRS,Plx,e_Plx,pmRA,pmDE,Gmag,BP-RP,RUWE,VarFlag,Teff,logg,[Fe/H]"),
        "gedr3dis": vizier_query("I/352/gedr3dis", RA_2016, DEC_2016, 5.0, "Source,rgeo,b_rgeo,B_rgeo,rpgeo,b_rpgeo,B_rpgeo"),
        "tic82": vizier_query("IV/39/tic82", ra0, dec0, 5.0, "TIC,2MASS,WISEA,GAIA,Tmag,Teff,Rad,Mass"),
        "twomass": vizier_query("II/246/out", ra0, dec0, 5.0, "2MASS,RAJ2000,DEJ2000,Jmag,Hmag,Kmag"),
        "allwise": vizier_query("II/328/allwise", ra0, dec0, 5.0, "AllWISE,W1mag,W2mag,var"),
        "ps1_dr2": vizier_query("II/389/ps1_dr2", ra0, dec0, 5.0, "objID,gmag,rmag,imag,zmag"),
        "sdss16": vizier_query("V/154/sdss16", ra0, dec0, 5.0, "objID,umag,gmag,rmag,imag,zmag"),
        "gaia_nb30": vizier_query("I/355/gaiadr3", RA_2016, DEC_2016, 30.0, "Source,Gmag,BP-RP"),
    }
    aliases = [f"Gaia DR3 {GAIA_ID}", f"Gaia DR2 {GAIA_ID}", GAIA_ID]
    if crossids["tic82"]["rows"]:
        aliases.append(f"TIC {crossids['tic82']['rows'][0].get('TIC','')}")
    if crossids["twomass"]["rows"]:
        aliases.append(f"2MASS J{crossids['twomass']['rows'][0].get('2MASS','')}")
    if crossids["allwise"]["rows"]:
        aliases.append(f"AllWISE {crossids['allwise']['rows'][0].get('AllWISE','')}")
    aliases = [a for a in dict.fromkeys(aliases) if a.strip()]
    print("  Aliases:", aliases)

    # 2. Unrestricted Live VSX (60", 180", 360" sanity + all aliases) & SIMBAD (15", 60" + aliases)
    vsx_cones = {}
    for rad in (60.0, 180.0, 360.0):
        u = f"https://vsx.aavso.org/index.php?view=api.list&ra={ra0:.6f}&dec={dec0:.6f}&radius={rad/3600.0:.6f}&format=json"
        r = http_get(u, timeout=20)
        objs = []
        if r["ok"]:
            d = json.loads(r["body"])
            vo = d.get("VSXObjects")
            if isinstance(vo, dict):
                it = vo.get("VSXObject", [])
                objs = [it] if isinstance(it, dict) else list(it)
        vsx_cones[f"cone_{int(rad)}"] = {"ok": r["ok"], "n": len(objs), "objects": objs[:3], "url": u, "checked_at": r["checked_at"]}

    vsx_idents = []
    for a in aliases:
        u = f"https://vsx.aavso.org/index.php?view=api.object&ident={urllib.parse.quote(a)}&format=json"
        r = http_get(u, timeout=20)
        found = False
        if r["ok"]:
            obj = json.loads(r["body"]).get("VSXObject", {})
            found = isinstance(obj, dict) and bool(obj.get("Name"))
        vsx_idents.append({"ident": a, "ok": r["ok"], "found": found})

    simbad = {}
    for key, adql in [
        ("cone_15", f"SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra0:.7f}, {dec0:.7f}, {15.0/3600.0:.7f})) = 1"),
        ("cone_60", f"SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra0:.7f}, {dec0:.7f}, {60.0/3600.0:.7f})) = 1"),
        ("by_id", "SELECT b.main_id, i.id FROM basic AS b JOIN ident AS i ON b.oid=i.oidref WHERE i.id IN (" + ", ".join(f"'{a}'" for a in aliases) + ")"),
    ]:
        u = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync?" + urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql})
        r = http_get(u, timeout=25)
        rows = json.loads(r["body"]).get("data", []) if r["ok"] else []
        simbad[key] = {"ok": r["ok"], "n": len(rows), "rows": rows[:5], "checked_at": r["checked_at"]}

    # 3. Literature APIs (NASA ADS unauth + arXiv + OpenAlex)
    lit = {"nasa_ads_unauth": http_get(f"https://api.adsabs.harvard.edu/v1/search/query?q=%22{GAIA_ID}%22&fl=bibcode", timeout=15), "arxiv": [], "openalex": []}
    for term in [GAIA_ID, str(R_OID)] + [a for a in aliases if a.startswith(("2MASS", "TIC", "AllWISE"))]:
        ra_x = http_get("https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": f'all:"{term}"', "max_results": "5"}), timeout=20)
        n_ax = len(ET.fromstring(ra_x["body"]).findall("{http://www.w3.org/2005/Atom}entry")) if ra_x["ok"] else None
        lit["arxiv"].append({"term": term, "ok": ra_x["ok"], "n": n_ax})
        ro = http_get("https://api.openalex.org/works?" + urllib.parse.urlencode({"search": term, "per-page": "5"}), timeout=20)
        n_oa = json.loads(ro["body"]).get("meta", {}).get("count", 0) if ro["ok"] else None
        lit["openalex"].append({"term": term, "ok": ro["ok"], "n": n_oa})

    # 4. ZTF catflags==0 reanalysis, seasonal stability, and 5 comparison stars
    target, comps = load_ztf_and_comparisons()
    res_r = periods2.best_period(target["r"]["hmjd"], target["r"]["mag"])
    res_g = periods2.best_period(target["g"]["hmjd"], target["g"]["mag"])
    p_best = float(res_r["period"])

    t_anchor = float(np.median(target["r"]["hjd"]))
    fit_r = fit_fourier(target["r"]["hjd"], target["r"]["mag"], target["r"]["err"], p_best, t_anchor, n_harm=2)
    t0_min_hjd = fit_r["t0_min"]
    fit_r_aligned = fit_fourier(target["r"]["hjd"], target["r"]["mag"], target["r"]["err"], p_best, t0_min_hjd, n_harm=2)
    fit_g_aligned = fit_fourier(target["g"]["hjd"], target["g"]["mag"], target["g"]["err"], p_best, t0_min_hjd, n_harm=2)
    fit_r_2p = fit_fourier(target["r"]["hjd"], target["r"]["mag"], target["r"]["err"], 2.0 * p_best, t0_min_hjd, n_harm=4)
    fit_r_half = fit_fourier(target["r"]["hjd"], target["r"]["mag"], target["r"]["err"], 0.5 * p_best, t0_min_hjd, n_harm=2)

    # Seasonal stability (by calendar year approximated from HMJD: 58119 = 2018-01-01)
    seasons = []
    for yr in range(2018, 2026):
        lo = 58119.0 + (yr - 2018) * 365.25
        hi = lo + 365.25
        sel = (target["r"]["hmjd"] >= lo) & (target["r"]["hmjd"] < hi)
        if int(np.sum(sel)) >= 25:
            fs = fit_fourier(target["r"]["hjd"][sel], target["r"]["mag"][sel], target["r"]["err"][sel], p_best, t0_min_hjd, n_harm=2)
            ph_rel = (fs["ph_min"] + 0.5) % 1.0 - 0.5
            seasons.append({"year": yr, "n": int(np.sum(sel)), "mean": fs["mean"], "ptp_amp": fs["ptp_amp"], "ph_min_rel": round(float(ph_rel), 4)})

    # Comparison stars check
    comp_summary = []
    for c in comps:
        cr = periods2.best_period(c["hmjd"], c["mag"])
        cf = fit_fourier(c["hmjd"] + HMJD_TO_HJD, c["mag"], c["err"], p_best, t0_min_hjd, n_harm=1)
        comp_summary.append({
            "oid": f"ZTFDR-{c['oid']}",
            "sep_arcsec": c["sep_arcsec"],
            "n": c["n"],
            "med_mag": c["med"],
            "blind_period": cr["period"] if cr else None,
            "blind_log10_fap": cr["log10_fap"] if cr else None,
            "forced_amp_at_P": cf["ptp_amp"],
        })

    # 5. Anonymous Pan-STARRS1 DR2 individual detections check
    ps1_det_summary: dict[str, Any] = {"ok": False}
    ps1_objid = crossids["ps1_dr2"]["rows"][0]["objID"] if crossids["ps1_dr2"]["rows"] else None
    if ps1_objid:
        u_det = f"https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.json?objID={ps1_objid}&columns=[obsTime,filterID,psfFlux,psfFluxErr]"
        r_det = http_get(u_det, timeout=25)
        if r_det["ok"]:
            dets = json.loads(r_det["body"]).get("data", [])
            ps1_det_summary = {"ok": True, "objID": ps1_objid, "n_detections": len(dets), "checked_at": r_det["checked_at"]}
        else:
            ps1_det_summary = {"ok": False, "objID": ps1_objid, "error": r_det["error"]}

    # 6. Archival finding chart & plots
    cutout_meta = fetch_cutouts_and_render_fc(ra0, dec0)
    render_phase_and_seasonal_plots(target, p_best, t0_min_hjd, seasons)

    # Save structured evidence
    evidence = {
        "validated_at": utc_now(),
        "gaia_dr3_id": GAIA_ID,
        "j2000": j2000,
        "aliases": aliases,
        "crossids": crossids,
        "vsx_unrestricted": {"cones": vsx_cones, "identifiers": vsx_idents},
        "simbad": simbad,
        "literature_apis": {
            "nasa_ads_status": lit["nasa_ads_unauth"]["status"],
            "arxiv": lit["arxiv"],
            "openalex": lit["openalex"],
        },
        "ztf_analysis": {
            "r_n": int(len(target["r"]["hjd"])),
            "g_n": int(len(target["g"]["hjd"])),
            "r_periods2": res_r,
            "g_periods2": res_g,
            "epoch_min_hjd": round(t0_min_hjd, 5),
            "fit_r_P": {k: v for k, v in fit_r_aligned.items() if k not in ("grid", "model")},
            "fit_g_P": {k: v for k, v in fit_g_aligned.items() if k not in ("grid", "model")},
            "fit_r_2P_chi2_red": fit_r_2p["chi2_red"],
            "fit_r_halfP_chi2_red": fit_r_half["chi2_red"],
            "seasons_r": seasons,
            "comparison_stars": comp_summary,
        },
        "ps1_dr2_detections": ps1_det_summary,
        "archival_cutouts": cutout_meta,
    }
    (EVIDENCE_DIR / "novelty-validation.json").write_text(
        json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"  J2000: {j2000['ra_hms']} {j2000['dec_dms']} ({ra0}, {dec0})")
    print(f"  VSX 60/180/360: {vsx_cones['cone_60']['n']}/{vsx_cones['cone_180']['n']}/{vsx_cones['cone_360']['n']}, idents found: {any(x['found'] for x in vsx_idents)}")
    print(f"  SIMBAD 15/60/id: {simbad['cone_15']['n']}/{simbad['cone_60']['n']}/{simbad['by_id']['n']}")
    print(f"  ZTF r: n={len(target['r']['hjd'])}, P={res_r['period']}, logFAP={res_r['log10_fap']}, amp={fit_r_aligned['ptp_amp']} ({fit_r_aligned['mag_max_bright']}-{fit_r_aligned['mag_min_faint']})")
    print(f"  ZTF g: n={len(target['g']['hjd'])}, P={res_g['period']}, logFAP={res_g['log10_fap']}, amp={fit_g_aligned['ptp_amp']} ({fit_g_aligned['mag_max_bright']}-{fit_g_aligned['mag_min_faint']})")
    print(f"  Seasons: {[(s['year'], s['ptp_amp'], s['ph_min_rel']) for s in seasons]}")
    print(f"  Comp stars max forced amp: {max((c['forced_amp_at_P'] for c in comp_summary), default=None)}")
    print(f"  PS1 detections: {ps1_det_summary}")
    print(f"[{utc_now()}] Done.")


if __name__ == "__main__":
    main()
