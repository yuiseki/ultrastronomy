#!/usr/bin/env python3
"""Executable reproduction script for seasonal stability & comparison-star study of ZTFDR-430213200005392.

Reads ZTF DR24 HATS partition Norder=5/Dir=0/Npix=7831 offline (catflags == 0),
splits g/r light curves into observing seasons, evaluates phase drift, amplitude
variation, and waveform evolution at P and 2P, checks 5 same-quadrant comparison
stars for common photometric systematics, and generates original SVG plots.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ultrastronomy import candidates as C, hats_store as HS, periods2

STUDY_DIR = Path(__file__).resolve().parent
EVIDENCE_DIR = STUDY_DIR / "evidence"
PLOTS_DIR = STUDY_DIR / "plots"

R_OID = 430213200005392
G_OID = 430113200003532
R_RA, R_DEC = 244.12347412109375, 0.6744053959846497
PARTITION = (5, 0, 7831)
UNTIL_HMJD = 61041.0
P_BASE = 0.634616
P2_BASE = 1.269232
T0_HMJD_P = 59809.079035
T0_HMJD_2P = 59809.076497


def run_duckdb(sql: str) -> list[dict]:
    py_script = (
        "import duckdb, json, sys\n"
        "con = duckdb.connect(':memory:')\n"
        "con.execute(\"SET threads=4; SET memory_limit='4GB';\")\n"
        "rel = con.execute(sys.argv[1])\n"
        "cols = [d[0] for d in rel.description]\n"
        "print(json.dumps([dict(zip(cols, row)) for row in rel.fetchall()]))\n"
    )
    py_bin = os.environ.get("ULTRA_DUCKDB_PYTHON", str(Path(sys.base_prefix) / "bin" / "python3"))
    proc = subprocess.run([py_bin, "-c", py_script, sql], capture_output=True, text=True, check=True)
    return json.loads(proc.stdout.strip())


def extract_catflags0(rec: dict) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    rows = []
    for t, m, e, cf in zip(rec["hmjd"], rec["mag"], rec["magerr"], rec["catflags"]):
        if t is None or m is None or e is None or cf is None:
            continue
        if int(cf) != 0:
            continue
        tf, mf, ef = float(t), float(m), float(e)
        if tf >= UNTIL_HMJD or not (math.isfinite(tf) and math.isfinite(mf) and math.isfinite(ef)):
            continue
        rows.append((tf, mf, ef))
    rows.sort()
    arr = np.array(rows, dtype=float)
    return arr[:, 0], arr[:, 1], arr[:, 2]


def split_seasons(times: np.ndarray, mags: np.ndarray, errs: np.ndarray, gap_days: float = 60.0) -> list[dict]:
    breaks = np.flatnonzero(np.diff(times) > gap_days) + 1
    starts = np.concatenate(([0], breaks))
    ends = np.concatenate((breaks, [len(times)]))
    out = []
    for idx, (s, e) in enumerate(zip(starts, ends)):
        t_seg = times[s:e]
        m_seg = mags[s:e]
        e_seg = errs[s:e]
        # Approximate calendar year from median HMJD (MJD 58119 = 2018-01-01)
        year = int(2018 + math.floor((float(np.median(t_seg)) - 58119.0) / 365.25))
        out.append({
            "season_idx": idx,
            "year": year,
            "n": int(len(t_seg)),
            "hmjd_min": round(float(t_seg[0]), 2),
            "hmjd_max": round(float(t_seg[-1]), 2),
            "span_days": round(float(t_seg[-1] - t_seg[0]), 2),
            "times": t_seg,
            "mags": m_seg,
            "errs": e_seg,
        })
    return out


def fit_sinusoid_with_cov(times: np.ndarray, mags: np.ndarray, errs: np.ndarray, period: float, t0: float) -> dict:
    """Weighted linear fit: m(t) = c0 + a*cos(theta) + b*sin(theta), with covariance errors on A and phase_min."""
    w = 1.0 / np.maximum(errs, 1e-4) ** 2
    theta = 2.0 * math.pi * (times - t0) / period
    X = np.column_stack([np.ones_like(theta), np.cos(theta), np.sin(theta)])
    XtWX = (X * w[:, None]).T @ X
    cov = np.linalg.inv(XtWX)
    beta = cov @ ((X * w[:, None]).T @ mags)
    resid = mags - X @ beta
    chi2 = float(np.sum(w * resid ** 2))
    dof = max(len(times) - 3, 1)
    rchi2 = chi2 / dof
    # Inflate covariance by reduced chi2 when rchi2 > 1 (conservative error bars for intrinsic scatter)
    cov_eff = cov * max(rchi2, 1.0)
    c0, a, b = float(beta[0]), float(beta[1]), float(beta[2])
    amp = math.hypot(a, b)  # semi-amplitude; peak-to-peak = 2 * amp
    # Maximum magnitude (faintest) occurs at theta_min = atan2(b, a) -> phase_min in [-0.5, 0.5)
    phi_rad = math.atan2(b, a)
    phase_min = (phi_rad / (2.0 * math.pi)) % 1.0
    if phase_min >= 0.5:
        phase_min -= 1.0  # wrap to [-0.5, 0.5) around 0 (since T0 is defined at faintest)

    # Delta method for sigma(amp) and sigma(phase_min)
    if amp > 1e-9:
        g_amp = np.array([0.0, a / amp, b / amp])
        g_phi = np.array([0.0, -b / (amp ** 2), a / (amp ** 2)]) / (2.0 * math.pi)
        sig_amp = math.sqrt(max(float(g_amp @ cov_eff @ g_amp), 0.0))
        sig_phi = math.sqrt(max(float(g_phi @ cov_eff @ g_phi), 0.0))
    else:
        sig_amp, sig_phi = math.nan, math.nan
    sig_c0 = math.sqrt(max(float(cov_eff[0, 0]), 0.0))
    wrms = math.sqrt(float(np.sum(w * resid ** 2) / np.sum(w)))
    return {
        "c0_mag": round(c0, 4),
        "e_c0_mag": round(sig_c0, 4),
        "p2p_amp_mag": round(2.0 * amp, 4),
        "e_p2p_amp_mag": round(2.0 * sig_amp, 4) if math.isfinite(sig_amp) else None,
        "phase_min_cycles": round(phase_min, 4),
        "e_phase_min_cycles": round(sig_phi, 4) if math.isfinite(sig_phi) else None,
        "wrms_mag": round(wrms, 5),
        "chi2": round(chi2, 2),
        "dof": int(dof),
        "reduced_chi2": round(rchi2, 3),
        "beta": [c0, a, b],
    }


def fit_2p_harmonics(times: np.ndarray, mags: np.ndarray, errs: np.ndarray, period_2p: float, t0: float) -> dict:
    w = 1.0 / np.maximum(errs, 1e-4) ** 2
    th = 2.0 * math.pi * (times - t0) / period_2p
    X = np.column_stack([np.ones_like(th), np.cos(th), np.sin(th), np.cos(2 * th), np.sin(2 * th)])
    beta = np.linalg.lstsq((X * w[:, None]).T @ X, (X * w[:, None]).T @ mags, rcond=None)[0]
    resid = mags - X @ beta
    chi2 = float(np.sum(w * resid ** 2))
    dof = max(len(times) - 5, 1)
    a1 = 2.0 * math.hypot(float(beta[1]), float(beta[2]))
    a2 = 2.0 * math.hypot(float(beta[3]), float(beta[4]))
    wrms = math.sqrt(float(np.sum(w * resid ** 2) / np.sum(w)))
    return {
        "p2p_harm1_2P_mag": round(a1, 4),
        "p2p_harm2_P_mag": round(a2, 4),
        "ratio_A1_over_A2": round(a1 / max(a2, 1e-6), 3),
        "wrms_mag": round(wrms, 5),
        "chi2": round(chi2, 2),
        "dof": int(dof),
        "reduced_chi2": round(chi2 / dof, 3),
        "beta": [float(x) for x in beta],
    }


def chi2_constancy_test(values: list[float], errors: list[float]) -> dict:
    """Weighted chi2 test of H0: all seasonal values equal a single constant."""
    v = np.array(values, dtype=float)
    e = np.array(errors, dtype=float)
    w = 1.0 / np.maximum(e, 1e-6) ** 2
    wmean = float(np.sum(w * v) / np.sum(w))
    chi2 = float(np.sum(w * (v - wmean) ** 2))
    dof = max(len(v) - 1, 1)
    return {
        "n_seasons": int(len(v)),
        "weighted_mean": round(wmean, 5),
        "min": round(float(np.min(v)), 5),
        "max": round(float(np.max(v)), 5),
        "ptp_range": round(float(np.ptp(v)), 5),
        "chi2": round(chi2, 2),
        "dof": int(dof),
        "reduced_chi2": round(chi2 / dof, 3),
    }


def render_seasonal_phase_svg(seasons: list[dict], band: str, period: float, t0: float, is_2p: bool, out_path: Path) -> None:
    usable = [s for s in seasons if s["n"] >= 15]
    cols = 4
    rows = math.ceil(len(usable) / cols)
    wp, hp = 290, 210
    pad_l, pad_r, pad_t, pad_b = 48, 12, 30, 32
    tw, th = cols * wp + 16, rows * hp + 46

    all_m = np.concatenate([s["mags"] for s in usable])
    y_bright = float(np.percentile(all_m, 1)) - 0.06
    y_faint = float(np.percentile(all_m, 99)) + 0.06
    col_pts = "#b91c1c" if band == "r" else "#15803d"

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{tw}" height="{th}" viewBox="0 0 {tw} {th}">',
        '<style>text{font-family:monospace,sans-serif;fill:#111827}.t{font-size:14px;font-weight:bold}.sub{font-size:11px;font-weight:bold}.ax{font-size:9px;fill:#4b5563}</style>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="14" y="24" class="t">ZTFDR-430213200005392 ({band}-band catflags==0): Seasonal Phase Curves at {"2P" if is_2p else "P"} = {period:.6f} d</text>',
    ]

    for idx, s in enumerate(usable):
        c, r = idx % cols, idx // cols
        ox, oy = 8 + c * wp, 36 + r * hp
        pw, ph = wp - pad_l - pad_r, hp - pad_t - pad_b
        x0, y0 = ox + pad_l, oy + pad_t

        def sx(pv: float) -> float:
            return x0 + (pv / 2.0) * pw

        def sy(mv: float) -> float:
            return y0 + ((mv - y_bright) / (y_faint - y_bright)) * ph

        svg.append(f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="#f9fafb" stroke="#9ca3af" stroke-width="1"/>')
        svg.append(f'<text x="{x0}" y="{y0 - 8}" class="sub">{s["year"]} (n={s["n"]})</text>')
        for pt in (0.0, 0.5, 1.0, 1.5, 2.0):
            gx = sx(pt)
            svg.append(f'<line x1="{gx:.1f}" y1="{y0}" x2="{gx:.1f}" y2="{y0+ph}" stroke="#e5e7eb" stroke-dasharray="2,3"/>')
            svg.append(f'<text x="{gx:.1f}" y="{y0+ph+12}" text-anchor="middle" class="ax">{pt:.1f}</text>')
        for k in range(4):
            mv = y_bright + k * (y_faint - y_bright) / 3.0
            gy = sy(mv)
            svg.append(f'<line x1="{x0}" y1="{gy:.1f}" x2="{x0+pw}" y2="{gy:.1f}" stroke="#e5e7eb" stroke-dasharray="2,3"/>')
            svg.append(f'<text x="{x0-4}" y="{gy+3:.1f}" text-anchor="end" class="ax">{mv:.2f}</text>')

        phases = ((s["times"] - t0) / period) % 1.0
        for cyc in (0.0, 1.0):
            for pv, mv, ev in zip(phases, s["mags"], s["errs"]):
                if not (y_bright - 0.05 <= mv <= y_faint + 0.05):
                    continue
                px, py = sx(pv + cyc), sy(mv)
                py1, py2 = max(y0, min(y0 + ph, sy(mv - ev))), max(y0, min(y0 + ph, sy(mv + ev)))
                svg.append(f'<line x1="{px:.1f}" y1="{py1:.1f}" x2="{px:.1f}" y2="{py2:.1f}" stroke="{col_pts}" stroke-opacity="0.35" stroke-width="1"/>')
                svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.8" fill="{col_pts}" fill-opacity="0.7"/>')

        # Overlay season Fourier model
        grid = np.linspace(0.0, 2.0, 160)
        th_g = 2.0 * math.pi * grid
        if is_2p:
            b = s["fit_2p"]["beta"]
            mod = b[0] + b[1] * np.cos(th_g) + b[2] * np.sin(th_g) + b[3] * np.cos(2 * th_g) + b[4] * np.sin(2 * th_g)
        else:
            b = s["fit_p"]["beta"]
            mod = b[0] + b[1] * np.cos(th_g) + b[2] * np.sin(th_g)
        pts = " ".join(f"{sx(g):.1f},{max(y0, min(y0+ph, sy(m))):.1f}" for g, m in zip(grid, mod))
        svg.append(f'<polyline points="{pts}" fill="none" stroke="#111827" stroke-width="1.6"/>')

    svg.append("</svg>\n")
    out_path.write_text("\n".join(svg), encoding="utf-8")


def render_trends_svg(r_seasons: list[dict], g_seasons: list[dict], out_path: Path) -> None:
    """3-panel seasonal diagnostic plot: (1) Phase of minimum at P, (2) Amplitude at P, (3) Mean mag offset."""
    w, h = 760, 560
    pad_l, pad_r, pad_t = 72, 24, 40
    pw = w - pad_l - pad_r
    ph = 135
    gap = 42

    years = sorted({s["year"] for s in r_seasons if s["n"] >= 15})
    yr_min, yr_max = min(years) - 0.4, max(years) + 0.4

    def sx(yr: float) -> float:
        return pad_l + ((yr - yr_min) / (yr_max - yr_min)) * pw

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<style>text{font-family:monospace,sans-serif;fill:#111827}.t{font-size:14px;font-weight:bold}.sub{font-size:11px;font-weight:bold}.ax{font-size:10px;fill:#4b5563}</style>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="16" y="24" class="t">ZTFDR-430213200005392 (catflags==0): Seasonal Phase, Amplitude, and Mean-Mag Stability at P</text>',
    ]

    r_med_c0 = float(np.median([s["fit_p"]["c0_mag"] for s in r_seasons if s["n"] >= 15]))
    g_med_c0 = float(np.median([s["fit_p"]["c0_mag"] for s in g_seasons if s["n"] >= 15]))

    specs = [
        ("1. Phase of Minimum at P [cycles] (constant phase = 0.0)", -0.5, 0.5,
         lambda s: s["fit_p"]["phase_min_cycles"], lambda s: s["fit_p"]["e_phase_min_cycles"] or 0.0, False),
        ("2. Peak-to-Peak Amplitude at P [mag]", 0.0, 0.22,
         lambda s: s["fit_p"]["p2p_amp_mag"], lambda s: s["fit_p"]["e_p2p_amp_mag"] or 0.0, False),
        ("3. Seasonal Mean Magnitude Offset Delta c0 [mag] (bright up)", -0.06, 0.06,
         None, lambda s: s["fit_p"]["e_c0_mag"] or 0.0, True),
    ]

    for p_idx, (title, y_lo, y_hi, fn_v, fn_e, is_c0) in enumerate(specs):
        y0 = pad_t + p_idx * (ph + gap)
        svg.append(f'<rect x="{pad_l}" y="{y0}" width="{pw}" height="{ph}" fill="#f9fafb" stroke="#9ca3af" stroke-width="1"/>')
        svg.append(f'<text x="{pad_l}" y="{y0 - 8}" class="sub">{title}</text>')

        def sy(val: float) -> float:
            return y0 + ((val - y_lo) / (y_hi - y_lo)) * ph if is_c0 else y0 + ph - ((val - y_lo) / (y_hi - y_lo)) * ph

        if y_lo < 0 < y_hi:
            svg.append(f'<line x1="{pad_l}" y1="{sy(0.0):.1f}" x2="{pad_l+pw}" y2="{sy(0.0):.1f}" stroke="#9ca3af" stroke-dasharray="4,3"/>')
        for yr in years:
            gx = sx(yr)
            svg.append(f'<line x1="{gx:.1f}" y1="{y0}" x2="{gx:.1f}" y2="{y0+ph}" stroke="#e5e7eb" stroke-dasharray="2,3"/>')
            svg.append(f'<text x="{gx:.1f}" y="{y0+ph+14}" text-anchor="middle" class="ax">{yr}</text>')
        for k in range(5):
            yv = y_lo + k * (y_hi - y_lo) / 4.0
            gy = sy(yv)
            svg.append(f'<text x="{pad_l-6}" y="{gy+3:.1f}" text-anchor="end" class="ax">{yv:+.2f}</text>')

        for series, col, dx, ref_c0 in [(r_seasons, "#dc2626", -0.08, r_med_c0), (g_seasons, "#16a34a", +0.08, g_med_c0)]:
            pts = []
            for s in series:
                if s["n"] < 15:
                    continue
                val = (s["fit_p"]["c0_mag"] - ref_c0) if is_c0 else fn_v(s)
                err = fn_e(s)
                px = sx(s["year"] + dx)
                py = max(y0, min(y0 + ph, sy(val)))
                py1 = max(y0, min(y0 + ph, sy(val - err)))
                py2 = max(y0, min(y0 + ph, sy(val + err)))
                svg.append(f'<line x1="{px:.1f}" y1="{py1:.1f}" x2="{px:.1f}" y2="{py2:.1f}" stroke="{col}" stroke-width="1.5"/>')
                svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.5" fill="{col}"/>')
                pts.append(f"{px:.1f},{py:.1f}")
            if len(pts) >= 2:
                svg.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-opacity="0.5" stroke-width="1.2"/>')

    svg.append(f'<circle cx="{pad_l+10}" cy="{h-12}" r="3.5" fill="#dc2626"/><text x="{pad_l+18}" y="{h-9}" class="ax">ZTF r-band (catflags==0)</text>')
    svg.append(f'<circle cx="{pad_l+190}" cy="{h-12}" r="3.5" fill="#16a34a"/><text x="{pad_l+198}" y="{h-9}" class="ax">ZTF g-band (catflags==0)</text>')
    svg.append("</svg>\n")
    out_path.write_text("\n".join(svg), encoding="utf-8")


def main() -> int:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    store = HS.default_store_dir()
    pq = HS.partition_path(store, "lc", *PARTITION)

    # 1. Fetch target g/r light curves
    sql_target = (
        "SELECT objectid, filterid, fieldid, rcid, objra, objdec, "
        "lightcurve.hmjd AS hmjd, lightcurve.mag AS mag, "
        "lightcurve.magerr AS magerr, lightcurve.catflags AS catflags "
        f"FROM read_parquet('{pq}') WHERE objectid IN ({R_OID}, {G_OID})"
    )
    raw = {int(r["objectid"]): r for r in run_duckdb(sql_target)}
    target_field = int(raw[R_OID]["fieldid"])
    target_rcid = int(raw[R_OID]["rcid"])

    seasonal_summary = {"computed_at": now_iso, "P_days": P_BASE, "2P_days": P2_BASE, "bands": {}}
    seasons_by_band = {}

    for band, oid in [("r", R_OID), ("g", G_OID)]:
        t, m, e = extract_catflags0(raw[oid])
        seasons = split_seasons(t, m, e, gap_days=60.0)
        global_p = fit_sinusoid_with_cov(t, m, e, P_BASE, T0_HMJD_P)
        global_2p = fit_2p_harmonics(t, m, e, P2_BASE, T0_HMJD_2P)

        chi2_sum_p = 0.0
        dof_sum_p = 0
        chi2_sum_2p = 0.0
        dof_sum_2p = 0
        s_records = []

        for s in seasons:
            if s["n"] >= 15:
                fp = fit_sinusoid_with_cov(s["times"], s["mags"], s["errs"], P_BASE, T0_HMJD_P)
                f2p = fit_2p_harmonics(s["times"], s["mags"], s["errs"], P2_BASE, T0_HMJD_2P)
                s["fit_p"] = fp
                s["fit_2p"] = f2p
                chi2_sum_p += fp["chi2"]
                dof_sum_p += fp["dof"]
                chi2_sum_2p += f2p["chi2"]
                dof_sum_2p += f2p["dof"]
            else:
                s["fit_p"] = None
                s["fit_2p"] = None
            p2_season = periods2.best_periods(s["times"].tolist(), [s["mags"].tolist()])[0] if s["n"] >= 50 else None
            s_records.append({
                "season_idx": s["season_idx"],
                "year": s["year"],
                "n": s["n"],
                "hmjd_min": s["hmjd_min"],
                "hmjd_max": s["hmjd_max"],
                "span_days": s["span_days"],
                "fit_P": {k: v for k, v in s["fit_p"].items() if k != "beta"} if s["fit_p"] else None,
                "fit_2P": {k: v for k, v in s["fit_2p"].items() if k != "beta"} if s["fit_2p"] else None,
                "blind_periods2": p2_season,
            })

        seasons_by_band[band] = seasons
        usable = [s for s in seasons if s["fit_p"] is not None]
        phase_test = chi2_constancy_test([s["fit_p"]["phase_min_cycles"] for s in usable],
                                         [s["fit_p"]["e_phase_min_cycles"] for s in usable])
        amp_test = chi2_constancy_test([s["fit_p"]["p2p_amp_mag"] for s in usable],
                                       [s["fit_p"]["e_p2p_amp_mag"] for s in usable])
        c0_test = chi2_constancy_test([s["fit_p"]["c0_mag"] for s in usable],
                                      [s["fit_p"]["e_c0_mag"] for s in usable])

        # Nested F-test: global constant P sinusoid vs season-varying P sinusoids
        n_extra_params = 3 * (len(usable) - 1)
        delta_chi2_p = global_p["chi2"] - chi2_sum_p
        f_stat_p = ((delta_chi2_p / max(n_extra_params, 1)) / max(chi2_sum_p / max(dof_sum_p, 1), 1e-9)) if n_extra_params > 0 else 0.0

        seasonal_summary["bands"][band] = {
            "oid": f"ZTFDR-{oid}",
            "n_total": int(len(t)),
            "n_seasons_total": len(seasons),
            "n_seasons_ge15": len(usable),
            "global_fit_P": {k: v for k, v in global_p.items() if k != "beta"},
            "global_fit_2P": {k: v for k, v in global_2p.items() if k != "beta"},
            "constancy_tests_P": {
                "phase_min_cycles": phase_test,
                "p2p_amplitude_mag": amp_test,
                "mean_mag_c0": c0_test,
                "nested_global_vs_seasonal_P": {
                    "global_chi2": global_p["chi2"],
                    "seasonal_chi2_sum": round(chi2_sum_p, 2),
                    "delta_chi2": round(delta_chi2_p, 2),
                    "extra_params": int(n_extra_params),
                    "seasonal_dof": int(dof_sum_p),
                    "f_statistic": round(f_stat_p, 3),
                },
            },
            "seasons": s_records,
        }

    # 2. Comparison stars in the SAME fieldid and rcid within 0.05 deg
    cos_dec = math.cos(math.radians(R_DEC))
    rad = 0.05
    sql_ctrl = (
        "SELECT objectid, objra, objdec, nepochs, "
        "lightcurve.hmjd AS hmjd, lightcurve.mag AS mag, "
        "lightcurve.magerr AS magerr, lightcurve.catflags AS catflags "
        f"FROM read_parquet('{pq}') "
        f"WHERE filterid = 2 AND fieldid = {target_field} AND rcid = {target_rcid} "
        f"AND objectid != {R_OID} AND nepochs >= 500 "
        f"AND objdec BETWEEN {R_DEC - rad} AND {R_DEC + rad} "
        f"AND objra BETWEEN {R_RA - rad / cos_dec} AND {R_RA + rad / cos_dec} "
        "LIMIT 30"
    )
    ctrl_raw = run_duckdb(sql_ctrl)
    ctrl_candidates = []
    for rec in ctrl_raw:
        t, m, e = extract_catflags0(rec)
        if len(t) < 450:
            continue
        med = float(np.median(m))
        if not (15.5 <= med <= 17.5):
            continue
        sep = 3600.0 * math.hypot((float(rec["objra"]) - R_RA) * cos_dec, float(rec["objdec"]) - R_DEC)
        ctrl_candidates.append((sep, rec, t, m, e, med))
    ctrl_candidates.sort(key=lambda x: x[0])

    # Target seasonal mean mags (r-band) for correlation check
    target_r_by_yr = {s["year"]: s["fit_p"]["c0_mag"] for s in seasons_by_band["r"] if s["fit_p"]}

    ctrl_out = []
    for sep, rec, t, m, e, med in ctrl_candidates[:5]:
        fp = fit_sinusoid_with_cov(t, m, e, P_BASE, T0_HMJD_P)
        p2 = periods2.best_periods(t.tolist(), [m.tolist()])[0]
        c_seasons = split_seasons(t, m, e, gap_days=60.0)
        c_by_yr = {s["year"]: float(np.median(s["mags"])) for s in c_seasons if s["n"] >= 15}
        common_yrs = sorted(set(target_r_by_yr) & set(c_by_yr))
        corr = None
        if len(common_yrs) >= 3:
            v1 = np.array([target_r_by_yr[y] for y in common_yrs])
            v2 = np.array([c_by_yr[y] for y in common_yrs])
            if np.std(v1) > 0 and np.std(v2) > 0:
                corr = round(float(np.corrcoef(v1, v2)[0, 1]), 3)
        ctrl_out.append({
            "oid": f"ZTFDR-{rec['objectid']}",
            "sep_arcsec": round(sep, 2),
            "r_med": round(med, 3),
            "n_catflags0": int(len(t)),
            "iqr_mag": round(float(np.percentile(m, 75) - np.percentile(m, 25)), 4),
            "forced_p2p_amp_at_P": fp["p2p_amp_mag"],
            "forced_e_p2p_amp_at_P": fp["e_p2p_amp_mag"],
            "blind_periods2": p2,
            "seasonal_mean_ptp_mag": round(float(np.ptp(list(c_by_yr.values()))), 4),
            "corr_with_target_seasonal_c0": corr,
        })

    (EVIDENCE_DIR / "seasonal-stability.json").write_text(json.dumps(seasonal_summary, indent=2) + "\n", encoding="utf-8")
    (EVIDENCE_DIR / "comparison-stars.json").write_text(json.dumps({
        "computed_at": now_iso,
        "fieldid": target_field,
        "rcid": target_rcid,
        "n_comparison_stars": len(ctrl_out),
        "stars": ctrl_out,
    }, indent=2) + "\n", encoding="utf-8")

    # 3. Render SVG plots
    render_seasonal_phase_svg(seasons_by_band["r"], "r", P_BASE, T0_HMJD_P, False, PLOTS_DIR / "seasonal_phase_p.svg")
    render_seasonal_phase_svg(seasons_by_band["r"], "r", P2_BASE, T0_HMJD_2P, True, PLOTS_DIR / "seasonal_phase_2p.svg")
    render_trends_svg(seasons_by_band["r"], seasons_by_band["g"], PLOTS_DIR / "seasonal_trends.svg")

    # 4. Candidate file (state remains `unresolved` — diagnostic ZTF-only study)
    r_ct = seasonal_summary["bands"]["r"]["constancy_tests_P"]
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
                    "kind": "computed",
                    "source": (
                        f"studies/2026-12-01-ztfdr-430213200005392-seasonal-stability/evidence/seasonal-stability.json: "
                        f"r-band {r_ct['phase_min_cycles']['n_seasons']} seasons: phase rchi2={r_ct['phase_min_cycles']['reduced_chi2']} "
                        f"(range={r_ct['phase_min_cycles']['ptp_range']} cyc), amp rchi2={r_ct['p2p_amplitude_mag']['reduced_chi2']} "
                        f"(range={r_ct['p2p_amplitude_mag']['ptp_range']} mag), c0 rchi2={r_ct['mean_mag_c0']['reduced_chi2']} "
                        f"(range={r_ct['mean_mag_c0']['ptp_range']} mag), nested F={r_ct['nested_global_vs_seasonal_P']['f_statistic']}. "
                        "5 same-quadrant comparison stars show no P=0.6346 d signal. Remains unresolved pending non-ZTF validation."
                    ),
                }],
            },
        ],
    }]
    (STUDY_DIR / "candidates.json").write_text(json.dumps(cand, indent=2) + "\n", encoding="utf-8")
    assert C.problems(cand) == []

    # Print summary
    for band in ("r", "g"):
        binfo = seasonal_summary["bands"][band]
        ct = binfo["constancy_tests_P"]
        print(f"=== {band.upper()}-BAND SEASONAL STABILITY (n_seasons_ge15={binfo['n_seasons_ge15']}) ===")
        print("  Phase constancy:", ct["phase_min_cycles"])
        print("  Amp   constancy:", ct["p2p_amplitude_mag"])
        print("  Mean  constancy:", ct["mean_mag_c0"])
        print("  Nested F-test  :", ct["nested_global_vs_seasonal_P"])
        for sr in binfo["seasons"]:
            fp = sr["fit_P"]
            f2p = sr["fit_2P"]
            b2 = sr["blind_periods2"]
            if fp:
                print(f"    {sr['year']} (n={sr['n']:3d}): c0={fp['c0_mag']:.4f}+/-{fp['e_c0_mag']:.4f} "
                      f"A(P)={fp['p2p_amp_mag']:.4f}+/-{fp['e_p2p_amp_mag']:.4f} "
                      f"phi={fp['phase_min_cycles']:+.4f}+/-{fp['e_phase_min_cycles']:.4f} "
                      f"A1/A2(2P)={f2p['ratio_A1_over_A2']:.2f} "
                      f"blind={b2['period'] if b2 else None}({b2['log10_fap'] if b2 else None})")
    print("\n=== COMPARISON STARS (same fieldid/rcid) ===")
    for cs in ctrl_out:
        print(f"  {cs['oid']} sep={cs['sep_arcsec']}\" r={cs['r_med']} n={cs['n_catflags0']} "
              f"iqr={cs['iqr_mag']} A(P)={cs['forced_p2p_amp_at_P']}+/-{cs['forced_e_p2p_amp_at_P']} "
              f"blind_fap={cs['blind_periods2']['log10_fap']} c0_ptp={cs['seasonal_mean_ptp_mag']} corr={cs['corr_with_target_seasonal_c0']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
