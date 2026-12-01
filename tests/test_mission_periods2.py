"""The periods mission, version 2, end to end on the fake sky of version 1's tests."""

import json
import shutil
from pathlib import Path

import pytest

from ultrastronomy import catalogues, cli, fink, mission as M, periods
from ultrastronomy import mission_periods as MP
from ultrastronomy import mission_periods2 as MP2
from ultrastronomy.gates import run_gates
from ultrastronomy.pipelines import pipeline
from ultrastronomy.run import COMPUTE, changed_since_lock, read_json, write_json

from test_mission_periods import fake_get

ROOT = Path(__file__).resolve().parents[1]
MISSION = M.load_mission("ztf-known-periods-v2")
V1 = M.load_mission("ztf-known-periods")


def test_version_2_differs_from_version_1_only_where_it_says():
    a = json.loads((MISSION["dir"] / "mission.json").read_text())
    b = json.loads((V1["dir"] / "mission.json").read_text())
    assert (a["id"], a["kind"]) == ("ztf-known-periods-v2", "periods2")
    different = {k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}
    assert different == {"id", "kind", "title", "question"}
    assert (MISSION["dir"] / "ground_truth.tsv").read_bytes() == (V1["dir"] / "ground_truth.tsv").read_bytes()


def test_the_kind_has_its_pipeline_and_its_compute_modules():
    P = pipeline(MISSION)
    assert isinstance(P, MP2.Periods2)
    # Same requests, same data: the cache does not depend on the mask.
    assert P.cache_name == pipeline(V1).cache_name
    assert {"periods2.py", "mission_periods2.py"} <= set(COMPUTE["periods2"])
    assert set(COMPUTE["periods"]) <= set(COMPUTE["periods2"])


def test_every_existing_record_still_recomputes_with_this_code():
    records = sorted(p for p in (ROOT / "contributions").iterdir() if p.is_dir())
    assert records
    for record in records:
        mission = M.load_mission(read_json(record / "plan.json")["mission"])
        assert changed_since_lock(read_json(record / "plan.lock"), mission) == [], record.name


@pytest.fixture(scope="module")
def finished_run(tmp_path_factory):
    root = tmp_path_factory.mktemp("periods2")
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(catalogues, "_get", fake_get)
        mp.setattr(fink, "PAUSE_SECONDS", 0)
        mp.setenv("ULTRA_CACHE", str(root / "cache"))
        mp.setattr(MP, "AMPLITUDES", [0.2])
        assert cli.main(["init", "p", "--mission", "ztf-known-periods-v2", "--ai-budget", "test", "--runs-dir", str(root)]) == 0
        run = root / "p"
        plan = read_json(run / "plan.json")
        assert plan["mission"] == "ztf-known-periods-v2"
        plan.update({"claim": "c", "rationale": "r", "failure_interpretation": "f", "seen_before_lock": "s",
                     "alternative_explanations": ["a"], "decision_rule": {"threshold": 5, "primary_stratum": "not catalogued"}})
        plan["data"].update({"seed": 4, "patches": 6, "per_stratum": 2, "max_requests": 60})
        write_json(run / "plan.json", plan)
        assert cli.main(["lock", str(run)]) == 0
        assert cli.main(["fetch", str(run), "--confirm"]) == 0
        assert cli.main(["evaluate", str(run)]) == 0
    write_json(run / "claims.json", [{"kind": "unverified", "text": "everything", "basis": "a fake sky"}])
    (run / "report.md").write_text("# Run p\n\n## Measured\n\n" + (run / "measured.md").read_text() +
                                   "\n## Inferred\n\nNothing.\n\n## Not verified\n\n- Everything.\n")
    return run, root / "cache"


@pytest.fixture
def periods_run(finished_run, tmp_path, monkeypatch):
    run, cache = finished_run
    monkeypatch.setattr(MP, "AMPLITUDES", [0.2])
    monkeypatch.setattr(catalogues, "_get", fake_get)
    monkeypatch.setattr(fink, "PAUSE_SECONDS", 0)
    shutil.copytree(run, tmp_path / "p")
    return tmp_path / "p", cache


