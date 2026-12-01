"""Tests for the discovery mission `ztf-uncatalogued-periods` (kind `discovery_periods`).

Written tests-first from the specification in `docs/discovery.md`.
"""

from __future__ import annotations

import json
import math
import random
import shutil
from pathlib import Path

import pytest

from ultrastronomy import candidates as C
from ultrastronomy import catalogues, cli, fink, mission as M
from ultrastronomy.gates import run_gates
from ultrastronomy.pipelines import pipeline
from ultrastronomy.run import COMPUTE, changed_since_lock, read_json, write_json

ROOT = Path(__file__).resolve().parents[1]


def _csv_rows(stars: list[dict]) -> bytes:
    lines = ["oid,mjd,mag,magerr,ra,dec"]
    for s in stars:
        for t, m in zip(s["times"], s["mags"]):
            lines.append(f"{s['oid']},{t:.5f},{m:.4f},0.02,{s['ra']:.6f},{s['dec']:.6f}")
    return ("\n".join(lines) + "\n").encode()


def _make_fake_get():
    """A deterministic fake sky with one clean periodic star, one alias star,
    one star near a VSX entry (15 arcsec), one blended star near a brighter ZTF
    neighbour (3 arcsec), one faint star (>19 mag), one sparse star (<100 epochs),
    and several constant stars."""
    t_dense = [58500.0 + i * 3.17 + 0.13 * math.sin(i) for i in range(140)]
    t_sparse = t_dense[:80]

    def fake_get(url: str, params: dict, budget: fink.Budget, timeout: float = 180.0) -> bytes:
        budget.spend()
        if "vsx.aavso.org" in url:
            ra = float(params["ra"])
            dec = float(params["dec"])
            # Put one VSX variable at (ra, dec) [excludes stars within 5"]
            # and one at (ra + 0.004, dec) [~14" from a star placed at ra+0.004+0.003]
            return json.dumps({
                "VSXObjects": {
                    "VSXObject": [
                        {
                            "OID": 1001,
                            "Name": "V_CLOSE",
                            "RA2000": f"{ra:.6f}",
                            "Declination2000": f"{dec:.6f}",
                            "Period": "1.234",
                            "MaxMag": "15.0",
                            "Discoverer": "Other",
                            "Category": "Variable",
                            "VariabilityType": "EA",
                        },
                        {
                            "OID": 1002,
                            "Name": "V_30ARCSEC",
                            "RA2000": f"{ra + 0.010:.6f}",
                            "Declination2000": f"{dec:.6f}",
                            "Period": "2.500",
                            "MaxMag": "16.0",
                            "Discoverer": "Other",
                            "Category": "Variable",
                            "VariabilityType": "RRAB",
                        },
                    ]
                }
            }).encode()

        # IRSA cone query: POS = "CIRCLE ra dec radius"
        parts = params["POS"].split()
        ra, dec = float(parts[1]), float(parts[2])
        base = abs(int(round(ra * 100))) * 1000 + abs(int(round((dec + 90) * 10)))

        stars = [
            # 1. Clean periodic uncatalogued star (P = 2.345 d, mag 16.0, 140 epochs) -> candidate
            {
                "oid": str(base + 1),
                "ra": ra + 0.030,
                "dec": dec + 0.020,
                "times": t_dense,
                "mags": [16.0 + 0.35 * math.sin(2 * math.pi * t / 2.345) for t in t_dense],
            },
            # 2. Periodic star within 2% of 1 day (P = 0.985 d -> f = 1.0152 c/d, outside v2 0.01 mask
            #    but within 2% of 1.0 day) -> rejected: alias_or_schedule
            {
                "oid": str(base + 2),
                "ra": ra + 0.035,
                "dec": dec + 0.020,
                "times": t_dense,
                "mags": [16.2 + 0.35 * math.sin(2 * math.pi * t / 0.985) for t in t_dense],
            },
            # 3. Periodic star 14.4" from V_30ARCSEC (outside 5" initial exclusion, inside 30" check) -> rejected: catalogued
            {
                "oid": str(base + 3),
                "ra": ra + 0.010,
                "dec": dec + 0.004,
                "times": t_dense,
                "mags": [16.5 + 0.35 * math.sin(2 * math.pi * t / 3.111) for t in t_dense],
            },
            # 4. Periodic star with a brighter ZTF neighbour 3" away -> rejected: neighbour_or_blend
            {
                "oid": str(base + 4),
                "ra": ra - 0.030,
                "dec": dec - 0.020,
                "times": t_dense,
                "mags": [17.0 + 0.35 * math.sin(2 * math.pi * t / 4.210) for t in t_dense],
            },
            {
                "oid": str(base + 5),
                "ra": ra - 0.030,
                "dec": dec - 0.020 + 0.0008,  # ~2.9 arcsec away, brighter (15.0 < 17.0)
                "times": t_dense,
                "mags": [15.0 + random.Random(100 + i).gauss(0, 0.02) for i in range(len(t_dense))],
            },
            # 5. Excluded before search: within 5" of V_CLOSE
            {
                "oid": str(base + 6),
                "ra": ra,
                "dec": dec + 0.0005,
                "times": t_dense,
                "mags": [16.0 + 0.35 * math.sin(2 * math.pi * t / 2.718) for t in t_dense],
            },
            # 6. Excluded before search: too faint (mag 20.2 > 19.0)
            {
                "oid": str(base + 7),
                "ra": ra - 0.015,
                "dec": dec + 0.015,
                "times": t_dense,
                "mags": [20.2 + 0.35 * math.sin(2 * math.pi * t / 2.718) for t in t_dense],
            },
            # 7. Excluded before search: too few epochs (80 < 100)
            {
                "oid": str(base + 8),
                "ra": ra + 0.015,
                "dec": dec - 0.015,
                "times": t_sparse,
                "mags": [16.0 + 0.35 * math.sin(2 * math.pi * t / 2.718) for t in t_sparse],
            },
            # 8. Constant uncatalogued star (not flagged)
            {
                "oid": str(base + 9),
                "ra": ra - 0.025,
                "dec": dec + 0.025,
                "times": t_dense,
                "mags": [16.8 + random.Random(200 + i).gauss(0, 0.02) for i in range(len(t_dense))],
            },
        ]
        return _csv_rows(stars)

    return fake_get


