"""Reproduce the frozen descriptive summary of the exploration registry."""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "studies/exploration-registry.json"
OUT = Path(__file__).with_name("evidence") / "metrics.json"


def main() -> None:
    raw = REGISTRY.read_bytes()
    registry = json.loads(raw)
    groups: dict[tuple[int, int, int], list[dict]] = defaultdict(list)
    eras: dict[str, list[dict]] = {"legacy_p001_p013": [], "sequential_p014_onward": []}
    for index, patch in enumerate(registry["patches"], start=1):
        partition = tuple(int(value) for value in patch["partition"])
        groups[partition].append(patch)
        eras["legacy_p001_p013" if index <= 13 else "sequential_p014_onward"].append(patch)

    def summarize(rows: list[dict]) -> dict[str, object]:
        searched = sum(int(row.get("n_searched", 0)) for row in rows)
        flagged = sum(int(row.get("n_flagged", 0)) for row in rows)
        candidates = sum(int(row.get("n_candidates", 0)) for row in rows)
        rejected = sum(int(row.get("n_rejected", 0)) for row in rows)
        unresolved = sum(len(row.get("surviving_ids", [])) for row in rows)
        elapsed = [float(row["checkpoint"]["elapsed_sec"]) for row in rows if row.get("checkpoint", {}).get("elapsed_sec") is not None]
        total_seconds = sum(elapsed)
        ordered_n = sorted(int(row.get("n_searched", 0)) for row in rows)
        median_n = None if not ordered_n else (ordered_n[(len(ordered_n)-1)//2] + ordered_n[len(ordered_n)//2]) / 2
        return {
            "patches": len(rows),
            "eligible_searches": searched,
            "raw_threshold_flags": flagged,
            "post_triage_candidates": candidates,
            "recorded_rejections": rejected,
            "recorded_surviving_ids": unresolved,
            "flag_rate_per_1000_eligible": flagged * 1000 / searched if searched else None,
            "candidate_rate_per_1000_eligible": candidates * 1000 / searched if searched else None,
            "recorded_runtime_patches": len(elapsed),
            "recorded_runtime_coverage": len(elapsed) / len(rows) if rows else None,
            "recorded_compute_hours": total_seconds / 3600,
            "searches_per_recorded_compute_hour": searched * 3600 / total_seconds if total_seconds else None,
            "flags_per_recorded_compute_hour": flagged * 3600 / total_seconds if total_seconds else None,
            "candidates_per_recorded_compute_hour": candidates * 3600 / total_seconds if total_seconds else None,
            "median_eligible_searches_per_patch": median_n,
        }

    partition_rows = []
    for partition, rows in sorted(groups.items()):
        partition_rows.append({"partition": list(partition), **summarize(rows)})
    partition_rows.sort(key=lambda row: (-float(row["candidates_per_recorded_compute_hour"] or 0), -int(row["eligible_searches"]), row["partition"]))
    output = {
        "plan": "studies/2026-12-06-exploration-yield-audit/plan.md",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "registry_sha256": hashlib.sha256(raw).hexdigest(),
        "registry_updated_at": registry.get("updated_at"),
        "patch_count": len(registry["patches"]),
        "cumulative_n_searched": int(registry["cumulative_n_searched"]),
        "partitions": partition_rows,
        "threshold_eras": {name: summarize(rows) for name, rows in eras.items()},
        "external_api_requests_and_wait_time": "not recorded in the canonical exploration registry; unavailable, not zero",
        "unique_searched_source_count": "not recorded; not inferred from eligible-search sum",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "registry_sha256": output["registry_sha256"],
        "patch_count": output["patch_count"],
        "cumulative_n_searched": output["cumulative_n_searched"],
        "partitions": partition_rows,
        "threshold_eras": output["threshold_eras"],
    }, indent=2))


if __name__ == "__main__":
    main()
