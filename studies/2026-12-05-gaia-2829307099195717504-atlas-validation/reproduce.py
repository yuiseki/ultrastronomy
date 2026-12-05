#!/usr/bin/env python3
"""Reproduce the pre-registered independent ATLAS validation for Gaia DR3 2829307099195717504."""

from __future__ import annotations

import hashlib
import json
import math
import os
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ultrastronomy import candidates as C, periods, periods2

from ultrastronomy.atlas_queue import AtlasJobQueue

STUDY_DIR = Path(__file__).resolve().parent
EVIDENCE_DIR = STUDY_DIR / "evidence"
PLOTS_DIR = STUDY_DIR / "plots"

QUEUE = AtlasJobQueue(Path(__file__).resolve().parents[2] / "studies" / "atlas-job-queue.json")
JOB_KEY = "gaia-2829307099195717504-reduced"
JOB = QUEUE.job(JOB_KEY)
TASK_ID = int(JOB["task_id"])
TASK_URL = f"https://fallingstar-data.com/forcedphot/queue/{TASK_ID}/"
RESULT_URL = str(JOB["result_url"] or f"https://fallingstar-data.com/forcedphot/static/results/job{TASK_ID}.txt")
ATLAS_FILE = Path(os.environ.get("ULTRA_ATLAS_FILE", str(QUEUE.local_file_path(JOB_KEY))))

GAIA_ID = "2829307099195717504"
ZTF_R_OID = "ZTFDR-598208400012345"
P_TARGET = 48.764953
P2_TARGET = 97.529906
T0_MJD_P = 57800.0
T0_MJD_2P = 57800.0


def parse_atlas(path: Path) -> list[dict]:
    rows = []
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split()
        if len(parts) < 18:
            continue
        try:
            rows.append({
                "mjd": float(parts[0]),
                "m": float(parts[1]),
                "dm": float(parts[2]),
                "uJy": float(parts[3]),
                "duJy": float(parts[4]),
                "F": parts[5],
                "err": int(parts[6]),
                "chi_n": float(parts[7]),
                "ra": float(parts[8]),
                "dec": float(parts[9]),
                "mag5sig": float(parts[16]),
                "sky": float(parts[17]),
                "obs": parts[18] if len(parts) > 18 else "",
            })
        except ValueError:
            continue
    rows.sort(key=lambda r: r["mjd"])
    return rows


def filter_band(rows: list[dict], band: str, *, clip_mad: bool = False) -> tuple[list[dict], dict]:
    b_rows = [r for r in rows if r["F"] == band]
    err_counts = Counter(r["err"] for r in b_rows)
    err0 = [r for r in b_rows if r["err"] == 0]
    pos = [r for r in err0 if r["m"] > 0 and r["dm"] > 0 and r["uJy"] > 0 and r["duJy"] > 0]
    snr5 = [r for r in pos if (r["uJy"] / r["duJy"]) >= 5.0]
    clean = [r for r in snr5 if r["dm"] <= 0.25 and r["chi_n"] <= 10.0]

    n_before_clip = len(clean)
    if clip_mad and clean:
        ms = np.array([r["m"] for r in clean])
        med = float(np.median(ms))
        mad = float(np.median(np.abs(ms - med)))
        sigma_mad = max(1.4826 * mad, 0.01)
        clean = [r for r in clean if abs(r["m"] - med) <= 5.0 * sigma_mad]

    ms = np.array([r["m"] for r in clean]) if clean else np.array([])
    dms = np.array([r["dm"] for r in clean]) if clean else np.array([])
    m5 = np.array([r["mag5sig"] for r in clean]) if clean else np.array([])
    chi = np.array([r["chi_n"] for r in clean]) if clean else np.array([])
    stats = {
        "n_raw": len(b_rows),
        "err_code_counts": {str(k): v for k, v in sorted(err_counts.items())},
        "n_err0": len(err0),
        "n_positive_flux_mag": len(pos),
        "n_snr_ge_5": len(snr5),
        "n_clean_primary": n_before_clip,
        "n_used": len(clean),
        "median_mag": round(float(np.median(ms)), 4) if len(ms) else None,
        "iqr_mag": round(float(np.percentile(ms, 75) - np.percentile(ms, 25)), 4) if len(ms) else None,
        "median_dm": round(float(np.median(dms)), 4) if len(dms) else None,
        "median_mag5sig": round(float(np.median(m5)), 3) if len(m5) else None,
        "median_chi_n": round(float(np.median(chi)), 3) if len(chi) else None,
        "mjd_min": round(float(clean[0]["mjd"]), 2) if clean else None,
        "mjd_max": round(float(clean[-1]["mjd"]), 2) if clean else None,
        "span_days": round(float(clean[-1]["mjd"] - clean[0]["mjd"]), 2) if len(clean) > 1 else 0.0,
    }
    return clean, stats