def failed(run, cache):
    return [g["gate"] for g in run_gates(run, MISSION, cache) if not g["passed"]]


def test_known_periods_are_found_and_constant_stars_are_not(periods_run):
    run, cache = periods_run
    results = read_json(run / "results.json")
    d = results["decision"]
    assert (d["positives_n"], d["background_n"]) == (12, 12)
    assert d["positives_passed"] == 12 and d["background_passed"] == 0
    assert d["verdict"] == "supported"
    assert results["injection"]["bins"][0]["n"] == 12
    assert failed(run, cache) == []


def test_the_lock_covers_the_version_2_modules(periods_run):
    run, _ = periods_run
    lock = read_json(run / "plan.lock")
    assert {"periods2.py", "mission_periods2.py"} <= set(lock["code_sha256"])
    record = {**lock, "code_sha256": {**lock["code_sha256"], "periods2.py": "0" * 64}}
    assert changed_since_lock(record, MISSION) == ["periods2.py"]
    # A version 1 record is not invalidated by a change to a version 2 module.
    assert not {"periods2.py", "mission_periods2.py"} & set(COMPUTE["periods"])


def test_a_star_moved_between_groups_is_caught(periods_run):
    run, cache = periods_run
    provenance = read_json(run / "provenance.json")
    next(p for p in provenance if p["label"] == MP.BY_ZTF)["label"] = MP.ELSEWHERE
    write_json(run / "provenance.json", provenance)
    assert "sample_matches_plan" in failed(run, cache)


def test_a_dropped_star_is_caught(periods_run):
    run, cache = periods_run
    write_json(run / "provenance.json", read_json(run / "provenance.json")[1:])
    assert "sample_matches_plan" in failed(run, cache)


def test_an_edited_result_is_caught(periods_run):
    run, cache = periods_run
    results = read_json(run / "results.json")
    results["decision"]["background_passed"] = 0
    results["objects"][0]["match"] = "exact"
    results["injection"]["bins"][0]["recovered"] = 0
    write_json(run / "results.json", results)
    assert "results_recomputed" in failed(run, cache)


def test_without_the_data_the_record_is_not_verified(periods_run, tmp_path):
    run, _ = periods_run
    assert failed(run, tmp_path / "empty") == ["data_matches_provenance"]


def test_a_version_1_computation_is_not_a_version_2_one(periods_run):
    """The two kinds recompute in one process; each must use its own search."""
    run, cache = periods_run
    plan, provenance = read_json(run / "plan.json"), read_json(run / "provenance.json")
    objects = pipeline(MISSION).load_objects(plan, provenance, cache)
    # A star whose light curve peaks just off one day: version 1 flags it there, version 2 does not.
    oid = next(iter(objects))
    t = [r[0] for r in objects[oid]["rows"]]
    import math
    objects = {oid: {**objects[oid], "rows": [[x, 16 + 0.2 * math.sin(2 * math.pi * x / 0.9945), 0.02] for x in t]}}
    known = [p for p in provenance if p["object_id"] == oid]
    v1 = MP.evaluate(objects, known, plan, MISSION)["objects"][0]
    v2 = MP2.evaluate(objects, known, plan, MISSION)["objects"][0]
    assert abs(v1["period"] / 0.9945 - 1) < 0.01
    assert abs(v2["period"] / 0.9945 - 1) > 0.01
    # With version 1's search passed in, version 2's evaluation is version 1's.
    assert MP2.evaluate(objects, known, plan, MISSION, search=periods.best_periods) == MP.evaluate(objects, known, plan, MISSION)


def test_the_measured_text_says_which_search_produced_it():
    from ultrastronomy.mission_periods import Periods
    from ultrastronomy.mission_periods2 import Periods2
    import json
    from pathlib import Path
    results = json.loads((Path(__file__).resolve().parents[1] / "contributions/2026-11-23-periods-first/results.json").read_text())
    v1, v2 = Periods().measured_markdown(results), Periods2().measured_markdown(results)
    assert v2.startswith("- Search: version 2.") and v2.endswith(v1) and "version 2" not in v1
