import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from reproduce import patch_metrics, wilson_interval


def test_wilson_interval_for_extreme_rate_is_finite():
    low, high = wilson_interval(202, 206)
    assert 0.94 < low < 0.96
    assert 0.98 < high < 1.0


def test_patch_metrics_requires_every_flagged_row_and_counts_reasons():
    summary = {
        "patch_id": "sample",
        "n_eligible_searched": 3,
        "n_flagged": 2,
        "elapsed_sec": 10,
        "flagged_objects": [
            {
                "id": "a",
                "period_r": 0.19956,
                "log10_fap_r": -12.0,
                "r_med": 16.0,
                "n_points_r": 100,
                "local_triage_reasons": ["alias_or_schedule"],
                "final_state": "rejected",
                "g_band": {"found": False},
            },
            {
                "id": "b",
                "period_r": 2.0,
                "log10_fap_r": -13.0,
                "r_med": 17.0,
                "n_points_r": 120,
                "local_triage_reasons": ["catalogued:VSX_live_15"],
                "final_state": "rejected",
                "g_band": {"found": True, "harmonic_match": True},
            },
        ],
    }
    result = patch_metrics(summary)
    assert result["flagged"] == 2
    assert result["flag_rate"] == 2 / 3
    assert result["reason_counts"] == {"alias_or_schedule": 1, "catalogued:VSX_live_15": 1}
    assert result["g_harmonic_match"] == 1


def test_patch_metrics_fails_closed_if_flagged_rows_are_missing():
    summary = {
        "patch_id": "broken",
        "n_eligible_searched": 10,
        "n_flagged": 3,
        "flagged_objects": [],
    }
    try:
        patch_metrics(summary)
    except ValueError as exc:
        assert "flagged_objects" in str(exc)
    else:
        raise AssertionError("incomplete summary must not produce metrics")
