"""periods_gaia: the periods2 periodogram with masks chosen for Gaia's sampling."""

import numpy as np
import pytest

from ultrastronomy import periods2, periods_gaia as pg


def _gaia_like_times(n=80, span=1950.0, seed=0):
    rng = np.random.default_rng(seed)
    # Gaia-like: groups of transits (two fields of view 106.5 min apart) scattered over the span.
    centres = np.sort(rng.uniform(0, span, n // 2))
    return np.sort(np.concatenate([centres, centres + 106.5 / 1440]))


def _lc(period, amp=0.1, noise=0.01, seed=1):
    t = _gaia_like_times(seed=seed)
    rng = np.random.default_rng(seed + 100)
    return t, amp * np.sin(2 * np.pi * t / period + 0.3) + rng.normal(0, noise, len(t))


def test_g0_grid_is_periods2_grid_without_the_masks():
    span = 1950.0
    g0 = pg.frequency_grid(span, pg.G0)
    full = np.arange(0.01, 10.0, 1 / (3 * span))
    assert len(g0) == len(full)
    assert len(periods2.frequency_grid(span)) < len(g0)


def test_g0_finds_a_period_inside_the_lunar_mask_of_periods2():
    t, y = _lc(29.6)
    got = pg.best_period(t, y, pg.G0)
    assert got["period"] == pytest.approx(29.6, rel=0.02)
    p2 = periods2.best_period(t, y)
    assert abs(p2["period"] / 29.6 - 1) > 0.02  # periods2 cannot return a masked frequency


def test_g0_agrees_with_periods2_outside_the_masks():
    t, y = _lc(3.3)
    got = pg.best_period(t, y, pg.G0)
    p2 = periods2.best_period(t, y)
    assert got["period"] == pytest.approx(p2["period"], rel=1e-6)
    assert got["log10_fap"] == pytest.approx(p2["log10_fap"], abs=1e-3)


def test_spin_mask_removes_frequencies_near_multiples_of_four_per_day():
    span = 1950.0
    v = pg.Variant(name="spin", spin_half_width=0.01)
    g = pg.frequency_grid(span, v)
    assert np.all(np.abs(g - 4 * np.rint(g / 4))[g > 3] > 0.01)
    assert len(g) < len(pg.frequency_grid(span, pg.G0))


def test_result_has_best_frequency_and_too_few_points_gives_none():
    t, y = _lc(5.0)
    r = pg.best_period(t, y, pg.G0)
    assert r["f_best"] == pytest.approx(1 / r["period"], rel=1e-5)
    assert pg.best_period(t[:30], y[:30], pg.G0) is None


def test_best_periods_searches_columns_independently():
    t, y1 = _lc(5.0)
    _, y2 = _lc(40.0)
    r = pg.best_periods(t, [y1, y2], pg.G0)
    assert r[0]["period"] == pytest.approx(5.0, rel=0.02)
    assert r[1]["period"] == pytest.approx(40.0, rel=0.02)
