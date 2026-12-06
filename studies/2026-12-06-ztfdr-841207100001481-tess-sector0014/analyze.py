#!/usr/bin/env python3
"""Apply the locked aperture-period and pixel-localization test in plan.md."""
from __future__ import annotations

import hashlib
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from astropy.io import fits
from astropy.timeseries import LombScargle
from astropy.wcs import WCS
from ultrastronomy.data_paths import data_dir

ROOT = Path(__file__).parent
RAW = (data_dir() / "tesscut/p553-sector0014-11px.zip")
OUT = ROOT / "evidence" / "analysis.json"
RA, DEC, PERIOD = 144.2073364, 69.1180801, 0.740389
GAP_DAYS, TREND_DAYS = 0.5, 5.0


def quad_trend(t: np.ndarray, y: np.ndarray, window: int) -> np.ndarray:
    """Centered local quadratic fit at each cadence, with fixed odd window."""
    half = window // 2
    result = np.empty(len(y), dtype=float)
    for i in range(len(y)):
        start = min(max(i - half, 0), len(y) - window)
        idx = np.arange(start, start + window)
        x = t[idx] - t[i]
        design = np.column_stack((np.ones(window), x, x * x))
        result[i] = np.linalg.lstsq(design, y[idx], rcond=None)[0][0]
    return result


def detrend_segments(t: np.ndarray, y: np.ndarray, cadence: float) -> tuple[np.ndarray, np.ndarray, list[int], int]:
    segment_ids = np.cumsum(np.r_[0, np.diff(t) > GAP_DAYS])
    window = int(np.floor(TREND_DAYS / cadence))
    if window % 2 == 0:
        window -= 1
    if window < 5:
        raise RuntimeError("fixed five-day trend window is shorter than five cadences")
    out_t: list[np.ndarray] = []
    out_y: list[np.ndarray] = []
    sizes: list[int] = []
    excluded = 0
    for sid in np.unique(segment_ids):
        idx = np.flatnonzero(segment_ids == sid)
        sizes.append(int(len(idx)))
        if len(idx) < window:
            excluded += int(len(idx))
            continue
        out_t.append(t[idx])
        out_y.append(y[idx] - quad_trend(t[idx], y[idx], window))
    if not out_t:
        raise RuntimeError("no segment supports the fixed five-day trend window")
    return np.concatenate(out_t), np.concatenate(out_y), sizes, excluded


