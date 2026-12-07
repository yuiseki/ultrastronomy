"""A period search for Gaia DR4 epoch photometry.

`periods2` (left unchanged) masks frequencies near whole cycles per day and near the lunar
sidebands, because a ground-based survey observes at night and less near full Moon. Gaia observes
from L2: it has neither. Its own sampling has the 6 h spin (4 d^-1 and harmonics), the 106.5 min
between its two fields of view and the 63 d precession; whether those belong in the search or in
the alias judgement afterwards is measured in `studies/2026-12-08-gaia-dr4-period-search/`.

Everything else is `periods`/`periods2`: the Lomb-Scargle periodogram, the frequency range 0.01 to
10 d^-1 with step 1/(3 x span), the white-noise false-alarm probability with (F_MAX - F_MIN) x span
independent frequencies, the rounding. A variant changes only the mask (and is named), so a search
here differs from `periods2` only where it is meant to.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .periods import F_MAX, F_MIN, FAP_DECIMALS, MIN_POINTS, OVERSAMPLE, PERIOD_DECIMALS, lomb_scargle


@dataclass(frozen=True)
class Variant:
    name: str
    spin_half_width: float = 0.0  # mask |f - 4k| <= w for k >= 1 (Gaia's 6 h spin), 0 = none


G0 = Variant("G0")


def frequency_grid(span_days: float, variant: Variant = G0) -> np.ndarray:
    freqs = np.arange(F_MIN, F_MAX, 1.0 / (OVERSAMPLE * span_days))
    if variant.spin_half_width > 0:
        k = np.rint(freqs / 4.0)
        freqs = freqs[(k < 1) | (np.abs(freqs - 4.0 * k) > variant.spin_half_width)]
    return freqs


def best_periods(times, columns, variant: Variant = G0) -> list[dict | None]:
    t = np.asarray(times, dtype=float)
    series = np.asarray(columns, dtype=float).T
    if len(t) < MIN_POINTS or np.ptp(t) <= 0:
        return [None] * series.shape[1]
    span = float(np.ptp(t))
    freqs = frequency_grid(span, variant)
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
        out.append({"period": round(float(1.0 / freqs[i]), PERIOD_DECIMALS), "f_best": float(freqs[i]),
                    "log10_fap": round(log10_fap, FAP_DECIMALS), "n_points": int(len(t)), "variant": variant.name})
    return out


def best_period(times, mags, variant: Variant = G0) -> dict | None:
    return best_periods(times, [mags], variant)[0]
