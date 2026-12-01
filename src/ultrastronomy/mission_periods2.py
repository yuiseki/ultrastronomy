"""Mission kind `periods2`: the periods mission with version 2 of the period search.

The sample, the data, the groups, the injection, the decision rule and the
sentences are version 1's (`mission_periods`), unchanged. Only `evaluate` is
written again here, because version 1's calls its search by name; it is the
same function with the search passed in. Everything else is inherited.
"""

from __future__ import annotations

import math
import random

from . import mission_periods as MP
from . import periods, periods2
from .mission import decide


def evaluate(objects: dict, provenance: list[dict], plan: dict, mission: dict, search=periods2.best_periods) -> dict:
    """`mission_periods.evaluate` with `search` in place of `periods.best_periods`."""
    e = plan["decision_rule"]["threshold"]
    order = sorted(provenance, key=lambda p: p["object_id"])

    # What will be injected into each background star is drawn first, amplitude by
    # amplitude and star by star, so that the draw does not depend on any result.
    rng = random.Random(plan["data"]["seed"])
    searchable = [p["object_id"] for p in order if p["role"] == "background"
                  and len(objects[p["object_id"]]["rows"]) >= periods.MIN_POINTS]
    drawn = {oid: [] for oid in searchable}
    for amplitude in MP.AMPLITUDES:
        for oid in searchable:
            drawn[oid].append((amplitude, 10 ** rng.uniform(math.log10(MP.PERIOD_RANGE[0]), math.log10(50.0)),
                               rng.uniform(0, 2 * math.pi)))

    scored, injected = [], {}
    for p in order:
        data = objects[p["object_id"]]
        times, mags = [r[0] for r in data["rows"]], [r[1] for r in data["rows"]]
        columns = [mags] + [[m + a * math.sin(2 * math.pi * t / period + phase) for t, m in zip(times, mags)]
                            for a, period, phase in drawn.get(p["object_id"], [])]
        best, *with_signal = search(times, columns) if times else [None]
        injected[p["object_id"]] = with_signal
        kind = periods.match(best["period"], data["cat_period"]) if best and data["cat_period"] else "none"
        scored.append({"id": p["object_id"], "role": p["role"], "label": p["label"],
                       "n_points": len(data["rows"]), "cat_period": data["cat_period"],
                       "period": best["period"] if best else None,
                       "log10_fap": best["log10_fap"] if best else None, "match": kind})

    labels = sorted({s["label"] for s in scored if s["role"] == "truth"})
    table = []
    for level in MP.EXPONENTS:
        row = {"exponent": level, "known": {}, "background": {}}
        for label in labels:
            members = [s for s in scored if s["label"] == label]
            hits = [s for s in members if s["log10_fap"] is not None and s["log10_fap"] < -level and s["match"] != "none"]
            row["known"][label] = {"recovered": len(hits), "exact": sum(s["match"] == "exact" for s in hits), "n": len(members)}
        bg = [s for s in scored if s["role"] == "background"]
        row["background"][MP.NOT_CATALOGUED] = {"flagged": sum(s["log10_fap"] is not None and s["log10_fap"] < -level for s in bg),
                                                "n": len(bg)}
        table.append(row)

    positives = [s for s in scored if s["role"] == "truth" and s["label"] in mission["positive_groups"]]
    background = [s for s in scored if s["role"] == "background"]
    hit = lambda s: s["log10_fap"] is not None and s["log10_fap"] < -e
    decision = {"threshold": e, "primary_stratum": MP.NOT_CATALOGUED, **decide(
        sum(hit(s) and s["match"] != "none" for s in positives), len(positives),
        sum(hit(s) for s in background), len(background))}

    # Injection results count only stars the search left alone: a star that is
    # already flagged cannot show whether an added signal would have been found.
    quiet = [s["id"] for s in background if s["id"] in drawn and not hit(s)]
    injection = []
    for k, amplitude in enumerate(MP.AMPLITUDES):
        recovered = sum(bool(MP._flagged(injected[oid][k], e)
                             and periods.match(injected[oid][k]["period"], drawn[oid][k][1]) != "none") for oid in quiet)
        injection.append({"amplitude": amplitude, "recovered": recovered, "n": len(quiet)})

    return {"data_source": plan["data"]["source"], "objects": scored, "table": table, "decision": decision,
            "injection": {"threshold": e, "on": "real r-band light curves of background stars that were not flagged",
                          "signal": "a sinusoid, period drawn log-uniformly from 0.11 to 50 days", "bins": injection}}


class Periods2(MP.Periods):
    """Version 1's pipeline with version 2's search. The cache is shared: the
    requests and the data do not depend on the search."""

    def compute(self, objects, provenance, plan, mission):
        known = [p for p in provenance if p["object_id"] in objects]
        return evaluate(objects, known, plan, mission)

    def measured_markdown(self, results) -> str:
        """Version 1's sentences, with a first line saying which search produced them."""
        return ("- Search: version 2. Frequencies within 0.01 cycles per day of a whole number, and within 0.005 "
                "of a whole number plus or minus the lunar frequency, are left out.\n"
                + super().measured_markdown(results))