def fit_pixel(t: np.ndarray, y: np.ndarray, frequency: float) -> tuple[float, float, int]:
    good = np.isfinite(t) & np.isfinite(y)
    if np.count_nonzero(good) < 20:
        return float("nan"), float("nan"), int(np.count_nonzero(good))
    theta = 2 * np.pi * frequency * t[good]
    design = np.column_stack((np.ones(len(theta)), np.sin(theta), np.cos(theta)))
    _, sine, cosine = np.linalg.lstsq(design, y[good], rcond=None)[0]
    return float(np.hypot(sine, cosine)), float(np.arctan2(cosine, sine)), int(np.count_nonzero(good))


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"Refusing to overwrite analysis: {OUT}")
    raw = RAW.read_bytes()
    raw_sha = hashlib.sha256(raw).hexdigest()
    with ZipFile(BytesIO(raw)) as archive:
        names = [name for name in archive.namelist() if name.lower().endswith(".fits")]
        if len(names) != 1:
            raise RuntimeError(f"expected one FITS file; got {len(names)}")
        with fits.open(BytesIO(archive.read(names[0])), memmap=False) as hdus:
            table, header = hdus[1].data, hdus[1].header
            if "QUALITY" not in table.names:
                raise RuntimeError("required QUALITY field is missing")
            times_all = np.asarray(table["TIME"], dtype=float)
            quality = np.asarray(table["QUALITY"], dtype=np.int64)
            cube_all = np.asarray(table["FLUX"], dtype=float)
            if cube_all.ndim != 3:
                raise RuntimeError(f"expected 3D FLUX cube; got shape {cube_all.shape}")
            valid_time = np.isfinite(times_all) & (quality == 0)
            times = times_all[valid_time]
            cube = cube_all[valid_time]
            order = np.argsort(times)
            times, cube = times[order], cube[order]
            if len(times) < 20:
                raise RuntimeError("fewer than 20 quality-zero finite cadences")
            # Astrocut places the image WCS in the APERTURE extension, not PIXELS.
            wcs = WCS(hdus["APERTURE"].header)
            target_x, target_y = wcs.world_to_pixel_values(RA, DEC)
            ix, iy = int(np.rint(target_x)), int(np.rint(target_y))
            ny, nx = cube.shape[1:]
            if not (0 <= ix < nx and 0 <= iy < ny):
                raise RuntimeError("WCS target falls outside the cutout")
            x0, x1 = max(0, ix - 1), min(nx, ix + 2)
            y0, y1 = max(0, iy - 1), min(ny, iy + 2)
            aperture_cube = cube[:, y0:y1, x0:x1]
            aperture_ok = np.all(np.isfinite(aperture_cube), axis=(1, 2))
            aperture_flux = np.sum(aperture_cube[aperture_ok], axis=(1, 2))
            aperture_time = times[aperture_ok]
            if len(aperture_time) < 20:
                raise RuntimeError("fewer than 20 complete aperture cadences")
            cadence = float(np.median(np.diff(times)))
            search_t, search_y, segments, excluded = detrend_segments(
                aperture_time, aperture_flux, cadence
            )
            frequency_grid, power = LombScargle(search_t, search_y).autopower(
                minimum_frequency=0.1, maximum_frequency=10.0, samples_per_peak=5
            )
            full_idx = int(np.nanargmax(power))
            full_period = 1.0 / float(frequency_grid[full_idx])
            target_freq = 1.0 / PERIOD
            within = (frequency_grid >= target_freq / 1.02) & (frequency_grid <= target_freq / 0.98)
            if not np.any(within):
                raise RuntimeError("frequency grid has no samples in locked ±2% interval")
            target_sub_idx = int(np.flatnonzero(within)[np.nanargmax(power[within])])
            target_period = 1.0 / float(frequency_grid[target_sub_idx])
            # Per-pixel fit at the preselected ZTF frequency after identical additive detrending.
            residual_pixels = np.full_like(cube, np.nan, dtype=float)
            segment_ids = np.cumsum(np.r_[0, np.diff(times) > GAP_DAYS])
            window = int(np.floor(TREND_DAYS / cadence))
            if window % 2 == 0:
                window -= 1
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
                        residual_pixels[idx, py, px] = vals - quad_trend(times[idx], filled, window)
            amplitudes = np.full((ny, nx), np.nan)
            phases = np.full((ny, nx), np.nan)
            pixel_counts = np.zeros((ny, nx), dtype=int)
            for py in range(ny):
                for px in range(nx):
                    amp, phase, count = fit_pixel(times, residual_pixels[:, py, px], target_freq)
                    amplitudes[py, px], phases[py, px], pixel_counts[py, px] = amp, phase, count
            yy, xx = np.mgrid[:ny, :nx]
            central = (np.abs(xx - ix) <= 2) & (np.abs(yy - iy) <= 2) & np.isfinite(amplitudes)
            outer = (np.abs(xx - ix) > 2) | (np.abs(yy - iy) > 2)
            outer &= np.isfinite(amplitudes)
            weights = amplitudes[central]
            sum_weights = float(np.sum(weights))
            centroid_x = float(np.sum(xx[central] * weights) / sum_weights) if sum_weights else float("nan")
            centroid_y = float(np.sum(yy[central] * weights) / sum_weights) if sum_weights else float("nan")
            central_median = float(np.nanmedian(amplitudes[central]))
            outer_median = float(np.nanmedian(amplitudes[outer]))
            ratio = central_median / outer_median if outer_median > 0 else None
            phase_resultant = {}
            for label, mask in (("central_5x5", central), ("outer_pixels", outer)):
                ph = phases[mask & np.isfinite(phases)]
                phase_resultant[label] = {
                    "n_pixels": int(len(ph)),
                    "circular_resultant": float(abs(np.mean(np.exp(1j * ph)))) if len(ph) else None,
                }
            baseline = float(times.max() - times.min())
            period_support = baseline >= 20 and len(aperture_time) >= 1000 and abs(full_period / PERIOD - 1) <= 0.02
            localization_support = (
                np.hypot(centroid_x - target_x, centroid_y - target_y) <= 1.5
                and ratio is not None and ratio >= 2.0
            )
            output = {
                "target": "Gaia DR3 1070861103535409280",
                "ztf_object": "ZTFDR-841207100001481",
                "tic_id": 147574859,
                "raw_zip_sha256": raw_sha,
                "fits_member": names[0],
                "fits_backapp": header.get("BACKAPP"),
                "sector": header.get("SECTOR"),
                "time_units": "BTJD days as delivered",
                "quality_zero_cadences": int(np.count_nonzero(valid_time)),
                "aperture_cadences": int(len(aperture_time)),
                "baseline_days": baseline,
                "median_cadence_days": cadence,
                "trend_window_cadences": window,
                "segment_cadences": segments,
                "aperture_excluded_short_segment_points": excluded,
                "wcs_target_pixel_xy_zero_based": [float(target_x), float(target_y)],
                "aperture_pixel_bounds_xy_inclusive": [x0, y0, x1 - 1, y1 - 1],
                "full_range_peak_period_days": full_period,
                "full_range_peak_power": float(power[full_idx]),
                "locked_interval_peak_period_days": target_period,
                "locked_interval_peak_power": float(power[target_sub_idx]),
                "period_support_rule_passed": bool(period_support),
                "preselected_frequency_pixel_amplitude_e_per_s": amplitudes.tolist(),
                "preselected_frequency_pixel_phase_radians": phases.tolist(),
                "pixel_valid_cadence_count": pixel_counts.tolist(),
                "central5x5_amplitude_weighted_centroid_xy": [centroid_x, centroid_y],
                "central5x5_median_amplitude_e_per_s": central_median,
                "outer_median_amplitude_e_per_s": outer_median,
                "central_to_outer_median_amplitude_ratio": ratio,
                "phase_resultant": phase_resultant,
                "localization_support_rule_passed": bool(localization_support),
                "independent_period_and_localization_both_passed": bool(period_support and localization_support),
                "interpretation_limit": "No FAP calibration; TESS pixels are coarse and cannot establish unique Gaia-source attribution.",
            }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in output.items() if "amplitude_e_per_s" not in key and "phase_radians" not in key and "count" not in key}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
