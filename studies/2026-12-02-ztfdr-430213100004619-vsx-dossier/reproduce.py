#!/usr/bin/env python3
"""Final pre-submission verification and VSX dossier generator for Gaia DR3 4408522284236062592 (HQ-003).

Reads immutable local ZTF DR24 HATS (catflags == 0) and ATLAS Forced Photometry Task 5425086,
unifies timestamps to HJD (ZTF HMJD + 2400000.5; ATLAS MJD + astropy heliocentric LTT),
performs:
  1. Final 4-band blind period recovery, period uncertainty (local chi2 curvature + 200x bootstrap),
     inverse-variance weighted period, alias/sideband/window-function check, and P/2 vs P vs 2P test.
  2. Synchronized multi-season (2018-2025) amplitude, phase-of-minimum, and mean-magnitude evolution
     across ZTF r and ATLAS o.
  3. Wavelength dependence of variability amplitude across ZTF g (472 nm), ATLAS c (533 nm),
     ZTF r (634 nm), and ATLAS o (679 nm) for both all-time and peak-activity seasons.
  4. Real archival Finding Chart (DESI Legacy Surveys DR10 3'x3' and Pan-STARRS1 gri 1'x1')
     with SHA-256 provenance.
  5. High-resolution VSX-ready figures (bright-up, 2 cycles, phase 0.0 = minimum light).
"""

from __future__ import annotations

import hashlib
import io
import json
import math
import os
import sys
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

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))
from ultrastronomy import mission_discovery as MD, periods2

STUDY_DIR = Path(__file__).resolve().parent
EVIDENCE_DIR = STUDY_DIR / "evidence"
PLOTS_DIR = STUDY_DIR / "plots"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
PLOTS_DIR.mkdir(parents=True, exist_ok=True)

GAIA_ID = "4408522284236062592"
R_OID = 430213100004619
G_OID = 430113100003177
RA_2016 = 244.89822027
DEC_2016 = 0.71302919
PM_RA = -8.584
PM_DEC = -6.327
RA_J2000 = 244.89825842
DEC_J2000 = 0.71305731

UNTIL_HMJD = 61041.0
HMJD_TO_HJD = 2400000.5

HATS_PARQUET = Path(
    os.environ.get(
        "ULTRA_ZTF_PARQUET",
        "/home/yuiseki/Workspaces/data/ultrastronomy/hats/ztf_dr24/lc/dataset/Norder=5/Dir=0/Npix=7831/part0.snappy.parquet",
    )
)
ATLAS_FILE = Path(
    os.environ.get(
        "ULTRA_ATLAS_FILE",
        "/home/yuiseki/Workspaces/data/ultrastronomy/atlas/job5425086.txt",
    )
)
USER_AGENT = "ultrastronomy-vsx-dossier/1.0 (https://github.com/yuiseki/ultrastronomy)"

EFFECTIVE_WAVELENGTH_NM = {
    "ztf_g": 472.0,
    "atlas_c": 533.0,
    "ztf_r": 634.0,
    "atlas_o": 679.0,
}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_ztf_catflags0() -> dict[str, dict[str, np.ndarray]]:
    con = duckdb.connect(":memory:")
    con.execute("SET threads=4; SET memory_limit='4GB';")
    rows = con.execute(
        "SELECT objectid, lightcurve.hmjd, lightcurve.mag, lightcurve.magerr, lightcurve.catflags "
        f"FROM read_parquet('{HATS_PARQUET}') WHERE objectid IN ({R_OID}, {G_OID})"
    ).fetchall()
    out: dict[str, dict[str, np.ndarray]] = {}
    for oid, hmjd, mag, magerr, cf in rows:
        band = "ztf_r" if int(oid) == R_OID else "ztf_g"
        ts, ms, es = [], [], []
        n_raw = 0
        for t, m, e, c in zip(hmjd, mag, magerr, cf):
            if t is None or m is None or e is None or c is None:
                continue
            n_raw += 1
            if int(c) != 0:
                continue
            tf, mf, ef = float(t), float(m), float(e)
            if tf < UNTIL_HMJD and math.isfinite(tf) and math.isfinite(mf) and math.isfinite(ef):
                ts.append(tf + HMJD_TO_HJD)
                ms.append(mf)
                es.append(ef)
        order = np.argsort(ts)
        out[band] = {
            "hjd": np.array(ts)[order],
            "mag": np.array(ms)[order],
            "err": np.array(es)[order],
            "n_raw": n_raw,
        }
    return out


