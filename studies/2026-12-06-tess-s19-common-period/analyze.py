#!/usr/bin/env python3
"""Exploratory per-pixel fixed-period diagnostic on existing Sector 19 cutouts."""
from __future__ import annotations

import hashlib
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from ultrastronomy.data_paths import data_dir

ROOT = Path(__file__).parent
DATA = (data_dir() / "tesscut")
PERIOD_D = 2.6347872213352788
GAP_D = 0.5
TREND_D = 5.0
TARGETS = {
    "p489": ("204768441352883968", 70.8016205, 44.0513535),
    "p490": ("204779784365334528", 71.2705841, 43.6400909),
    "p492": ("204904574637476096", 71.6894608, 44.7305565),
}


def quad_trend(t: np.ndarray, y: np.ndarray, window: int) -> np.ndarray:
    half = window // 2
    out = np.empty(len(y), dtype=float)
    for i in range(len(y)):
        start = min(max(i - half, 0), len(y) - window)
        idx = np.arange(start, start + window)
        x = t[idx] - t[i]
        design = np.column_stack((np.ones(window), x, x * x))
        out[i] = np.linalg.lstsq(design, y[idx], rcond=None)[0][0]
    return out


def run_target(label: str, source_id: str, ra: float, dec: float) -> dict[str, object]:
    raw_path = DATA / f"{label}-sector0019-11px.zip"
    manifest_path = ROOT.parent / f"2026-12-06-{label}-tesscut-followup" / "evidence" / "retrieval.json"
    if label == "p490":
        manifest_path = ROOT.parent / "2026-12-06-p490-tesscut-photometry" / "evidence" / "retrieval.json"
    manifest = json.loads(manifest_path.read_text())
    raw = raw_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != manifest["response_sha256"]:
        raise ValueError(f"{label}: raw ZIP hash differs from its retrieval manifest")
    with ZipFile(BytesIO(raw)) as zf:
        fits_names = [name for name in zf.namelist() if name.lower().endswith(".fits")]
        if len(fits_names) != 1:
            raise ValueError(f"{label}: expected one FITS member, got {len(fits_names)}")
        with fits.open(BytesIO(zf.read(fits_names[0])), memmap=False) as hdus:
            tab = hdus[1].data
            time0 = np.asarray(tab["TIME"], dtype=float)
            quality = np.asarray(tab["QUALITY"], dtype=np.int64)
            cube0 = np.asarray(tab["FLUX"], dtype=float)
            valid = np.isfinite(time0) & (quality == 0)
            times, cube = time0[valid], cube0[valid]
            order = np.argsort(times)
            times, cube = times[order], cube[order]
            cadence = float(np.median(np.diff(times)))
            window = int(np.floor(TREND_D / cadence))
            if window % 2 == 0:
                window -= 1
            wcs = WCS(hdus["APERTURE"].header)
            tx, ty = wcs.world_to_pixel_values(ra, dec)
            ix, iy = int(np.rint(tx)), int(np.rint(ty))
            ny, nx = cube.shape[1:]
            segment_ids = np.cumsum(np.r_[0, np.diff(times) > GAP_D])
            residual = np.full_like(cube, np.nan, dtype=float)
            for sid in np.unique(segment_ids):
                idx = np.flatnonzero(segment_ids == sid)
                if len(idx) < window:
                    continue
                for py in range(ny):
                    for px in range(nx):
                        vals = cube[idx, py, px]
                        good = np.isfinite(vals)
                        if np.count_nonzero(good) < window:
                            continue
                        filled = vals.copy()
                        if not np.all(good):
                            filled[~good] = np.interp(np.flatnonzero(~good), np.flatnonzero(good), filled[good])
                        residual[idx, py, px] = vals - quad_trend(times[idx], filled, window)

            frequency = 1.0 / PERIOD_D
            theta = 2 * np.pi * frequency * times
            amp = np.full((ny, nx), np.nan)
            phase = np.full((ny, nx), np.nan)
            counts = np.zeros((ny, nx), dtype=int)
            for py in range(ny):
                for px in range(nx):
                    y = residual[:, py, px]
                    good = np.isfinite(y)
                    counts[py, px] = int(good.sum())
                    if good.sum() < 1000:
                        continue
                    design = np.column_stack((np.ones(good.sum()), np.sin(theta[good]), np.cos(theta[good])))
                    _, sine, cosine = np.linalg.lstsq(design, y[good], rcond=None)[0]
                    amp[py, px] = np.hypot(sine, cosine)
                    phase[py, px] = np.arctan2(cosine, sine)

            yy, xx = np.mgrid[:ny, :nx]
            center = (np.abs(xx - ix) <= 2) & (np.abs(yy - iy) <= 2) & np.isfinite(amp)
            outer = ((np.abs(xx - ix) > 2) | (np.abs(yy - iy) > 2)) & np.isfinite(amp)
            center_amp = float(np.nanmedian(amp[center]))
            outer_amp = float(np.nanmedian(amp[outer]))
            center_phase = phase[center & np.isfinite(phase)]
            outer_phase = phase[outer & np.isfinite(phase)]
            center_r = float(abs(np.mean(np.exp(1j * center_phase))))
            outer_r = float(abs(np.mean(np.exp(1j * outer_phase))))
            return {
                "gaia_dr3_source_id": source_id,
                "raw_zip_sha256": digest,
                "fits_member": fits_names[0],
                "sector": int(hdus[0].header.get("SECTOR", 19)),
                "camera": int(hdus[0].header.get("CAMERA", -1)),
                "ccd": int(hdus[0].header.get("CCD", -1)),
                "quality_zero_cadences": int(len(times)),
                "time_start_btjd": float(times.min()),
                "time_end_btjd": float(times.max()),
                "cadence_days": cadence,
                "fixed_period_days": PERIOD_D,
                "target_pixel_xy": [float(tx), float(ty)],
                "center5x5_pixels_n": int(center.sum()),
                "outer_pixels_n": int(outer.sum()),
                "center5x5_median_amplitude_e_per_s": center_amp,
                "outer_median_amplitude_e_per_s": outer_amp,
                "outer_to_center_amplitude_ratio": outer_amp / center_amp if center_amp > 0 else None,
                "center5x5_phase_resultant": center_r,
                "outer_phase_resultant": outer_r,
                "broad_common_response_rule_passed": bool(outer_amp / center_amp >= 0.5 and outer_r >= 0.8) if center_amp > 0 else False,
            }


def main() -> None:
    out_path = ROOT / "evidence" / "common-period-analysis.json"
    if out_path.exists():
        raise SystemExit(f"Refusing to overwrite existing result: {out_path}")
    results = {label: run_target(label, *target) for label, target in TARGETS.items()}
    result = {
        "analysis_mode": "exploratory_post_hoc",
        "fixed_period_days": PERIOD_D,
        "rule": "broad response if outer/center median amplitude >= 0.5 and outer phase resultant >= 0.8",
        "targets": results,
        "all_three_broad_common_response": all(r["broad_common_response_rule_passed"] for r in results.values()),
        "interpretation_limit": "No null calibration, independent sample, or source attribution; no candidate state changes.",
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
