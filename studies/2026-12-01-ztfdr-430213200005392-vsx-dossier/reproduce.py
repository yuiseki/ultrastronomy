#!/usr/bin/env python3
"""Generate human-review VSX submission dossier artifacts for Gaia DR3 4408556953212027520.

Reads offline ZTF DR24 HATS (catflags == 0) and ATLAS Forced Photometry Task 5424357,
unifies timestamps to HJD (ZTF HMJD + 2400000.5; ATLAS MJD + heliocentric light-travel time),
computes VSX parameters (weighted period, minimum-light reference epoch T0 in HJD,
per-band representative magnitude ranges), downloads real archival survey cutouts
(DESI Legacy Surveys DR10 and Pan-STARRS1 gri), and renders:
  - plots/vsx-phase-folded-4band.png
  - plots/vsx-phase-folded-2021-vs-2p.png
  - plots/finding-chart-archival.png
  - evidence/vsx-computed-parameters.json
"""

from __future__ import annotations

import hashlib
import io
import json
import math
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import astropy.units as u
import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from astropy.coordinates import EarthLocation, SkyCoord
from astropy.time import Time
from PIL import Image

STUDY_DIR = Path(__file__).resolve().parent
EVIDENCE_DIR = STUDY_DIR / "evidence"
PLOTS_DIR = STUDY_DIR / "plots"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
PLOTS_DIR.mkdir(parents=True, exist_ok=True)

# Target astrometry (Gaia DR3 4408556953212027520)
GAIA_ID = "4408556953212027520"
RA_J2000 = 244.12352328
DEC_J2000 = 0.67441194
RA_2016 = 244.12348458
DEC_2016 = 0.67438674

# Notable companion (from Gaia DR3 & El-Badry+ 2021)
COMPANION_WB = {
    "label": "Wide-binary companion\nGaia DR3 4408556884492545408\n(56.1\", G=18.71)",
    "ra": 244.13849450,
    "dec": 0.67021198,
}

# Local immutable data paths
HATS_PARQUET = Path(
    os.environ.get(
        "ULTRA_ZTF_PARQUET",
        "/home/yuiseki/Workspaces/data/ultrastronomy/hats/ztf_dr24/lc/dataset/Norder=5/Dir=0/Npix=7831/part0.snappy.parquet",
    )
)
ATLAS_FILE = Path(
    os.environ.get(
        "ULTRA_ATLAS_FILE",
        "/home/yuiseki/Workspaces/data/ultrastronomy/atlas/job5424357.txt",
    )
)
R_OID = 430213200005392
G_OID = 430113200003532
UNTIL_HMJD = 61041.0
HMJD_TO_HJD = 2400000.5

# Inverse-variance weighted period from ZTF r (0.634616 ± 4.5e-6 d) and ATLAS o (0.634618 ± 4.0e-6 d)
P_ZTF_R, E_P_ZTF_R = 0.634616, 4.5e-6
P_ATLAS_O, E_P_ATLAS_O = 0.634618, 4.0e-6
W_ZTF = 1.0 / (E_P_ZTF_R ** 2)
W_ATLAS = 1.0 / (E_P_ATLAS_O ** 2)
P_ADOPTED = (P_ZTF_R * W_ZTF + P_ATLAS_O * W_ATLAS) / (W_ZTF + W_ATLAS)
E_P_ADOPTED = math.sqrt(1.0 / (W_ZTF + W_ATLAS))

USER_AGENT = "ultrastronomy-vsx-dossier/1.0 (https://github.com/yuiseki/ultrastronomy)"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_ztf_catflags0() -> dict[str, dict[str, np.ndarray]]:
    con = duckdb.connect(":memory:")
    con.execute("SET threads=4; SET memory_limit='4GB';")
    sql = (
        "SELECT objectid, lightcurve.hmjd AS hmjd, lightcurve.mag AS mag, "
        "lightcurve.magerr AS magerr, lightcurve.catflags AS catflags "
        f"FROM read_parquet('{HATS_PARQUET}') "
        f"WHERE objectid IN ({R_OID}, {G_OID})"
    )
    rows = con.execute(sql).fetchall()
    out: dict[str, dict[str, np.ndarray]] = {}
    for oid, hmjd, mag, magerr, cf in rows:
        band = "ztf_r" if int(oid) == R_OID else "ztf_g"
        ts, ms, es = [], [], []
        for t, m, e, c in zip(hmjd, mag, magerr, cf):
            if t is None or m is None or e is None or c is None:
                continue
            tf, mf, ef, ci = float(t), float(m), float(e), int(c)
            if not (math.isfinite(tf) and math.isfinite(mf) and math.isfinite(ef)):
                continue
            if tf >= UNTIL_HMJD or ci != 0:
                continue
            ts.append(tf + HMJD_TO_HJD)
            ms.append(mf)
            es.append(ef)
        order = np.argsort(ts)
        out[band] = {
            "hjd": np.array(ts)[order],
            "mag": np.array(ms)[order],
            "err": np.array(es)[order],
        }
    return out


