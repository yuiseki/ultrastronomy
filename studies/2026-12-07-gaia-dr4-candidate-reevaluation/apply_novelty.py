"""Record the Gaia DR4 novelty evidence of evidence/objects.json in the exploration registry.

Rule (plan.md, "What can change"; report.md, "Problems and choices"): an id whose primary DR4
counterpart has a class-table period agreeing with P_ref gets `prior_period_or_paper`; otherwise,
if the primary is flagged VARIABLE, `prior_automated_classification`. Nothing is recorded for
an id without a counterpart or with a primary not flagged VARIABLE (no DR4 entry is not novelty).
Patch records are not edited; the reassessment goes in `novelty_reassessments`. Scientific state
and external registration are not touched.

Run from the repository root: uv run python studies/2026-12-07-gaia-dr4-candidate-reevaluation/apply_novelty.py
"""

from __future__ import annotations

import json
from pathlib import Path

from ultrastronomy.exploration_registry import ExplorationRegistry

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EVIDENCE = "studies/2026-12-07-gaia-dr4-candidate-reevaluation/"
AT = "2026-12-07T00:00:00Z"


def decide(obj: dict) -> str | None:
    prim = [g for g in (obj.get("gaia_catalogue") or {}).values() if g.get("role") == "primary"]
    if not prim:
        return None
    g = prim[0]
    if g.get("class_table_period_agrees_with_p_ref"):
        return "prior_period_or_paper"
    if (g.get("all_source_flags") or {}).get("phot_variable_flag") == "VARIABLE":
        return "prior_automated_classification"
    return None


def main() -> None:
    objs = json.loads((HERE / "evidence/objects.json").read_text())
    reg = ExplorationRegistry(ROOT / "studies/exploration-registry.json")
    known = set(reg.data["known_candidate_ids"])
    counts: dict[str, int] = {}
    for o in objs:
        st = decide(o)
        for cid in o["ids"]:
            if st is None or cid not in known:
                continue
            reg.reassess_novelty(cid, st, EVIDENCE, at=AT)
            counts[st] = counts.get(st, 0) + 1
    reg.save()
    (ROOT / "studies/EXPLORATION_LEDGER.md").write_text(reg.render_ledger_markdown(), encoding="utf-8")
    print(json.dumps({"recorded": counts, "novelty_candidates_still_open": reg.novelty_candidates_still_open()}))


if __name__ == "__main__":
    main()