def fourier_fit(times: np.ndarray, mags: np.ndarray, errs: np.ndarray, period: float, n_harm: int) -> dict:
    w = 1.0 / np.maximum(errs, 1e-4) ** 2
    mean0 = float(np.sum(w * mags) / np.sum(w))
    chi2_const = float(np.sum(w * (mags - mean0) ** 2))
    cols = [np.ones_like(times)]
    for k in range(1, n_harm + 1):
        ang = 2.0 * math.pi * k * times / period
        cols.append(np.cos(ang))
        cols.append(np.sin(ang))
    X = np.column_stack(cols)
    Xw = X * w[:, None]
    beta = np.linalg.lstsq(Xw.T @ X, Xw.T @ mags, rcond=None)[0]
    resid = mags - X @ beta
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
    return {
        "n_harmonics": n_harm,
        "wrms_mag": round(wrms, 5),
        "chi2_const": round(chi2_const, 2),
        "chi2_model": round(chi2, 2),
        "delta_chi2": round(chi2_const - chi2, 2),
        "dof": int(dof),
        "reduced_chi2": round(chi2 / dof, 3),
        "model_amplitude_mag": round(float(np.max(model) - np.min(model)), 4),
    }


def bootstrap_period(times: np.ndarray, mags: np.ndarray, center_p: float, n_boot: int = 80) -> dict:
    rng = np.random.default_rng(42)
    f0 = 1.0 / center_p
    span = float(np.ptp(times))
    freqs = np.linspace(f0 - 3.0 / span, f0 + 3.0 / span, 2001)
    n = len(times)
    ps = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        pw = periods.lomb_scargle(times[idx], mags[idx][:, None], freqs)[:, 0]
        ps.append(1.0 / float(freqs[int(np.argmax(pw))]))
    arr = np.array(ps)
    return {
        "n_boot": n_boot,
        "median_period_d": round(float(np.median(arr)), 7),
        "std_period_d": round(float(np.std(arr, ddof=1)), 7),
        "rayleigh_resolution_d": round(float(center_p ** 2 / span), 7),
    }


def phase_bins(times: np.ndarray, mags: np.ndarray, period: float, t0: float, n_bins: int = 20) -> list[dict]:
    phases = ((times - t0) / period) % 1.0
    out = []
    for b in range(n_bins):
        lo, hi = b / n_bins, (b + 1) / n_bins
        mask = (phases >= lo) & (phases < hi)
        if np.any(mask):
            out.append({"phase": (lo + hi) / 2, "n": int(mask.sum()), "med": float(np.median(mags[mask]))})
        else:
            out.append({"phase": (lo + hi) / 2, "n": 0, "med": None})
    return out