def load_atlas_clean() -> dict[str, dict[str, np.ndarray]]:
    coord = SkyCoord(ra=RA_J2000 * u.deg, dec=DEC_J2000 * u.deg, frame="icrs")
    geocenter = EarthLocation.from_geocentric(0.0 * u.m, 0.0 * u.m, 0.0 * u.m)

    raw_by_band: dict[str, list[tuple[float, float, float]]] = {"atlas_o": [], "atlas_c": []}
    for ln in ATLAS_FILE.read_text(encoding="utf-8", errors="replace").splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        p = s.split()
        if len(p) < 18:
            continue
        try:
            mjd = float(p[0])
            mag = float(p[1])
            dmag = float(p[2])
            ujy = float(p[3])
            dujy = float(p[4])
            filt = p[5]
            err = int(p[6])
            chi_n = float(p[7])
        except ValueError:
            continue
        if filt not in ("o", "c"):
            continue
        if err != 0 or mag <= 0 or dmag <= 0 or ujy <= 0 or dujy <= 0:
            continue
        if (ujy / dujy) < 5.0 or dmag > 0.25 or chi_n > 10.0:
            continue
        raw_by_band[f"atlas_{filt}"].append((mjd, mag, dmag))

    out: dict[str, dict[str, np.ndarray]] = {}
    for band, recs in raw_by_band.items():
        recs.sort(key=lambda x: x[0])
        mjds = np.array([r[0] for r in recs], dtype=float)
        mags = np.array([r[1] for r in recs], dtype=float)
        errs = np.array([r[2] for r in recs], dtype=float)

        # 5-MAD outlier clip for clean phase-curve presentation & representative extrema
        med = float(np.median(mags))
        mad = float(np.median(np.abs(mags - med)))
        sig = max(1.4826 * mad, 0.01)
        keep = np.abs(mags - med) <= 5.0 * sig
        mjds, mags, errs = mjds[keep], mags[keep], errs[keep]

        # Convert MJD (UTC) -> HJD via astropy heliocentric light-travel time
        t_utc = Time(mjds, format="mjd", scale="utc", location=geocenter)
        ltt = t_utc.light_travel_time(coord, kind="heliocentric")
        hjds = mjds + HMJD_TO_HJD + ltt.to_value(u.day)

        out[band] = {
            "hjd": hjds,
            "mag": mags,
            "err": errs,
            "ltt_min_sec": float(np.min(ltt.to_value(u.s))),
            "ltt_max_sec": float(np.max(ltt.to_value(u.s))),
        }
    return out


def fit_fourier(hjd: np.ndarray, mag: np.ndarray, err: np.ndarray, period: float, t_ref: float, n_harm: int = 2) -> dict[str, Any]:
    w = 1.0 / np.maximum(err, 0.005) ** 2
    dt = hjd - t_ref
    cols = [np.ones_like(dt)]
    for k in range(1, n_harm + 1):
        ang = 2.0 * math.pi * k * dt / period
        cols.append(np.cos(ang))
        cols.append(np.sin(ang))
    X = np.column_stack(cols)
    Xw = X * w[:, None]
    cov = np.linalg.pinv(Xw.T @ X)
    beta = cov @ (Xw.T @ mag)

    # Evaluate on dense phase grid to find minimum light (faintest = largest mag) and maximum light (brightest = smallest mag)
    grid_ph = np.linspace(0.0, 1.0, 2001, endpoint=False)
    G = [np.ones_like(grid_ph)]
    for k in range(1, n_harm + 1):
        ang = 2.0 * math.pi * k * grid_ph
        G.append(np.cos(ang))
        G.append(np.sin(ang))
    Gmat = np.column_stack(G)
    model_grid = Gmat @ beta

    idx_min = int(np.argmax(model_grid))  # faintest mag = minimum light
    idx_max = int(np.argmin(model_grid))  # brightest mag = maximum light
    ph_min = float(grid_ph[idx_min])
    ph_max = float(grid_ph[idx_max])
    mag_min_light = float(model_grid[idx_min])  # faintest
    mag_max_light = float(model_grid[idx_max])  # brightest
    ptp_amp = mag_min_light - mag_max_light

    # Formal uncertainty on phase of minimum via Monte Carlo from parameter covariance
    rng = np.random.default_rng(42)
    draws = rng.multivariate_normal(beta, cov, size=400)
    ph_mins = []
    for b in draws:
        mg = Gmat @ b
        pm = float(grid_ph[int(np.argmax(mg))])
        # circular wrap relative to ph_min
        d = (pm - ph_min + 0.5) % 1.0 - 0.5
        ph_mins.append(d)
    e_ph_min = float(np.std(ph_mins))
    e_t0_days = e_ph_min * period

    return {
        "beta": beta.tolist(),
        "ph_min_light": ph_min,
        "ph_max_light": ph_max,
        "t0_min_hjd": float(t_ref + ph_min * period),
        "e_t0_days": e_t0_days,
        "mag_max_bright": round(mag_max_light, 4),
        "mag_min_faint": round(mag_min_light, 4),
        "ptp_amplitude": round(ptp_amp, 4),
        "mean_mag": round(float(beta[0]), 4),
        "grid_ph": grid_ph,
        "model_grid": model_grid,
    }


