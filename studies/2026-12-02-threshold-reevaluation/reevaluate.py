"""Re-evaluate the surviving stars of the HATS exploration against four multiple-testing thresholds.

Reads only committed files: `studies/exploration-registry.json` and each surviving
patch's discovery summary. Nothing is recomputed from light curves; the log10 FAP
of each star is the value its patch recorded.

Run from anywhere: `uv run --offline python studies/2026-12-02-threshold-reevaluation/reevaluate.py`
"""

from __future__ import annotations

import json
from pathlib import Path

from ultrastronomy.exploration_registry import (
    alpha_spending_log10_fap_threshold,
    bonferroni_log10_fap_threshold,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REGISTRY = ROOT / "studies" / "exploration-registry.json"
OUT = HERE / "evidence" / "thresholds.json"


def recorded_log10_fap(study_dir: Path, star_id: str) -> tuple[float, str]:
    """The r-band log10 FAP the patch recorded for this star, and the file it came from."""
    for name, list_key, fap_key in (
        ("discovery-summary.json", "flagged_objects", "log10_fap_r"),
        ("discovery_summary.json", "flagged", "log10_fap"),
    ):
        path = study_dir / "evidence" / name
        if not path.exists():
            continue
        summary = json.loads(path.read_text(encoding="utf-8"))
        for obj in summary.get(list_key, []):
            if obj.get("id") == star_id:
                return float(obj[fap_key]), str(path.relative_to(ROOT))
    raise LookupError(f"{star_id} not found in the discovery summary of {study_dir}")


def main() -> None:
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    patches = registry["patches"]
    total_n = sum(int(p["n_searched"]) for p in patches)
    if total_n != int(registry["cumulative_n_searched"]):
        raise ValueError(f"registry total {registry['cumulative_n_searched']} != sum of patches {total_n}")
    current_cum_thr = bonferroni_log10_fap_threshold(total_n)

    rows = []
    running_n = 0
    for k, p in enumerate(patches, start=1):
        n_k = int(p["n_searched"])
        running_n += n_k
        if running_n != int(p["cumulative_n_searched"]):
            raise ValueError(f"{p['patch_id']}: recorded cumulative N {p['cumulative_n_searched']} != {running_n}")
        patch_thr = float(p["patch_log10_fap_threshold"])
        cum_thr = float(p["cumulative_log10_fap_threshold"])
        seq_thr = alpha_spending_log10_fap_threshold(k, n_k)
        for star in p.get("surviving_ids", []):
            fap, source = recorded_log10_fap(ROOT / p["study_dir"], star)
            rows.append({
                "id": star,
                "log10_fap_r": fap,
                "fap_source": source,
                "patch_id": p["patch_id"],
                "patch_index": k,
                "n_patch": n_k,
                "patch_threshold_used": patch_thr,
                "patch_threshold_recomputed": bonferroni_log10_fap_threshold(n_k),
                "passes_patch_threshold": fap < patch_thr,
                "cumulative_n_at_patch": running_n,
                "cumulative_threshold_at_patch": cum_thr,
                "cumulative_threshold_at_patch_recomputed": bonferroni_log10_fap_threshold(running_n),
                "passes_cumulative_at_patch": fap < cum_thr,
                "cumulative_n_now": total_n,
                "cumulative_threshold_now": current_cum_thr,
                "passes_cumulative_now": fap < current_cum_thr,
                "alpha_spending_threshold": round(seq_thr, 4),
                "passes_alpha_spending": fap < seq_thr,
                "margin_alpha_spending": round(seq_thr - fap, 4),
            })

    out = {
        "registry": str(REGISTRY.relative_to(ROOT)),
        "n_patches": len(patches),
        "cumulative_n_now": total_n,
        "rules": {
            "patch": "log10 FAP < -(5 + ceil(log10 n_k)), as recorded per patch",
            "cumulative_at_patch": "log10 FAP < -(5 + ceil(log10 N_k)), N_k = stars searched up to and including patch k",
            "cumulative_now": f"log10 FAP < -(5 + ceil(log10 {total_n}))",
            "alpha_spending": "log10 FAP < -5 - log10(k (k + 1)) - log10(n_k), k = 1-based patch position in the registry",
        },
        "n_survivors": len(rows),
        "n_failing": {
            key: sum(not r[key] for r in rows)
            for key in ("passes_patch_threshold", "passes_cumulative_at_patch",
                        "passes_cumulative_now", "passes_alpha_spending")
        },
        "survivors": rows,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for r in rows:
        print(f"{r['id']}  {r['log10_fap_r']:8.3f}  {r['patch_id']}  k={r['patch_index']:2d}  "
              f"patch {r['patch_threshold_used']:.0f}:{r['passes_patch_threshold']!s:5}  "
              f"cum@patch {r['cumulative_threshold_at_patch']:.0f}:{r['passes_cumulative_at_patch']!s:5}  "
              f"cum now {r['cumulative_threshold_now']:.0f}:{r['passes_cumulative_now']!s:5}  "
              f"seq {r['alpha_spending_threshold']:.3f}:{r['passes_alpha_spending']}")
    print("failing:", out["n_failing"])


if __name__ == "__main__":
    main()
