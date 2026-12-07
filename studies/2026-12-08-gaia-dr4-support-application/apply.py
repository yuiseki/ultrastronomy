"""Apply the validated Gaia DR4 support rule (plan.md) to the exploration candidates.

Inputs, committed: the re-evaluation study's evidence/objects.json and the validation study's
evidence/validation-summary.json. No new data is read. Writes evidence/application.json and
candidates.json. Run from the repository root: uv run python studies/2026-12-08-gaia-dr4-support-application/apply.py
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REEV = "studies/2026-12-07-gaia-dr4-candidate-reevaluation"
VAL = "studies/2026-12-07-gaia-dr4-periods2-evaluation"
AT = "2026-12-08T12:00:00Z"
GAIA_URL = "https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry.html"


def main() -> None:
    objs = json.loads((ROOT / REEV / "evidence/objects.json").read_text())
    per_ref = json.loads((ROOT / VAL / "evidence/validation-summary.json").read_text())["per_ref"]
    q_by_id = {r["id"]: r["-3"]["q"] for r in per_ref}
    q_by_p = {round(r["p_ref"], 6): r["-3"]["q"] for r in per_ref}
    rows, promoted = [], []
    for o in objs:
        states = o["unchanged_states"]["per_id"]
        row = {"ids": o["ids"], "p_ref_d": o["p_ref_d"],
               "states_before": {i: s["scientific_state"] for i, s in states.items()}}
        cat = o.get("gaia_catalogue") or {}
        prim = [s for s, g in cat.items() if g.get("role") == "primary"]
        if not prim:
            row.update(result="not_applicable", why=o.get("status"))
            rows.append(row)
            continue
        sid = prim[0]
        g = ((o.get("gaia_period") or {}).get(sid) or {}).get("bands", {}).get("G", {})
        att = o.get("attribution") or {}
        dist = next((s["dist_arcsec"] for s in att.get("sources_within_5arcsec", []) if s.get("role") == "primary"), None)
        showing = [s["source_id"] for s in att.get("sources_within_5arcsec", []) if s.get("g_band_vs_p_ref") in ("match", "harmonic")]
        q = next((q_by_id[i] for i in o["ids"] if i in q_by_id), q_by_p.get(round(o["p_ref_d"], 6)))
        fap = g.get("periods2_log10_fap_not_interpreted")
        c = {
            "1_primary_within_1.5arcsec_and_50_points": dist is not None and dist <= 1.5 and bool(g.get("evaluable")) and (g.get("n_points") or 0) >= 50,
            "2_match_or_harmonic": g.get("match_class") in ("match", "harmonic"),
            "3_log10_fap_le_-3_and_off_comb": fap is not None and fap <= -3 and not g.get("scanning_law", {}).get("near_precession_comb", True),
            "4_only_the_primary_shows_p_ref": showing == [int(sid)] or showing == [sid],
            "5_q_at_-3_le_1e-3": q is not None and q <= 1e-3,
        }
        row.update(gaia_dr4_source_id=int(sid), dist_arcsec=dist, n_points=g.get("n_points"),
                   best_period_d=g.get("best_period_d"), match_class=g.get("match_class"), log10_fap=fap,
                   on_comb=g.get("scanning_law", {}).get("near_precession_comb"), q_at_minus3=q, conditions=c)
        ok = all(c.values())
        row["result"] = "meets_rule" if ok else "does_not_meet_rule"
        if ok:
            for i, s in states.items():
                if s["scientific_state"] in ("unresolved", "candidate"):
                    promoted.append((i, s["scientific_state_record"]["file"], row))
        rows.append(row)
    entries = []
    for cid, src, row in promoted:
        recs = json.loads((ROOT / src).read_text())
        rec = next(r for r in recs if r["id"] == cid)
        hist = list(rec["history"])
        hist.append({
            "state": "independently_supported", "at": AT, "recorded_by": "agent",
            "evidence": [
                {"kind": "external", "url": GAIA_URL,
                 "source": (f"Gaia DR4 epoch photometry, source {row['gaia_dr4_source_id']} at {row['dist_arcsec']:.3f} arcsec: "
                            f"periods2 G best period {row['best_period_d']} d ({row['match_class']} of ZTF P_ref {row['p_ref_d']} d), "
                            f"log10 FAP {row['log10_fap']}, off the precession comb, {row['n_points']} points; "
                            f"{REEV}/evidence/objects.json")},
                {"kind": "computed",
                 "source": (f"rule of {VAL}/report-validation.md (T* = -3, q(P_ref) = {row['q_at_minus3']:.2e} <= 1e-3), "
                            "applied in studies/2026-12-08-gaia-dr4-support-application/ (exploratory: the Gaia periods were read before the rule was fixed)")},
            ],
        })
        entries.append({"id": cid, "origin": rec["origin"], "exploratory": True, "history": hist})
    out = {"definition": __doc__, "n_objects": len(rows),
           "n_meets_rule": sum(r["result"] == "meets_rule" for r in rows),
           "n_does_not_meet": sum(r["result"] == "does_not_meet_rule" for r in rows),
           "n_not_applicable": sum(r["result"] == "not_applicable" for r in rows),
           "promoted_ids": [e["id"] for e in entries], "objects": rows}
    (HERE / "evidence").mkdir(exist_ok=True)
    (HERE / "evidence/application.json").write_text(json.dumps(out, indent=1) + "\n")
    (HERE / "candidates.json").write_text(json.dumps(entries, indent=2) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("objects", "definition")}, indent=1))


if __name__ == "__main__":
    main()