def load_atlas_clean() -> dict[str, dict[str, Any]]:
    raw = []
    for ln in ATLAS_FILE.read_text(encoding="utf-8", errors="replace").splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        p = s.split()
        if len(p) < 18:
            continue
        try:
            raw.append({
                "mjd": float(p[0]),
                "m": float(p[1]),
                "dm": float(p[2]),
                "uJy": float(p[3]),
                "duJy": float(p[4]),
                "F": p[5],
                "err": int(p[6]),
                "chi_n": float(p[7]),
            })
        except ValueError:
            continue

    sc = SkyCoord(ra=RA_J2000 * u.deg, dec=DEC_J2000 * u.deg, frame="icrs")
    loc = EarthLocation.of_site("Haleakala")

    out: dict[str, dict[str, Any]] = {}
    for band_code, key in [("o", "atlas_o"), ("c", "atlas_c")]:
        b = [r for r in raw if r["F"] == band_code]
        clean = [
            r for r in b
            if r["err"] == 0 and r["m"] > 0 and r["dm"] > 0 and r["uJy"] > 0 and r["duJy"] > 0
            and (r["uJy"] / r["duJy"]) >= 5.0 and r["dm"] <= 0.25 and r["chi_n"] <= 10.0
        ]
        m_arr = np.array([r["m"] for r in clean])
        med = float(np.median(m_arr))
        mad = float(np.median(np.abs(m_arr - med)))
        sigma = max(1.4826 * mad, 0.01)
        clipped = [r for r in clean if abs(r["m"] - med) <= 5.0 * sigma]

        mjds = np.array([r["mjd"] for r in clipped])
        t_ast = Time(mjds, format="mjd", scale="utc", location=loc)
        ltt = t_ast.light_travel_time(sc, kind="heliocentric").to_value(u.day)
        hjd = mjds + HMJD_TO_HJD + ltt
        order = np.argsort(hjd)
        out[key] = {
            "hjd": hjd[order],
            "mag": np.array([r["m"] for r in clipped])[order],
            "err": np.array([r["dm"] for r in clipped])[order],
            "n_raw": len(b),
            "n_clean": len(clean),
            "n_5mad": len(clipped),
        }
    return out


def fit_fourier(t: np.ndarray, m: np.ndarray, e: np.ndarray, period: float, t_ref: float, n_harm: int = 2) -> dict[str, Any]:
    w = 1.0 / np.maximum(e, 0.005) ** 2
    dt = t - t_ref
    cols = [np.ones_like(dt)]
    for k in range(1, n_harm + 1):
        ang = 2.0 * math.pi * k * dt / period
        cols.append(np.cos(ang))
        cols.append(np.sin(ang))
    X = np.column_stack(cols)
    WX = X * w[:, None]
    beta = np.linalg.lstsq(WX.T @ X, WX.T @ m, rcond=None)[0]
    pred = X @ beta
    resid = m - pred
    chi2 = float(np.sum(w * resid ** 2))
    dof = max(len(t) - len(beta), 1)
    chi2_red = chi2 / dof
    bic = chi2 + len(beta) * math.log(max(len(t), 1))

    grid = np.linspace(0.0, 1.0, 2000, endpoint=False)
    Xg = [np.ones_like(grid)]
    for k in range(1, n_harm + 1):
        ang = 2.0 * math.pi * k * grid
        Xg.append(np.cos(ang))
        Xg.append(np.sin(ang))
    yg = np.column_stack(Xg) @ beta
    idx_min = int(np.argmax(yg))  # faintest = largest mag
    idx_max = int(np.argmin(yg))  # brightest = smallest mag
    ph_min = float(grid[idx_min])
    return {
        "mean": round(float(beta[0]), 4),
        "mag_max_bright": round(float(yg[idx_max]), 4),
        "mag_min_faint": round(float(yg[idx_min]), 4),
        "ptp_amp": round(float(yg[idx_min] - yg[idx_max]), 4),
        "ph_min": ph_min,
        "t0_min_hjd": float(t_ref + ph_min * period),
        "chi2": round(chi2, 2),
        "chi2_red": round(chi2_red, 4),
        "bic": round(bic, 2),
        "dof": dof,
        "grid": grid,
        "model": yg,
    }


