import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reproduce import select_controls


def patch(pid, ra, dec, n, flagged, *, quality="catflags == 0, r=[15.5,18.2]", algorithm="periods2"):
    return {
        "patch_id": pid,
        "ra_deg": ra,
        "dec_deg": dec,
        "n_searched": n,
        "n_flagged": flagged,
        "quality_filter": quality,
        "algorithm": algorithm,
        "status": "completed",
    }


def test_controls_exclude_old_threshold_era_and_do_not_cap_flag_rate():
    registry = {"patches": [
        patch("hats-n5-7605-p020", 0, 0, 100, 90),
        patch("hats-n5-7605-p090", 0.2, 0, 100, 90),
        patch("hats-n5-0001-p013", 0.01, 0, 100, 0),  # closer but pre-sequential
        patch("hats-n5-0001-p014", 1, 0, 100, 20),  # eligible despite >10% flags
        patch("hats-n5-0001-p015", 2, 0, 100, 0),
        patch("hats-n5-0001-p016", 3, 0, 100, 0, quality="different"),
    ]}
    targets = ["hats-n5-7605-p020", "hats-n5-7605-p090"]
    selected = select_controls(registry, targets)
    assert selected[0]["control"] == "hats-n5-0001-p014"
    assert all(row["control"] not in targets for row in selected)
    assert len({row["control"] for row in selected}) == len(selected)
