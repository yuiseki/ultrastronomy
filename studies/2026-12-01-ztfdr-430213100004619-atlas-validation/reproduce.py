#!/usr/bin/env python3
"""Pre-registered independent ATLAS Forced Photometry validation for Gaia DR3 4408609661049194368 (Task 5424960)."""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import astropy.units as u
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from astropy.coordinates import EarthLocation, SkyCoord
from astropy.time import Time

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))
from ultrastronomy import mission_discovery as MD, periods2
from ultrastronomy.atlas_queue import AtlasJob, AtlasJobQueue

from ultrastronomy import data_paths

STUDY_DIR = Path(__file__).resolve().parent
EVIDENCE_DIR = STUDY_DIR / "evidence"
PLOTS_DIR = STUDY_DIR / "plots"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
PLOTS_DIR.mkdir(parents=True, exist_ok=True)

TASK_ID = 5425086
TASK_URL = f"https://fallingstar-data.com/forcedphot/queue/{TASK_ID}/"
GAIA_ID = "4408522284236062592"
ZTF_ID = "ZTFDR-430213100004619"
RA_J2000 = 244.89825842
DEC_J2000 = 0.71305731
P_TARGET = 6.180168
P2_TARGET = 12.360336
HMJD_TO_HJD = 2400000.5

ATLAS_FILE = Path(
    os.environ.get(
        "ULTRA_ATLAS_FILE",
        str(data_paths.atlas_dir() / f"job{TASK_ID}.txt"),
    )
)


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_atlas(path: Path) -> list[dict[str, Any]]:
    rows = []
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        p = s.split()
        if len(p) < 18:
            continue
        try:
            rows.append({
                "mjd": float(p[0]),
                "m": float(p[1]),
                "dm": float(p[2]),
                "uJy": float(p[3]),
                "duJy": float(p[4]),
                "F": p[5],
                "err": int(p[6]),
                "chi_n": float(p[7]),
                "mag5sig": float(p[16]),
            })
        except ValueError:
            continue
    rows.sort(key=lambda r: r["mjd"])
    return rows


def filter_band(rows: list[dict[str, Any]], band: str, clip_mad: bool = False) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    b = [r for r in rows if r["F"] == band]
    err0 = [r for r in b if r["err"] == 0]
    pos = [r for r in err0 if r["m"] > 0 and r["dm"] > 0 and r["uJy"] > 0 and r["duJy"] > 0]
    snr5 = [r for r in pos if (r["uJy"] / r["duJy"]) >= 5.0]
    clean = [r for r in snr5 if r["dm"] <= 0.25 and r["chi_n"] <= 10.0]
    n_pre_clip = len(clean)
    if clip_mad and clean:
        ms = np.array([r["m"] for r in clean])
        med = float(np.median(ms))
        mad = float(np.median(np.abs(ms - med)))
        sig = max(1.4826 * mad, 0.01)
        clean = [r for r in clean if abs(r["m"] - med) <= 5.0 * sig]
    ms = np.array([r["m"] for r in clean]) if clean else np.array([])
    dms = np.array([r["dm"] for r in clean]) if clean else np.array([])
    m5 = np.array([r["mag5sig"] for r in clean]) if clean else np.array([])
    stats = {
        "n_raw": len(b),
        "n_err0": len(err0),
        "n_pos_snr5": len(snr5),
        "n_clean": n_pre_clip,
        "n_after_clip": len(clean),
        "median_mag": round(float(np.median(ms)), 4) if len(ms) else None,
        "median_dm": round(float(np.median(dms)), 4) if len(dms) else None,
        "median_mag5sig": round(float(np.median(m5)), 3) if len(m5) else None,
    }
    return clean, stats


def match_kind(p: float) -> str:
    for lbl, ref in (("exact", P_TARGET), ("2P", P2_TARGET), ("P/2", 0.5 * P_TARGET)):
        if abs(p - ref) / ref <= 0.01:
            return lbl
    return "none"


