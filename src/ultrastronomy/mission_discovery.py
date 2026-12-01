"""Mission kind `discovery_periods`: search uncatalogued ZTF stars with version 2's period search.

Specified in `docs/discovery.md`. This module lives beside `mission_periods` and
`mission_periods2` without modifying any module in existing `COMPUTE` locks.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

from . import catalogues, fink, periods, periods2
from .mission_periods import NOT_CATALOGUED, _arcsec, patch_centres, until_mjd
from .run import log

MIN_EPOCHS = 100
MAG_RANGE = (13.5, 19.0)
EXCLUSION_ARCSEC = 5.0
CATALOGUE_REJECT_ARCSEC = 30.0
BLEND_ARCSEC = 5.0
ALIAS_TOL = 0.02  # 2 percent around schedule or lunar alias periods


def _median(values: list[float]) -> float:
    s = sorted(values)
    n = len(s)
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def near_alias_2pct(period: float) -> tuple[bool, str]:
    """True if `period` is within 2% of a daily harmonic or lunar alias, or inside `periods2.masked`."""
    f = 1.0 / period
    if bool(periods2.masked(np.array([f]))[0]):
        return True, f"inside periods2 mask (f={f:.6f} c/d)"
    # Check integer daily harmonics n = 1..10 (and lunar aliases n +/- F_MOON for n = 0..10).
    for n in range(1, int(periods.F_MAX) + 2):
        ref_p = 1.0 / n
        if abs(period - ref_p) / ref_p <= ALIAS_TOL:
            return True, f"within 2% of 1/{n} day ({ref_p:.6f} d)"
    for n in range(0, int(periods.F_MAX) + 2):
        for sign, lbl in ((+1, "+"), (-1, "-")):
            ref_f = n + sign * periods2.F_MOON
            if ref_f <= 0:
                continue
            ref_p = 1.0 / ref_f
            if abs(period - ref_p) / ref_p <= ALIAS_TOL:
                return True, f"within 2% of 1/({n}{lbl}f_moon) ({ref_p:.6f} d)"
    return False, f"outside 2% alias tolerance (f={f:.6f} c/d)"


def derive(plan: dict, mission: dict, cache: Path, budget, note=lambda **_: None) -> list[dict]:
    """Select all uncatalogued ZTF r-band stars in random patches meeting magnitude and epoch cuts."""
    d = plan["data"]
    limit = until_mjd(mission)
    items, taken = [], set()
    for index, (ra, dec) in enumerate(patch_centres(d["seed"], d["patches"])):
        patch = f"{index}: {ra} {dec}"
        listing = catalogues.known_variables(ra, dec, mission["patch_radius_deg"], cache, budget, mission["vsx_max_oid"])
        vsx_stars = listing["stars"]
        cone = catalogues.light_curves(ra, dec, mission["search_radius_deg"], cache, budget, limit)
        curves = cone["curves"]

        # Precompute median magnitudes for all curves in the cone to check brighter neighbours.
        medians = {oid: _median([r[1] for r in c["rows"]]) for oid, c in curves.items() if c["rows"]}

        eligible = []
        for oid in sorted(curves):
            c = curves[oid]
            if len(c["rows"]) < MIN_EPOCHS or f"ZTFDR-{oid}" in taken:
                continue
            med = medians[oid]
            if not (MAG_RANGE[0] <= med <= MAG_RANGE[1]):
                continue
            vsx_dists = [_arcsec(c["ra"], c["dec"], s["ra"], s["dec"]) for s in vsx_stars]
            min_vsx = min(vsx_dists) if vsx_dists else None
            if min_vsx is not None and min_vsx <= EXCLUSION_ARCSEC:
                continue
            brighter_nbrs = [
                {"oid": f"ZTFDR-{other}", "sep_arcsec": round(sep, 3), "r_med": round(medians[other], 3)}
                for other, oc in curves.items()
                if other != oid and other in medians and medians[other] < med
                for sep in (_arcsec(c["ra"], c["dec"], oc["ra"], oc["dec"]),)
                if sep <= BLEND_ARCSEC
            ]
            eligible.append((oid, c, med, min_vsx, brighter_nbrs))

        note(patch=patch, stratum=NOT_CATALOGUED, available=len(eligible), picked=[e[0] for e in eligible])
        for oid, c, med, min_vsx, brighter_nbrs in eligible:
            taken.add(f"ZTFDR-{oid}")
            items.append({
                "object_id": f"ZTFDR-{oid}",
                "role": "background",
                "label": NOT_CATALOGUED,
                "patch": patch,
                "data": {
                    "rows": c["rows"],
                    "ra": round(c["ra"], 6),
                    "dec": round(c["dec"], 6),
                    "r_med": round(med, 3),
                    "min_vsx_arcsec": round(min_vsx, 3) if min_vsx is not None else None,
                    "brighter_neighbours": brighter_nbrs,
                },
                "source": cone["source"],
                "retrieved_at": cone["retrieved_at"],
            })
    return items


def evaluate(objects: dict, provenance: list[dict], plan: dict, mission: dict) -> dict:
    """Run periods2.best_periods on all selected stars and build pre-registered candidate histories."""
    e = plan["decision_rule"]["threshold"]
    order = sorted(provenance, key=lambda p: p["object_id"])
    exploratory = plan.get("kind") == "exploratory"

    scored = []
    candidate_entries = []
    rejection_counts: Counter[str] = Counter()

    for p in order:
        oid = p["object_id"]
        data = objects[oid]
        times = [r[0] for r in data["rows"]]
        mags = [r[1] for r in data["rows"]]
        best = periods2.best_periods(times, [mags])[0] if times else None
        flagged = best is not None and best["log10_fap"] < -e
        entry = {
            "id": oid,
            "patch": p["week"],
            "ra": data["ra"],
            "dec": data["dec"],
            "r_med": data["r_med"],
            "n_points": len(data["rows"]),
            "period": best["period"] if best else None,
            "log10_fap": best["log10_fap"] if best else None,
            "flagged": flagged,
        }
        scored.append(entry)

        if not flagged:
            continue

        at = p["accessed_at"]
        origin = f"mission:{mission['id']}:seed={plan['data']['seed']}"
        history = [{
            "state": "flagged",
            "at": at,
            "recorded_by": "agent",
            "evidence": [{
                "kind": "computed",
                "source": (f"periods2.best_periods on {oid} (ra={data['ra']}, dec={data['dec']}, "
                           f"r_med={data['r_med']}, n={len(data['rows'])}): "
                           f"period={best['period']} d, log10_fap={best['log10_fap']} < -{e}"),
            }],
        }]

        # Pre-registered automatic checks in order.
        reject_reason = None
        reject_detail = ""
        is_alias, alias_detail = near_alias_2pct(best["period"])
        if len(data["rows"]) < MIN_EPOCHS:
            reject_reason = "insufficient_data"
            reject_detail = f"n_points={len(data['rows'])} < {MIN_EPOCHS}"
        elif is_alias:
            reject_reason = "alias_or_schedule"
            reject_detail = alias_detail
        elif data.get("min_vsx_arcsec") is not None and data["min_vsx_arcsec"] <= CATALOGUE_REJECT_ARCSEC:
            reject_reason = "catalogued"
            reject_detail = f"VSX entry at {data['min_vsx_arcsec']} arcsec (<= {CATALOGUE_REJECT_ARCSEC} arcsec)"
        elif data.get("brighter_neighbours"):
            nbr = data["brighter_neighbours"][0]
            reject_reason = "neighbour_or_blend"
            reject_detail = f"brighter ZTF source {nbr['oid']} (r_med={nbr['r_med']}) at {nbr['sep_arcsec']} arcsec"

        if reject_reason is not None:
            rejection_counts[reject_reason] += 1
            history.append({
                "state": "rejected",
                "at": at,
                "recorded_by": "agent",
                "reason": reject_reason,
                "evidence": [{"kind": "computed", "source": f"automatic check: {reject_detail}"}],
            })
        else:
            history.append({
                "state": "candidate",
                "at": at,
                "recorded_by": "agent",
                "evidence": [{
                    "kind": "computed",
                    "source": (f"passed pre-registered automatic checks: n={len(data['rows'])} >= {MIN_EPOCHS}, "
                               f"{alias_detail}, min_vsx_arcsec={data.get('min_vsx_arcsec')}, "
                               "no brighter ZTF source within 5 arcsec"),
                }],
            })

        candidate_entries.append({
            "id": oid,
            "origin": origin,
            "exploratory": exploratory,
            "history": history,
        })

    n_flagged = len(candidate_entries)
    n_rejected = sum(rejection_counts.values())
    n_candidates = n_flagged - n_rejected
    return {
        "data_source": plan["data"]["source"],
        "summary": {
            "patches": plan["data"]["patches"],
            "threshold": e,
            "searched_stars": len(scored),
            "flagged_stars": n_flagged,
            "rejected": n_rejected,
            "rejected_by_reason": dict(sorted(rejection_counts.items())),
            "candidates": n_candidates,
        },
        "decision": {"threshold": e, "primary_stratum": NOT_CATALOGUED, "verdict": "discovery_search"},
        "objects": scored,
        "candidates": candidate_entries,
    }


def _hash(data: dict) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


class DiscoveryPeriods:
    """Pipeline for `ztf-uncatalogued-periods`."""

    cache_name = "periods"

    def planned_requests(self, plan, mission) -> int:
        # 1 VSX query + 1 IRSA cone query per patch.
        return plan["data"]["patches"] * 2

    def fetch(self, run: Path, plan, mission, cache: Path, budget) -> list[dict]:
        items = derive(plan, mission, cache, budget, note=lambda **kw: log(run, "sample", **kw))
        return [{
            "object_id": it["object_id"],
            "role": it["role"],
            "label": it["label"],
            "week": it["patch"],
            "source": it["source"],
            "retrieved_at": it["retrieved_at"],
            "accessed_at": fink.now(),
            "sha256": _hash(it["data"]),
            "n_rows": len(it["data"]["rows"]),
        } for it in items]

    def fetch_summary(self, plan, mission, provenance) -> str:
        return (f"Selected {len(provenance)} uncatalogued stars (r = {MAG_RANGE[0]} to {MAG_RANGE[1]}, "
                f">= {MIN_EPOCHS} epochs, > {EXCLUSION_ARCSEC}\" from VSX) across {plan['data']['patches']} patches.")

    def load_objects(self, plan, provenance, cache: Path) -> dict:
        mission_path = Path(__file__).resolve().parents[2] / "missions" / plan["mission"] / "mission.json"
        mission = json.loads(mission_path.read_text(encoding="utf-8"))
        by_id = {it["object_id"]: it["data"] for it in derive(plan, mission, cache, budget=None)}
        objects = {}
        for p in provenance:
            if p["object_id"] not in by_id:
                raise FileNotFoundError(f"{p['object_id']} is not in the cache")
            data = by_id[p["object_id"]]
            if _hash(data) != p["sha256"]:
                raise ValueError(f"data hash mismatch for {p['object_id']}")
            objects[p["object_id"]] = data
        return objects

    def compute(self, objects, provenance, plan, mission) -> dict:
        known = [p for p in provenance if p["object_id"] in objects]
        return evaluate(objects, known, plan, mission)

    def measured_markdown(self, results: dict) -> str:
        s = results["summary"]
        reasons = ", ".join(f"{k}: {v}" for k, v in s["rejected_by_reason"].items()) or "none"
        lines = [
            "- Search: discovery mode with version 2 period search (`periods2.best_periods`).",
            "- Data: ZTF public r-band light curves from IRSA; AAVSO VSX for exclusion (>5 arcsec) and catalogued rejection (<=30 arcsec).",
            f"- Locked rule: uncatalogued stars of r = {MAG_RANGE[0]} to {MAG_RANGE[1]} with at least {MIN_EPOCHS} epochs, flagged when log10 FAP < -{s['threshold']}.",
            f"- Patches searched: {s['patches']}. Stars searched: {s['searched_stars']}.",
            f"- Flagged stars: {s['flagged_stars']}. Automatically rejected: {s['rejected']} ({reasons}). Surviving candidates: {s['candidates']}.",
            "- Note: `candidates.json` lists every flagged star and its automatic check outcome; none are confirmed or independently supported by this run.",
        ]
        return "\n".join(lines) + "\n"

    def leaky_columns(self, objects) -> list[str]:
        return []

    def expected_sample(self, plan, mission, cache: Path) -> list[tuple]:
        if cache is None:
            raise FileNotFoundError("no cache")
        return [(it["object_id"], it["role"], it["label"], it["patch"])
                for it in derive(plan, mission, cache, budget=None)]

    def refetch_count(self, plan, mission, provenance) -> int:
        return self.planned_requests(plan, mission)

    def refetch(self, plan, mission, provenance, cache: Path, budget) -> None:
        derive(plan, mission, cache, budget)
