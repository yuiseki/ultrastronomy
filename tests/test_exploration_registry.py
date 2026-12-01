"""Tests for persistent exploration registry, overlap detection, and cumulative multiple-testing."""

from pathlib import Path
import pytest

from ultrastronomy.exploration_registry import (
    ExplorationRegistry,
    PatchRecord,
    angular_sep_deg,
    bonferroni_log10_fap_threshold,
)


def test_bonferroni_threshold() -> None:
    assert bonferroni_log10_fap_threshold(1) == -5.0
    assert bonferroni_log10_fap_threshold(10) == -6.0
    assert bonferroni_log10_fap_threshold(346) == -8.0
    assert bonferroni_log10_fap_threshold(1000) == -8.0
    assert bonferroni_log10_fap_threshold(1001) == -9.0


def test_angular_separation() -> None:
    assert angular_sep_deg(244.0, 0.0, 244.0, 0.0) == pytest.approx(0.0)
    assert angular_sep_deg(244.0, 0.0, 245.0, 0.0) == pytest.approx(1.0, abs=1e-6)


def test_registry_overlap_and_cumulative_counts(tmp_path: Path) -> None:
    reg_path = tmp_path / "exploration-registry.json"
    reg = ExplorationRegistry(reg_path)

    p1 = PatchRecord(
        patch_id="patch-001",
        study_dir="studies/patch-001",
        partition=[5, 0, 7831],
        ra_deg=244.26606,
        dec_deg=0.70083,
        radius_deg=0.15,
        algorithm="periods2",
        quality_filter="catflags & 32768 == 0",
        n_searched=346,
        patch_log10_fap_threshold=-8.0,
        cumulative_n_searched=346,
        cumulative_log10_fap_threshold=-8.0,
        n_flagged=9,
        n_candidates=1,
        n_rejected=8,
        surviving_ids=["ZTFDR-430213200005392"],
    )
    reg.add_or_update_patch(p1)
    reg.save()

    # Reload from disk and verify persistence
    reg2 = ExplorationRegistry(reg_path)
    assert reg2.cumulative_n_searched() == 346
    assert reg2.is_known_candidate("ZTFDR-430213200005392")
    assert not reg2.is_known_candidate("ZTFDR-999")

    # Overlapping patch must be rejected by default
    overlaps = reg2.check_overlap(244.30, 0.70, 0.15)
    assert len(overlaps) == 1
    p_bad = PatchRecord(
        patch_id="patch-overlap",
        study_dir="studies/patch-overlap",
        partition=[5, 0, 7831],
        ra_deg=244.30,
        dec_deg=0.70,
        radius_deg=0.15,
        algorithm="periods2",
        quality_filter="catflags == 0",
        n_searched=100,
        patch_log10_fap_threshold=-7.0,
        cumulative_n_searched=446,
        cumulative_log10_fap_threshold=-8.0,
        n_flagged=0,
        n_candidates=0,
        n_rejected=0,
    )
    with pytest.raises(ValueError, match="overlaps"):
        reg2.add_or_update_patch(p_bad)

    # Non-overlapping patch succeeds and updates cumulative trials
    p2 = PatchRecord(
        patch_id="patch-002",
        study_dir="studies/patch-002",
        partition=[5, 0, 7831],
        ra_deg=244.90,
        dec_deg=1.30,
        radius_deg=0.20,
        algorithm="periods2",
        quality_filter="catflags == 0",
        n_searched=700,
        patch_log10_fap_threshold=-8.0,
        cumulative_n_searched=1046,
        cumulative_log10_fap_threshold=-9.0,
        n_flagged=4,
        n_candidates=1,
        n_rejected=3,
        surviving_ids=["ZTFDR-123456"],
    )
    reg2.add_or_update_patch(p2)
    assert reg2.cumulative_n_searched() == 1046
    assert reg2.data["cumulative_log10_fap_threshold"] == -9.0
    md = reg2.render_ledger_markdown()
    assert "patch-001" in md and "patch-002" in md
