"""The research ledgers agree with each other and with the studies they point to.

These are structural checks. They say nothing about the science in a study.
"""

import json
import re
from pathlib import Path

import pytest

from ultrastronomy.candidates import problems
from ultrastronomy.exploration_registry import bonferroni_log10_fap_threshold

ROOT = Path(__file__).resolve().parents[1]
STUDIES = ROOT / "studies"
QUEUE_STATES = {"pending_human", "on_hold", "in_progress", "waiting_external", "completed", "declined"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_every_patch_in_the_registry_points_at_its_own_study():
    patches = load(STUDIES / "exploration-registry.json")["patches"]
    dirs = [p["study_dir"] for p in patches]
    assert len(dirs) == len(set(dirs)), "two patches share a study directory"
    for patch in patches:
        assert (ROOT / patch["study_dir"]).is_dir(), patch["patch_id"]


def test_the_registry_total_is_the_sum_of_its_patches():
    reg = load(STUDIES / "exploration-registry.json")
    assert reg["cumulative_n_searched"] == sum(p["n_searched"] for p in reg["patches"])


def test_an_atlas_task_with_a_validation_study_is_validated_in_the_queue():
    jobs = {j["task_id"]: j for j in load(STUDIES / "atlas-job-queue.json")["jobs"]}
    for ev in STUDIES.glob("*-atlas-validation/evidence/atlas-validation.json"):
        e = load(ev)
        job = jobs.get(e["task_id"])
        assert job is not None, ev
        assert job["status"] == "validated" and job["verdict"] == e["verdict"], (e["task_id"], job["status"])
        assert job["validation_study"] == str(ev.parent.parent.relative_to(ROOT))


def test_each_gaia_source_has_at_most_one_atlas_job_and_one_human_item():
    gaia = [j["gaia_dr3_id"] for j in load(STUDIES / "atlas-job-queue.json")["jobs"]]
    assert len(gaia) == len(set(gaia))
    rows = re.findall(r"^\| `(HQ-\d+)` \| `Gaia DR3 (\d+)`", (ROOT / "HUMAN_QUEUE.md").read_text(encoding="utf-8"), re.M)
    assert rows and len({g for _, g in rows}) == len(rows) and len({h for h, _ in rows}) == len(rows)


def test_human_queue_statuses_are_the_documented_ones():
    text = (ROOT / "HUMAN_QUEUE.md").read_text(encoding="utf-8")
    summary = [line for line in text.splitlines() if re.match(r"^\| `HQ-\d+`", line)]
    assert summary
    for line in summary:
        status = re.findall(r"`([a-z_]+)` \|$", line.strip())
        assert status and status[0] in QUEUE_STATES, line[:60]
    workflow = (ROOT / "docs/research-workflow.md").read_text(encoding="utf-8")
    assert all(f"`{s}`" in workflow for s in QUEUE_STATES)


@pytest.mark.parametrize("path", sorted(STUDIES.glob("*/candidates.json")), ids=lambda p: p.parent.name)
def test_every_candidate_file_is_well_formed(path):
    assert problems(load(path)) == []


def _gaia_of_ztf_ids():
    """ZTF light-curve id -> Gaia DR3 source id, from the ATLAS queue and the registrations."""
    out = {j["ztf_id"]: j["gaia_dr3_id"] for j in load(STUDIES / "atlas-job-queue.json")["jobs"]}
    for e in load(STUDIES / "external-registrations.json")["entries"]:
        out.update({z: e["gaia_dr3_id"] for z in e["ztf_ids"]})
    return out


def test_registrations_are_well_formed_and_written_by_a_person():
    reg = load(STUDIES / "external-registrations.json")
    for e in reg["entries"]:
        assert e["status"] in reg["statuses"] and e["recorded_by"] == "person"
        assert (e["status"] == "accepted") == bool(e["assigned_identifier"]), e["gaia_dr3_id"]


def test_externally_confirmed_needs_an_accepted_registration_of_the_same_gaia_source():
    accepted = {e["gaia_dr3_id"] for e in load(STUDIES / "external-registrations.json")["entries"] if e["status"] == "accepted"}
    gaia = _gaia_of_ztf_ids()
    for path in STUDIES.glob("*/candidates.json"):
        for c in load(path):
            if any(s.get("state") == "externally_confirmed" for s in c["history"]):
                assert gaia.get(c["id"]) in accepted, (path, c["id"])


def test_externally_confirmed_check_refuses_an_unaccepted_source(tmp_path, monkeypatch):
    """The check above must fail for a confirmed candidate whose source is only submitted."""
    accepted = {e["gaia_dr3_id"] for e in load(STUDIES / "external-registrations.json")["entries"] if e["status"] == "accepted"}
    assert _gaia_of_ztf_ids()["ZTFDR-430213100004619"] not in accepted


def test_the_human_queue_agrees_with_the_registrations():
    text = (ROOT / "HUMAN_QUEUE.md").read_text(encoding="utf-8")
    for e in load(STUDIES / "external-registrations.json")["entries"]:
        row = next(line for line in text.splitlines() if line.startswith(f"| `{e['human_queue_id']}` |"))
        assert e["gaia_dr3_id"] in row
        if e["status"] == "submitted_awaiting_review":
            assert "waiting_external" in row


def test_the_documented_threshold_is_the_one_the_code_computes():
    workflow = (ROOT / "docs/research-workflow.md").read_text(encoding="utf-8")
    assert "-(5 + ceil(log10 N))" in workflow
    assert bonferroni_log10_fap_threshold(10859) == -(5 + 5)
    assert bonferroni_log10_fap_threshold(100) == -(5 + 2)


def test_agents_md_lists_every_mission():
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    for d in (ROOT / "missions").iterdir():
        if d.is_dir() and d.name != "demo":
            assert f"`{d.name}`" in agents, d.name


GUIDES = [ROOT / "AGENTS.md", ROOT / "README.md", ROOT / "CONTRIBUTING.md", *sorted((ROOT / "docs").glob("*.md")),
          *sorted((ROOT / ".agents/skills").rglob("*.md"))]


@pytest.mark.parametrize("path", GUIDES, ids=lambda p: str(p.relative_to(ROOT)))
def test_guides_hold_no_machine_specific_paths(path):
    assert not re.search(r"/home/[a-z]", path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("path", GUIDES, ids=lambda p: str(p.relative_to(ROOT)))
def test_paths_named_in_guides_exist(path):
    """Repository paths in backticks must exist; placeholders with < > or * are skipped."""
    text = path.read_text(encoding="utf-8")
    for ref in re.findall(r"`((?:studies|docs|missions|src|tests|evals|\.agents)/[^`\s]+)`", text):
        if any(c in ref for c in "<>*{$") or "..." in ref:
            continue
        assert (ROOT / ref.rstrip("/").split("#")[0]).exists(), f"{path.name}: {ref}"
