"""Reproduce the exploratory summary-level audit of anomalous HATS patch rates.

This intentionally uses committed discovery summaries, not raw light curves. It
therefore cannot diagnose cadence/systematics below the summary's resolution.
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DATA_REVISION = "86e5bc06df2fdb0166538a5e9e8864734555c80d"
TARGETS = [
    "hats-n5-7605-p020",
    "hats-n5-7605-p089",
    "hats-n5-7605-p090",
    "hats-n5-7605-p137",
    "hats-n5-7605-p166",
]


def wilson_interval(successes: int, trials: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if trials <= 0 or successes < 0 or successes > trials:
        raise ValueError("Wilson interval requires 0 <= successes <= positive trials")
    p = successes / trials
    denom = 1 + z * z / trials
    center = (p + z * z / (2 * trials)) / denom
    half = z * math.sqrt(p * (1 - p) / trials + z * z / (4 * trials * trials)) / denom
    return center - half, center + half


def patch_metrics(summary: dict[str, Any]) -> dict[str, Any]:
    n = int(summary["n_eligible_searched"])
    flagged = int(summary["n_flagged"])
    rows = summary.get("flagged_objects")
    if not isinstance(rows, list) or len(rows) != flagged:
        raise ValueError(f"{summary.get('patch_id')}: flagged_objects must contain all {flagged} flagged rows")
    low, high = wilson_interval(flagged, n)
    reasons: Counter[str] = Counter()
    periods: Counter[str] = Counter()
    g_harmonic = 0
    g_found = 0
    fap_values: list[float] = []
    r_mags: list[float] = []
    epochs: list[int] = []
    state_counts: Counter[str] = Counter()
    for row in rows:
        reasons.update(row.get("local_triage_reasons", []))
        if row.get("period_r") is not None:
            periods[f"{float(row['period_r']):.5f}"] += 1
        g = row.get("g_band") or {}
        g_found += int(bool(g.get("found")))
        g_harmonic += int(bool(g.get("found") and g.get("harmonic_match")))
        state_counts[str(row.get("final_state", "missing"))] += 1
        if row.get("log10_fap_r") is not None:
            fap_values.append(float(row["log10_fap_r"]))
        if row.get("r_med") is not None:
            r_mags.append(float(row["r_med"]))
        if row.get("n_points_r") is not None:
            epochs.append(int(row["n_points_r"]))
    return {
        "patch_id": summary["patch_id"],
        "eligible": n,
        "flagged": flagged,
        "flag_rate": flagged / n,
        "wilson_95": [low, high],
        "elapsed_sec": summary.get("elapsed_sec"),
        "reason_counts": dict(sorted(reasons.items())),
        "top_periods_days_rounded_5dp": periods.most_common(10),
        "g_found": g_found,
        "g_harmonic_match": g_harmonic,
        "final_states": dict(sorted(state_counts.items())),
        "median_log10_fap_flagged": sorted(fap_values)[len(fap_values) // 2] if fap_values else None,
        "median_r_mag_flagged": sorted(r_mags)[len(r_mags) // 2] if r_mags else None,
        "median_r_epochs_flagged": sorted(epochs)[len(epochs) // 2] if epochs else None,
    }


def angular_sep_deg(a: dict[str, Any], b: dict[str, Any]) -> float:
    ra1, dec1, ra2, dec2 = map(math.radians, (a["ra_deg"], a["dec_deg"], b["ra_deg"], b["dec_deg"]))
    cosine = math.sin(dec1) * math.sin(dec2) + math.cos(dec1) * math.cos(dec2) * math.cos(ra1 - ra2)
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))


def select_controls(registry: dict[str, Any]) -> list[dict[str, Any]]:
    """Select distinct controls by the plan's metadata-only nearest-neighbour rule."""
    patches = registry["patches"]
    by_id = {p["patch_id"]: p for p in patches}
    used: set[str] = set()
    selected = []
    for target_id in TARGETS:
        target = by_id[target_id]
        n = target["n_searched"]
        eligible = [
            p for p in patches
            if p["patch_id"] not in used
            and p["patch_id"] != target_id
            and p.get("algorithm") == target.get("algorithm")
            and p.get("status") == "completed"
            and n / 2 <= p["n_searched"] <= n * 2
            and p["n_flagged"] / max(p["n_searched"], 1) <= 0.10
        ]
        if not eligible:
            raise ValueError(f"no prespecified normal-rate control available for {target_id}")
        control = min(eligible, key=lambda p: (angular_sep_deg(target, p), p["patch_id"]))
        used.add(control["patch_id"])
        selected.append({
            "target": target_id,
            "control": control["patch_id"],
            "separation_deg": angular_sep_deg(target, control),
            "eligible_ratio": control["n_searched"] / n,
        })
    return selected


def committed_json(relative_path: str) -> tuple[dict[str, Any], str]:
    data = subprocess.check_output(["git", "show", f"{DATA_REVISION}:{relative_path}"], cwd=ROOT)
    return json.loads(data), hashlib.sha256(data).hexdigest()


def main() -> None:
    registry, registry_sha = committed_json("studies/exploration-registry.json")
    controls = select_controls(registry)
    summaries = {}
    for patch_id in TARGETS + [x["control"] for x in controls]:
        patch = next(p for p in registry["patches"] if p["patch_id"] == patch_id)
        relative = f"{patch['study_dir']}/evidence/discovery-summary.json"
        summary, digest = committed_json(relative)
        if summary.get("patch_id") != patch_id:
            raise ValueError(f"patch id mismatch in {relative}")
        summaries[patch_id] = {"sha256": digest, **patch_metrics(summary)}
    target = [summaries[x] for x in TARGETS]
    control = [summaries[x["control"]] for x in controls]
    nt = sum(x["eligible"] for x in target)
    ft = sum(x["flagged"] for x in target)
    nc = sum(x["eligible"] for x in control)
    fc = sum(x["flagged"] for x in control)
    result = {
        "analysis_type": "exploratory_retrospective_summary_audit",
        "data_revision": DATA_REVISION,
        "data_resolution_limit": "committed discovery-summary rows only; no raw light curve or unflagged per-object rows",
        "registry_sha256": registry_sha,
        "control_rule": "distinct nearest completed periods2 patch with 0-10% flagged and eligible count within factor two; ties by patch id",
        "controls": controls,
        "patches": summaries,
        "flagged_rows_across_target_and_control_patches": sum(x["flagged"] for x in summaries.values()),
        "unique_flagged_lightcurve_ids_across_target_and_control_patches": len({
            row["id"]
            for patch_id in summaries
            for row in json.loads(subprocess.check_output([
                "git", "show",
                f"{DATA_REVISION}:{next(p for p in registry['patches'] if p['patch_id'] == patch_id)['study_dir']}/evidence/discovery-summary.json",
            ], cwd=ROOT))["flagged_objects"]
        }),
        "target_pooled": {"eligible": nt, "flagged": ft, "flag_rate": ft / nt, "wilson_95": list(wilson_interval(ft, nt))},
        "control_pooled": {"eligible": nc, "flagged": fc, "flag_rate": fc / nc, "wilson_95": list(wilson_interval(fc, nc))},
        "rate_ratio_target_over_control": (ft / nt) / (fc / nc) if fc else None,
    }
    out = ROOT / "studies/2026-12-05-reliability-followup/evidence"
    out.mkdir(parents=True, exist_ok=True)
    (out / "flag-rate-summary.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