def render_atlas_phase_svg(o_rows: list[dict], c_rows: list[dict], out_path: Path) -> None:
    panels = [
        {"label": f"ATLAS o-band (n={len(o_rows)}) at P = {P_TARGET:.6f} d", "rows": o_rows, "period": P_TARGET, "t0": T0_MJD_P, "color": "#ea580c"},
        {"label": f"ATLAS o-band (n={len(o_rows)}) at 2P = {P2_TARGET:.6f} d", "rows": o_rows, "period": P2_TARGET, "t0": T0_MJD_2P, "color": "#ea580c"},
        {"label": f"ATLAS c-band (n={len(c_rows)}) at P = {P_TARGET:.6f} d", "rows": c_rows, "period": P_TARGET, "t0": T0_MJD_P, "color": "#0284c7"},
        {"label": f"ATLAS c-band (n={len(c_rows)}) at 2P = {P2_TARGET:.6f} d", "rows": c_rows, "period": P2_TARGET, "t0": T0_MJD_2P, "color": "#0284c7"},
    ]
    wp, hp = 520, 260
    pad_l, pad_r, pad_t, pad_b = 62, 20, 36, 42
    tw, th = 2 * wp + 20, 2 * hp + 52

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{tw}" height="{th}" viewBox="0 0 {tw} {th}">',
        '<style>text{font-family:monospace,sans-serif;fill:#111827}.t{font-size:14px;font-weight:bold}.sub{font-size:12px;font-weight:bold}.ax{font-size:10px;fill:#4b5563}</style>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="16" y="26" class="t">ATLAS Forced Photometry Task {TASK_ID} (Gaia DR3 {GAIA_ID}): Phase-Folded Light Curves</text>',
    ]

    for idx, p in enumerate(panels):
        c, r = idx % 2, idx // 2
        ox, oy = 10 + c * wp, 40 + r * hp
        pw, ph = wp - pad_l - pad_r, hp - pad_t - pad_b
        x0, y0 = ox + pad_l, oy + pad_t
        ts = np.array([x["mjd"] for x in p["rows"]])
        ms = np.array([x["m"] for x in p["rows"]])
        es = np.array([x["dm"] for x in p["rows"]])
        y_bright = float(np.percentile(ms, 2)) - 0.08
        y_faint = float(np.percentile(ms, 98)) + 0.08

        def sx(pv: float) -> float:
            return x0 + (pv / 2.0) * pw

        def sy(mv: float) -> float:
            return y0 + ((mv - y_bright) / (y_faint - y_bright)) * ph

        svg.append(f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="#f9fafb" stroke="#9ca3af" stroke-width="1"/>')
        svg.append(f'<text x="{x0}" y="{y0-10}" class="sub">{p["label"]}</text>')
        for pt in (0.0, 0.5, 1.0, 1.5, 2.0):
            gx = sx(pt)
            svg.append(f'<line x1="{gx:.1f}" y1="{y0}" x2="{gx:.1f}" y2="{y0+ph}" stroke="#e5e7eb" stroke-dasharray="3,3"/>')
            svg.append(f'<text x="{gx:.1f}" y="{y0+ph+14}" text-anchor="middle" class="ax">{pt:.1f}</text>')
        for k in range(5):
            mv = y_bright + k * (y_faint - y_bright) / 4.0
            gy = sy(mv)
            svg.append(f'<line x1="{x0}" y1="{gy:.1f}" x2="{x0+pw}" y2="{gy:.1f}" stroke="#e5e7eb" stroke-dasharray="3,3"/>')
            svg.append(f'<text x="{x0-6}" y="{gy+3:.1f}" text-anchor="end" class="ax">{mv:.2f}</text>')
        svg.append(f'<text x="{x0+pw/2:.1f}" y="{y0+ph+30}" text-anchor="middle" class="ax">Phase (2 cycles, bright up; ATLAS MJD)</text>')
        svg.append(f'<text x="{ox+14}" y="{y0+ph/2:.1f}" text-anchor="middle" class="ax" transform="rotate(-90 {ox+14} {y0+ph/2:.1f})">AB mag</text>')

        phases = ((ts - p["t0"]) / p["period"]) % 1.0
        for cyc in (0.0, 1.0):
            for pv, mv, ev in zip(phases, ms, es):
                if not (y_bright - 0.05 <= mv <= y_faint + 0.05):
                    continue
                px, py = sx(pv + cyc), sy(mv)
                ey = abs(sy(mv + ev) - sy(mv))
                svg.append(f'<line x1="{px:.1f}" y1="{py-ey:.1f}" x2="{px:.1f}" y2="{py+ey:.1f}" stroke="{p["color"]}" stroke-opacity="0.45" stroke-width="0.7"/>')
                svg.append(f'<line x1="{px-1.5:.1f}" y1="{py-ey:.1f}" x2="{px+1.5:.1f}" y2="{py-ey:.1f}" stroke="{p["color"]}" stroke-opacity="0.45" stroke-width="0.7"/>')
                svg.append(f'<line x1="{px-1.5:.1f}" y1="{py+ey:.1f}" x2="{px+1.5:.1f}" y2="{py+ey:.1f}" stroke="{p["color"]}" stroke-opacity="0.45" stroke-width="0.7"/>')
                svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.4" fill="{p["color"]}" fill-opacity="0.35"/>')

        bins = phase_bins(ts, ms, p["period"], p["t0"], n_bins=20)
        pts = []
        for cyc in (0.0, 1.0):
            for b in bins:
                if b["med"] is not None and b["n"] >= 5:
                    pts.append(f"{sx(b['phase'] + cyc):.1f},{max(y0, min(y0+ph, sy(b['med']))):.1f}")
        if len(pts) >= 2:
            svg.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="#111827" stroke-width="2.2"/>')

    svg.append("</svg>\n")
    out_path.write_text("\n".join(svg), encoding="utf-8")


def main() -> int:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    assert ATLAS_FILE.exists(), f"Missing {ATLAS_FILE}"
    raw_bytes = ATLAS_FILE.read_bytes()
    file_sha = hashlib.sha256(raw_bytes).hexdigest()
    raw_rows = parse_atlas(ATLAS_FILE)
    analysis_cutoff_mjd = None  # analyse every row returned by this completed task
    all_rows = raw_rows if analysis_cutoff_mjd is None else [r for r in raw_rows if r["mjd"] <= analysis_cutoff_mjd]

    # 1. Input manifest
    manifest = {
        "computed_at": now_iso,
        "task_id": TASK_ID,
        "task_url": TASK_URL,
        "result_url": RESULT_URL,
        "target": {"gaia_dr3": GAIA_ID, "ztf_r": ZTF_R_OID, "ra_j2000": 344.67254593, "dec_j2000": 17.70355166},
        "parameters": {"mjd_min": float(JOB["mjd_min"]), "use_reduced": bool(JOB["use_reduced"])},
        "local_file": ATLAS_FILE.name,  # relative to $ULTRA_ATLAS_DIR; no machine path in records
        "file_bytes": len(raw_bytes),
        "file_sha256": file_sha,
        "n_parsed_rows_returned": len(raw_rows),
        "n_parsed_rows_in_analysis_window": len(all_rows),
        "analysis_cutoff_mjd": analysis_cutoff_mjd,
        "actual_mjd_min": min((r["mjd"] for r in raw_rows), default=None),
        "actual_mjd_max": max((r["mjd"] for r in raw_rows), default=None),
        "time_scale": "ATLAS MJD (UTC, geocentric exposure start; 30s exposures)",
    }
    (EVIDENCE_DIR / "input-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    # 2. Band-by-band quality checks & period search
    quality_out = {"computed_at": now_iso, "bands": {}}
    period_out = {"computed_at": now_iso, "target_periods": {"P": P_TARGET, "2P": P2_TARGET}, "bands": {}}
    clean_by_band = {}

    for band in ("o", "c"):
        clean, qstats = filter_band(all_rows, band, clip_mad=False)
        clean_mad, qstats_mad = filter_band(all_rows, band, clip_mad=True)
        clean_by_band[band] = clean
        quality_out["bands"][band] = {**qstats, "n_after_5mad_clip": qstats_mad["n_used"]}

        ts = np.array([r["mjd"] for r in clean])
        ms = np.array([r["m"] for r in clean])
        es = np.array([r["dm"] for r in clean])

        p2_blind = periods2.best_periods(ts.tolist(), [ms.tolist()])[0] if len(ts) >= periods.MIN_POINTS else None
        p2_match = periods.match(p2_blind["period"], P_TARGET) if p2_blind else "none"

        # Sensitivity check with 5-MAD outlier clipping
        ts_m = np.array([r["mjd"] for r in clean_mad])
        ms_m = np.array([r["m"] for r in clean_mad])
        p2_blind_mad = periods2.best_periods(ts_m.tolist(), [ms_m.tolist()])[0] if len(ts_m) >= periods.MIN_POINTS else None
        p2_match_mad = periods.match(p2_blind_mad["period"], P_TARGET) if p2_blind_mad else "none"

        f1_p = fourier_fit(ts, ms, es, P_TARGET, 1)
        f2_p = fourier_fit(ts, ms, es, P_TARGET, 2)
        f2_2p = fourier_fit(ts, ms, es, P2_TARGET, 2)
        bins_p = phase_bins(ts, ms, P_TARGET, T0_MJD_P, n_bins=20)
        filled = [b for b in bins_p if b["n"] >= 5]
        bin_amp = round(max(b["med"] for b in filled) - min(b["med"] for b in filled), 4) if filled else None

        # Season-by-season amplitude check (calendar year from MJD)
        seasonal = []
        for yr in range(2017, 2026):
            lo = 57754.0 + (yr - 2017) * 365.25
            hi = lo + 365.25
            sub = [r for r in clean if lo <= r["mjd"] < hi]
            if len(sub) >= 25:
                st = np.array([r["mjd"] for r in sub])
                sm = np.array([r["m"] for r in sub])
                se = np.array([r["dm"] for r in sub])
                sf = fourier_fit(st, sm, se, P_TARGET, 1)
                sp2 = periods2.best_periods(st.tolist(), [sm.tolist()])[0] if len(sub) >= 50 else None
                seasonal.append({
                    "year": yr, "n": len(sub),
                    "f1_amp_mag": sf["model_amplitude_mag"],
                    "f1_delta_chi2": sf["delta_chi2"],
                    "blind_p": sp2["period"] if sp2 else None,
                    "blind_fap": sp2["log10_fap"] if sp2 else None,
                })

        boot = bootstrap_period(ts, ms, p2_blind["period"], n_boot=80) if (p2_blind and p2_match != "none") else None
        period_out["bands"][band] = {
            "n_clean": len(clean),
            "blind_periods2": p2_blind,
            "blind_match": p2_match,
            "blind_periods2_5mad_clip": p2_blind_mad,
            "blind_match_5mad_clip": p2_match_mad,
            "bootstrap_uncertainty": boot,
            "targeted_P_F1": f1_p,
            "targeted_P_F2": f2_p,
            "targeted_2P_F2": f2_2p,
            "binned_amplitude_at_P_mag": bin_amp,
            "seasonal": seasonal,
        }

    # Combined demeaned c+o diagnostic
    comb_t, comb_m = [], []
    for band in ("o", "c"):
        med = quality_out["bands"][band]["median_mag"]
        for r in clean_by_band[band]:
            comb_t.append(r["mjd"])
            comb_m.append(r["m"] - med)
    order = np.argsort(comb_t)
    comb_t = [comb_t[i] for i in order]
    comb_m = [comb_m[i] for i in order]
    p2_comb = periods2.best_periods(comb_t, [comb_m])[0]
    period_out["combined_demeaned_co"] = {
        "n_points": len(comb_t),
        "blind_periods2": p2_comb,
        "blind_match": periods.match(p2_comb["period"], P_TARGET) if p2_comb else "none",
    }

    (EVIDENCE_DIR / "atlas-quality.json").write_text(json.dumps(quality_out, indent=2) + "\n", encoding="utf-8")
    (EVIDENCE_DIR / "atlas-period-analysis.json").write_text(json.dumps(period_out, indent=2) + "\n", encoding="utf-8")

    # 3. Render phase-folded SVG
    render_atlas_phase_svg(clean_by_band["o"], clean_by_band["c"], PLOTS_DIR / "atlas_phase_folded.svg")

    # 4. Candidate state decision strictly by pre-registered criteria
    o_res = period_out["bands"]["o"]
    c_res = period_out["bands"]["c"]
    o_pass = bool(o_res["n_clean"] >= 50 and o_res["blind_periods2"] and o_res["blind_periods2"]["log10_fap"] < -3.0 and o_res["blind_match"] != "none")
    c_pass = bool(c_res["n_clean"] >= 50 and c_res["blind_periods2"] and c_res["blind_periods2"]["log10_fap"] < -3.0 and c_res["blind_match"] != "none")
    supported = o_pass or c_pass
    final_state = "independently_supported" if supported else "unresolved"

    cand = json.loads((STUDY_DIR / "candidates.json").read_text(encoding="utf-8"))
    already_supported = any(
        item.get("state") == "independently_supported"
        and any(f"Task {TASK_ID}" in str(ev.get("source", "")) for ev in item.get("evidence", []))
        for item in cand[0].get("history", [])
    )
    if supported and not already_supported:
        cand[0]["history"].append({
            "state": "independently_supported",
            "at": now_iso,
            "recorded_by": "agent",
            "evidence": [{
                "kind": "external",
                "source": (
                    f"ATLAS Forced Photometry Task {TASK_ID} (sha256={file_sha}): "
                    f"o-band n={o_res['n_clean']} blind={o_res['blind_periods2']} match={o_res['blind_match']}; "
                    f"c-band n={c_res['n_clean']} blind={c_res['blind_periods2']} match={c_res['blind_match']}."
                ),
                "url": TASK_URL,
            }],
        })
    (STUDY_DIR / "candidates.json").write_text(json.dumps(cand, indent=2) + "\n", encoding="utf-8")
    assert C.problems(cand) == []

    print("=== ATLAS QUALITY ===")
    for b in ("o", "c"):
        q = quality_out["bands"][b]
        print(f"  [{b}] raw={q['n_raw']} err0={q['n_err0']} clean={q['n_clean_primary']} (5mad={q['n_after_5mad_clip']}) med={q['median_mag']} dm={q['median_dm']} mag5sig={q['median_mag5sig']} iqr={q['iqr_mag']}")
    print("\n=== ATLAS BLIND & TARGETED PERIOD ANALYSIS ===")
    for b in ("o", "c"):
        r = period_out["bands"][b]
        print(f"  [{b}] blind={r['blind_periods2']} match={r['blind_match']} | 5mad={r['blind_periods2_5mad_clip']} match={r['blind_match_5mad_clip']}")
        print(f"      boot={r['bootstrap_uncertainty']} | bin_amp(P)={r['binned_amplitude_at_P_mag']}")
        print(f"      F1(P)={r['targeted_P_F1']}")
        print(f"      F2(2P)={r['targeted_2P_F2']}")
        print(f"      seasonal: {r['seasonal']}")
    print(f"  [c+o] blind={p2_comb} match={period_out['combined_demeaned_co']['blind_match']}")
    print(f"\n=== FINAL STATE: {final_state} (o_pass={o_pass}, c_pass={c_pass}) ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
