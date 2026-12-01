#!/usr/bin/env python3
"""Executable reproduction script for the ZTFDR-430213200005392 catflags==0 study.

Reads original ZTF DR24 HATS Parquet arrays offline via DuckDB, verifies the
partition MD5 against IRSA's official `md5sums.txt`, runs frozen `periods2` and
`periods` searches across quality filters, compares P/2, P, and 2P via harmonic
fits and phase-binned morphology, generates original bright-up SVG phase plots,
and writes all evidence files and `candidates.json`.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ultrastronomy import candidates as C, hats_store as HS, periods, periods2

STUDY_DIR = Path(__file__).resolve().parent
EVIDENCE_DIR = STUDY_DIR / "evidence"
PLOTS_DIR = STUDY_DIR / "plots"

R_OID = 430213200005392
G_OID = 430113200003532
PARTITION = (5, 0, 7831)
UNTIL_HMJD = 61041.0  # 2026-01-01 (matches baseline study)
HMJD_TO_HJD = 2400000.5


def query_raw_arrays(parquet_path: Path, objectids: list[int]) -> tuple[str, dict[int, dict]]:
    id_list = ", ".join(str(i) for i in objectids)
    sql = (
        "SELECT objectid, filterid, fieldid, rcid, objra, objdec, nepochs, "
        "lightcurve.hmjd AS hmjd, lightcurve.mag AS mag, "
        "lightcurve.magerr AS magerr, lightcurve.catflags AS catflags "
        f"FROM read_parquet('{parquet_path}') "
        f"WHERE objectid IN ({id_list})"
    )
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
    rows = json.loads(proc.stdout.strip())
    return sql, {int(r["objectid"]): r for r in rows}


def extract_filtered(rec: dict, mode: str, until_hmjd: float | None = UNTIL_HMJD) -> list[tuple[float, float, float, int]]:
    out = []
    for t, m, e, cf in zip(rec["hmjd"], rec["mag"], rec["magerr"], rec["catflags"]):
        if t is None or m is None or e is None or cf is None:
            continue
        tf, mf, ef, cfi = float(t), float(m), float(e), int(cf)
        if not (math.isfinite(tf) and math.isfinite(mf) and math.isfinite(ef)):
            continue
        if until_hmjd is not None and tf >= until_hmjd:
            continue
        if mode == "mask_32768" and (cfi & 32768) != 0:
            continue
        if mode == "catflags_zero" and cfi != 0:
            continue
        out.append((tf, mf, ef, cfi))
    out.sort(key=lambda x: x[0])
    return out


def fourier_fit(times: np.ndarray, mags: np.ndarray, errs: np.ndarray, period: float, n_harmonics: int) -> dict:
    """Weighted least-squares Fourier series fit at `period` with `n_harmonics` terms."""
    w = 1.0 / np.maximum(errs, 1e-4) ** 2
    cols = [np.ones_like(times)]
    for k in range(1, n_harmonics + 1):
        ang = 2.0 * math.pi * k * times / period
        cols.append(np.cos(ang))
        cols.append(np.sin(ang))
    X = np.column_stack(cols)
    Xw = X * w[:, None]
    beta = np.linalg.lstsq(Xw.T @ X, Xw.T @ mags, rcond=None)[0]
    pred = X @ beta
    resid = mags - pred
    chi2 = float(np.sum(w * resid ** 2))
    dof = max(len(times) - X.shape[1], 1)
    wrms = float(math.sqrt(np.sum(w * resid ** 2) / np.sum(w)))
    # Evaluate smooth curve on dense grid to find model bright/faint extrema and reference phase.
    grid = np.linspace(0.0, 1.0, 1000, endpoint=False)
    Xg = [np.ones_like(grid)]
    for k in range(1, n_harmonics + 1):
        ang = 2.0 * math.pi * k * grid
        Xg.append(np.cos(ang))
        Xg.append(np.sin(ang))
    model = np.column_stack(Xg) @ beta
    i_min_flux = int(np.argmax(model))  # faintest (largest mag)
    i_max_flux = int(np.argmin(model))  # brightest (smallest mag)
    return {
        "n_harmonics": n_harmonics,
        "wrms_mag": round(wrms, 5),
        "chi2": round(chi2, 2),
        "dof": int(dof),
        "reduced_chi2": round(chi2 / dof, 3),
        "model_bright_mag": round(float(model[i_max_flux]), 4),
        "model_faint_mag": round(float(model[i_min_flux]), 4),
        "model_amplitude_mag": round(float(model[i_min_flux] - model[i_max_flux]), 4),
        "phase_at_faintest": round(float(grid[i_min_flux]), 5),
        "phase_at_brightest": round(float(grid[i_max_flux]), 5),
    }


def phase_bins(times: np.ndarray, mags: np.ndarray, errs: np.ndarray, period: float, t0: float, n_bins: int = 20) -> dict:
    phases = ((times - t0) / period) % 1.0
    bins = []
    for b in range(n_bins):
        lo, hi = b / n_bins, (b + 1) / n_bins
        mask = (phases >= lo) & (phases < hi)
        if np.any(mask):
            bm = mags[mask]
            be = errs[mask]
            med = float(np.median(bm))
            q25, q75 = float(np.percentile(bm, 25)), float(np.percentile(bm, 75))
            bins.append({
                "bin": b,
                "phase_center": round((lo + hi) / 2, 4),
                "n": int(mask.sum()),
                "median_mag": round(med, 4),
                "iqr_mag": round(q75 - q25, 4),
                "median_err": round(float(np.median(be)), 4),
            })
        else:
            bins.append({"bin": b, "phase_center": round((lo + hi) / 2, 4), "n": 0, "median_mag": None, "iqr_mag": None, "median_err": None})
    filled = [b for b in bins if b["n"] >= 3]
    bright = min(filled, key=lambda x: x["median_mag"]) if filled else None
    faint = max(filled, key=lambda x: x["median_mag"]) if filled else None
    # For 2P check: compare faintest bin in [0, 0.5) vs [0.5, 1.0)
    half1 = [b for b in filled if b["phase_center"] < 0.5]
    half2 = [b for b in filled if b["phase_center"] >= 0.5]
    min1 = max(half1, key=lambda x: x["median_mag"]) if half1 else None
    min2 = max(half2, key=lambda x: x["median_mag"]) if half2 else None
    return {
        "n_bins": n_bins,
        "filled_bins": len(filled),
        "brightest_bin": bright,
        "faintest_bin": faint,
        "binned_amplitude_mag": round(faint["median_mag"] - bright["median_mag"], 4) if (bright and faint) else None,
        "half1_faintest": min1,
        "half2_faintest": min2,
        "half_min_diff_mag": round(abs(min1["median_mag"] - min2["median_mag"]), 4) if (min1 and min2) else None,
        "bins": bins,
    }


def bootstrap_period_uncertainty(times: np.ndarray, mags: np.ndarray, center_period: float, n_boot: int = 80) -> dict:
    """Estimate period uncertainty by bootstrapping around `center_period` with a fine local Lomb-Scargle grid."""
    rng = np.random.default_rng(42)
    f0 = 1.0 / center_period
    span = float(np.ptp(times))
    df_win = 3.0 / span
    freqs = np.linspace(f0 - df_win, f0 + df_win, 2001)
    boot_periods = []
    n = len(times)
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        p = periods.lomb_scargle(times[idx], mags[idx][:, None], freqs)[:, 0]
        boot_periods.append(1.0 / float(freqs[int(np.argmax(p))]))
    arr = np.array(boot_periods)
    return {
        "n_boot": n_boot,
        "median_period_d": round(float(np.median(arr)), 7),
        "std_period_d": round(float(np.std(arr, ddof=1)), 7),
        "p16_p84_halfwidth_d": round(float(0.5 * (np.percentile(arr, 84) - np.percentile(arr, 16))), 7),
        "rayleigh_resolution_d": round(float(center_period ** 2 / span), 7),
        "time_span_days": round(span, 2),
    }


def render_svg_panels(panels: list[dict], title: str, out_path: Path) -> None:
    """Render bright-up, 2-cycle phase-folded light-curve panels with error bars as clean standalone SVG."""
    w_panel, h_panel = 520, 260
    pad_l, pad_r, pad_t, pad_b = 62, 20, 36, 42
    cols = 2
    rows = math.ceil(len(panels) / cols)
    total_w = cols * w_panel + 20
    total_h = rows * h_panel + 52

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{total_h}" viewBox="0 0 {total_w} {total_h}">',
        '<style>text{font-family:monospace,sans-serif;fill:#1f2937}.title{font-size:15px;font-weight:bold}.sub{font-size:12px;font-weight:bold}.ax{font-size:10px;fill:#4b5563}</style>',
        f'<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="16" y="26" class="title">{title}</text>',
    ]

    for idx, p in enumerate(panels):
        c = idx % cols
        r = idx // cols
        ox = 10 + c * w_panel
        oy = 40 + r * h_panel
        pw = w_panel - pad_l - pad_r
        ph = h_panel - pad_t - pad_b
        x0, y0 = ox + pad_l, oy + pad_t

        times = np.asarray(p["times"], dtype=float)
        mags = np.asarray(p["mags"], dtype=float)
        errs = np.asarray(p["errs"], dtype=float)
        period = p["period"]
        t0 = p["t0"]
        color = p["color"]

        # Robust bright-up y-limits (1st to 99th percentile + margin)
        y_bright = float(np.percentile(mags, 1)) - 0.08
        y_faint = float(np.percentile(mags, 99)) + 0.08
        if y_faint - y_bright < 0.25:
            mid = 0.5 * (y_bright + y_faint)
            y_bright, y_faint = mid - 0.15, mid + 0.15

        def sx(ph_val: float) -> float:
            return x0 + (ph_val / 2.0) * pw

        def sy(mag_val: float) -> float:
            # bright-up: smaller mag at top (y0), larger mag at bottom (y0 + ph)
            return y0 + ((mag_val - y_bright) / (y_faint - y_bright)) * ph

        svg.append(f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="#f9fafb" stroke="#9ca3af" stroke-width="1"/>')
        svg.append(f'<text x="{x0}" y="{y0 - 10}" class="sub">{p["label"]}</text>')

        # Grid lines
        for ph_tick in (0.0, 0.5, 1.0, 1.5, 2.0):
            gx = sx(ph_tick)
            svg.append(f'<line x1="{gx:.1f}" y1="{y0}" x2="{gx:.1f}" y2="{y0 + ph}" stroke="#e5e7eb" stroke-dasharray="3,3"/>')
            svg.append(f'<text x="{gx:.1f}" y="{y0 + ph + 14}" text-anchor="middle" class="ax">{ph_tick:.1f}</text>')
        for k in range(5):
            mv = y_bright + k * (y_faint - y_bright) / 4.0
            gy = sy(mv)
            svg.append(f'<line x1="{x0}" y1="{gy:.1f}" x2="{x0 + pw}" y2="{gy:.1f}" stroke="#e5e7eb" stroke-dasharray="3,3"/>')
            svg.append(f'<text x="{x0 - 6}" y="{gy + 3:.1f}" text-anchor="end" class="ax">{mv:.2f}</text>')

        svg.append(f'<text x="{x0 + pw / 2:.1f}" y="{y0 + ph + 30}" text-anchor="middle" class="ax">Phase (2 cycles, bright up)</text>')
        svg.append(f'<text x="{ox + 14}" y="{y0 + ph / 2:.1f}" text-anchor="middle" class="ax" transform="rotate(-90 {ox + 14} {y0 + ph / 2:.1f})">mag</text>')

        # Points + error bars (plotted across 2 cycles: [0, 1) and [1, 2))
        phases = ((times - t0) / period) % 1.0
        for cycle in (0.0, 1.0):
            for ph_v, mv, ev in zip(phases, mags, errs):
                if mv < y_bright - 0.1 or mv > y_faint + 0.1:
                    continue
                px = sx(ph_v + cycle)
                py = sy(mv)
                py1 = max(y0, min(y0 + ph, sy(mv - ev)))
                py2 = max(y0, min(y0 + ph, sy(mv + ev)))
                svg.append(f'<line x1="{px:.1f}" y1="{py1:.1f}" x2="{px:.1f}" y2="{py2:.1f}" stroke="{color}" stroke-opacity="0.35" stroke-width="1"/>')
                svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.8" fill="{color}" fill-opacity="0.65"/>')

        # Binned median curve overlay
        binfo = phase_bins(times, mags, errs, period, t0, n_bins=20)
        pts = []
        for cycle in (0.0, 1.0):
            for b in binfo["bins"]:
                if b["median_mag"] is not None and b["n"] >= 3:
                    pts.append(f'{sx(b["phase_center"] + cycle):.1f},{sy(b["median_mag"]):.1f}')
        if len(pts) >= 2:
            svg.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="#111827" stroke-width="2"/>')

    svg.append("</svg>\n")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(svg), encoding="utf-8")


def main() -> int:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)

    store = HS.default_store_dir()
    pq = HS.partition_path(store, "lc", *PARTITION)
    md5_txt = store / "lc" / "md5sums.txt"
    rel_path = f"dataset/Norder={PARTITION[0]}/Dir={PARTITION[1]}/Npix={PARTITION[2]}/part0.snappy.parquet"
    exp_md5 = HS.expected_md5(md5_txt, rel_path)
    md5_ok = bool(exp_md5 and HS.verify_md5(pq, exp_md5))
    assert md5_ok, f"MD5 check failed for {pq}"

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sql, raw = query_raw_arrays(pq, [R_OID, G_OID])
    assert R_OID in raw and G_OID in raw, f"Missing OIDs in {pq}"

    # 1. Input manifest
    manifest = {
        "computed_at": now_iso,
        "baseline_commit": "7a2a184aa32a31df26f94cfd553095c80d79a553",
        "baseline_study": "studies/2026-12-01-hats-exploratory-discovery",
        "dataset": HS.DATA_RELEASE,
        "dataset_doi": HS.DATASET_DOI,
        "partition": rel_path,
        "partition_md5_expected": exp_md5,
        "partition_md5_verified": md5_ok,
        "time_convention": "lightcurve.hmjd = HJD - 2400000.5 (Heliocentric Modified Julian Date)",
        "until_hmjd": UNTIL_HMJD,
        "sql_query": sql,
        "objects": {
            "r": {"oid": R_OID, "filterid": raw[R_OID]["filterid"], "objra": raw[R_OID]["objra"], "objdec": raw[R_OID]["objdec"], "nepochs_dr24": raw[R_OID]["nepochs"]},
            "g": {"oid": G_OID, "filterid": raw[G_OID]["filterid"], "objra": raw[G_OID]["objra"], "objdec": raw[G_OID]["objdec"], "nepochs_dr24": raw[G_OID]["nepochs"]},
        },
    }
    (EVIDENCE_DIR / "input-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    # 2. Photometry quality-flag audit & period search across filters
    quality = {"computed_at": now_iso, "until_hmjd": UNTIL_HMJD, "bands": {}}
    period_out = {"computed_at": now_iso, "until_hmjd": UNTIL_HMJD, "filter_comparison": {}, "harmonics_catflags0": {}}
    extracted: dict[tuple[str, str], list[tuple[float, float, float, int]]] = {}

    for band, oid in [("r", R_OID), ("g", G_OID)]:
        rec = raw[oid]
        cf_all_dr24 = Counter(int(x) for x in rec["catflags"] if x is not None)
        rows_unfilt = extract_filtered(rec, "unfiltered", UNTIL_HMJD)
        rows_mask = extract_filtered(rec, "mask_32768", UNTIL_HMJD)
        rows_zero = extract_filtered(rec, "catflags_zero", UNTIL_HMJD)
        extracted[(band, "unfiltered")] = rows_unfilt
        extracted[(band, "mask_32768")] = rows_mask
        extracted[(band, "catflags_zero")] = rows_zero

        cf_before_cut = Counter(r[3] for r in rows_unfilt)
        quality["bands"][band] = {
            "oid": f"ZTFDR-{oid}",
            "n_dr24_total": int(rec["nepochs"]),
            "n_unfiltered_cut": len(rows_unfilt),
            "n_mask_32768_cut": len(rows_mask),
            "n_catflags_zero_cut": len(rows_zero),
            "dropped_from_mask_to_zero": len(rows_mask) - len(rows_zero),
            "catflags_counts_dr24_total": {str(k): v for k, v in sorted(cf_all_dr24.items())},
            "catflags_counts_hmjd_cut": {str(k): v for k, v in sorted(cf_before_cut.items())},
        }

        band_comp = {}
        for mode, rows in [("unfiltered", rows_unfilt), ("mask_32768", rows_mask), ("catflags_zero", rows_zero)]:
            ts = [r[0] for r in rows]
            ms = [r[1] for r in rows]
            p2 = periods2.best_periods(ts, [ms])[0]
            p1 = periods.best_periods(ts, [ms])[0]
            band_comp[mode] = {
                "n_points": len(rows),
                "median_mag": round(float(np.median(ms)), 4),
                "iqr_mag": round(float(np.percentile(ms, 75) - np.percentile(ms, 25)), 4),
                "periods2": p2,
                "periods1": p1,
            }
        period_out["filter_comparison"][band] = band_comp

    # 3. Physical period comparison (P/2, P, 2P) on `catflags == 0`
    p_base = period_out["filter_comparison"]["r"]["catflags_zero"]["periods2"]["period"]
    r0 = extracted[("r", "catflags_zero")]
    g0 = extracted[("g", "catflags_zero")]
    rt, rm, re = np.array([x[0] for x in r0]), np.array([x[1] for x in r0]), np.array([x[2] for x in r0])
    gt, gm, ge = np.array([x[0] for x in g0]), np.array([x[1] for x in g0]), np.array([x[2] for x in g0])

    # Determine reference epoch T0 at faintest model point of r-band at P (and 2P)
    fit_r_p = fourier_fit(rt, rm, re, p_base, 2)
    t_mid = float(np.median(rt))
    # Reference HMJD near median epoch aligned to phase_at_faintest
    cycles_to_mid = round((t_mid - fit_r_p["phase_at_faintest"] * p_base) / p_base)
    t0_hmjd_p = cycles_to_mid * p_base + fit_r_p["phase_at_faintest"] * p_base

    fit_r_2p = fourier_fit(rt, rm, re, 2.0 * p_base, 4)
    cycles_to_mid_2p = round((t_mid - fit_r_2p["phase_at_faintest"] * (2.0 * p_base)) / (2.0 * p_base))
    t0_hmjd_2p = cycles_to_mid_2p * (2.0 * p_base) + fit_r_2p["phase_at_faintest"] * (2.0 * p_base)

    period_out["reference_epochs"] = {
        "P_days": p_base,
        "t0_hmjd_faintest_at_P": round(t0_hmjd_p, 6),
        "t0_hjd_faintest_at_P": round(t0_hmjd_p + HMJD_TO_HJD, 6),
        "2P_days": round(2.0 * p_base, 6),
        "t0_hmjd_faintest_at_2P": round(t0_hmjd_2p, 6),
        "t0_hjd_faintest_at_2P": round(t0_hmjd_2p + HMJD_TO_HJD, 6),
    }
    period_out["period_uncertainty_r_catflags0"] = bootstrap_period_uncertainty(rt, rm, p_base, n_boot=80)
    period_out["period_uncertainty_g_catflags0"] = bootstrap_period_uncertainty(gt, gm, p_base, n_boot=80)

    for label, mult, t0_use in [("P/2", 0.5, t0_hmjd_p), ("P", 1.0, t0_hmjd_p), ("2P", 2.0, t0_hmjd_2p)]:
        per = p_base * mult
        h_entry = {"period_days": round(per, 6), "bands": {}}
        for band, bt, bm, be in [("r", rt, rm, re), ("g", gt, gm, ge)]:
            h_entry["bands"][band] = {
                "fourier_1": fourier_fit(bt, bm, be, per, 1),
                "fourier_2": fourier_fit(bt, bm, be, per, 2),
                "fourier_4": fourier_fit(bt, bm, be, per, 4),
                "phase_bins": phase_bins(bt, bm, be, per, t0_use, n_bins=20),
            }
        period_out["harmonics_catflags0"][label] = h_entry

    (EVIDENCE_DIR / "photometry-quality.json").write_text(json.dumps(quality, indent=2) + "\n", encoding="utf-8")
    (EVIDENCE_DIR / "period-analysis.json").write_text(json.dumps(period_out, indent=2) + "\n", encoding="utf-8")

    # 4. Generate original bright-up 2-cycle SVG phase plots
    rmask = extracted[("r", "mask_32768")]
    gmask = extracted[("g", "mask_32768")]
    render_svg_panels(
        [
            {"label": f"r-band mask_32768 (n={len(rmask)}, P={p_base:.6f} d)", "times": [x[0] for x in rmask], "mags": [x[1] for x in rmask], "errs": [x[2] for x in rmask], "period": p_base, "t0": t0_hmjd_p, "color": "#dc2626"},
            {"label": f"r-band catflags==0 (n={len(r0)}, P={p_base:.6f} d)", "times": rt, "mags": rm, "errs": re, "period": p_base, "t0": t0_hmjd_p, "color": "#b91c1c"},
            {"label": f"g-band mask_32768 (n={len(gmask)}, P={p_base:.6f} d)", "times": [x[0] for x in gmask], "mags": [x[1] for x in gmask], "errs": [x[2] for x in gmask], "period": p_base, "t0": t0_hmjd_p, "color": "#16a34a"},
            {"label": f"g-band catflags==0 (n={len(g0)}, P={p_base:.6f} d)", "times": gt, "mags": gm, "errs": ge, "period": p_base, "t0": t0_hmjd_p, "color": "#15803d"},
        ],
        "ZTFDR-430213200005392: Quality Filter Comparison (mask_32768 vs catflags==0, folded at P)",
        PLOTS_DIR / "quality_comparison_p.svg",
    )

    render_svg_panels(
        [
            {"label": f"r-band catflags==0 at P/2 = {0.5*p_base:.6f} d", "times": rt, "mags": rm, "errs": re, "period": 0.5 * p_base, "t0": t0_hmjd_p, "color": "#b91c1c"},
            {"label": f"g-band catflags==0 at P/2 = {0.5*p_base:.6f} d", "times": gt, "mags": gm, "errs": ge, "period": 0.5 * p_base, "t0": t0_hmjd_p, "color": "#15803d"},
            {"label": f"r-band catflags==0 at P = {p_base:.6f} d", "times": rt, "mags": rm, "errs": re, "period": p_base, "t0": t0_hmjd_p, "color": "#b91c1c"},
            {"label": f"g-band catflags==0 at P = {p_base:.6f} d", "times": gt, "mags": gm, "errs": ge, "period": p_base, "t0": t0_hmjd_p, "color": "#15803d"},
            {"label": f"r-band catflags==0 at 2P = {2.0*p_base:.6f} d", "times": rt, "mags": rm, "errs": re, "period": 2.0 * p_base, "t0": t0_hmjd_2p, "color": "#b91c1c"},
            {"label": f"g-band catflags==0 at 2P = {2.0*p_base:.6f} d", "times": gt, "mags": gm, "errs": ge, "period": 2.0 * p_base, "t0": t0_hmjd_2p, "color": "#15803d"},
        ],
        "ZTFDR-430213200005392: catflags==0 Phase-Folded Comparison (P/2, P, 2P)",
        PLOTS_DIR / "harmonics_catflags0.svg",
    )

    # 5. Candidate state file (remains `unresolved` — same telescope only)
    r_z = period_out["filter_comparison"]["r"]["catflags_zero"]["periods2"]
    g_z = period_out["filter_comparison"]["g"]["catflags_zero"]["periods2"]
    cand = [{
        "id": f"ZTFDR-{R_OID}",
        "origin": "studies/2026-12-01-hats-exploratory-discovery",
        "exploratory": True,
        "history": [
            {
                "state": "flagged",
                "at": "2026-12-01T08:02:42Z",
                "recorded_by": "agent",
                "evidence": [{"kind": "computed", "source": "studies/2026-12-01-hats-exploratory-discovery/evidence/discovery_summary.json: r-band mask_32768 (n=560) P=0.634616 d, log10_fap=-47.226"}],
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
                        f"studies/2026-12-01-ztfdr-430213200005392-catflags0/evidence/period-analysis.json: "
                        f"ZTF DR24 HATS catflags==0 (MD5-verified): r n={r_z['n_points']} P={r_z['period']} d log10_fap={r_z['log10_fap']}; "
                        f"g n={g_z['n_points']} P={g_z['period']} d log10_fap={g_z['log10_fap']}. "
                        "Remains unresolved pending non-ZTF independent photometry and astrometric/finding-chart checks."
                    ),
                }],
            },
        ],
    }]
    (STUDY_DIR / "candidates.json").write_text(json.dumps(cand, indent=2) + "\n", encoding="utf-8")
    probs = C.problems(cand)
    assert probs == [], probs

    # Print concise summary
    print("=== QUALITY FILTER COMPARISON ===")
    for band in ("r", "g"):
        qb = quality["bands"][band]
        print(f"[{band}] dr24={qb['n_dr24_total']} unfilt={qb['n_unfiltered_cut']} mask32768={qb['n_mask_32768_cut']} catflags==0={qb['n_catflags_zero_cut']} (dropped={qb['dropped_from_mask_to_zero']}) catflags={qb['catflags_counts_hmjd_cut']}")
        for mode in ("unfiltered", "mask_32768", "catflags_zero"):
            fc = period_out["filter_comparison"][band][mode]
            p2 = fc["periods2"]
            print(f"    {mode:14s}: n={fc['n_points']:4d} P={p2['period']:.6f} d  log10_fap={p2['log10_fap']:8.3f}  med={fc['median_mag']:.4f}  iqr={fc['iqr_mag']:.4f}")
    print("\n=== P/2 vs P vs 2P (catflags==0) ===")
    for lbl in ("P/2", "P", "2P"):
        h = period_out["harmonics_catflags0"][lbl]
        print(f"  {lbl} ({h['period_days']} d):")
        for band in ("r", "g"):
            hb = h["bands"][band]
            f1, f2, f4 = hb["fourier_1"], hb["fourier_2"], hb["fourier_4"]
            pb = hb["phase_bins"]
            print(f"    {band}: F1 wrms={f1['wrms_mag']} rchi2={f1['reduced_chi2']} | F2 wrms={f2['wrms_mag']} rchi2={f2['reduced_chi2']} | F4 wrms={f4['wrms_mag']} rchi2={f4['reduced_chi2']} | bin_amp={pb['binned_amplitude_mag']} half_min_diff={pb['half_min_diff_mag']}")
    print("\n=== UNCERTAINTY & EPOCHS ===")
    print("  r boot:", period_out["period_uncertainty_r_catflags0"])
    print("  g boot:", period_out["period_uncertainty_g_catflags0"])
    print("  epochs:", period_out["reference_epochs"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
