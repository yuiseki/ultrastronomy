"""Version 2 of the period search: the same periodogram with a wider mask."""

import numpy as np
import pytest

from ultrastronomy import periods, periods2

from test_periods import sampled


@pytest.mark.parametrize("f", [1.0055, 3.0084, 0.0339, 0.9662, 2.0339])
def test_frequencies_near_the_observing_rhythm_are_left_out(f):
    assert periods2.masked(np.array([f]))[0]


@pytest.mark.parametrize("f", [1.02, 0.5, 1.6])
def test_other_frequencies_are_kept(f):
    assert not periods2.masked(np.array([f]))[0]


def test_the_grid_is_version_1_s_grid_without_the_masked_frequencies():
    v1, v2 = periods.frequency_grid(900.0), periods2.frequency_grid(900.0)
    assert set(v2) <= set(v1)
    assert not periods2.masked(v2).any()
    # About 4 percent of the searched range is left out (version 1 leaves out about 1).
    full = np.arange(periods.F_MIN, periods.F_MAX, 1.0 / (periods.OVERSAMPLE * 900.0))
    assert 1 - len(v2) / len(full) == pytest.approx(0.04, abs=0.005)


def test_a_period_just_off_one_day_is_flagged_by_version_1_and_not_by_version_2():
    t, y = sampled(0.9945, 0.2)
    v1, v2 = periods.best_period(t, y), periods2.best_period(t, y)
    assert periods.match(v1["period"], 0.9945) == "exact" and v1["log10_fap"] < -10
    assert abs(v2["period"] / 0.9945 - 1) > periods.TOLERANCE
    assert v2["log10_fap"] > v1["log10_fap"]


def test_a_period_outside_the_mask_is_found_by_both_at_the_same_period():
    t, y = sampled(0.6, 0.2)
    v1, v2 = periods.best_period(t, y), periods2.best_period(t, y)
    assert periods.match(v2["period"], 0.6) == "exact"
    assert v2 == v1


def test_too_few_points_gives_no_answer():
    t, y = sampled(2.0, 0.2, n=30)
    assert periods2.best_period(t, y) is None


def test_several_series_in_one_pass_give_what_they_give_alone():
    t, a = sampled(0.6, 0.1, n=120)
    _, b = sampled(2.3, 0.2, n=120, seed=9)
    together = periods2.best_periods(t, [a, b, np.full(len(t), 17.0)])
    assert together[0] == periods2.best_period(t, a)
    assert together[1] == periods2.best_period(t, b)
    assert together[2] is None
