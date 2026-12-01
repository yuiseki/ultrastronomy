"""Version 2 of the period search: version 1's periodogram with a wider frequency mask.

Everything except the mask is taken from `periods`: the periodogram, the
frequency range and oversampling, the false-alarm probability, the rounding
and the matching rule. The mask, fixed before any star of version 2 was
fetched (notebook/2026-12-01.md), leaves out

- frequencies within 0.01 cycles per day of a whole number, zero included;
- frequencies within 0.005 cycles per day of a whole number plus or minus the
  lunar frequency 1/29.530589, zero included.

A ground-based survey observes at night, in seasons, and less near full Moon,
so a constant star picks up power at those frequencies. A real variable with
its period there is lost too: about 4 percent of the searched range is masked.
"""

from __future__ import annotations

import math

import numpy as np

from .periods import F_MAX, F_MIN, FAP_DECIMALS, MIN_POINTS, OVERSAMPLE, PERIOD_DECIMALS, lomb_scargle

DAY_HALF_WIDTH = 0.01
F_MOON = 1 / 29.530589
MOON_HALF_WIDTH = 0.005


def masked(freqs: np.ndarray) -> np.ndarray:
    """True where a frequency (cycles per day, positive) is left out."""
    near_day = np.abs(freqs - np.rint(freqs)) <= DAY_HALF_WIDTH
    near_moon = np.zeros(len(freqs), dtype=bool)
    for s in (+1, -1):
        # n + s*F_MOON for whole n >= 0: the nearest such n to f - s*F_MOON, not below zero.
        n = np.maximum(np.rint(freqs - s * F_MOON), 0)
        near_moon |= np.abs(freqs - (n + s * F_MOON)) <= MOON_HALF_WIDTH
    return near_day | near_moon


def frequency_grid(span_days: float) -> np.ndarray:
    """Version 1's grid before its mask, with this module's mask instead."""
    freqs = np.arange(F_MIN, F_MAX, 1.0 / (OVERSAMPLE * span_days))
    return freqs[~masked(freqs)]


def best_periods(times, columns) -> list[dict | None]:
    """As `periods.best_periods`, on this module's grid.

    The number of independent frequencies in the false-alarm probability is
    version 1's, the frequency span times the time span, so that the two
    versions differ only in which frequencies are searched.
    """
    t = np.asarray(times, dtype=float)
    series = np.asarray(columns, dtype=float).T
    if len(t) < MIN_POINTS or np.ptp(t) <= 0:
        return [None] * series.shape[1]
    span = float(np.ptp(t))
    freqs = frequency_grid(span)
    usable = series.var(axis=0) > 0
    power = np.zeros((len(freqs), series.shape[1]))
    if usable.any():
        power[:, usable] = lomb_scargle(t, series[:, usable], freqs)
    independent = (F_MAX - F_MIN) * span
    out = []
    for k in range(series.shape[1]):
        if not usable[k]:
            out.append(None)
            continue
        i = int(np.argmax(power[:, k]))
        z = float(power[i, k])
        log10_fap = math.log10(max(-math.expm1(independent * math.log1p(-math.exp(-z))), 1e-300))
        out.append({"period": round(float(1.0 / freqs[i]), PERIOD_DECIMALS),
                    "log10_fap": round(log10_fap, FAP_DECIMALS), "n_points": int(len(t))})
    return out


def best_period(times, mags) -> dict | None:
    return best_periods(times, [mags])[0]
