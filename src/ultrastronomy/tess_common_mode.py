"""Compare already-recorded aggregate TESS follow-up summaries."""

from __future__ import annotations

import json
import hashlib
from pathlib import Path
from typing import Any


STUDY_ROOT = Path("studies/2026-12-06-p489-p490-p492-tess-common-mode")
INPUTS = {
    "p489": Path("studies/2026-12-06-p489-tesscut-followup/evidence/analysis.json"),
    "p490": Path("studies/2026-12-06-p490-tesscut-photometry/evidence/analysis.json"),
    "p490_pixel": Path(
        "studies/2026-12-06-p490-tesscut-photometry/evidence/pixel-modulation.json"
    ),
    "p492": Path("studies/2026-12-06-p492-tesscut-followup/evidence/analysis.json"),
}


def _detector_parts(member: str) -> dict[str, int | None]:
    # Astrocut member form: tess-s0019-<camera>-<ccd>_...fits
    pieces = member.split("_", 1)[0].split("-")
    try:
        return {"camera": int(pieces[2]), "ccd": int(pieces[3])}
    except (IndexError, ValueError):
        return {"camera": None, "ccd": None}


def summarize(studies: dict[str, dict[str, Any]]) -> dict[str, Any]:
    p489 = studies["p489"]
    p490 = studies["p490"]
    p492 = studies["p492"]
    p490_pixel = studies["p490_pixel"]
    p489_period = p489["full_range_peak_period_days"]
    p492_period = p492["full_range_peak_period_days"]
    detector = _detector_parts(p489["fits_member"])
    return {
        "status": "retrospective_exploratory_aggregate_comparison",
        "p489": {
            "detector": _detector_parts(p489["fits_member"]),
            "sector": p489["sector"],
            "baseline_days": p489["baseline_days"],
            "quality_zero_cadences": p489["quality_zero_cadences"],
            "full_range_peak_period_days": p489_period,
            "full_range_peak_power": p489["full_range_peak_power"],
            "candidate_locked_period_central_to_outer_amplitude_ratio": p489[
                "central_to_outer_median_amplitude_ratio"
            ],
            "candidate_locked_period_phase_resultant": p489["phase_resultant"],
        },
        "p490": {
            "detector": _detector_parts(p490["cutout_fits_member"]),
            "sector": p490["sector"],
            "baseline_days": p490["observation"]["baseline_days"],
            "quality_zero_cadences": p490["observation"][
                "quality_zero_finite_cadences"
            ],
            "full_range_peak_period_days": p490["period_search"][
                "strongest_full_range_peak"
            ]["period_days"],
            "full_range_peak_power": p490["period_search"][
                "strongest_full_range_peak"
            ]["power"],
            "pixel_map_reference_period_days": p490_pixel[
                "period_days_preselected_from_ztf"
            ],
            "pixel_map_centroid_xy": p490_pixel[
                "central_5x5_amplitude_weighted_centroid_xy"
            ],
            "pixel_map_maximum_offset_pixels": p490_pixel[
                "maximum_pixel_offset_from_target_pixels"
            ],
        },
        "p492": {
            "detector": _detector_parts(p492["fits_member"]),
            "sector": p492["sector"],
            "baseline_days": p492["baseline_days"],
            "quality_zero_cadences": p492["quality_zero_cadences"],
            "full_range_peak_period_days": p492_period,
            "full_range_peak_power": p492["full_range_peak_power"],
            "candidate_locked_period_central_to_outer_amplitude_ratio": p492[
                "central_to_outer_median_amplitude_ratio"
            ],
            "candidate_locked_period_phase_resultant": p492["phase_resultant"],
        },
        "detector_context": {
            **detector,
            "all_three_same_sector_camera_ccd": (
                p489["sector"] == p490["sector"] == p492["sector"]
                and all(
                    _detector_parts(
                        studies[key][
                            "fits_member" if key != "p490" else "cutout_fits_member"
                        ]
                    )
                    == detector
                    for key in ("p489", "p490", "p492")
                )
            ),
        },
        "p489_p492_peak_period_absolute_difference_days": abs(
            p489_period - p492_period
        ),
        "p489_p492_peak_power_absolute_difference": abs(
            p489["full_range_peak_power"] - p492["full_range_peak_power"]
        ),
        "localization_periods_are_candidate_locked_periods": True,
        "repeated_peak_is_causal_evidence": False,
        "candidate_state_changed": False,
    }


def main() -> None:
    studies = {
        label: json.loads(path.read_text()) for label, path in INPUTS.items()
    }
    output = summarize(studies)
    output["input_sha256"] = {
        label: hashlib.sha256(path.read_bytes()).hexdigest()
        for label, path in INPUTS.items()
    }
    evidence_path = STUDY_ROOT / "evidence/aggregate-comparison.json"
    evidence_path.parent.mkdir(parents=True, exist_ok=True)
    evidence_path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
