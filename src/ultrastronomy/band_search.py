"""A cheap screen for long periods: `periods2`'s periodogram restricted to a frequency band.

Uses the `periods2` grid (and its mask) between `f_lo` and `f_hi`, and the false-alarm formula
of `periods` with the number of independent frequencies of the whole `periods2` range, so a
band peak is not made more significant by searching fewer frequencies. A screen only: a period
is established by the full `periods2.best_period`, not by this.
"""

from __future__ import annotations

import math

import numpy as np

from . import periods2
from .periods import F_MAX, F_MIN, MIN_POINTS, lomb_scargle


def band_peak(times, mags, f_lo: float, f_hi: float) -> dict | None:
    t = np.asarray(times, float)
    y = np.asarray(mags, float)
    if len(t) < MIN_POINTS or np.ptp(t) <= 0 or not y.var() > 0:
        return None
    span = float(np.ptp(t))
    grid = periods2.frequency_grid(span)
    grid = grid[(grid >= f_lo) & (grid <= f_hi)]
    if not len(grid):
        return None
    power = lomb_scargle(t, (y - y.mean())[:, None], grid)[:, 0]
    i = int(np.argmax(power))
    z = float(power[i])
    independent = (F_MAX - F_MIN) * span
    log10_fap = math.log10(max(-math.expm1(independent * math.log1p(-math.exp(-z))), 1e-300))
    return {"period": float(1.0 / grid[i]), "log10_fap": round(log10_fap, 3), "power": z,
            "n_independent": independent, "n_points": int(len(t))}