def test_mission_metadata_and_compute_isolation():
    mission = M.load_mission("ztf-uncatalogued-periods")
    assert mission["id"] == "ztf-uncatalogued-periods"
    assert mission["kind"] == "discovery_periods"
    P = pipeline(mission)
    assert P.cache_name == "periods"
    assert "mission_discovery.py" in COMPUTE["discovery_periods"]
    assert "periods2.py" in COMPUTE["discovery_periods"]
    # Existing records must remain untouched and recomputable.
    for record in sorted(p for p in (ROOT / "contributions").iterdir() if p.is_dir()):
        rec_mission = M.load_mission(read_json(record / "plan.json")["mission"])
        assert changed_since_lock(read_json(record / "plan.lock"), rec_mission) == [], record.name


def test_discovery_pipeline_end_to_end(tmp_path, monkeypatch):
    fake_get = _make_fake_get()
    monkeypatch.setattr(catalogues, "_get", fake_get)
    monkeypatch.setattr(fink, "PAUSE_SECONDS", 0)
    monkeypatch.setenv("ULTRA_CACHE", str(tmp_path / "cache"))

    assert cli.main([
        "init", "disc-test", "--mission", "ztf-uncatalogued-periods",
        "--ai-budget", "test", "--runs-dir", str(tmp_path),
    ]) == 0
    run = tmp_path / "disc-test"
    plan = read_json(run / "plan.json")
    assert plan["mission"] == "ztf-uncatalogued-periods"
    plan.update({
        "claim": "At level 10^-6, version 2 period search flags uncatalogued stars of magnitude 13.5 to 19 with at least 100 epochs and filters them by pre-registered automatic checks.",
        "rationale": "Threshold 6 set before data for a small test search.",
        "failure_interpretation": "Zero surviving candidates is a valid null result.",
        "seen_before_lock": "Nothing.",
        "alternative_explanations": ["Residual aliases", "Uncatalogued neighbours"],
        "decision_rule": {"threshold": 6, "primary_stratum": "not catalogued"},
    })
    plan["data"].update({"seed": 42, "patches": 1, "max_requests": 10})
    write_json(run / "plan.json", plan)

    assert cli.main(["lock", str(run)]) == 0
    assert cli.main(["fetch", str(run), "--confirm"]) == 0
    assert cli.main(["evaluate", str(run)]) == 0

    results = read_json(run / "results.json")
    # Eligible stars in patch 0: stars 1, 2, 3, 4, 5 (bright neighbour), 9 (constant) = 6 stars.
    # Excluded: star 6 (<5" from VSX), star 7 (mag 20.2), star 8 (80 epochs).
    assert results["summary"]["searched_stars"] == 6
    assert results["summary"]["flagged_stars"] == 4
    assert results["summary"]["candidates"] == 1
    assert results["summary"]["rejected"] == 3

    # candidates.json must be written by evaluate and pass `candidates.problems()`.
    cands = read_json(run / "candidates.json")
    assert C.problems(cands) == []
    assert cli.main(["candidates", str(run / "candidates.json")]) == 0
    by_state = {c["history"][-1]["state"]: [] for c in cands}
    for c in cands:
        by_state[c["history"][-1]["state"]].append(c["history"][-1].get("reason"))
    assert len(by_state["candidate"]) == 1
    assert sorted(by_state["rejected"]) == ["alias_or_schedule", "catalogued", "neighbour_or_blend"]

    # Write minimal valid report and claims, then check all gates.
    write_json(run / "claims.json", [{"kind": "unverified", "text": "None of the candidates have been checked in independent data.", "basis": "Fake sky test."}])
    (run / "report.md").write_text(
        "# Run disc-test\n\n## Measured\n\n"
        + (run / "measured.md").read_text()
        + "\n## Inferred\n\nOne star survived the pre-registered automatic checks.\n\n## Not verified\n\n- Independent data.\n"
    )
    mission = M.load_mission("ztf-uncatalogued-periods")
    gates = run_gates(run, mission, tmp_path / "cache")
    failed = [g["gate"] for g in gates if not g["passed"]]
    assert failed == [], gates

    # Tampering with candidates.json must fail a gate.
    cands[0]["history"].append({"state": "externally_confirmed", "at": "2026-12-01T00:00:00Z", "recorded_by": "agent", "evidence": [{"kind": "computed", "source": "x"}]})
    write_json(run / "candidates.json", cands)
    failed_after = [g["gate"] for g in run_gates(run, mission, tmp_path / "cache") if not g["passed"]]
    assert "candidates_valid" in failed_after
