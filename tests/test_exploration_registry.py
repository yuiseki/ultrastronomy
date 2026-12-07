"""Tests for persistent exploration registry, overlap detection, and cumulative multiple-testing."""

from fractions import Fraction
import math
from pathlib import Path

import pytest

from ultrastronomy.exploration_registry import (
    ExplorationRegistry,
    PatchRecord,
    alpha_spending_log10_fap_threshold,
    angular_sep_deg,
    bonferroni_log10_fap_threshold,
    patch_alpha_share,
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


# Sequential rule: patch k of the open-ended exploration spends alpha / (k (k + 1)) of the total
# alpha = 10**-base_exponent, split by Bonferroni over its n_k stars.


def test_patch_alpha_share_exact_small_cases() -> None:
    assert patch_alpha_share(1) == Fraction(1, 2)
    assert patch_alpha_share(2) == Fraction(1, 6)
    assert patch_alpha_share(3) == Fraction(1, 12)
    assert patch_alpha_share(13) == Fraction(1, 182)
    with pytest.raises(ValueError):
        patch_alpha_share(0)


def test_allocated_alpha_never_exceeds_total_over_many_patches() -> None:
    # Partial sums telescope: sum_{k<=K} 1/(k(k+1)) = K/(K+1) < 1, for every K.
    total = Fraction(0)
    for k in range(1, 5001):
        total += patch_alpha_share(k)
        assert total == Fraction(k, k + 1)
        assert total < 1


def test_family_wise_alpha_bound_holds_for_any_patch_sizes() -> None:
    # Spent alpha per patch = n_k * 10**threshold_k = alpha * share_k, whatever n_k is.
    sizes = [1, 346, 10_000, 7, 1868, 1, 671] * 200
    spent = sum(n * 10 ** alpha_spending_log10_fap_threshold(k, n) for k, n in enumerate(sizes, start=1))
    assert spent <= 1e-5 * (1 + 1e-9)


def test_alpha_spending_threshold_exact_values() -> None:
    assert alpha_spending_log10_fap_threshold(1, 1) == pytest.approx(-5 - math.log10(2))
    assert alpha_spending_log10_fap_threshold(1, 346) == pytest.approx(-5 - math.log10(2) - math.log10(346))
    assert alpha_spending_log10_fap_threshold(2, 10) == pytest.approx(-6 - math.log10(6))
    assert alpha_spending_log10_fap_threshold(3, 100, base_exponent=4) == pytest.approx(-6 - math.log10(12))


def test_alpha_spending_patch_sizes_one_and_ten_thousand() -> None:
    assert alpha_spending_log10_fap_threshold(1, 1) == pytest.approx(-5.30103, abs=1e-5)
    assert alpha_spending_log10_fap_threshold(1, 10_000) == pytest.approx(-9.30103, abs=1e-5)
    assert alpha_spending_log10_fap_threshold(100, 10_000) == pytest.approx(-9 - math.log10(10_100))
    # Size 0 is treated as one star, as in the Bonferroni rule.
    assert alpha_spending_log10_fap_threshold(4, 0) == alpha_spending_log10_fap_threshold(4, 1)
    with pytest.raises(ValueError):
        alpha_spending_log10_fap_threshold(0, 10)


def test_alpha_spending_never_loosens() -> None:
    # For a fixed patch size, each later patch is strictly stricter than the one before.
    for n in (1, 10, 1000, 10_000):
        thr = [alpha_spending_log10_fap_threshold(k, n) for k in range(1, 2001)]
        assert all(b < a for a, b in zip(thr, thr[1:]))
    # Shares are strictly decreasing.
    assert all(patch_alpha_share(k + 1) < patch_alpha_share(k) for k in range(1, 2000))


def _patch(pid: str, ra: float, n: int) -> PatchRecord:
    return PatchRecord(
        patch_id=pid,
        study_dir=f"studies/{pid}",
        partition=[5, 0, 7831],
        ra_deg=ra,
        dec_deg=0.0,
        radius_deg=0.1,
        algorithm="periods2",
        quality_filter="catflags == 0",
        n_searched=n,
        patch_log10_fap_threshold=bonferroni_log10_fap_threshold(n),
        cumulative_n_searched=0,
        cumulative_log10_fap_threshold=-5.0,
        n_flagged=0,
        n_candidates=0,
        n_rejected=0,
    )


def test_registry_threshold_for_next_patch_and_recorded_patches(tmp_path: Path) -> None:
    reg = ExplorationRegistry(tmp_path / "r.json")
    assert reg.patch_index("p1") == 1
    assert reg.alpha_spending_threshold("p1", 346) == pytest.approx(alpha_spending_log10_fap_threshold(1, 346))
    reg.add_or_update_patch(_patch("p1", 10.0, 346))
    reg.add_or_update_patch(_patch("p2", 20.0, 771))
    # A recorded patch keeps its index; a new one gets the next.
    assert reg.patch_index("p1") == 1
    assert reg.patch_index("p2") == 2
    assert reg.patch_index("p3") == 3
    assert reg.next_patch_log10_fap_threshold(500) == pytest.approx(alpha_spending_log10_fap_threshold(3, 500))
    # Adding later patches does not change an earlier patch's threshold.
    before = reg.alpha_spending_threshold("p1", 346)
    reg.add_or_update_patch(_patch("p3", 30.0, 10_000))
    assert reg.alpha_spending_threshold("p1", 346) == before


def test_novelty_reassessment_is_kept_apart_from_patch_records(tmp_path: Path) -> None:
    """A later novelty check is recorded beside the patches, never by editing a patch record."""
    reg = ExplorationRegistry(tmp_path / "r.json")
    p = _patch("p-1", 10.0, 100)
    p.surviving_ids = ["A", "B"]
    p.novelty_candidate_ids = ["A", "B"]
    reg.add_or_update_patch(p)
    reg.reassess_novelty("A", "prior_period_or_paper", "studies/x/", at="2026-12-07T00:00:00Z")
    reg.save()

    reg2 = ExplorationRegistry(tmp_path / "r.json")
    assert reg2.patches[0]["novelty_candidate_ids"] == ["A", "B"]
    assert reg2.data["novelty_reassessments"]["A"] == {
        "status": "prior_period_or_paper", "evidence": "studies/x/", "at": "2026-12-07T00:00:00Z"
    }
    assert reg2.novelty_candidates_still_open() == ["B"]
    # Survives a later patch update.
    reg2.add_or_update_patch(_patch("p-2", 50.0, 10))
    assert reg2.novelty_candidates_still_open() == ["B"]
    md = reg2.render_ledger_markdown()
    assert "High-novelty candidates (no prior report in searched catalogues)**: `2`" in md
    assert "of which reassessed since with a prior report**: `1`" in md
    assert "still without a prior report**: `1`" in md


def test_novelty_reassessment_refuses_an_unknown_status_or_id(tmp_path: Path) -> None:
    reg = ExplorationRegistry(tmp_path / "r.json")
    p = _patch("p-1", 10.0, 100)
    p.surviving_ids = ["A"]
    reg.add_or_update_patch(p)
    with pytest.raises(ValueError):
        reg.reassess_novelty("A", "novel", "studies/x/")
    with pytest.raises(ValueError):
        reg.reassess_novelty("Z", "prior_period_or_paper", "studies/x/")
