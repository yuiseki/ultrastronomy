"""Recompute descriptive yield for the fixed exploratory patch interval."""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "studies/exploration-registry.json"
OUT = Path(__file__).with_name("evidence") / "metrics.json"
FIRST = 613
LAST = 621


def summarize(rows: list[dict]) -> dict[str, object]:
    searched = sum(int(p.get("n_searched", 0)) for p in rows)
    flagged = sum(int(p.get("n_flagged", 0)) for p in rows)
    candidates = sum(int(p.get("n_candidates", 0)) for p in rows)
    rejected = sum(int(p.get("n_rejected", 0)) for p in rows)
    survivors = sum(len(p.get("surviving_ids", [])) for p in rows)
    times = [float(p["checkpoint"]["elapsed_sec"]) for p in rows
             if p.get("checkpoint", {}).get("elapsed_sec") is not None]
    seconds = sum(times)
    return {
        "patches": len(rows),
        "eligible_searches": searched,
        "raw_threshold_flags": flagged,
        "recorded_rejections": rejected,
        "post_triage_candidate_records": candidates,
        "recorded_surviving_ids": survivors,
        "runtime_recorded_patches": len(times),
        "runtime_coverage": len(times) / len(rows) if rows else None,
        "recorded_compute_seconds": seconds,
        "eligible_searches_per_recorded_compute_hour": searched * 3600 / seconds if seconds else None,
        "candidate_records_per_recorded_compute_hour": candidates * 3600 / seconds if seconds else None,
    }


def main() -> None:
    raw = REGISTRY.read_bytes()
    registry = json.loads(raw)
    rows = [p for i, p in enumerate(registry["patches"], start=1) if FIRST <= i <= LAST]
    if len(rows) != LAST - FIRST + 1:
        raise SystemExit(f"expected {LAST - FIRST + 1} patches, found {len(rows)}")
    groups: dict[tuple[int, int, int], list[dict]] = defaultdict(list)
    for p in rows:
        groups[tuple(int(v) for v in p["partition"])].append(p)
    output = {
        "plan": "studies/2026-12-06-yield-followup-p613-p621/plan.md",
        "registry_sha256": hashlib.sha256(raw).hexdigest(),
        "registry_patch_count": len(registry["patches"]),
        "registry_cumulative_n_searched": int(registry["cumulative_n_searched"]),
        "fixed_registry_indices": [FIRST, LAST],
        "aggregate": summarize(rows),
        "partitions": [
            {"partition": list(part), **summarize(group)}
            for part, group in sorted(groups.items())
        ],
        "unique_source_count": "not recorded; not inferred from light-curve search counts",
        "external_api_requests_and_wait_time": "not available from the registry; not zero",
        "selection_note": "retrospective slice selected after its zero-flag outcome was visible",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
