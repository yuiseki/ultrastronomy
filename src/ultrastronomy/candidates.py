"""The states of an object found by a search, and what each change of state needs.

A candidate file is a JSON list. Each entry is one object:

    {"id": ..., "origin": "<record it came from>", "exploratory": true|false,
     "history": [{"state", "at", "recorded_by", "evidence": [...], "reason"?}, ...]}

The model follows how variable stars and transients are handled in practice:
a search output is not yet a candidate; a candidate is not supported until data
that played no part in flagging it shows the same thing; and only the body that
registers such objects (VSX, the Transient Name Server, the Minor Planet Center)
confirms. See docs/discovery.md.

This module checks the structure of a history. It cannot check that the
evidence says what the history claims: a reviewer reads that.
"""

from __future__ import annotations

STATES = ["flagged", "candidate", "rejected", "unresolved", "independently_supported", "externally_confirmed"]

NEXT = {
    "flagged": {"candidate", "rejected"},
    "candidate": {"rejected", "unresolved", "independently_supported"},
    "unresolved": {"rejected", "unresolved", "independently_supported"},
    "independently_supported": {"rejected", "externally_confirmed"},
    "rejected": set(),
    "externally_confirmed": set(),
}

# Why an object stops being pursued. Each is a finding, not a failure.
REASONS = {"catalogued", "alias_or_schedule", "neighbour_or_blend", "instrumental", "insufficient_data",
           "not_reproduced", "other_explained"}

EVIDENCE_KINDS = {"computed", "external", "person"}


def problems(candidates) -> list[str]:
    out = []
    if not isinstance(candidates, list):
        return ["the file must hold a list"]
    for i, c in enumerate(candidates):
        where = f"entry {i} ({c.get('id', '?') if isinstance(c, dict) else '?'})"
        if not isinstance(c, dict) or not {"id", "origin", "exploratory", "history"} <= set(c):
            out.append(f"{where}: needs id, origin, exploratory and history")
            continue
        if not isinstance(c["exploratory"], bool):
            out.append(f"{where}: exploratory must be true or false")
        history = c["history"]
        if not history or history[0].get("state") != "flagged":
            out.append(f"{where}: the history must start at 'flagged'")
        for k, s in enumerate(history):
            at = f"{where}, step {k}"
            state = s.get("state")
            if state not in STATES:
                out.append(f"{at}: unknown state {state!r}")
                continue
            if k and state not in NEXT.get(history[k - 1].get("state"), set()):
                out.append(f"{at}: {history[k - 1].get('state')} -> {state} is not a transition of the model")
            evidence = s.get("evidence") or []
            if not evidence or not all(isinstance(e, dict) and e.get("kind") in EVIDENCE_KINDS and e.get("source") for e in evidence):
                out.append(f"{at}: every step needs evidence, each with a kind {sorted(EVIDENCE_KINDS)} and a source")
            if not s.get("at") or s.get("recorded_by") not in ("agent", "person"):
                out.append(f"{at}: needs 'at' and 'recorded_by' (agent or person)")
            external = [e for e in evidence if isinstance(e, dict) and e.get("kind") == "external" and e.get("url")]
            if state == "rejected" and s.get("reason") not in REASONS:
                out.append(f"{at}: a rejection needs a reason, one of {sorted(REASONS)}")
            if state == "independently_supported" and not external:
                out.append(f"{at}: independent support needs external evidence with a url: data that played no part in the flag")
            if state == "externally_confirmed" and (not external or s.get("recorded_by") != "person"):
                out.append(f"{at}: only a person records external confirmation, with the url of the public entry")
    return out
