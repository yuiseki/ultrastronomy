"""Persistent registry of explored ZTF DR24 HATS sky regions, cumulative trials, and checkpoints.

This module is outside the compute lock (like `candidates.py`) and does not alter
any frozen mission code or historical research records.
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def angular_sep_deg(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    """Great-circle angular separation in degrees."""
    r1, d1 = math.radians(ra1), math.radians(dec1)
    r2, d2 = math.radians(ra2), math.radians(dec2)
    sin_d = math.sin(0.5 * (d2 - d1))
    sin_r = math.sin(0.5 * (r2 - r1))
    a = sin_d * sin_d + math.cos(d1) * math.cos(d2) * sin_r * sin_r
    a = min(1.0, max(0.0, a))
    return math.degrees(2.0 * math.asin(math.sqrt(a)))


def bonferroni_log10_fap_threshold(n_trials: int, base_exponent: int = 5) -> float:
    """Bonferroni look-elsewhere threshold: -(base_exponent + ceil(log10(max(n, 1))))."""
    n = max(int(n_trials), 1)
    return -float(base_exponent + math.ceil(math.log10(n)))


def patch_alpha_share(patch_index: int) -> Fraction:
    """Share of the total alpha spent by patch k (1-based): 1 / (k (k + 1)).

    The shares telescope, sum_{k<=K} = K / (K + 1) < 1, so any number of patches,
    of any sizes, spends less than the total alpha. Patch k's share depends only
    on k, never on later patches.
    """
    k = int(patch_index)
    if k < 1:
        raise ValueError(f"patch_index must be >= 1, got {patch_index}")
    return Fraction(1, k * (k + 1))


def alpha_spending_log10_fap_threshold(patch_index: int, n_patch: int, base_exponent: int = 5) -> float:
    """Sequential threshold for a star in patch k with n_k stars searched.

    log10 FAP < -base_exponent - log10(k (k + 1)) - log10(max(n_k, 1)):
    total alpha 10**-base_exponent, alpha-spending share 1/(k (k + 1)) to patch k,
    Bonferroni within the patch. The family-wise error over an unbounded
    sequence of patches is below 10**-base_exponent (under the FAP's own null).
    """
    k = int(patch_index)
    if k < 1:
        raise ValueError(f"patch_index must be >= 1, got {patch_index}")
    n = max(int(n_patch), 1)
    return -float(base_exponent) - math.log10(k * (k + 1)) - math.log10(n)


@dataclass
class PatchRecord:
    patch_id: str
    study_dir: str
    partition: list[int]  # [Norder, Dir, Npix]
    ra_deg: float
    dec_deg: float
    radius_deg: float
    algorithm: str
    quality_filter: str
    n_searched: int
    patch_log10_fap_threshold: float
    cumulative_n_searched: int
    cumulative_log10_fap_threshold: float
    n_flagged: int
    n_candidates: int
    n_rejected: int
    surviving_ids: list[str] = field(default_factory=list)
    novelty_candidate_ids: list[str] = field(default_factory=list)
    prior_reported_ids: list[str] = field(default_factory=list)
    status: str = "completed"  # "in_progress" | "completed"
    checkpoint: dict[str, Any] = field(default_factory=dict)
    recorded_at: str = field(default_factory=utc_now)


class ExplorationRegistry:
    """Tracks explored HATS patches, prevents overlap/duplicate candidates, and computes cumulative trials."""

    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self.data: dict[str, Any] = {
            "schema_version": 1,
            "updated_at": utc_now(),
            "cumulative_n_searched": 0,
            "cumulative_log10_fap_threshold": bonferroni_log10_fap_threshold(1),
            "known_candidate_ids": [],
            "patches": [],
        }
        if self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))

    @property
    def patches(self) -> list[dict[str, Any]]:
        return self.data.get("patches", [])

    def cumulative_n_searched(self) -> int:
        return sum(int(p.get("n_searched", 0)) for p in self.patches)

    def patch_index(self, patch_id: str) -> int:
        """1-based position of a recorded patch in the registry; the next index for a new one."""
        for i, p in enumerate(self.patches, start=1):
            if p["patch_id"] == patch_id:
                return i
        return len(self.patches) + 1

    def alpha_spending_threshold(self, patch_id: str, n_patch: int, base_exponent: int = 5) -> float:
        """Sequential (alpha-spending) threshold for this patch, recorded or new."""
        return alpha_spending_log10_fap_threshold(self.patch_index(patch_id), n_patch, base_exponent)

    def next_patch_log10_fap_threshold(self, n_patch: int, base_exponent: int = 5) -> float:
        """Sequential threshold for a new patch appended after those recorded."""
        return alpha_spending_log10_fap_threshold(len(self.patches) + 1, n_patch, base_exponent)

    def check_overlap(
        self,
        ra_deg: float,
        dec_deg: float,
        radius_deg: float,
        min_buffer_deg: float = 0.0,
    ) -> list[dict[str, Any]]:
        """Return list of existing patches that overlap the proposed cone."""
        overlaps: list[dict[str, Any]] = []
        for p in self.patches:
            sep = angular_sep_deg(ra_deg, dec_deg, float(p["ra_deg"]), float(p["dec_deg"]))
            min_allowed = float(p["radius_deg"]) + float(radius_deg) + float(min_buffer_deg)
            if sep < min_allowed:
                overlaps.append(
                    {
                        "patch_id": p["patch_id"],
                        "separation_deg": round(sep, 6),
                        "min_allowed_deg": round(min_allowed, 6),
                    }
                )
        return overlaps

    def is_known_candidate(self, object_id: str) -> bool:
        return str(object_id) in set(self.data.get("known_candidate_ids", []))

    def add_or_update_patch(self, rec: PatchRecord, *, allow_overlap: bool = False) -> None:
        existing_idx = next(
            (i for i, p in enumerate(self.patches) if p["patch_id"] == rec.patch_id),
            None,
        )
        if existing_idx is None and not allow_overlap:
            overlaps = self.check_overlap(rec.ra_deg, rec.dec_deg, rec.radius_deg)
            if overlaps:
                raise ValueError(f"Proposed patch {rec.patch_id} overlaps existing patch(es): {overlaps}")

        rec_dict = asdict(rec)
        if existing_idx is not None:
            self.data["patches"][existing_idx] = rec_dict
        else:
            self.data["patches"].append(rec_dict)

        # Recompute cumulative totals and deduplicated candidate set
        cum_n = self.cumulative_n_searched()
        self.data["cumulative_n_searched"] = cum_n
        self.data["cumulative_log10_fap_threshold"] = bonferroni_log10_fap_threshold(cum_n)
        known = set(self.data.get("known_candidate_ids", []))
        novelty_ids = set()
        prior_ids = set()
        for p in self.data["patches"]:
            for cid in p.get("surviving_ids", []):
                known.add(str(cid))
            for cid in p.get("novelty_candidate_ids", []):
                novelty_ids.add(str(cid))
            for cid in p.get("prior_reported_ids", []):
                prior_ids.add(str(cid))
        self.data["known_candidate_ids"] = sorted(known)
        self.data["novelty_candidate_ids"] = sorted(novelty_ids)
        self.data["prior_reported_ids"] = sorted(prior_ids)
        self.data["updated_at"] = utc_now()

    NOVELTY_STATUSES = (
        "not_found_in_searched_catalogues",
        "prior_automated_classification",
        "prior_period_or_paper",
        "insufficiently_checked",
    )

    def reassess_novelty(self, object_id: str, status: str, evidence: str, at: str | None = None) -> None:
        """Record a novelty check made after the patch, beside the patch records.

        Patch records keep what was known when the patch was explored; a later check (a new
        catalogue such as Gaia DR4) goes in `novelty_reassessments` and never edits them.
        """
        if status not in self.NOVELTY_STATUSES:
            raise ValueError(f"unknown novelty status {status!r}")
        if object_id not in set(self.data.get("known_candidate_ids", [])):
            raise ValueError(f"{object_id} is not a known candidate id")
        self.data.setdefault("novelty_reassessments", {})[object_id] = {
            "status": status, "evidence": evidence, "at": at or utc_now(),
        }

    def novelty_candidates_still_open(self) -> list[str]:
        """Novelty candidates of the patches with no later reassessment finding a prior report."""
        re = self.data.get("novelty_reassessments", {})
        return [
            c for c in self.data.get("novelty_candidate_ids", [])
            if re.get(c, {}).get("status") not in ("prior_automated_classification", "prior_period_or_paper")
        ]

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self.data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    def render_ledger_markdown(self) -> str:
        lines = [
            "# ZTF DR24 HATS Exploration Ledger (Novelty-First Breadth-First)",
            "",
            "- **Exploration strategy**: Priority-based breadth-first search prioritizing candidates with no prior variability/period/classification reports for the scarce first AAVSO VSX submission slot.",
            f"- **Last updated**: `{self.data['updated_at']}`",
            f"- **Total patches recorded**: `{len(self.patches)}`",
            f"- **Cumulative stars searched**: `{self.data['cumulative_n_searched']}`",
            f"- **Cumulative Bonferroni threshold**: `log10_fap < {self.data['cumulative_log10_fap_threshold']:.1f}`",
            f"- **Unique surviving candidate IDs (all)**: `{len(self.data.get('known_candidate_ids', []))}`",
            f"- **High-novelty candidates (no prior report in searched catalogues)**: `{len(self.data.get('novelty_candidate_ids', []))}`",
            f"  - **of which reassessed since with a prior report**: `{len(self.data.get('novelty_candidate_ids', [])) - len(self.novelty_candidates_still_open())}` (`novelty_reassessments`)",
            f"  - **still without a prior report**: `{len(self.novelty_candidates_still_open())}`",
            f"- **Prior-reported candidates (scientific state preserved, deprioritized for first VSX slot)**: `{len(self.data.get('prior_reported_ids', []))}`",
            "",
            "| Patch ID | Partition | Center (RA, Dec) | Radius | Algorithm | Filter | Searched | Patch Thr. | Cum. N | Flagged | Novelty | Prior-Rep. | Status |",
            "|---|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|---|",
        ]
        for p in self.patches:
            part = f"({p['partition'][0]},{p['partition'][1]},{p['partition'][2]})"
            n_nov = len(p.get("novelty_candidate_ids", []))
            n_pri = len(p.get("prior_reported_ids", []))
            lines.append(
                f"| `{p['patch_id']}` | `{part}` | `({p['ra_deg']:.4f}, {p['dec_deg']:+.4f})` | "
                f"`{p['radius_deg']:.2f}°` | `{p['algorithm']}` | `{p['quality_filter']}` | "
                f"{p['n_searched']} | `{p['patch_log10_fap_threshold']:.1f}` | "
                f"{p['cumulative_n_searched']} | {p['n_flagged']} | {n_nov} | {n_pri} | `{p['status']}` |"
            )
        lines.append("")
        return "\n".join(lines)