def fit_2harm(hjd: np.ndarray, mag: np.ndarray, err: np.ndarray, period: float, t_ref: float) -> dict[str, Any]:
    w = 1.0 / np.maximum(err, 0.005) ** 2
    dt = hjd - t_ref
    X = np.column_stack([
        np.ones_like(dt),
        np.cos(2 * math.pi * dt / period),
        np.sin(2 * math.pi * dt / period),
        np.cos(4 * math.pi * dt / period),
        np.sin(4 * math.pi * dt / period),
    ])
    beta = np.linalg.lstsq(X * w[:, None], mag * w, rcond=None)[0]
    grid = np.linspace(0, 1, 2001, endpoint=False)
    G = np.column_stack([
        np.ones_like(grid),
        np.cos(2 * math.pi * grid),
        np.sin(2 * math.pi * grid),
        np.cos(4 * math.pi * grid),
        np.sin(4 * math.pi * grid),
    ])
    mg = G @ beta
    i_min = int(np.argmax(mg))
    i_max = int(np.argmin(mg))
    return {
        "mag_max_bright": round(float(mg[i_max]), 4),
        "mag_min_faint": round(float(mg[i_min]), 4),
        "ptp_amp": round(float(mg[i_min] - mg[i_max]), 4),
        "t0_min_hjd": float(t_ref + grid[i_min] * period),
        "grid": grid,
        "model": mg,
    }


