import pytest

from ultrastronomy.intervals import newcombe_difference, wilson


def test_wilson_matches_a_published_value():
    # Newcombe (1998), Statistics in Medicine 17, 857: 81 of 263 gives 0.2553 to 0.3662.
    lo, hi = wilson(81, 263)
    assert lo == pytest.approx(0.2553, abs=5e-4)
    assert hi == pytest.approx(0.3662, abs=5e-4)


def test_wilson_stays_inside_zero_and_one_at_the_edges():
    assert wilson(0, 10)[0] == 0.0
    assert wilson(10, 10)[1] == pytest.approx(1.0)
    assert wilson(0, 10)[1] > 0.0


def test_difference_matches_a_published_value():
    # Newcombe (1998), Statistics in Medicine 17, 873, example (a):
    # 56/70 against 48/80 gives +0.2000 with interval 0.0524 to 0.3339.
    d, lo, hi = newcombe_difference(56, 70, 48, 80)
    assert d == pytest.approx(0.2)
    assert lo == pytest.approx(0.0524, abs=5e-4)
    assert hi == pytest.approx(0.3339, abs=5e-4)


def test_equal_proportions_straddle_zero():
    d, lo, hi = newcombe_difference(5, 20, 25, 100)
    assert d == pytest.approx(0.0)
    assert lo < 0 < hi


def test_clopper_pearson_upper_one_sided_zero_successes_has_closed_form():
    from ultrastronomy.intervals import clopper_pearson_upper
    # k = 0: the p with (1 - p)^n = alpha.
    assert clopper_pearson_upper(0, 2000) == pytest.approx(1 - 0.05 ** (1 / 2000), rel=1e-9)
    assert clopper_pearson_upper(0, 2000) == pytest.approx(0.0014967, abs=1e-6)
    assert clopper_pearson_upper(0, 10000) == pytest.approx(2.9953e-4, rel=1e-4)


def test_clopper_pearson_upper_satisfies_its_definition():
    import math
    from ultrastronomy.intervals import clopper_pearson_upper

    def cdf(k, n, p):
        return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))

    for k, n in [(1, 300), (3, 1000), (5, 10000), (0, 1)]:
        u = clopper_pearson_upper(k, n)
        assert cdf(k, n, u) == pytest.approx(0.05, abs=1e-9)
    assert clopper_pearson_upper(10, 10) == 1.0
    # Known values (one-sided 95 %): k=1 and k=4 in 10,000 trials.
    assert clopper_pearson_upper(1, 10000) == pytest.approx(4.743e-4, rel=1e-3)
    assert clopper_pearson_upper(4, 10000) == pytest.approx(9.151e-4, rel=1e-3)


def test_clopper_pearson_upper_rejects_bad_counts():
    from ultrastronomy.intervals import clopper_pearson_upper
    with pytest.raises(ValueError):
        clopper_pearson_upper(3, 2)
    with pytest.raises(ValueError):
        clopper_pearson_upper(0, 0)
