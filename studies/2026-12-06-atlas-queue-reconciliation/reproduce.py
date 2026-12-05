#!/usr/bin/env python3
"""Recount the current ATLAS queue and registry novelty-priority crosswalk."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    queue_path = ROOT / "studies/atlas-job-queue.json"
    registry_path = ROOT / "studies/exploration-registry.json"
    queue = json.loads(queue_path.read_text())
    registry = json.loads(registry_path.read_text())
    jobs = queue["jobs"]
    priorities = registry["novelty_candidate_ids"]
    jobs_by_source = {job["ztf_id"]: job for job in jobs}

    queue_states = Counter(job["status"] for job in jobs)
    verdicts = Counter(job["verdict"] for job in jobs if job["status"] == "validated")
    priority_crosswalk = Counter(
        jobs_by_source[source]["verdict"]
        if source in jobs_by_source and jobs_by_source[source]["status"] == "validated"
        else jobs_by_source[source]["status"]
        if source in jobs_by_source
        else "no_atlas_task"
        for source in priorities
    )
    unmatched = sorted(source for source in priorities if source not in jobs_by_source)

    result = {
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "source": "studies/atlas-job-queue.json",
        "source_sha256": digest(queue_path),
        "registry_source": "studies/exploration-registry.json",
        "registry_source_sha256": digest(registry_path),
        "queue_total": len(jobs),
        "queue_status_counts": dict(sorted(queue_states.items())),
        "validated_verdict_counts": dict(sorted(verdicts.items())),
        "registry_novelty_priority_id_count": len(priorities),
        "priority_crosswalk_counts": dict(sorted(priority_crosswalk.items())),
        "priority_ids_without_atlas_task": unmatched,
        "formerly_queued_now_validated": [
            {
                "gaia_dr3_id": "2828937044813337216",
                "ztf_id": "ZTFDR-598204100004979",
                "current_verdict": jobs_by_source["ZTFDR-598204100004979"]["verdict"],
            },
            {
                "gaia_dr3_id": "2829307099195717504",
                "ztf_id": "ZTFDR-598208400012345",
                "current_verdict": jobs_by_source["ZTFDR-598208400012345"]["verdict"],
            },
        ],
        "historical_prevalidation_snapshot": "studies/2026-12-05-reliability-followup/evidence/atlas-queue-count.json",
    }
    out = ROOT / "studies/2026-12-06-atlas-queue-reconciliation/evidence/current-count.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
