#!/usr/bin/env python3
"""Run the fixed exploratory Sector 14 test recorded in plan.md."""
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
RAW = (data_dir() / "tesscut/p599-sector0014-11px.zip")
OUT = ROOT / "evidence" / "analysis.json"
RA, DEC, PERIOD = 145.1585388, 68.5988312, 20.036863


def fit_linear_sinusoid(t: np.ndarray, y: np.ndarray, frequency: float) -> tuple[float, float]:
    """Return sinusoid semi-amplitude and RSS after fitting trend jointly."""
    tc = t - np.mean(t)
    phase = 2.0 * np.pi * frequency * tc
    design = np.column_stack((np.ones(len(t)), tc, np.sin(phase), np.cos(phase)))
    coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    resid = y - design @ coef
    return float(np.hypot(coef[2], coef[3])), float(np.dot(resid, resid))


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"Refusing to overwrite analysis: {OUT}")
    raw = RAW.read_bytes()
    with ZipFile(BytesIO(raw)) as archive:
        fits_members = [name for name in archive.namelist() if name.lower().endswith(".fits")]
        if len(fits_members) != 1:
            raise RuntimeError(f"expected one FITS member, got {len(fits_members)}")
        with fits.open(BytesIO(archive.read(fits_members[0])), memmap=False) as hdus:
            table = hdus[1].data
            times_all = np.asarray(table["TIME"], dtype=float)
            quality_all = np.asarray(table["QUALITY"], dtype=np.int64)
            cube_all = np.asarray(table["FLUX"], dtype=float)
            if cube_all.ndim != 3:
                raise RuntimeError(f"expected 3D FLUX cube, got {cube_all.shape}")
            valid = np.isfinite(times_all) & (quality_all == 0)
            times, cube = times_all[valid], cube_all[valid]
            order = np.argsort(times)
            times, cube = times[order], cube[order]
            wcs = WCS(hdus["APERTURE"].header)
            tx, ty = wcs.world_to_pixel_values(RA, DEC)
            ix, iy = int(np.rint(tx)), int(np.rint(ty))
            ny, nx = cube.shape[1:]
            if not (0 <= ix < nx and 0 <= iy < ny):
                raise RuntimeError(f"target WCS pixel {(tx, ty)} outside {nx}x{ny} cutout")

            x0, x1 = max(0, ix - 1), min(nx, ix + 2)
            y0, y1 = max(0, iy - 1), min(ny, iy + 2)
            aperture = cube[:, y0:y1, x0:x1]
            aperture_valid = np.all(np.isfinite(aperture), axis=(1, 2))
            t, flux = times[aperture_valid], np.sum(aperture[aperture_valid], axis=(1, 2))
            if len(t) < 20:
                raise RuntimeError("fewer than 20 finite quality-zero aperture cadences")

            relative = flux / np.nanmedian(flux) - 1.0
            tc = t - np.mean(t)
            trend = np.column_stack((np.ones(len(t)), tc))
            relative_resid = relative - trend @ np.linalg.lstsq(trend, relative, rcond=None)[0]
            periodogram = LombScargle(t, relative_resid, fit_mean=False, center_data=False)
            freq, power = periodogram.autopower(
                minimum_frequency=1.0 / 30.0,
                maximum_frequency=1.0 / 0.5,
                samples_per_peak=5,
            )
            max_idx = int(np.nanargmax(power))
            peak_period = float(1.0 / freq[max_idx])
            target_amp, target_rss = fit_linear_sinusoid(t, relative, 1.0 / PERIOD)

            amp_map = np.full((ny, nx), np.nan)
            for py in range(ny):
                for px in range(nx):
                    vals = cube[:, py, px]
                    good = np.isfinite(vals)
                    if np.count_nonzero(good) < 20:
                        continue
                    amp_map[py, px], _ = fit_linear_sinusoid(times[good], vals[good], 1.0 / PERIOD)
            yy, xx = np.mgrid[:ny, :nx]
            central = (np.abs(xx - ix) <= 2) & (np.abs(yy - iy) <= 2) & np.isfinite(amp_map)
            outer = ((np.abs(xx - ix) > 2) | (np.abs(yy - iy) > 2)) & np.isfinite(amp_map)
            weights = amp_map[central]
            weight_sum = float(np.sum(weights))
            centroid = [
                float(np.sum(xx[central] * weights) / weight_sum) if weight_sum else None,
                float(np.sum(yy[central] * weights) / weight_sum) if weight_sum else None,
            ]
            central_median = float(np.nanmedian(amp_map[central]))
            outer_median = float(np.nanmedian(amp_map[outer]))
            ratio = central_median / outer_median if outer_median > 0 else None
            centroid_distance = float(np.hypot(centroid[0] - tx, centroid[1] - ty)) if centroid[0] is not None else None
            baseline = float(t[-1] - t[0])
            period_pass = baseline >= 25.0 and len(t) >= 1000 and abs(peak_period / PERIOD - 1.0) <= 0.02
            localization_pass = centroid_distance is not None and centroid_distance <= 1.5 and ratio is not None and ratio >= 2.0

            result = {
                "target": "TIC 159504711 / ZTFDR-841207100005896",
                "ra_deg": RA,
                "dec_deg": DEC,
                "ztf_period_days": PERIOD,
                "raw_zip_sha256": hashlib.sha256(raw).hexdigest(),
                "fits_member": fits_members[0],
                "sector": hdus[1].header.get("SECTOR"),
                "camera": hdus[1].header.get("CAMERA"),
                "ccd": hdus[1].header.get("CCD"),
                "quality_zero_finite_cadences": int(np.count_nonzero(valid)),
                "aperture_finite_cadences": int(len(t)),
                "baseline_days": baseline,
                "median_cadence_days": float(np.median(np.diff(t))),
                "target_wcs_pixel_xy_zero_based": [float(tx), float(ty)],
                "aperture_bounds_xy_inclusive": [x0, y0, x1 - 1, y1 - 1],
                "period_search_days": [0.5, 30.0],
                "full_range_peak_period_days": peak_period,
                "full_range_peak_power_after_linear_detrend": float(power[max_idx]),
                "fixed_ztf_period_relative_flux_semi_amplitude": target_amp,
                "fixed_ztf_period_residual_sum_squares": target_rss,
                "period_recurrence_screen_passed": bool(period_pass),
                "target_frequency_amplitude_map_e_per_s": amp_map.tolist(),
                "central5x5_amplitude_weighted_centroid_xy": centroid,
                "centroid_distance_pixels": centroid_distance,
                "central5x5_median_amplitude_e_per_s": central_median,
                "outer_median_amplitude_e_per_s": outer_median,
                "central_to_outer_median_amplitude_ratio": ratio,
                "localization_screen_passed": bool(localization_pass),
                "both_screens_passed": bool(period_pass and localization_pass),
                "interpretation_limit": "Exploratory only: sector selection followed examination of a nearby target in the same sector; about 1.3 cycles at 20 d; no calibrated FAP or injection-recovery; TESS pixels do not uniquely identify the Gaia source.",
            }
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if "amplitude_map" not in k}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
