#!/usr/bin/env python3
"""Apply the fixed Sector 19 aperture and period procedure in plan.md."""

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
RAW = (data_dir() / "tesscut/p490-sector0019-11px.zip")
OUT = ROOT / "evidence" / "analysis.json"
RA_DEG = 71.2705841
DEC_DEG = 43.6400909
REFERENCE_PERIOD_D = 0.740463
PERIOD_MIN_D = 0.1
PERIOD_MAX_D = 10.0
TREND_WINDOW_D = 5.0
MAX_SEGMENT_GAP_D = 0.5


def savgol_trend(values: np.ndarray, window: int, polyorder: int = 2) -> np.ndarray:
    """Evaluate the centered local polynomial smoother, including edge windows."""
    half = window // 2
    result = np.empty(len(values), dtype=float)
    for index in range(len(values)):
        start = min(max(index - half, 0), len(values) - window)
        positions = np.arange(start, start + window, dtype=float) - index
        coefficients = np.polynomial.polynomial.polyfit(
            positions, values[start : start + window], deg=polyorder
        )
        result[index] = coefficients[0]
    return result


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"Refusing to overwrite analysis: {OUT}")
    if not RAW.is_file():
        raise SystemExit("The frozen one-shot cutout file is missing")

    raw_sha256 = hashlib.sha256(RAW.read_bytes()).hexdigest()
    with ZipFile(RAW) as archive:
        fits_names = [name for name in archive.namelist() if name.lower().endswith(".fits")]
        if len(fits_names) != 1:
            raise SystemExit(f"Expected one FITS member, got {len(fits_names)}")
        with fits.open(BytesIO(archive.read(fits_names[0])), memmap=False) as hdus:
            if len(hdus) < 2 or hdus[1].name != "PIXELS":
                raise SystemExit("Unexpected FITS extension layout")
            table = hdus[1].data
            required = {"TIME", "FLUX", "FLUX_ERR", "QUALITY"}
            if not required.issubset(set(table.names or [])):
                raise SystemExit(f"PIXELS table lacks required fields: {sorted(required - set(table.names or []))}")

            # Astrocut stores the 2-D WCS for the FLUX vector in FITS WCS key 5.
            header = hdus[1].header
            wcs = WCS(naxis=2)
            wcs.wcs.ctype = [header["1CTYP5"], header["2CTYP5"]]
            wcs.wcs.crpix = [header["1CRPX5"], header["2CRPX5"]]
            wcs.wcs.crval = [header["1CRVL5"], header["2CRVL5"]]
            wcs.wcs.cdelt = [header["1CDLT5"], header["2CDLT5"]]
            wcs.wcs.pc = [
                [header["11PC5"], header["12PC5"]],
                [header["21PC5"], header["22PC5"]],
            ]
            x_float, y_float = wcs.all_world2pix([[RA_DEG, DEC_DEG]], 0)[0]
            x_center, y_center = int(np.rint(x_float)), int(np.rint(y_float))

            flux_cube = np.asarray(table["FLUX"], dtype=float)
            error_cube = np.asarray(table["FLUX_ERR"], dtype=float)
            if flux_cube.ndim != 3 or flux_cube.shape[1:] != (11, 11):
                raise SystemExit(f"Unexpected FLUX shape: {flux_cube.shape}")
            if not (1 <= x_center <= 9 and 1 <= y_center <= 9):
                raise SystemExit("Target pixel is too near cutout edge for the fixed 3x3 aperture")

            aperture = np.zeros((11, 11), dtype=bool)
            aperture[y_center - 1 : y_center + 2, x_center - 1 : x_center + 2] = True
            border = np.zeros((11, 11), dtype=bool)
            border[[0, -1], :] = True
            border[:, [0, -1]] = True
            background_per_pixel = np.nanmedian(flux_cube[:, border], axis=1)
            aperture_flux = np.nansum(flux_cube[:, aperture], axis=1) - 9 * background_per_pixel
            aperture_error = np.sqrt(np.nansum(error_cube[:, aperture] ** 2, axis=1))
            times = np.asarray(table["TIME"], dtype=float)
            quality = np.asarray(table["QUALITY"], dtype=np.int64)
            good = (
                (quality == 0)
                & np.isfinite(times)
                & np.isfinite(aperture_flux)
                & np.isfinite(aperture_error)
            )

            t = times[good]
            f = aperture_flux[good]
            order = np.argsort(t)
            t, f = t[order], f[order]
            if len(t) < 10:
                raise SystemExit("Fewer than 10 quality-zero finite cadences")
            cadence = float(np.median(np.diff(t)))
            window = int(np.floor(TREND_WINDOW_D / cadence))
            if window % 2 == 0:
                window -= 1
            if window < 5:
                raise SystemExit("Five-day trend window is too short for the available cadence")

            segment_ids = np.cumsum(np.r_[0, np.diff(t) > MAX_SEGMENT_GAP_D])
            detrended_t: list[np.ndarray] = []
            detrended_f: list[np.ndarray] = []
            segment_counts: list[int] = []
            excluded_short = 0
            for segment_id in np.unique(segment_ids):
                idx = np.flatnonzero(segment_ids == segment_id)
                segment_counts.append(int(len(idx)))
                if len(idx) < window:
                    excluded_short += int(len(idx))
                    continue
                trend_window = min(window, len(idx) if len(idx) % 2 else len(idx) - 1)
                if trend_window < 5:
                    excluded_short += int(len(idx))
                    continue
                trend = savgol_trend(f[idx], trend_window, polyorder=2)
                detrended_t.append(t[idx])
                detrended_f.append(f[idx] / trend - 1.0)

            if not detrended_t:
                raise SystemExit("No segment is long enough for the frozen 5-day detrending")
            fit_t = np.concatenate(detrended_t)
            fit_f = np.concatenate(detrended_f)
            baseline = float(fit_t.max() - fit_t.min())
            frequency, power = LombScargle(fit_t, fit_f).autopower(
                minimum_frequency=1 / PERIOD_MAX_D,
                maximum_frequency=1 / PERIOD_MIN_D,
                samples_per_peak=5,
                normalization="standard",
            )
            periods = 1 / frequency
            full_idx = int(np.argmax(power))
            period_low = REFERENCE_PERIOD_D * 0.98
            period_high = REFERENCE_PERIOD_D * 1.02
            target_band = (periods >= period_low) & (periods <= period_high)
            if not np.any(target_band):
                raise SystemExit("The fixed target-period interval has no sampled frequencies")
            local_indices = np.flatnonzero(target_band)
            target_idx = int(local_indices[np.argmax(power[target_band])])

            def peak(index: int) -> dict[str, float]:
                model = LombScargle(fit_t, fit_f).model(fit_t, frequency[index])
                return {
                    "period_days": float(periods[index]),
                    "power": float(power[index]),
                    "sinusoid_peak_to_peak_fraction": float(np.nanmax(model) - np.nanmin(model)),
                }

            full_peak = peak(full_idx)
            target_peak = peak(target_idx)
            recovered = (
                baseline >= 20
                and period_low <= full_peak["period_days"] <= period_high
            )
            output = {
                "target": "Gaia DR3 204779784365334528",
                "ztf_object_id": "ZTFDR-702215100018559",
                "sector": 19,
                "cutout_fits_member": fits_names[0],
                "raw_zip_sha256": raw_sha256,
                "observation": {
                    "tstart_btjd": float(header["TSTART"]),
                    "tstop_btjd": float(header["TSTOP"]),
                    "cadence_days_header": float(header["TIMEDEL"]),
                    "raw_cadences": int(len(times)),
                    "quality_zero_finite_cadences": int(np.count_nonzero(good)),
                    "analysis_cadences": int(len(fit_t)),
                    "baseline_days": baseline,
                    "segment_good_cadences": segment_counts,
                    "excluded_short_segment_cadences": excluded_short,
                },
                "fixed_aperture": {
                    "wcs_system": "ICRS",
                    "target_pixel_xy_zero_based_float": [float(x_float), float(y_float)],
                    "target_pixel_xy_zero_based_nearest": [x_center, y_center],
                    "shape": "3x3 square",
                    "background": "median per-pixel flux on outer one-pixel border; subtract 9x",
                    "quality_rule": "QUALITY == 0 and finite time, aperture flux, aperture error",
                },
                "detrending": {
                    "method": "second-order Savitzky-Golay per time segment",
                    "gap_split_days": MAX_SEGMENT_GAP_D,
                    "nominal_window_days": TREND_WINDOW_D,
                    "median_cadence_days": cadence,
                    "window_samples_odd": window,
                },
                "period_search": {
                    "method": "Astropy generalized Lomb-Scargle, standard normalization",
                    "period_range_days": [PERIOD_MIN_D, PERIOD_MAX_D],
                    "samples_per_peak": 5,
                    "reference_period_days": REFERENCE_PERIOD_D,
                    "target_interval_days": [period_low, period_high],
                    "strongest_full_range_peak": full_peak,
                    "strongest_peak_in_target_interval": target_peak,
                    "fap_interpreted": False,
                },
                "pre_registered_independent_recurrence": bool(recovered),
                "interpretation_limit": "A period recovery is survey-level recurrence; TESS pixels do not prove Gaia-source attribution.",
            }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps(output, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
