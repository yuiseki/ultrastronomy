"""The state model of a candidate: every change of state rests on recorded evidence."""

import json

from ultrastronomy import cli
from ultrastronomy.candidates import STATES, problems


def ev(kind="computed", **extra):
    return {"kind": kind, "source": "results.json of a record", "detail": "x", **extra}


def step(state, *evidence, by="agent", reason=None):
    s = {"state": state, "at": "2026-12-02T00:00:00Z", "recorded_by": by, "evidence": list(evidence)}
    if reason:
        s["reason"] = reason
    return s


def cand(*steps):
    return {"id": "ZTFDR-1", "origin": "contributions/r", "exploratory": False, "history": list(steps)}


def test_a_clean_history_passes():
    c = cand(step("flagged", ev()), step("candidate", ev()), step("independently_supported", ev("external", url="https://example.org/lc")))
    assert problems([c]) == []


def test_the_states_are_the_documented_ones():
    assert STATES == ["flagged", "candidate", "rejected", "unresolved", "independently_supported", "externally_confirmed"]


def test_history_starts_at_flagged():
    assert problems([cand(step("candidate", ev()))])


def test_a_transition_not_in_the_model_is_refused():
    assert problems([cand(step("flagged", ev()), step("independently_supported", ev("external", url="u")))])


def test_every_step_needs_evidence():
    assert problems([cand(step("flagged"))])


def test_a_rejection_needs_a_reason_from_the_list():
    base = [step("flagged", ev()), step("candidate", ev())]
    assert problems([cand(*base, step("rejected", ev()))])
    assert problems([cand(*base, step("rejected", ev(), reason="looked wrong"))])
    assert problems([cand(*base, step("rejected", ev(), reason="catalogued"))]) == []


def test_independent_support_needs_outside_data_with_a_link():
    base = [step("flagged", ev()), step("candidate", ev())]
    assert problems([cand(*base, step("independently_supported", ev()))])
    assert problems([cand(*base, step("independently_supported", ev("external")))])


def test_only_a_person_records_external_confirmation():
    base = [step("flagged", ev()), step("candidate", ev()), step("independently_supported", ev("external", url="u"))]
    assert problems([cand(*base, step("externally_confirmed", ev("external", url="https://vsx.aavso.org/x")))])
    assert problems([cand(*base, step("externally_confirmed", ev("external", url="https://vsx.aavso.org/x"), by="person"))]) == []


def test_exploratory_must_be_stated():
    c = cand(step("flagged", ev()))
    del c["exploratory"]
    assert problems([c])


def test_the_command_reports_and_exits(tmp_path, capsys):
    f = tmp_path / "candidates.json"
    f.write_text(json.dumps([cand(step("candidate", ev()))]))
    assert cli.main(["candidates", str(f)]) == 1
    f.write_text(json.dumps([cand(step("flagged", ev()))]))
    assert cli.main(["candidates", str(f)]) == 0
