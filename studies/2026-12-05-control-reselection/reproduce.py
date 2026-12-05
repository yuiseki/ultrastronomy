#!/usr/bin/env python3
"""Retrospective control selection using only committed registry and summary records."""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DATA_REVISION = "f6983f5"
TARGETS = [
    "hats-n5-7605-p020",
    "hats-n5-7605-p089",
    "hats-n5-7605-p090",
    "hats-n5-7605-p137",
    "hats-n5-7605-p166",
]
QUALITY_FILTER = "catflags == 0, r=[15.5,18.2]"


def patch_index(patch_id: str) -> int:
    match = re.search(r"-p(\d+)$", patch_id)
    if not match:
        raise ValueError(f"patch id has no numeric index: {patch_id}")
    return int(match.group(1))


def angular_sep_deg(a: dict[str, Any], b: dict[str, Any]) -> float:
    ra1, dec1, ra2, dec2 = map(math.radians, (a["ra_deg"], a["dec_deg"], b["ra_deg"], b["dec_deg"]))
    ddec = dec2 - dec1
    dra = ra2 - ra1
    hav = math.sin(ddec / 2) ** 2 + math.cos(dec1) * math.cos(dec2) * math.sin(dra / 2) ** 2
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(hav))))


def select_controls(registry: dict[str, Any], target_ids: list[str] = TARGETS) -> list[dict[str, Any]]:
    patches = registry["patches"]
    by_id = {patch["patch_id"]: patch for patch in patches}
    used: set[str] = set()
    target_set = set(target_ids)
    selected = []
    for target_id in target_ids:
        target = by_id[target_id]
        n = int(target["n_searched"])
        eligible = [
            patch for patch in patches
            if patch["patch_id"] not in target_set
            and patch["patch_id"] not in used
            and patch.get("status") == "completed"
            and patch.get("algorithm") == "periods2"
            and patch.get("quality_filter") == QUALITY_FILTER
            and patch_index(patch["patch_id"]) >= 14
            and n / 2 <= int(patch["n_searched"]) <= n * 2
        ]
        if not eligible:
            selected.append({"target": target_id, "control": None, "reason": "no eligible patch"})
            continue
        control = min(eligible, key=lambda patch: (angular_sep_deg(target, patch), patch["patch_id"]))
        used.add(control["patch_id"])
        selected.append({
            "target": target_id,
            "control": control["patch_id"],
            "separation_deg": angular_sep_deg(target, control),
            "eligible_ratio": control["n_searched"] / n,
            "control_flag_rate_recorded": control["n_flagged"] / max(control["n_searched"], 1),
        })
    return selected


def wilson_interval(successes: int, trials: int, z: float = 1.959963984540054) -> list[float]:
    if trials <= 0 or not 0 <= successes <= trials:
        raise ValueError("Wilson interval requires 0 <= successes <= positive trials")
    p = successes / trials
    denom = 1 + z * z / trials
    center = (p + z * z / (2 * trials)) / denom
    half = z * math.sqrt(p * (1 - p) / trials + z * z / (4 * trials * trials)) / denom
    return [center - half, center + half]


def git_blob(revision: str, path: str) -> tuple[bytes, str]:
    blob = subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    return blob, hashlib.sha256(blob).hexdigest()


def main() -> None:
    reg_blob, reg_hash = git_blob(DATA_REVISION, "studies/exploration-registry.json")
    registry = json.loads(reg_blob)
    controls = select_controls(registry)
    by_id = {patch["patch_id"]: patch for patch in registry["patches"]}
    summaries: dict[str, dict[str, Any]] = {}
    for patch_id in TARGETS + [row["control"] for row in controls if row["control"]]:
        patch = by_id[patch_id]
        path = f"{patch['study_dir']}/evidence/discovery-summary.json"
        blob, digest = git_blob(DATA_REVISION, path)
        summary = json.loads(blob)
        if summary.get("patch_id") != patch_id:
            raise ValueError(f"patch id mismatch in {path}")
        n, flagged = int(summary["n_eligible_searched"]), int(summary["n_flagged"])
        summaries[patch_id] = {
            "eligible": n,
            "flagged": flagged,
            "flag_rate": flagged / n,
            "wilson_95": wilson_interval(flagged, n),
            "elapsed_sec": summary.get("elapsed_sec"),
            "summary_sha256": digest,
        }

    def pool(ids: list[str]) -> dict[str, Any]:
        n = sum(summaries[pid]["eligible"] for pid in ids)
        flagged = sum(summaries[pid]["flagged"] for pid in ids)
        return {"eligible": n, "flagged": flagged, "flag_rate": flagged / n, "wilson_95": wilson_interval(flagged, n)}

    target_ids = [pid for pid in TARGETS if pid in summaries]
    control_ids = [row["control"] for row in controls if row["control"] in summaries]
    result = {
        "analysis_type": "retrospective_exploratory_control_reselection",
        "data_revision": subprocess.check_output(["git", "rev-parse", DATA_REVISION], cwd=ROOT, text=True).strip(),
        "registry_sha256": reg_hash,
        "selection_rule": "completed periods2; exact quality_filter catflags == 0, r=[15.5,18.2]; patch index >=14; n within factor 2; distinct nearest sky centre, ties by patch id; no flag-rate cap",
        "controls": controls,
        "patches": summaries,
        "target_pooled": pool(target_ids),
        "control_pooled": pool(control_ids),
        "target_elapsed_sec": sum(summaries[x]["elapsed_sec"] or 0 for x in target_ids),
        "control_elapsed_sec": sum(summaries[x]["elapsed_sec"] or 0 for x in control_ids),
        "limits": ["post hoc exploratory comparison", "committed summaries only; no raw time series", "not a causal or confirmatory test"],
    }
    out = ROOT / "studies/2026-12-05-control-reselection/evidence"
    out.mkdir(parents=True, exist_ok=True)
    (out / "control-reselection.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