def refine_period_and_uncertainty(
    t: np.ndarray, m: np.ndarray, e: np.ndarray, p_init: float, n_boot: int = 200, seed: int = 42
) -> dict[str, Any]:
    """Refine period on fine frequency grid around p_init via 2-harmonic weighted chi2,
    and estimate 1-sigma uncertainty from both 200x bootstrap resampling and Delta-chi2 curvature."""
    t0 = float(np.median(t))
    baseline = float(np.max(t) - np.min(t))
    f0 = 1.0 / p_init
    df_half = 1.5 / max(baseline, 100.0)
    freqs = np.linspace(f0 - df_half, f0 + df_half, 601)

    def eval_chi2(tt: np.ndarray, mm: np.ndarray, ee: np.ndarray, freq_grid: np.ndarray) -> np.ndarray:
        w = 1.0 / np.maximum(ee, 0.005) ** 2
        dt = tt - t0
        chi2s = np.empty(len(freq_grid))
        for i, f in enumerate(freq_grid):
            ang1 = 2.0 * math.pi * f * dt
            ang2 = 2.0 * ang1
            X = np.column_stack([np.ones_like(dt), np.cos(ang1), np.sin(ang1), np.cos(ang2), np.sin(ang2)])
            WX = X * w[:, None]
            beta = np.linalg.lstsq(WX.T @ X, WX.T @ mm, rcond=None)[0]
            r = mm - X @ beta
            chi2s[i] = float(np.sum(w * r * r))
        return chi2s

    chi2s = eval_chi2(t, m, e, freqs)
    best_i = int(np.argmin(chi2s))
    f_best = float(freqs[best_i])
    p_best = 1.0 / f_best
    chi2_min = float(chi2s[best_i])
    dof = max(len(t) - 5, 1)
    # Rescale chi2 to reduced chi2 = 1 for realistic formal error
    chi2_scaled = chi2s / max(chi2_min / dof, 1.0)
    # Local parabolic curvature around best_i
    if 1 <= best_i < len(freqs) - 1:
        df_step = float(freqs[1] - freqs[0])
        d2 = (chi2_scaled[best_i + 1] - 2.0 * chi2_scaled[best_i] + chi2_scaled[best_i - 1]) / (df_step ** 2)
        sigma_f_curv = math.sqrt(2.0 / max(d2, 1e-12))
    else:
        sigma_f_curv = df_half / 10.0
    sigma_p_curv = sigma_f_curv * (p_best ** 2)

    # Bootstrap resampling (200 draws) on tighter grid around f_best
    rng = np.random.default_rng(seed)
    f_boot_grid = np.linspace(f_best - 6.0 * sigma_f_curv, f_best + 6.0 * sigma_f_curv, 121)
    boot_ps = []
    n = len(t)
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        c = eval_chi2(t[idx], m[idx], e[idx], f_boot_grid)
        boot_ps.append(1.0 / float(f_boot_grid[int(np.argmin(c))]))
    boot_arr = np.array(boot_ps)
    sigma_p_boot = float(np.std(boot_arr, ddof=1))
    sigma_p_adopted = max(sigma_p_curv, sigma_p_boot)

    return {
        "p_refined": round(p_best, 6),
        "sigma_p_curv": round(sigma_p_curv, 6),
        "sigma_p_boot": round(sigma_p_boot, 6),
        "sigma_p_adopted": round(sigma_p_adopted, 6),
        "baseline_days": round(baseline, 2),
        "n_cycles": round(baseline / p_best, 1),
        "n_boot": n_boot,
    }


def check_aliases_and_harmonics(t: np.ndarray, m: np.ndarray, e: np.ndarray, p_adopted: float, t_ref: float) -> dict[str, Any]:
    f0 = 1.0 / p_adopted
    f_sid = 1.002737909
    candidates = {
        "P": p_adopted,
        "P/2": p_adopted / 2.0,
        "2P": p_adopted * 2.0,
        "alias_plus_1d": 1.0 / (f0 + f_sid),
        "alias_minus_1d": 1.0 / abs(f0 - f_sid),
        "alias_1d": 1.0,
        "alias_sidereal": 1.0 / f_sid,
    }
    res: dict[str, Any] = {}
    for label, p_test in candidates.items():
        n_harm = 4 if label == "2P" else 2
        fit = fit_fourier(t, m, e, p_test, t_ref, n_harm=n_harm)
        entry = {
            "period": round(p_test, 6),
            "n_harm": n_harm,
            "chi2_red": fit["chi2_red"],
            "bic": fit["bic"],
            "ptp_amp": fit["ptp_amp"],
        }
        if label == "2P":
            # Measure primary vs secondary minimum depths in 2P fold
            yg = fit["model"]
            half = len(yg) // 2
            min1 = float(np.max(yg[:half]))
            min2 = float(np.max(yg[half:]))
            entry["min1_mag"] = round(min1, 4)
            entry["min2_mag"] = round(min2, 4)
            entry["min_diff_mag"] = round(abs(min1 - min2), 4)
        res[label] = entry

    # Window function power at f0 and 1-day sidereal frequency
    dt = t - np.min(t)
    win_f0 = float(np.abs(np.mean(np.exp(-2j * np.pi * f0 * dt))) ** 2)
    win_1d = float(np.abs(np.mean(np.exp(-2j * np.pi * f_sid * dt))) ** 2)
    is_alias, alias_reason = MD.near_alias_2pct(p_adopted)
    return {
        "models": res,
        "window_power_at_P": round(win_f0, 5),
        "window_power_at_1d_sidereal": round(win_1d, 5),
        "near_standard_alias_2pct": is_alias,
        "alias_note": alias_reason,
    }


