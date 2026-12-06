"""Small helpers for the pre-registered independent TESS validation."""
from __future__ import annotations

import numpy as np


def fit_frequency_amplitudes(times, cube, frequency: float) -> np.ndarray:
    """Fit offset, linear trend, and fixed-frequency sine/cosine per pixel.

    `cube` has shape (cadence, row, column). Pixels with fewer than four finite
    samples are returned as NaN. The returned amplitude is in the input flux
    units and is not a period search or significance estimate.
    """
    t = np.asarray(times, dtype=float)
    values = np.asarray(cube, dtype=float)
    if values.ndim != 3 or values.shape[0] != t.size:
        raise ValueError("cube must have shape (len(times), rows, columns)")
    result = np.full(values.shape[1:], np.nan, dtype=float)
    centered = t - np.nanmean(t)
    phase = 2 * np.pi * frequency * centered
    design = np.column_stack((np.ones(t.size), centered, np.sin(phase), np.cos(phase)))
    for row in range(values.shape[1]):
        for col in range(values.shape[2]):
            series = values[:, row, col]
            finite = np.isfinite(t) & np.isfinite(series)
            if finite.sum() < 4:
                continue
            coefficients, *_ = np.linalg.lstsq(design[finite], series[finite], rcond=None)
            result[row, col] = np.hypot(coefficients[2], coefficients[3])
    return result


def amplitude_localization(amplitudes, target_x: float, target_y: float) -> dict:
    """Summarize amplitude centroid distance and central/outer median ratio."""
    amp = np.asarray(amplitudes, dtype=float)
    if amp.ndim != 2:
        raise ValueError("amplitudes must be a 2-D image")
    finite = np.isfinite(amp) & (amp > 0)
    yy, xx = np.indices(amp.shape, dtype=float)
    weights = np.where(finite, amp, 0.0)
    total = float(weights.sum())
    if total <= 0:
        return {"centroid_x": None, "centroid_y": None, "centroid_distance_px": None,
                "central5x5_to_outer_median_ratio": None}
    cx = float((xx * weights).sum() / total)
    cy = float((yy * weights).sum() / total)
    dx = xx - target_x
    dy = yy - target_y
    central = (np.abs(dx) <= 2.5) & (np.abs(dy) <= 2.5) & finite
    outer = (np.abs(dx) > 2.5) | (np.abs(dy) > 2.5)
    outer &= finite
    central_median = float(np.median(amp[central])) if central.any() else float("nan")
    outer_median = float(np.median(amp[outer])) if outer.any() else float("nan")
    ratio = central_median / outer_median if outer_median > 0 else None
    return {"centroid_x": cx, "centroid_y": cy,
            "centroid_distance_px": float(np.hypot(cx - target_x, cy - target_y)),
            "central5x5_to_outer_median_ratio": ratio}


def inject_sinusoid_after_linear_detrend(times, magnitudes, period: float,
                                         semi_amplitude: float, phase: float) -> np.ndarray:
    """Add a fixed-phase signal to residuals after removing an offset and trend."""
    t = np.asarray(times, dtype=float)
    y = np.asarray(magnitudes, dtype=float)
    if t.ndim != 1 or y.shape != t.shape or not np.isfinite(t).all() or not np.isfinite(y).all():
        raise ValueError("times and magnitudes must be matching finite 1-D arrays")
    if period <= 0 or semi_amplitude < 0:
        raise ValueError("period must be positive and semi_amplitude nonnegative")
    centered = t - t.mean()
    design = np.column_stack((np.ones(t.size), centered))
    trend = design @ np.linalg.lstsq(design, y, rcond=None)[0]
    residual = y - trend
    return residual + semi_amplitude * np.sin(2 * np.pi * centered / period + phase)