def fetch_archival_images() -> dict[str, Any]:
    meta: dict[str, Any] = {}

    # 1. DESI Legacy Surveys DR10 (3' x 3' = 360 px @ 0.5"/px)
    ls_url = (
        f"https://www.legacysurvey.org/viewer/jpeg-cutout"
        f"?ra={RA_J2000:.6f}&dec={DEC_J2000:.6f}&size=360&layer=ls-dr10&pixscale=0.5"
    )
    req = urllib.request.Request(ls_url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as r:
        ls_bytes = r.read()
    meta["legacy_dr10"] = {
        "url": ls_url,
        "checked_at": utc_now(),
        "fov_arcsec": 180.0,
        "pixscale_arcsec": 0.5,
        "sha256": hashlib.sha256(ls_bytes).hexdigest(),
        "bytes": len(ls_bytes),
        "image": Image.open(io.BytesIO(ls_bytes)).convert("RGB"),
    }

    # 2. Pan-STARRS1 (PS1) gri color cutout (1' x 1' = 240 px @ 0.25"/px)
    fn_url = f"https://ps1images.stsci.edu/cgi-bin/ps1filenames.py?ra={RA_J2000:.6f}&dec={DEC_J2000:.6f}&filters=gri"
    req_fn = urllib.request.Request(fn_url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req_fn, timeout=30) as r:
        fn_txt = r.read().decode("utf-8", errors="replace")
    filt_files: dict[str, str] = {}
    for ln in fn_txt.splitlines()[1:]:
        parts = ln.split()
        if len(parts) >= 8:
            filt_files[parts[4]] = parts[7]

    ps1_params = urllib.parse.urlencode(
        {
            "ra": f"{RA_J2000:.6f}",
            "dec": f"{DEC_J2000:.6f}",
            "size": "240",
            "format": "jpg",
            "red": filt_files["i"],
            "green": filt_files["r"],
            "blue": filt_files["g"],
        }
    )
    ps1_url = f"https://ps1images.stsci.edu/cgi-bin/fitscut.cgi?{ps1_params}"
    req_ps1 = urllib.request.Request(ps1_url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req_ps1, timeout=30) as r:
        ps1_bytes = r.read()
    meta["ps1_gri"] = {
        "url": ps1_url,
        "filenames_url": fn_url,
        "checked_at": utc_now(),
        "fov_arcsec": 60.0,
        "pixscale_arcsec": 0.25,
        "sha256": hashlib.sha256(ps1_bytes).hexdigest(),
        "bytes": len(ps1_bytes),
        "image": Image.open(io.BytesIO(ps1_bytes)).convert("RGB"),
    }
    return meta


def sky_to_pixel(ra_deg: float, dec_deg: float, ra0: float, dec0: float, size_px: int, pixscale: float) -> tuple[float, float]:
    """Convert (RA, Dec) to (x, y) pixel in standard N-up, E-left cutout."""
    cos_dec = math.cos(math.radians(dec0))
    dra_arcsec = (ra_deg - ra0) * cos_dec * 3600.0
    ddec_arcsec = (dec_deg - dec0) * 3600.0
    # East is left (-x), North is up (-y in image coords with origin='upper')
    cx = size_px / 2.0
    cy = size_px / 2.0
    x = cx - dra_arcsec / pixscale
    y = cy - ddec_arcsec / pixscale
    return x, y


def render_finding_chart(images: dict[str, Any]) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 6.2), dpi=180)
    fig.patch.set_facecolor("white")

    # Left panel: Legacy Surveys DR10 (3' x 3')
    ax0 = axes[0]
    ls_img = images["legacy_dr10"]["image"]
    sz0, ps0 = 360, 0.5
    ax0.imshow(ls_img, origin="upper")
    cx0, cy0 = sz0 / 2.0, sz0 / 2.0

    # Open crosshair on target
    gap, arm = 8, 22
    for dx1, dx2, dy1, dy2 in [
        (gap, arm, 0, 0),
        (-arm, -gap, 0, 0),
        (0, 0, gap, arm),
        (0, 0, -arm, -gap),
    ]:
        ax0.plot([cx0 + dx1, cx0 + dx2], [cy0 + dy1, cy0 + dy2], color="#00ff88", lw=1.6)
    ax0.text(cx0 + 14, cy0 - 16, "Target\nGaia DR3\n4408556953212027520", color="#00ff88", fontsize=8.5, fontweight="bold",
             bbox=dict(facecolor="black", alpha=0.55, edgecolor="none", pad=2))

    # Wide-binary companion (56.1")
    wb_x, wb_y = sky_to_pixel(COMPANION_WB["ra"], COMPANION_WB["dec"], RA_J2000, DEC_J2000, sz0, ps0)
    wb_circ = plt.Circle((wb_x, wb_y), 10, fill=False, edgecolor="#ffd166", lw=1.4, ls="--")
    ax0.add_patch(wb_circ)
    ax0.annotate(
        "Wide-binary companion\n4408556884492545408\n(56.1\", 23,690 AU)",
        xy=(wb_x, wb_y + 11),
        xytext=(wb_x - 35, wb_y + 52),
        color="#ffd166",
        fontsize=7.8,
        fontweight="bold",
        arrowprops=dict(arrowstyle="->", color="#ffd166", lw=1.1),
        bbox=dict(facecolor="black", alpha=0.6, edgecolor="none", pad=2),
    )

    # Scale bar (30" = 60 px) & N-E compass
    ax0.plot([25, 85], [335, 335], color="white", lw=2.5)
    ax0.text(55, 326, '30"', color="white", fontsize=9, ha="center", fontweight="bold")
    ax0.annotate("", xy=(325, 290), xytext=(325, 335), arrowprops=dict(arrowstyle="->", color="white", lw=1.8))
    ax0.text(325, 282, "N", color="white", fontsize=9.5, ha="center", fontweight="bold")
    ax0.annotate("", xy=(280, 335), xytext=(325, 335), arrowprops=dict(arrowstyle="->", color="white", lw=1.8))
    ax0.text(272, 338, "E", color="white", fontsize=9.5, ha="right", fontweight="bold")

    ax0.set_title("DESI Legacy Surveys DR10 (3' × 3', 0.5\"/px)", fontsize=11, fontweight="bold")
    ax0.set_xticks([])
    ax0.set_yticks([])

    # Right panel: Pan-STARRS1 gri (1' x 1')
    ax1 = axes[1]
    ps1_img = images["ps1_gri"]["image"]
    sz1, ps1 = 240, 0.25
    ax1.imshow(ps1_img, origin="upper")
    cx1, cy1 = sz1 / 2.0, sz1 / 2.0

    # Open crosshair
    gap1, arm1 = 10, 26
    for dx1, dx2, dy1, dy2 in [
        (gap1, arm1, 0, 0),
        (-arm1, -gap1, 0, 0),
        (0, 0, gap1, arm1),
        (0, 0, -arm1, -gap1),
    ]:
        ax1.plot([cx1 + dx1, cx1 + dx2], [cy1 + dy1, cy1 + dy2], color="#00ff88", lw=1.6)

    # ZTF 2", ATLAS 7", and 17" (ASAS-SN / neighbour-free) reference circles
    c_ztf = plt.Circle((cx1, cy1), 2.0 / ps1, fill=False, edgecolor="#00ff88", lw=1.2, ls="-", label='ZTF 2" radius')
    c_atlas = plt.Circle((cx1, cy1), 7.0 / ps1, fill=False, edgecolor="#ff9f1c", lw=1.4, ls="--", label='ATLAS 7" radius')
    c_clean = plt.Circle((cx1, cy1), 17.0 / ps1, fill=False, edgecolor="#66d9ff", lw=1.1, ls=":", label='17" radius (0 Gaia neighbours < 25.5")')
    ax1.add_patch(c_ztf)
    ax1.add_patch(c_atlas)
    ax1.add_patch(c_clean)

    # Scale bar (10" = 40 px) & N-E compass
    ax1.plot([18, 58], [222, 222], color="white", lw=2.5)
    ax1.text(38, 215, '10"', color="white", fontsize=9, ha="center", fontweight="bold")
    ax1.annotate("", xy=(215, 190), xytext=(215, 222), arrowprops=dict(arrowstyle="->", color="white", lw=1.8))
    ax1.text(215, 184, "N", color="white", fontsize=9.5, ha="center", fontweight="bold")
    ax1.annotate("", xy=(183, 222), xytext=(215, 222), arrowprops=dict(arrowstyle="->", color="white", lw=1.8))
    ax1.text(177, 224, "E", color="white", fontsize=9.5, ha="right", fontweight="bold")

    ax1.legend(loc="upper left", fontsize=8.5, facecolor="black", edgecolor="white", labelcolor="white", framealpha=0.65)
    ax1.set_title("Pan-STARRS1 gri Zoom (1' × 1', 0.25\"/px)", fontsize=11, fontweight="bold")
    ax1.set_xticks([])
    ax1.set_yticks([])

    fig.suptitle(
        f"Archival Finding Chart: Gaia DR3 {GAIA_ID} (J2000: 16h 16m 29.65s, +00° 40' 27.9\")",
        fontsize=12.5,
        fontweight="bold",
        y=0.98,
    )
    plt.tight_layout(rect=[0, 0.02, 1, 0.94])
    out_path = PLOTS_DIR / "finding-chart-archival.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def render_4band_phase_plot(
    datasets: dict[str, dict[str, np.ndarray]],
    fits: dict[str, dict[str, Any]],
    t0_hjd: float,
    period: float,
) -> Path:
    fig, axes = plt.subplots(4, 1, figsize=(10.5, 11.5), sharex=True, dpi=180)
    fig.patch.set_facecolor("white")

    specs = [
        ("ztf_g", "ZTF DR24 g (catflags==0)", "#1f77b4"),
        ("atlas_c", "ATLAS Forced Photometry c (clean, 5-MAD)", "#17becf"),
        ("ztf_r", "ZTF DR24 r (catflags==0)", "#d62728"),
        ("atlas_o", "ATLAS Forced Photometry o (clean, 5-MAD)", "#ff7f0e"),
    ]

    for ax, (key, title, color) in zip(axes, specs):
        d = datasets[key]
        hjd, mag, err = d["hjd"], d["mag"], d["err"]
        phase = ((hjd - t0_hjd) / period) % 1.0

        # Duplicate over 2 full cycles [0, 2)
        ph2 = np.concatenate([phase, phase + 1.0])
        m2 = np.concatenate([mag, mag])
        e2 = np.concatenate([err, err])

        ax.errorbar(ph2, m2, yerr=e2, fmt=".", ms=3.2, color=color, alpha=0.28, elinewidth=0.5, capsize=0, zorder=1)

        # Phase-binned medians (20 bins per cycle)
        edges = np.linspace(0.0, 1.0, 21)
        b_ph, b_med, b_err = [], [], []
        for i in range(20):
            sel = (phase >= edges[i]) & (phase < edges[i + 1])
            if np.sum(sel) >= 3:
                b_ph.append(0.5 * (edges[i] + edges[i + 1]))
                b_med.append(float(np.median(mag[sel])))
                mad = float(np.median(np.abs(mag[sel] - b_med[-1])))
                b_err.append(1.4826 * mad / math.sqrt(int(np.sum(sel))))
        if b_ph:
            bph2 = np.array(b_ph + [x + 1.0 for x in b_ph])
            bm2 = np.array(b_med + b_med)
            be2 = np.array(b_err + b_err)
            ax.errorbar(bph2, bm2, yerr=be2, fmt="o", ms=4.5, color="black", mfc="white", mew=1.2, elinewidth=1.0, zorder=3, label="Phase-binned median")

        # 2-harmonic fit curve evaluated relative to T0_hjd
        fit_t0 = fit_fourier(hjd, mag, err, period, t0_hjd, n_harm=2)
        gph2 = np.concatenate([fit_t0["grid_ph"], fit_t0["grid_ph"] + 1.0])
        gmod2 = np.concatenate([fit_t0["model_grid"], fit_t0["model_grid"]])
        ax.plot(gph2, gmod2, color="black", lw=1.6, zorder=4, label=f"2-harm fit (amp={fit_t0['ptp_amplitude']:.3f} mag)")

        ax.axvline(0.0, color="gray", ls=":", lw=0.9)
        ax.axvline(1.0, color="gray", ls=":", lw=0.9)
        ax.invert_yaxis()  # bright-up (VSX requirement)
        p1, p99 = np.percentile(mag, [1, 99])
        pad = max(0.06, 0.25 * (p99 - p1))
        ax.set_ylim(p99 + pad, p1 - pad)
        ax.set_ylabel("Mag (bright up)", fontsize=9.5)
        ax.set_title(
            f"{title}   |   n={len(hjd)}   |   Fit range: {fit_t0['mag_max_bright']:.3f} – {fit_t0['mag_min_faint']:.3f} mag",
            fontsize=10,
            loc="left",
            fontweight="bold",
        )
        ax.legend(loc="upper right", fontsize=8, framealpha=0.85)
        ax.grid(True, alpha=0.25)

    axes[-1].set_xlim(0.0, 2.0)
    axes[-1].set_xlabel(f"Phase  (Epoch Min = HJD {t0_hjd:.5f},  Period = {period:.6f} d)", fontsize=10.5, fontweight="bold")
    fig.suptitle(
        f"Gaia DR3 {GAIA_ID} — Multi-Survey Phase-Folded Light Curves\n(ZTF DR24 catflags==0 + ATLAS Forced Photometry Task 5424357)",
        fontsize=11.5,
        fontweight="bold",
        y=0.992,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.955])
    out_path = PLOTS_DIR / "vsx-phase-folded-4band.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def render_2021_and_2p_plot(
    datasets: dict[str, dict[str, np.ndarray]],
    t0_hjd: float,
    period: float,
) -> Path:
    fig, axes = plt.subplots(2, 2, figsize=(12.0, 7.6), dpi=180)
    fig.patch.set_facecolor("white")

    # 2021 season window: HJD 2459215.5 (2021-01-01) .. 2459580.5 (2022-01-01)
    hjd_2021_lo, hjd_2021_hi = 2459215.5, 2459580.5

    # Top-left: 2021 high-amplitude season ZTF r + ATLAS o folded at P
    ax = axes[0, 0]
    for key, label, col, off in [
        ("ztf_r", "ZTF r (2021)", "#d62728", 0.0),
        ("atlas_o", "ATLAS o (2021, +0.38 mag offset)", "#ff7f0e", 0.38),
    ]:
        d = datasets[key]
        sel = (d["hjd"] >= hjd_2021_lo) & (d["hjd"] < hjd_2021_hi)
        ph = ((d["hjd"][sel] - t0_hjd) / period) % 1.0
        m = d["mag"][sel] + off
        e = d["err"][sel]
        ax.errorbar(np.concatenate([ph, ph + 1]), np.concatenate([m, m]), yerr=np.concatenate([e, e]),
                    fmt="o", ms=3.5, color=col, alpha=0.55, elinewidth=0.6, label=f"{label} (n={int(np.sum(sel))})")
    ax.invert_yaxis()
    ax.set_xlim(0, 2)
    ax.set_title("High-Amplitude Season (2021) at P = 0.634617 d", fontsize=10, fontweight="bold")
    ax.set_ylabel("Mag (bright up)")
    ax.legend(fontsize=8, loc="upper right")
    ax.grid(True, alpha=0.25)

    # Top-right: 2022 low-amplitude collapse season ZTF r + ATLAS o folded at P
    hjd_2022_lo, hjd_2022_hi = 2459580.5, 2459945.5
    ax = axes[0, 1]
    for key, label, col, off in [
        ("ztf_r", "ZTF r (2022)", "#d62728", 0.0),
        ("atlas_o", "ATLAS o (2022, +0.38 mag offset)", "#ff7f0e", 0.38),
    ]:
        d = datasets[key]
        sel = (d["hjd"] >= hjd_2022_lo) & (d["hjd"] < hjd_2022_hi)
        ph = ((d["hjd"][sel] - t0_hjd) / period) % 1.0
        m = d["mag"][sel] + off
        e = d["err"][sel]
        ax.errorbar(np.concatenate([ph, ph + 1]), np.concatenate([m, m]), yerr=np.concatenate([e, e]),
                    fmt="o", ms=3.5, color=col, alpha=0.55, elinewidth=0.6, label=f"{label} (n={int(np.sum(sel))})")
    ax.invert_yaxis()
    ax.set_xlim(0, 2)
    ax.set_title("Low-Amplitude Collapse (2022) at P = 0.634617 d (Starspot Evolution)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Mag (bright up)")
    ax.legend(fontsize=8, loc="upper right")
    ax.grid(True, alpha=0.25)

    # Bottom-left: ZTF r all seasons folded at 2P = 1.269234 d
    ax = axes[1, 0]
    d = datasets["ztf_r"]
    p2 = 2.0 * period
    ph = ((d["hjd"] - t0_hjd) / p2) % 1.0
    ax.errorbar(np.concatenate([ph, ph + 1]), np.concatenate([d["mag"], d["mag"]]),
                yerr=np.concatenate([d["err"], d["err"]]), fmt=".", ms=3.0, color="#d62728", alpha=0.35, elinewidth=0.5)
    f2p = fit_fourier(d["hjd"], d["mag"], d["err"], p2, t0_hjd, n_harm=4)
    ax.plot(np.concatenate([f2p["grid_ph"], f2p["grid_ph"] + 1]),
            np.concatenate([f2p["model_grid"], f2p["model_grid"]]), color="black", lw=1.6, label="4-harm fit at 2P")
    ax.invert_yaxis()
    ax.set_xlim(0, 2)
    ax.set_title(f"ZTF r Folded at 2P = {p2:.6f} d (No Distinct Min I / Min II Depth)", fontsize=10, fontweight="bold")
    ax.set_xlabel("Phase (2P)")
    ax.set_ylabel("ZTF r (mag, bright up)")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.25)

    # Bottom-right: ATLAS o all seasons folded at 2P = 1.269234 d
    ax = axes[1, 1]
    d = datasets["atlas_o"]
    ph = ((d["hjd"] - t0_hjd) / p2) % 1.0
    ax.errorbar(np.concatenate([ph, ph + 1]), np.concatenate([d["mag"], d["mag"]]),
                yerr=np.concatenate([d["err"], d["err"]]), fmt=".", ms=2.5, color="#ff7f0e", alpha=0.25, elinewidth=0.4)
    f2p_o = fit_fourier(d["hjd"], d["mag"], d["err"], p2, t0_hjd, n_harm=4)
    ax.plot(np.concatenate([f2p_o["grid_ph"], f2p_o["grid_ph"] + 1]),
            np.concatenate([f2p_o["model_grid"], f2p_o["model_grid"]]), color="black", lw=1.6, label="4-harm fit at 2P")
    ax.invert_yaxis()
    ax.set_xlim(0, 2)
    ax.set_title(f"ATLAS o Folded at 2P = {p2:.6f} d (Symmetric Halves)", fontsize=10, fontweight="bold")
    ax.set_xlabel("Phase (2P)")
    ax.set_ylabel("ATLAS o (mag, bright up)")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.25)

    fig.suptitle(
        f"Gaia DR3 {GAIA_ID} — Seasonal Starspot Amplitude Evolution (2021 vs 2022) & 2P Comparison",
        fontsize=12,
        fontweight="bold",
        y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    out_path = PLOTS_DIR / "vsx-phase-folded-2021-vs-2p.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def main() -> None:
    print(f"[{utc_now()}] Generating VSX human-review dossier artifacts for Gaia DR3 {GAIA_ID}")
    ztf = load_ztf_catflags0()
    atlas = load_atlas_clean()
    datasets = {**ztf, **atlas}

    # Reference epoch T0 (minimum light = faintest mag, VSX convention for dark-spotted ROT/BY)
    # Anchor near median HJD of ATLAS o + ZTF r (~2459800) using ATLAS o (highest S/N, n=2826)
    t_anchor = float(np.median(datasets["atlas_o"]["hjd"]))
    fit_o_all = fit_fourier(datasets["atlas_o"]["hjd"], datasets["atlas_o"]["mag"], datasets["atlas_o"]["err"], P_ADOPTED, t_anchor, n_harm=2)
    t0_min_hjd = fit_o_all["t0_min_hjd"]
    e_t0_days = fit_o_all["e_t0_days"]

    # Fit all 4 bands relative to this unified T0_min_hjd (all-time and 2021 high-amplitude season)
    hjd_2021_lo, hjd_2021_hi = 2459215.5, 2459580.5
    band_summary: dict[str, Any] = {}
    for band, d in datasets.items():
        f_all = fit_fourier(d["hjd"], d["mag"], d["err"], P_ADOPTED, t0_min_hjd, n_harm=2)
        sel21 = (d["hjd"] >= hjd_2021_lo) & (d["hjd"] < hjd_2021_hi)
        f_2021 = None
        if int(np.sum(sel21)) >= 15:
            f_2021 = fit_fourier(d["hjd"][sel21], d["mag"][sel21], d["err"][sel21], P_ADOPTED, t0_min_hjd, n_harm=2)
        p5, p50, p95 = np.percentile(d["mag"], [5, 50, 95])
        band_summary[band] = {
            "n_points": int(len(d["hjd"])),
            "hjd_min": round(float(np.min(d["hjd"])), 5),
            "hjd_max": round(float(np.max(d["hjd"])), 5),
            "median_mag": round(float(p50), 4),
            "p05_p95_range": [round(float(p5), 4), round(float(p95), 4)],
            "all_time_2harm": {
                "mag_max_bright": f_all["mag_max_bright"],
                "mag_min_faint": f_all["mag_min_faint"],
                "ptp_amplitude": f_all["ptp_amplitude"],
                "phase_of_min_rel_t0": round(float((f_all["ph_min_light"] + 0.5) % 1.0 - 0.5), 4),
            },
            "season_2021_2harm": (
                {
                    "n_points": int(np.sum(sel21)),
                    "mag_max_bright": f_2021["mag_max_bright"],
                    "mag_min_faint": f_2021["mag_min_faint"],
                    "ptp_amplitude": f_2021["ptp_amplitude"],
                    "phase_of_min_rel_t0": round(float((f_2021["ph_min_light"] + 0.5) % 1.0 - 0.5), 4),
                }
                if f_2021
                else None
            ),
        }

    # Fetch real archival cutouts & render finding chart
    print("  Fetching archival cutouts (Legacy Surveys DR10 & Pan-STARRS1 gri)...")
    images = fetch_archival_images()
    fc_path = render_finding_chart(images)
    p4_path = render_4band_phase_plot(datasets, {}, t0_min_hjd, P_ADOPTED)
    p2_path = render_2021_and_2p_plot(datasets, t0_min_hjd, P_ADOPTED)

    evidence = {
        "generated_at": utc_now(),
        "target_gaia_dr3": GAIA_ID,
        "period_adopted_days": round(P_ADOPTED, 6),
        "period_uncertainty_days": round(E_P_ADOPTED, 6),
        "period_inputs": {
            "ztf_r": {"period": P_ZTF_R, "err": E_P_ZTF_R},
            "atlas_o": {"period": P_ATLAS_O, "err": E_P_ATLAS_O},
        },
        "epoch_min_hjd": round(t0_min_hjd, 5),
        "epoch_min_uncertainty_days": round(e_t0_days, 5),
        "epoch_convention": "Minimum light (faintest magnitude = phase 0.0, VSX convention for dark-spotted ROT/BY variables)",
        "time_conversion": {
            "ztf_dr24_hats": "HJD = HMJD + 2400000.5 (no double heliocentric correction)",
            "atlas_forcedphot": f"HJD = MJD + 2400000.5 + astropy heliocentric light_travel_time (range {atlas['atlas_o']['ltt_min_sec']:.1f} to {atlas['atlas_o']['ltt_max_sec']:.1f} s)",
        },
        "bands": band_summary,
        "archival_images": {
            k: {mk: mv for mk, mv in v.items() if mk != "image"}
            for k, v in images.items()
        },
        "plots": [
            str(fc_path.relative_to(STUDY_DIR)),
            str(p4_path.relative_to(STUDY_DIR)),
            str(p2_path.relative_to(STUDY_DIR)),
        ],
    }
    (EVIDENCE_DIR / "vsx-computed-parameters.json").write_text(
        json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"  Period = {P_ADOPTED:.6f} ± {E_P_ADOPTED:.6f} d")
    print(f"  Epoch (Min, HJD) = {t0_min_hjd:.5f} ± {e_t0_days:.5f}")
    for b, s in band_summary.items():
        s21 = s["season_2021_2harm"]
        s21_str = f"2021: {s21['mag_max_bright']:.3f}-{s21['mag_min_faint']:.3f} (A={s21['ptp_amplitude']:.3f})" if s21 else "2021: n/a"
        print(f"  {b}: n={s['n_points']} all={s['all_time_2harm']['mag_max_bright']:.3f}-{s['all_time_2harm']['mag_min_faint']:.3f} (A={s['all_time_2harm']['ptp_amplitude']:.3f}) ph_min={s['all_time_2harm']['phase_of_min_rel_t0']:+.3f} | {s21_str}")
    print(f"[{utc_now()}] Done.")


if __name__ == "__main__":
    main()
