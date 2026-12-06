#!/usr/bin/env python3
"""Fixed-frequency exploratory pixel map defined in pixel-modulation-exploratory-plan.md."""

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
RAW = (data_dir() / "tesscut/p490-sector0019-11px.zip")
OUT = ROOT / "evidence" / "pixel-modulation.json"
RA, DEC, PERIOD = 71.2705841, 43.6400909, 0.740463
WINDOW_DAYS, GAP_DAYS = 5.0, 0.5


def savgol_matrix(values: np.ndarray, cadence: float, window: int) -> np.ndarray:
    """Centered local quadratic fits, equivalent SG coefficients for each sample."""
    half = window // 2
    n, n_pixels = values.shape
    trend = np.empty_like(values, dtype=float)
    for i in range(n):
        start = min(max(i - half, 0), n - window)
        x = (np.arange(start, start + window, dtype=float) - i) * cadence
        design = np.column_stack((np.ones(window), x, x * x))
        intercept_weights = np.linalg.pinv(design)[0]
        trend[i, :] = intercept_weights @ values[start : start + window, :]
    return trend


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"Refusing to overwrite exploratory map: {OUT}")
    raw = RAW.read_bytes()
    raw_hash = hashlib.sha256(raw).hexdigest()
    with ZipFile(BytesIO(raw)) as archive:
        fits_names = [n for n in archive.namelist() if n.lower().endswith(".fits")]
        if len(fits_names) != 1:
            raise SystemExit(f"Expected one FITS member, got {len(fits_names)}")
        with fits.open(BytesIO(archive.read(fits_names[0])), memmap=False) as hdus:
            table, header = hdus[1].data, hdus[1].header
            times = np.asarray(table["TIME"], dtype=float)
            pixels = np.asarray(table["FLUX"], dtype=float).reshape(len(times), -1)
            quality = np.asarray(table["QUALITY"], dtype=np.int64)
            quality_good = (quality == 0) & np.isfinite(times)
            times, pixels = times[quality_good], pixels[quality_good]
            sort_idx = np.argsort(times)
            times, pixels = times[sort_idx], pixels[sort_idx]
            cadence = float(np.median(np.diff(times)))
            window = int(np.floor(WINDOW_DAYS / cadence))
            if window % 2 == 0:
                window -= 1
            if window < 5 or window > len(times):
                raise SystemExit("Frozen 5-day trend window incompatible with available data")

            segment_ids = np.cumsum(np.r_[0, np.diff(times) > GAP_DAYS])
            resid_t: list[np.ndarray] = []
            resid_pixels: list[np.ndarray] = []
            segment_sizes: list[int] = []
            for segment_id in np.unique(segment_ids):
                idx = np.flatnonzero(segment_ids == segment_id)
                segment_sizes.append(int(len(idx)))
                if len(idx) < window:
                    continue
                segment = pixels[idx]
                finite = np.isfinite(segment)
                # Fill isolated missing samples only for trend calculation; never fit them.
                filled = segment.copy()
                for col in range(filled.shape[1]):
                    good = finite[:, col]
                    if np.count_nonzero(good) < window:
                        filled[:, col] = np.nan
                    elif not np.all(good):
                        filled[~good, col] = np.interp(
                            np.flatnonzero(~good), np.flatnonzero(good), filled[good, col]
                        )
                trend = savgol_matrix(filled, cadence, window)
                residual = segment - trend
                residual[~finite] = np.nan
                resid_t.append(times[idx])
                resid_pixels.append(residual)

            if not resid_t:
                raise SystemExit("No segment supports the fixed 5-day trend window")
            t = np.concatenate(resid_t)
            residual = np.concatenate(resid_pixels)
            omega = 2 * np.pi / PERIOD
            amplitudes = np.full(residual.shape[1], np.nan)
            phases = np.full(residual.shape[1], np.nan)
            cadence_counts = np.zeros(residual.shape[1], dtype=int)
            for pixel_idx in range(residual.shape[1]):
                y = residual[:, pixel_idx]
                good = np.isfinite(y) & np.isfinite(t)
                cadence_counts[pixel_idx] = int(np.count_nonzero(good))
                if cadence_counts[pixel_idx] < 20:
                    continue
                theta = omega * t[good]
                design = np.column_stack((np.ones(len(theta)), np.sin(theta), np.cos(theta)))
                intercept, sine, cosine = np.linalg.lstsq(design, y[good], rcond=None)[0]
                amplitudes[pixel_idx] = float(np.hypot(sine, cosine))
                phases[pixel_idx] = float(np.arctan2(cosine, sine))

            amp_map = amplitudes.reshape(11, 11)
            phase_map = phases.reshape(11, 11)
            count_map = cadence_counts.reshape(11, 11)
            peak_y, peak_x = np.unravel_index(np.nanargmax(amp_map), amp_map.shape)
            yy, xx = np.mgrid[0:11, 0:11]
            central = (np.abs(xx - 5) <= 2) & (np.abs(yy - 5) <= 2) & np.isfinite(amp_map)
            weights = amp_map[central]
            weight_sum = float(np.sum(weights))
            centroid_x = float(np.sum(xx[central] * weights) / weight_sum)
            centroid_y = float(np.sum(yy[central] * weights) / weight_sum)
            output = {
                "status": "exploratory_fixed_frequency_pixel_map",
                "candidate_state_changed": False,
                "target": "Gaia DR3 204779784365334528",
                "period_days_preselected_from_ztf": PERIOD,
                "raw_zip_sha256": raw_hash,
                "fits_member": fits_names[0],
                "fits_backapp": header.get("BACKAPP"),
                "sector": int(header["SECTOR"]),
                "cadence_quality_zero": int(len(t)),
                "baseline_days": float(t.max() - t.min()),
                "segment_cadences": segment_sizes,
                "detrending": "additive second-order Savitzky-Golay, 5-day window, split at >0.5-day gaps",
                "fixed_frequency_fit": "per pixel: intercept + sin(2pi*t/P) + cos(2pi*t/P), unweighted LS",
                "target_pixel_xy_zero_based_float": [5.039579483754945, 5.3510071694966745],
                "amplitude_map_e_per_s": amp_map.tolist(),
                "phase_map_radians": phase_map.tolist(),
                "valid_cadence_map": count_map.tolist(),
                "maximum_amplitude_pixel_xy": [int(peak_x), int(peak_y)],
                "maximum_amplitude_e_per_s": float(amp_map[peak_y, peak_x]),
                "maximum_pixel_offset_from_target_pixels": [
                    float(peak_x - 5.039579483754945),
                    float(peak_y - 5.3510071694966745),
                ],
                "central_5x5_amplitude_weighted_centroid_xy": [centroid_x, centroid_y],
                "interpretation_limit": "Amplitude/phase localization is exploratory; no significance or unique-source attribution is established.",
            }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps(output, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