def main() -> None:
    if not ATLAS_FILE.exists():
        raise FileNotFoundError(f"ATLAS file not found: {ATLAS_FILE}")

    raw_bytes = ATLAS_FILE.read_bytes()
    sha256 = hashlib.sha256(raw_bytes).hexdigest()
    rows = parse_atlas(ATLAS_FILE)

    coord = SkyCoord(ra=RA_J2000 * u.deg, dec=DEC_J2000 * u.deg, frame="icrs")
    geocenter = EarthLocation.from_geocentric(0.0 * u.m, 0.0 * u.m, 0.0 * u.m)

    results: dict[str, Any] = {}
    band_arrays: dict[str, dict[str, np.ndarray]] = {}
    supported = False

    for band in ("o", "c"):
        clean, st_noclip = filter_band(rows, band, clip_mad=False)
        clean_clip, st_clip = filter_band(rows, band, clip_mad=True)
        mjds = np.array([r["mjd"] for r in clean], dtype=float)
        mags = np.array([r["m"] for r in clean], dtype=float)
        errs = np.array([r["dm"] for r in clean], dtype=float)

        mjds_c = np.array([r["mjd"] for r in clean_clip], dtype=float)
        mags_c = np.array([r["m"] for r in clean_clip], dtype=float)
        errs_c = np.array([r["dm"] for r in clean_clip], dtype=float)

        bp = periods2.best_period(mjds, mags) if len(mjds) >= 50 else None
        bp_c = periods2.best_period(mjds_c, mags_c) if len(mjds_c) >= 50 else None

        mk = match_kind(bp["period"]) if bp else "none"
        mk_c = match_kind(bp_c["period"]) if bp_c else "none"
        is_al = MD.near_alias_2pct(bp["period"])[0] if bp else True
        if bp and mk != "none" and bp["log10_fap"] < -5.0 and not is_al:
            supported = True

        # Convert clipped MJD -> HJD for plotting
        t_utc = Time(mjds_c, format="mjd", scale="utc", location=geocenter)
        ltt = t_utc.light_travel_time(coord, kind="heliocentric")
        hjds_c = mjds_c + HMJD_TO_HJD + ltt.to_value(u.day)
        band_arrays[band] = {"hjd": hjds_c, "mag": mags_c, "err": errs_c}

        results[band] = {
            "quality": st_noclip,
            "quality_5mad": st_clip,
            "blind_periods2": bp,
            "blind_match": mk,
            "blind_periods2_5mad": bp_c,
            "blind_match_5mad": mk_c,
        }

    # Anchor T0 from o-band (use 5-MAD period when it matches exact, giving highest S/N)
    p_plot = results["o"]["blind_periods2_5mad"]["period"] if results["o"]["blind_match_5mad"] == "exact" else P_TARGET
    t_anc = float(np.median(band_arrays["o"]["hjd"]))
    fo = fit_2harm(band_arrays["o"]["hjd"], band_arrays["o"]["mag"], band_arrays["o"]["err"], p_plot, t_anc)
    t0_hjd = fo["t0_min_hjd"]

    # Plot ATLAS o and c 2-cycle phase-folded light curves
    fig, axes = plt.subplots(2, 1, figsize=(10.2, 7.2), sharex=True, dpi=180)
    fig.patch.set_facecolor("white")
    for ax, band, col, lbl in [
        (axes[0], "c", "#17becf", "ATLAS Forced Photometry c (5-MAD clean)"),
        (axes[1], "o", "#ff7f0e", "ATLAS Forced Photometry o (5-MAD clean)"),
    ]:
        d = band_arrays[band]
        ph = ((d["hjd"] - t0_hjd) / p_plot) % 1.0
        ax.errorbar(np.concatenate([ph, ph + 1]), np.concatenate([d["mag"], d["mag"]]),
                    yerr=np.concatenate([d["err"], d["err"]]), fmt=".", ms=3.0, color=col, alpha=0.28, elinewidth=0.5)
        edges = np.linspace(0, 1, 21)
        bp_x, bp_m, bp_e = [], [], []
        for i in range(20):
            s = (ph >= edges[i]) & (ph < edges[i + 1])
            if np.sum(s) >= 3:
                bp_x.append(0.5 * (edges[i] + edges[i + 1]))
                med = float(np.median(d["mag"][s]))
                bp_m.append(med)
                bp_e.append(1.4826 * float(np.median(np.abs(d["mag"][s] - med))) / math.sqrt(int(np.sum(s))))
        if bp_x:
            ax.errorbar(np.array(bp_x + [x + 1 for x in bp_x]), np.array(bp_m + bp_m), yerr=np.array(bp_e + bp_e),
                        fmt="o", ms=4.5, color="black", mfc="white", mew=1.2, zorder=3, label="Phase-binned median")
        f2 = fit_2harm(d["hjd"], d["mag"], d["err"], p_plot, t0_hjd)
        results[band]["fit_2harm_5mad"] = {k: v for k, v in f2.items() if k not in ("grid", "model")}
        ax.plot(np.concatenate([f2["grid"], f2["grid"] + 1]), np.concatenate([f2["model"], f2["model"]]),
                color="black", lw=1.6, zorder=4, label=f"2-harm fit (amp={f2['ptp_amp']:.3f} mag)")
        ax.invert_yaxis()
        p1, p99 = np.percentile(d["mag"], [1, 99])
        pad = max(0.05, 0.25 * (p99 - p1))
        ax.set_ylim(p99 + pad, p1 - pad)
        ax.axvline(0, color="gray", ls=":", lw=0.9); ax.axvline(1, color="gray", ls=":", lw=0.9)
        ax.set_ylabel("Mag (bright up)")
        ax.set_title(f"{lbl}  |  n={len(d['hjd'])}  |  Range: {f2['mag_max_bright']:.3f}–{f2['mag_min_faint']:.3f} mag", loc="left", fontsize=10, fontweight="bold")
        ax.legend(loc="upper right", fontsize=8.5)
        ax.grid(True, alpha=0.25)

    axes[-1].set_xlim(0, 2)
    axes[-1].set_xlabel(f"Phase (Epoch Min = HJD {t0_hjd:.5f}, Period = {p_plot:.6f} d)", fontweight="bold")
    fig.suptitle(f"Gaia DR3 {GAIA_ID} — Independent ATLAS Forced Photometry Validation (Task {TASK_ID})", fontsize=11.5, fontweight="bold", y=0.985)
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(PLOTS_DIR / "atlas-phase-folded-co.png", dpi=180)
    plt.close(fig)

    verdict = "independently_supported" if supported else "unresolved"
    summary = {
        "validated_at": utc_now(),
        "task_id": TASK_ID,
        "task_url": TASK_URL,
        "local_file": ATLAS_FILE.name,  # relative to $ULTRA_ATLAS_DIR; no machine path in records
        "sha256": sha256,
        "gaia_dr3_id": GAIA_ID,
        "ztf_id": ZTF_ID,
        "p_target": P_TARGET,
        "epoch_min_hjd": round(t0_hjd, 5),
        "verdict": verdict,
        "bands": results,
    }
    (EVIDENCE_DIR / "atlas-validation.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"VERDICT: {verdict} (sha256={sha256[:16]})")
    for b in ("o", "c"):
        print(f"  ATLAS {b}: n={results[b]['quality']['n_clean']} blind={results[b]['blind_periods2']} match={results[b]['blind_match']} (5MAD={results[b]['blind_periods2_5mad']})")


if __name__ == "__main__":
    main()
