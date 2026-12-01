"""Tests for Priority 4: safe computation cache and fast `ultra status`."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ultrastronomy import cli, compute_cache as CC, mission as M
from ultrastronomy.gates import run_gates
from ultrastronomy.pipelines import pipeline
from ultrastronomy.run import read_json, write_json


def test_cache_key_changes_when_any_input_changes():
    base = dict(
        plan_sha256="a" * 64,
        code_sha256={"mission.py": "b" * 64},
        provenance=[{"object_id": "X1", "sha256": "c" * 64}],
        plan={"data": {"seed": 1}, "decision_rule": {"threshold": 5, "primary_stratum": "Unknown"}},
    )
    k0 = CC.cache_key(**base)
    assert k0 == CC.cache_key(**base)
    # Changing plan hash, code hash, provenance hash, seed, or threshold must invalidate key.
    assert CC.cache_key(**{**base, "plan_sha256": "d" * 64}) != k0
    assert CC.cache_key(**{**base, "code_sha256": {"mission.py": "e" * 64}}) != k0
    assert CC.cache_key(**{**base, "provenance": [{"object_id": "X1", "sha256": "f" * 64}]}) != k0
    assert CC.cache_key(**{**base, "plan": {"data": {"seed": 2}, "decision_rule": {"threshold": 5, "primary_stratum": "Unknown"}}}) != k0
    assert CC.cache_key(**{**base, "plan": {"data": {"seed": 1}, "decision_rule": {"threshold": 6, "primary_stratum": "Unknown"}}}) != k0


def test_cache_put_get_and_tamper_rejection(tmp_path):
    key = "testkey123"
    payload = {"decision": {"verdict": "supported"}, "objects": [{"id": "A", "score": 5}]}
    CC.put(tmp_path, key, payload)
    assert CC.get(tmp_path, key) == payload

    # Tampering with stored results without updating digest must reject the cache entry.
    path = tmp_path / f"{key}.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw["results"]["decision"]["verdict"] = "rejected"
    path.write_text(json.dumps(raw), encoding="utf-8")
    assert CC.get(tmp_path, key) is None


def test_local_gates_use_cache_but_independent_verify_ignores_cache(tmp_path, monkeypatch):
    monkeypatch.setenv("ULTRA_COMPUTE_CACHE", str(tmp_path / "ccache"))
    assert cli.main(["demo", "--seed", "7", "--runs-dir", str(tmp_path)]) == 0
    run = tmp_path / "demo-seed7"
    mission = M.load_mission("demo")

    calls = {"n": 0}
    real_compute = pipeline(mission).compute

    def counting_compute(self, objects, provenance, plan, mission):
        calls["n"] += 1
        return real_compute(objects, provenance, plan, mission)

    from ultrastronomy.pipelines import Screen
    monkeypatch.setattr(Screen, "compute", counting_compute)

    # First cached run_gates populates compute cache (1 call).
    gates1 = run_gates(run, mission, use_cache=True)
    assert all(g["passed"] for g in gates1)
    assert calls["n"] == 1

    # Second cached run_gates reuses compute cache (0 additional calls).
    gates2 = run_gates(run, mission, use_cache=True)
    assert all(g["passed"] for g in gates2)
    assert calls["n"] == 1

    # Independent verification (`use_cache=False`, used by `ultra verify`) MUST recompute.
    gates3 = run_gates(run, mission, use_cache=False)
    assert all(g["passed"] for g in gates3)
    assert calls["n"] == 2

    # `ultra status` must NOT call compute at all.
    assert cli.main(["status", str(run)]) == 0
    assert calls["n"] == 2
