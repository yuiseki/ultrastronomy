from ultrastronomy.tess_common_mode import summarize


def test_summarize_records_shared_peak_without_claiming_causation():
    studies = {
        "p489": {
            "fits_member": "tess-s0019-1-2_a.fits",
            "sector": 19,
            "baseline_days": 25.0,
            "quality_zero_cadences": 1124,
            "full_range_peak_period_days": 2.0,
            "full_range_peak_power": 0.08,
            "central_to_outer_median_amplitude_ratio": 1.1,
            "phase_resultant": {
                "central_5x5": {"circular_resultant": 0.99},
                "outer_pixels": {"circular_resultant": 0.98},
            },
        },
        "p490": {
            "cutout_fits_member": "tess-s0019-1-2_b.fits",
            "sector": 19,
            "observation": {"baseline_days": 25.0, "quality_zero_finite_cadences": 1124},
            "period_search": {
                "strongest_full_range_peak": {"period_days": 0.5, "power": 0.01}
            },
        },
        "p490_pixel": {
            "target_pixel_xy_zero_based_float": [5.0, 5.0],
            "central_5x5_amplitude_weighted_centroid_xy": [5.1, 5.2],
            "maximum_amplitude_pixel_xy": [5, 6],
            "maximum_pixel_offset_from_target_pixels": [0.0, 1.0],
            "period_days_preselected_from_ztf": 0.7,
        },
        "p492": {
            "fits_member": "tess-s0019-1-2_c.fits",
            "sector": 19,
            "baseline_days": 25.0,
            "quality_zero_cadences": 1124,
            "full_range_peak_period_days": 2.00001,
            "full_range_peak_power": 0.079,
            "central_to_outer_median_amplitude_ratio": 1.0,
            "phase_resultant": {
                "central_5x5": {"circular_resultant": 0.99},
                "outer_pixels": {"circular_resultant": 0.95},
            },
        },
    }

    result = summarize(studies)

    assert abs(result["p489_p492_peak_period_absolute_difference_days"] - 0.00001) < 1e-12
    assert result["repeated_peak_is_causal_evidence"] is False
    assert result["localization_periods_are_candidate_locked_periods"] is True
    assert result["detector_context"]["camera"] == 1
    assert result["detector_context"]["ccd"] == 2
