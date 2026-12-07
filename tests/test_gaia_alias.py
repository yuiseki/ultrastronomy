"""Alias judgement for Gaia DR4 best frequencies: baseline comb and diagnostic-based acceptance."""

import pytest

from ultrastronomy import gaia_alias as ga


def test_baseline_comb_matches_the_poc_definition():
    # f = (m 5.8 + n)/365.25, |m| <= 6, |n| <= 10, within 0.002 d^-1.
    f = (2 * 5.8 + 3) / 365.25
    assert ga.on_comb(f)
    assert ga.on_comb(f + 0.0019)
    assert not ga.on_comb(0.5)
    # The comb covers 0.01 to 0.1247 d^-1 without a gap (report-main.md).
    assert all(ga.on_comb(0.01 + i * 1e-4) for i in range(1147))
    assert not ga.on_comb(0.1250)


def test_s_rule_accepts_a_comb_frequency_only_with_quiet_diagnostics():
    rule = ga.SRule(sig24_max=4.0, corr_max=0.3, astro_sig35_max=3.0)
    quiet = {"phot_g_scanangle_sig24": 2.0, "phot_g_corr_ipd": 0.1, "phot_g_corr_exf": -0.2, "astro_scanangle_sig35": 1.5}
    assert rule.accepts(quiet)
    for k, v in [("phot_g_scanangle_sig24", 4.01), ("phot_g_corr_ipd", -0.31), ("phot_g_corr_exf", 0.31),
                 ("astro_scanangle_sig35", 3.01)]:
        assert not rule.accepts({**quiet, k: v})
    assert not rule.accepts({**quiet, "phot_g_corr_exf": None})
    assert not rule.accepts(None)


def test_judge_combines_comb_and_rule():
    rule = ga.SRule(sig24_max=4.0, corr_max=0.3, astro_sig35_max=3.0)
    quiet = {"phot_g_scanangle_sig24": 2.0, "phot_g_corr_ipd": 0.0, "phot_g_corr_exf": 0.0, "astro_scanangle_sig35": 1.0}
    loud = {**quiet, "phot_g_scanangle_sig24": 20.0}
    f_comb, f_free = 0.05, 2.5
    assert ga.alias_baseline(f_comb) and not ga.alias_baseline(f_free)
    assert not ga.alias_s(f_comb, quiet, rule)
    assert ga.alias_s(f_comb, loud, rule)
    assert not ga.alias_s(f_free, loud, rule)  # off the comb the rule does not reject


def test_s_rule_parameters_are_recorded():
    rule = ga.SRule(sig24_max=7.206, corr_max=0.3, astro_sig35_max=3.0)
    assert rule.as_dict() == {"sig24_max": 7.206, "corr_max": 0.3, "astro_sig35_max": 3.0, "missing_astro_ok": False}
    with pytest.raises(ValueError):
        ga.SRule(sig24_max=-1, corr_max=0.3, astro_sig35_max=3.0)


def test_baseline_equals_the_poc_scan_flags_on_a_dense_grid():
    pytest.importorskip("duckdb")  # the PoC script imports it; CI runs without the studies extra
    import importlib.util
    from pathlib import Path
    p = Path(__file__).resolve().parents[1] / "studies/2026-12-07-gaia-dr4-poc/analyze.py"
    spec = importlib.util.spec_from_file_location("poc_analyze", p)
    poc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(poc)
    for i in range(0, 20000):
        f = 0.005 + i * 1.3e-5
        assert ga.on_comb(f) == poc.scan_flags(f)["near_precession_comb"], f


def test_s_rule_can_let_a_missing_astrometric_diagnostic_pass():
    rule = ga.SRule(7.206, 0.3, 3.0, missing_astro_ok=True)
    d = {"phot_g_scanangle_sig24": 2.0, "phot_g_corr_ipd": 0.0, "phot_g_corr_exf": 0.0, "astro_scanangle_sig35": None}
    assert rule.accepts(d)
    assert not rule.accepts({**d, "astro_scanangle_sig35": 3.5})
    assert not rule.accepts({**d, "phot_g_scanangle_sig24": None})
    assert not ga.SRule(7.206, 0.3, 3.0).accepts(d)
    assert rule.as_dict()["missing_astro_ok"] is True