def seasonal_analysis(t_hjd: np.ndarray, m: np.ndarray, e: np.ndarray, period: float, t0_hjd: float) -> list[dict[str, Any]]:
    years = Time(t_hjd, format="jd", scale="utc").jyear.astype(int)
    out = []
    for yr in sorted(set(int(y) for y in years)):
        mask = years == yr
        n = int(np.sum(mask))
        if n < 20:
            continue
        fit = fit_fourier(t_hjd[mask], m[mask], e[mask], period, t0_hjd, n_harm=2)
        ph = fit["ph_min"]
        if ph > 0.5:
            ph -= 1.0
        out.append({
            "year": yr,
            "n": n,
            "mean": fit["mean"],
            "mag_max_bright": fit["mag_max_bright"],
            "mag_min_faint": fit["mag_min_faint"],
            "ptp_amp": fit["ptp_amp"],
            "ph_min_rel": round(ph, 4),
        })
    return out


def fetch_bytes(url: str, timeout: int = 30) -> tuple[bytes, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    return data, hashlib.sha256(data).hexdigest()


def make_finding_chart() -> dict[str, Any]:
    leg_url = (
        f"https://www.legacysurvey.org/viewer/jpeg-cutout?"
        f"ra={RA_J2000:.6f}&dec={DEC_J2000:.6f}&size=360&layer=ls-dr10&pixscale=0.5"
    )
    leg_bytes, leg_sha = fetch_bytes(leg_url)
    leg_img = Image.open(io.BytesIO(leg_bytes))

    ps_list_url = f"https://ps1images.stsci.edu/cgi-bin/ps1filenames.py?ra={RA_J2000:.6f}&dec={DEC_J2000:.6f}&filters=gri"
    ps_list_bytes, _ = fetch_bytes(ps_list_url)
    fmap = {}
    for ln in ps_list_bytes.decode("utf-8", errors="replace").splitlines()[1:]:
        parts = ln.split()
        if len(parts) >= 8:
            fmap[parts[4]] = parts[7]
    ps_url = (
        f"https://ps1images.stsci.edu/cgi-bin/fitscut.cgi?ra={RA_J2000:.6f}&dec={DEC_J2000:.6f}&size=240&format=jpg"
        f"&red={urllib.parse.quote(fmap['i'])}&green={urllib.parse.quote(fmap['r'])}&blue={urllib.parse.quote(fmap['g'])}"
    )
    ps_bytes, ps_sha = fetch_bytes(ps_url)
    ps_img = Image.open(io.BytesIO(ps_bytes))

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(12, 6), dpi=160)
    ax0.imshow(leg_img)
    ax0.set_title("DESI Legacy Surveys DR10 (3' × 3', 0.5\"/px)", fontsize=11, fontweight="bold")
    cx, cy = 180.0, 180.0
    for d1, d2, e1, e2 in [(8, 22, 0, 0), (-22, -8, 0, 0), (0, 0, 8, 22), (0, 0, -22, -8)]:
        ax0.plot([cx + d1, cx + d2], [cy + e1, cy + e2], color="#00ff88", lw=1.6)
    ax0.text(cx + 14, cy - 18, f"Target\nGaia DR3\n{GAIA_ID}", color="#00ff88", fontsize=8.5, fontweight="bold",
             bbox=dict(facecolor="black", alpha=0.65, edgecolor="none", pad=2))
    ax0.plot([24, 84], [334, 334], color="white", lw=2.5)
    ax0.text(54, 324, '30"', color="white", fontsize=9, ha="center", fontweight="bold")
    ax0.annotate("", xy=(325, 290), xytext=(325, 334), arrowprops=dict(arrowstyle="->", color="white", lw=1.8))
    ax0.text(325, 282, "N", color="white", fontsize=9.5, ha="center", fontweight="bold")
    ax0.annotate("", xy=(281, 334), xytext=(325, 334), arrowprops=dict(arrowstyle="->", color="white", lw=1.8))
    ax0.text(273, 338, "E", color="white", fontsize=9.5, ha="center", fontweight="bold")
    ax0.set_xticks([]); ax0.set_yticks([])

    ax1.imshow(ps_img)
    ax1.set_title("Pan-STARRS1 gri Zoom (1' × 1', 0.25\"/px)", fontsize=11, fontweight="bold")
    cx1, cy1 = 120.0, 120.0
    for d1, d2, e1, e2 in [(10, 26, 0, 0), (-26, -10, 0, 0), (0, 0, 10, 26), (0, 0, -26, -10)]:
        ax1.plot([cx1 + d1, cx1 + d2], [cy1 + e1, cy1 + e2], color="#00ff88", lw=1.6)
    ax1.add_patch(plt.Circle((cx1, cy1), 2.0 / 0.25, fill=False, edgecolor="#00ff88", lw=1.2, label='ZTF 2" radius'))
    ax1.add_patch(plt.Circle((cx1, cy1), 7.0 / 0.25, fill=False, edgecolor="#ff9f1c", lw=1.4, ls="--", label='ATLAS 7" radius'))
    ax1.add_patch(plt.Circle((cx1, cy1), 27.1 / 0.25, fill=False, edgecolor="#66d9ff", lw=1.1, ls=":", label='27.1" (nearest Gaia G=19.81)'))
    ax1.plot([18, 58], [222, 222], color="white", lw=2.5)
    ax1.text(38, 215, '10"', color="white", fontsize=9, ha="center", fontweight="bold")
    ax1.annotate("", xy=(215, 190), xytext=(215, 222), arrowprops=dict(arrowstyle="->", color="white", lw=1.8))
    ax1.text(215, 184, "N", color="white", fontsize=9.5, ha="center", fontweight="bold")
    ax1.annotate("", xy=(183, 222), xytext=(215, 222), arrowprops=dict(arrowstyle="->", color="white", lw=1.8))
    ax1.text(177, 225, "E", color="white", fontsize=9.5, ha="center", fontweight="bold")
    ax1.legend(loc="upper left", fontsize=8.5, facecolor="black", labelcolor="white", framealpha=0.72)
    ax1.set_xticks([]); ax1.set_yticks([])

    fig.suptitle(f"Archival Finding Chart: Gaia DR3 {GAIA_ID} (J2000 16 19 35.58 +00 42 47.0)", fontsize=12, fontweight="bold", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(PLOTS_DIR / "finding-chart-archival.png", dpi=160)
    plt.close(fig)
    return {
        "legacy_dr10": {"url": leg_url, "sha256": leg_sha, "bytes": len(leg_bytes)},
        "ps1_gri": {"url": ps_url, "sha256": ps_sha, "bytes": len(ps_bytes)},
    }


def make_4band_phase_plot(bands: dict[str, dict[str, Any]], fits: dict[str, dict[str, Any]], p_adopted: float, e_p: float, t0_hjd: float) -> None:
    specs = [
        ("ztf_g", "ZTF DR24 g (catflags==0, 472 nm)", "#1f77b4"),
        ("atlas_c", "ATLAS c (5-MAD clean, 533 nm)", "#17becf"),
        ("ztf_r", "ZTF DR24 r (catflags==0, 634 nm)", "#d62728"),
        ("atlas_o", "ATLAS o (5-MAD clean, 679 nm)", "#ff7f0e"),
    ]
    fig, axes = plt.subplots(4, 1, figsize=(10.5, 11.5), dpi=160, sharex=True)
    for ax, (key, title, color) in zip(axes, specs):
        d = bands[key]
        f = fits[key]
        ph = ((d["hjd"] - t0_hjd) / p_adopted) % 1.0
        ph2 = np.concatenate([ph, ph + 1.0])
        m2 = np.concatenate([d["mag"], d["mag"]])
        e2 = np.concatenate([d["err"], d["err"]])
        ax.errorbar(ph2, m2, yerr=e2, fmt=".", color=color, alpha=0.22, ms=3, elinewidth=0.5, rasterized=True)

        # 20 phase-binned medians
        edges = np.linspace(0.0, 1.0, 21)
        bx, by, be = [], [], []
        for i in range(20):
            mask = (ph >= edges[i]) & (ph < edges[i + 1])
            if np.sum(mask) >= 3:
                bx.append(0.5 * (edges[i] + edges[i + 1]))
                by.append(float(np.median(d["mag"][mask])))
                be.append(float(1.4826 * np.median(np.abs(d["mag"][mask] - by[-1])) / math.sqrt(np.sum(mask))))
        bx_arr = np.array(bx); by_arr = np.array(by); be_arr = np.array(be)
        ax.errorbar(np.concatenate([bx_arr, bx_arr + 1.0]), np.concatenate([by_arr, by_arr]),
                    yerr=np.concatenate([be_arr, be_arr]), fmt="o", color="black", mfc="white", ms=4.5, lw=1.0, zorder=5, label="Phase-binned median")
        g2 = np.concatenate([f["grid"], f["grid"] + 1.0])
        y2 = np.concatenate([f["model"], f["model"]])
        ax.plot(g2, y2, color="black", lw=1.8, zorder=6, label=f"2-harm fit (amp={f['ptp_amp']:.3f} mag)")
        ax.axvline(1.0, color="gray", ls=":", lw=0.9)
        ax.invert_yaxis()
        ax.set_ylabel("Mag (bright up)")
        ax.set_title(f"{title} | n={len(d['hjd'])} | Range: {f['mag_max_bright']:.3f}–{f['mag_min_faint']:.3f} mag", loc="left", fontsize=9.8, fontweight="bold")
        ax.grid(True, alpha=0.25)
        ax.legend(loc="upper right", fontsize=8.2)
    axes[-1].set_xlim(0.0, 2.0)
    axes[-1].set_xlabel(f"Phase (P = {p_adopted:.6f} ± {e_p:.6f} d; Epoch Min = HJD {t0_hjd:.4f})", fontweight="bold")
    fig.suptitle(f"Gaia DR3 {GAIA_ID} (ZTFDR-{R_OID}) — 4-Band Phase-Folded Light Curves (ZTF DR24 + ATLAS)", fontsize=10.5, fontweight="bold", y=0.99)
    plt.tight_layout(rect=[0, 0, 1, 0.975])
    fig.savefig(PLOTS_DIR / "vsx-phase-folded-4band.png", dpi=160)
    plt.close(fig)


def make_seasonal_and_wavelength_plot(
    seas_r: list[dict[str, Any]],
    seas_o: list[dict[str, Any]],
    bands: dict[str, dict[str, Any]],
    fits_all: dict[str, dict[str, Any]],
    fits_peak: dict[str, dict[str, Any]],
    p_adopted: float,
    t0_hjd: float,
) -> None:
    fig = plt.figure(figsize=(12.5, 9.2), dpi=160)
    gs = fig.add_gridspec(3, 2, width_ratios=[1.15, 1.0], hspace=0.35, wspace=0.25)

    # Left column: 3 synchronized seasonal panels (ZTF r vs ATLAS o)
    ax_amp = fig.add_subplot(gs[0, 0])
    ax_ph = fig.add_subplot(gs[1, 0], sharex=ax_amp)
    ax_mean = fig.add_subplot(gs[2, 0], sharex=ax_amp)

    yr_r = [s["year"] for s in seas_r]
    yr_o = [s["year"] for s in seas_o]

    ax_amp.plot(yr_r, [s["ptp_amp"] for s in seas_r], "o-", color="#d62728", lw=1.8, label="ZTF r")
    ax_amp.plot(yr_o, [s["ptp_amp"] for s in seas_o], "s--", color="#ff7f0e", lw=1.8, label="ATLAS o")
    ax_amp.set_ylabel("Peak-to-Peak Amp (mag)")
    ax_amp.set_title("Synchronized Seasonal Starspot Evolution (ZTF r vs ATLAS o)", fontweight="bold", fontsize=10)
    ax_amp.grid(True, alpha=0.25)
    ax_amp.legend(fontsize=8.5)

    ax_ph.plot(yr_r, [s["ph_min_rel"] for s in seas_r], "o-", color="#d62728", lw=1.8, label="ZTF r")
    ax_ph.plot(yr_o, [s["ph_min_rel"] for s in seas_o], "s--", color="#ff7f0e", lw=1.8, label="ATLAS o")
    ax_ph.set_ylim(-0.5, 0.5)
    ax_ph.axhline(0.0, color="gray", ls=":", lw=0.9)
    ax_ph.set_ylabel("Phase of Min (cycles)")
    ax_ph.grid(True, alpha=0.25)

    # Mean magnitude offset from overall median for direct comparison
    med_r = float(np.median([s["mean"] for s in seas_r]))
    med_o = float(np.median([s["mean"] for s in seas_o]))
    ax_mean.plot(yr_r, [s["mean"] - med_r for s in seas_r], "o-", color="#d62728", lw=1.8, label="ZTF r (Δmag)")
    ax_mean.plot(yr_o, [s["mean"] - med_o for s in seas_o], "s--", color="#ff7f0e", lw=1.8, label="ATLAS o (Δmag)")
    ax_mean.invert_yaxis()
    ax_mean.set_ylabel("Mean Δmag (bright up)")
    ax_mean.set_xlabel("Observing Year", fontweight="bold")
    ax_mean.grid(True, alpha=0.25)
    ax_mean.legend(fontsize=8.5)

    # Right top: Wavelength dependence of amplitude
    ax_wl = fig.add_subplot(gs[0, 1])
    keys = ["ztf_g", "atlas_c", "ztf_r", "atlas_o"]
    wls = [EFFECTIVE_WAVELENGTH_NM[k] for k in keys]
    amps_all = [fits_all[k]["ptp_amp"] for k in keys]
    amps_pk = [fits_peak[k]["ptp_amp"] for k in keys]
    ax_wl.plot(wls, amps_all, "o-", color="#1f77b4", lw=2.0, ms=7, label="All-time (2018–2025)")
    ax_wl.plot(wls, amps_pk, "s--", color="#d62728", lw=2.0, ms=7, label="High-amplitude season (2024)")
    for wl, a, lbl in zip(wls, amps_all, ["ZTF g", "ATLAS c", "ZTF r", "ATLAS o"]):
        ax_wl.annotate(lbl, (wl, a), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=8)
    ax_wl.set_xlabel("Effective Wavelength (nm)")
    ax_wl.set_ylabel("2-Harmonic Amplitude (mag)")
    ax_wl.set_title("Wavelength Dependence of Variability Amplitude", fontweight="bold", fontsize=10)
    ax_wl.grid(True, alpha=0.25)
    ax_wl.legend(fontsize=8.2)

    # Right middle + bottom: 2P = 12.360 d comparison on ATLAS o & ZTF r
    ax_2p_r = fig.add_subplot(gs[1, 1])
    ax_2p_o = fig.add_subplot(gs[2, 1], sharex=ax_2p_r)
    for ax, key, title, col in [(ax_2p_r, "ztf_r", "ZTF r Folded at 2P = 12.360 d", "#d62728"),
                                (ax_2p_o, "atlas_o", "ATLAS o Folded at 2P = 12.360 d", "#ff7f0e")]:
        d = bands[key]
        f2 = fit_fourier(d["hjd"], d["mag"], d["err"], 2.0 * p_adopted, t0_hjd, n_harm=4)
        ph = ((d["hjd"] - t0_hjd) / (2.0 * p_adopted)) % 1.0
        ax.errorbar(ph, d["mag"], yerr=d["err"], fmt=".", color=col, alpha=0.2, ms=2.5, elinewidth=0.5, rasterized=True)
        ax.plot(f2["grid"], f2["model"], color="black", lw=1.8, label=f"4-harm fit at 2P (χ²_red={f2['chi2_red']:.2f})")
        ax.invert_yaxis()
        ax.set_ylabel("Mag")
        ax.set_title(title, fontsize=9.5, fontweight="bold")
        ax.grid(True, alpha=0.25)
        ax.legend(fontsize=8, loc="upper right")
    ax_2p_o.set_xlabel("Phase at 2P (symmetric halves favour P = 6.180 d)", fontweight="bold")
    ax_2p_o.set_xlim(0.0, 1.0)

    fig.suptitle(f"Gaia DR3 {GAIA_ID} — Seasonal Spot Evolution, Wavelength Dependence & 2P Test", fontsize=12, fontweight="bold", y=0.985)
    fig.savefig(PLOTS_DIR / "vsx-seasonal-and-wavelength.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    print(f"[{utc_now()}] Running final VSX dossier verification for Gaia DR3 {GAIA_ID} (HQ-003)")
    ztf = load_ztf_catflags0()
    atlas = load_atlas_clean()
    bands = {**ztf, **atlas}

    # 1. Blind period recovery + uncertainty per band
    blind: dict[str, Any] = {}
    refined: dict[str, Any] = {}
    for key in ["ztf_r", "ztf_g", "atlas_o", "atlas_c"]:
        d = bands[key]
        b = periods2.best_period(d["hjd"], d["mag"])
        blind[key] = b
        refined[key] = refine_period_and_uncertainty(d["hjd"], d["mag"], d["err"], float(b["period"]), n_boot=200)
        print(f"  {key}: n={len(d['hjd'])}, blind P={b['period']:.6f} (logFAP={b['log10_fap']:.3f}), "
              f"refined P={refined[key]['p_refined']:.6f} ± {refined[key]['sigma_p_adopted']:.6f} d")

    # Inverse-variance weighted period from the two primary deep/high-cadence bands (ZTF r + ATLAS o)
    # and also check 4-band weighted mean
    w_r = 1.0 / (refined["ztf_r"]["sigma_p_adopted"] ** 2)
    w_o = 1.0 / (refined["atlas_o"]["sigma_p_adopted"] ** 2)
    p_2band = (refined["ztf_r"]["p_refined"] * w_r + refined["atlas_o"]["p_refined"] * w_o) / (w_r + w_o)
    e_2band = math.sqrt(1.0 / (w_r + w_o))

    w_all = sum(1.0 / (refined[k]["sigma_p_adopted"] ** 2) for k in refined)
    p_4band = sum(refined[k]["p_refined"] / (refined[k]["sigma_p_adopted"] ** 2) for k in refined) / w_all
    e_4band = math.sqrt(1.0 / w_all)

    # Check consistency between ZTF r and ATLAS o
    diff_ro = abs(refined["ztf_r"]["p_refined"] - refined["atlas_o"]["p_refined"])
    sigma_ro = math.hypot(refined["ztf_r"]["sigma_p_adopted"], refined["atlas_o"]["sigma_p_adopted"])
    z_ro = diff_ro / max(sigma_ro, 1e-9)

    p_adopted = p_4band
    # Inflate uncertainty if cross-band spread exceeds formal error
    e_adopted = max(e_4band, diff_ro / 2.0)

    # Reference epoch T0 (minimum light in ATLAS o anchored near median HJD)
    t_anchor = float(np.median(bands["atlas_o"]["hjd"]))
    fit_o_init = fit_fourier(bands["atlas_o"]["hjd"], bands["atlas_o"]["mag"], bands["atlas_o"]["err"], p_adopted, t_anchor, n_harm=2)
    t0_hjd = fit_o_init["t0_min_hjd"]

    # 2. All-time and peak-season (2024) 2-harmonic fits per band
    fits_all: dict[str, Any] = {}
    fits_peak: dict[str, Any] = {}
    for key in ["ztf_g", "atlas_c", "ztf_r", "atlas_o"]:
        d = bands[key]
        fits_all[key] = fit_fourier(d["hjd"], d["mag"], d["err"], p_adopted, t0_hjd, n_harm=2)
        yrs = Time(d["hjd"], format="jd", scale="utc").jyear.astype(int)
        m24 = yrs == 2024
        fits_peak[key] = fit_fourier(d["hjd"][m24], d["mag"][m24], d["err"][m24], p_adopted, t0_hjd, n_harm=2)

    # 3. Alias & P/2, P, 2P tests on ZTF r and ATLAS o
    alias_r = check_aliases_and_harmonics(bands["ztf_r"]["hjd"], bands["ztf_r"]["mag"], bands["ztf_r"]["err"], p_adopted, t0_hjd)
    alias_o = check_aliases_and_harmonics(bands["atlas_o"]["hjd"], bands["atlas_o"]["mag"], bands["atlas_o"]["err"], p_adopted, t0_hjd)

    # 4. Synchronized seasonal analysis
    seas_r = seasonal_analysis(bands["ztf_r"]["hjd"], bands["ztf_r"]["mag"], bands["ztf_r"]["err"], p_adopted, t0_hjd)
    seas_o = seasonal_analysis(bands["atlas_o"]["hjd"], bands["atlas_o"]["mag"], bands["atlas_o"]["err"], p_adopted, t0_hjd)

    # 5. Generate plots & archival finding chart
    make_4band_phase_plot(bands, fits_all, p_adopted, e_adopted, t0_hjd)
    make_seasonal_and_wavelength_plot(seas_r, seas_o, bands, fits_all, fits_peak, p_adopted, t0_hjd)
    cutout_meta = make_finding_chart()

    summary = {
        "generated_at": utc_now(),
        "gaia_dr3_id": GAIA_ID,
        "ztf_r_oid": R_OID,
        "ztf_g_oid": G_OID,
        "j2000": {"ra_deg": RA_J2000, "dec_deg": DEC_J2000, "ra_hms": "16 19 35.582", "dec_dms": "+00 42 47.01"},
        "provenance": {
            "ztf_parquet": str(HATS_PARQUET),
            "atlas_file": str(ATLAS_FILE),
            "atlas_sha256": sha256_file(ATLAS_FILE),
            "atlas_task_id": 5425086,
        },
        "counts": {
            k: {ck: cv for ck, cv in v.items() if ck not in ("hjd", "mag", "err")}
            for k, v in bands.items()
        },
        "blind_periods": blind,
        "refined_periods": refined,
        "adopted_ephemeris": {
            "p_2band_ro": round(p_2band, 6),
            "e_p_2band_ro": round(e_2band, 6),
            "p_4band": round(p_4band, 6),
            "e_p_4band": round(e_4band, 6),
            "p_adopted": round(p_adopted, 6),
            "e_p_adopted": round(e_adopted, 6),
            "ztf_r_vs_atlas_o_diff_d": round(diff_ro, 6),
            "ztf_r_vs_atlas_o_sigma": round(z_ro, 2),
            "epoch_min_hjd": round(t0_hjd, 5),
        },
        "wavelength_dependence": {
            k: {
                "lambda_eff_nm": EFFECTIVE_WAVELENGTH_NM[k],
                "all_time": {fk: fv for fk, fv in fits_all[k].items() if fk not in ("grid", "model")},
                "season_2024": {fk: fv for fk, fv in fits_peak[k].items() if fk not in ("grid", "model")},
            }
            for k in ["ztf_g", "atlas_c", "ztf_r", "atlas_o"]
        },
        "alias_and_harmonic_tests": {"ztf_r": alias_r, "atlas_o": alias_o},
        "seasonal_evolution": {"ztf_r": seas_r, "atlas_o": seas_o},
        "archival_cutouts": cutout_meta,
    }
    (EVIDENCE_DIR / "vsx-computed-parameters.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"  ADOPTED: P = {p_adopted:.6f} ± {e_adopted:.6f} d (ZTF r vs ATLAS o diff = {diff_ro:.6f} d, {z_ro:.2f}σ), T0_min = HJD {t0_hjd:.5f}")
    print(f"  Amps all-time (g/c/r/o): {[fits_all[k]['ptp_amp'] for k in ['ztf_g','atlas_c','ztf_r','atlas_o']]}")
    print(f"  Amps 2024     (g/c/r/o): {[fits_peak[k]['ptp_amp'] for k in ['ztf_g','atlas_c','ztf_r','atlas_o']]}")
    print(f"[{utc_now()}] Done.")


if __name__ == "__main__":
    main()
