"""Band-limited Lomb-Scargle screen used to find long-period candidates cheaply."""

import numpy as np
import pytest

from ultrastronomy import band_search, periods2


def _lc(period, amp, n=400, span=1800.0, noise=0.02, seed=1):
    rng = np.random.default_rng(seed)
    t = np.sort(rng.uniform(0, span, n))
    return t, amp * np.sin(2 * np.pi * t / period) + rng.normal(0, noise, n)


def test_finds_a_long_period_inside_the_band():
    t, y = _lc(23.0, 0.1)
    r = band_search.band_peak(t, y, 1 / 100, 1 / 8)
    assert r["period"] == pytest.approx(23.0, rel=0.01)
    assert r["log10_fap"] < -10


def test_noise_gives_no_strong_peak():
    rng = np.random.default_rng(3)
    t = np.sort(rng.uniform(0, 1800, 400))
    r = band_search.band_peak(t, rng.normal(0, 0.02, 400), 1 / 100, 1 / 8)
    assert r["log10_fap"] > -3


def test_uses_the_periods2_grid_and_full_range_trial_count():
    t, y = _lc(40.0, 0.05)
    r = band_search.band_peak(t, y, 1 / 100, 1 / 8)
    grid = periods2.frequency_grid(float(np.ptp(t)))
    assert np.min(np.abs(grid - 1 / r["period"])) < 1e-9 * 0 + 1e-6
    # Conservative: the false-alarm count is that of the whole periods2 range, not of the band.
    assert r["n_independent"] == pytest.approx((10.0 - 0.01) * np.ptp(t))


def test_too_few_points_returns_none():
    t, y = _lc(20.0, 0.1, n=30)
    assert band_search.band_peak(t, y, 1 / 100, 1 / 8) is None
