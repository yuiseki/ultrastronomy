"""Local data locations come from environment variables, never from a machine's absolute path."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from ultrastronomy import data_paths, hats_store

ROOT = Path(__file__).resolve().parents[1]


def _tracked_py(*dirs: str) -> list[Path]:
    try:
        out = subprocess.run(
            ["git", "ls-files", "--", *(f"{d}/*.py" for d in dirs)],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.split()
        files = [ROOT / p for p in out]
    except (OSError, subprocess.CalledProcessError):
        files = [p for d in dirs for p in (ROOT / d).rglob("*.py")]
    return [p for p in files if p.exists()]


PY_FILES = _tracked_py("src", "studies")


def test_there_are_files_to_check():
    assert any("studies" in p.parts for p in PY_FILES)
    assert any("src" in p.parts for p in PY_FILES)


@pytest.mark.parametrize("path", PY_FILES, ids=lambda p: str(p.relative_to(ROOT)))
def test_no_home_paths_in_code(path):
    text = path.read_text(encoding="utf-8")
    assert "/home/" not in text
    assert "/Workspaces/" not in text, "use ultrastronomy.data_paths, not a machine's directory"
    assert "_datasets/" not in text, "use ultrastronomy.data_paths, not a machine's directory"


def test_default_data_dir_is_inside_the_repository(monkeypatch):
    for v in ("ULTRA_DATA_DIR", "ULTRA_HATS_DIR", "ULTRA_ATLAS_DIR"):
        monkeypatch.delenv(v, raising=False)
    assert data_paths.repo_tmp_dir() == ROOT / "tmp"
    assert data_paths.data_dir() == ROOT / "tmp" / "data"
    assert data_paths.hats_dir() == ROOT / "tmp" / "data" / "hats" / "ztf_dr24"


def test_tmp_is_ignored_by_git():
    out = subprocess.run(["git", "check-ignore", "-q", "tmp/data/x"], cwd=ROOT)
    assert out.returncode == 0


def test_defaults_follow_data_dir(monkeypatch, tmp_path):
    for v in ("ULTRA_DATA_DIR", "ULTRA_HATS_DIR", "ULTRA_ATLAS_DIR"):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.setenv("ULTRA_DATA_DIR", str(tmp_path))
    assert data_paths.hats_dir() == tmp_path / "hats" / "ztf_dr24"
    assert data_paths.atlas_dir() == tmp_path / "atlas"
    assert hats_store.default_store_dir() == tmp_path / "hats" / "ztf_dr24"
    assert data_paths.hats_partition("lc", 5, 0, 7832) == (
        tmp_path / "hats/ztf_dr24/lc/dataset/Norder=5/Dir=0/Npix=7832/part0.snappy.parquet"
    )


def test_specific_variables_override(monkeypatch, tmp_path):
    monkeypatch.setenv("ULTRA_DATA_DIR", str(tmp_path / "root"))
    monkeypatch.setenv("ULTRA_HATS_DIR", str(tmp_path / "h"))
    monkeypatch.setenv("ULTRA_ATLAS_DIR", str(tmp_path / "a"))
    assert data_paths.hats_dir() == tmp_path / "h"
    assert data_paths.atlas_dir() == tmp_path / "a"
    assert data_paths.resolve_atlas_file("job5424357.txt") == tmp_path / "a" / "job5424357.txt"
    assert data_paths.resolve_atlas_file(tmp_path / "x.txt") == tmp_path / "x.txt"


def test_untracked_study_file_goes_under_tmp_cache(monkeypatch, tmp_path):
    repo = tmp_path / "repo"
    (repo / "studies" / "s1" / "evidence").mkdir(parents=True)
    monkeypatch.setattr(data_paths, "repo_tmp_dir", lambda: repo / "tmp")
    p = data_paths.study_untracked_file(repo / "studies" / "s1" / "evidence", "external-cache.json")
    assert p == repo / "tmp" / "cache" / "s1" / "evidence" / "external-cache.json"
    assert p.parent.is_dir()
    assert not (repo / "tmp" / "studies").exists()


def test_committed_study_file_stays_where_it_is(monkeypatch, tmp_path):
    repo = tmp_path / "repo"
    ev = repo / "studies" / "s1" / "evidence"
    ev.mkdir(parents=True)
    (ev / "external-cache.json").write_text("{}")
    monkeypatch.setattr(data_paths, "repo_tmp_dir", lambda: repo / "tmp")
    assert data_paths.study_untracked_file(ev, "external-cache.json") == ev / "external-cache.json"


def test_study_file_outside_studies_is_left_alone(monkeypatch, tmp_path):
    monkeypatch.setattr(data_paths, "repo_tmp_dir", lambda: tmp_path / "repo" / "tmp")
    out = tmp_path / "elsewhere" / "evidence"
    assert data_paths.study_untracked_file(out, "checkpoint.json") == out / "checkpoint.json"


STUDY_SCRIPTS = [p for p in PY_FILES if "studies" in p.parts]


@pytest.mark.parametrize("path", STUDY_SCRIPTS, ids=lambda p: str(p.relative_to(ROOT)))
def test_study_caches_are_not_written_into_the_study(path):
    text = path.read_text(encoding="utf-8")
    for name in ("external-cache.json", "checkpoint.json"):
        assert f'EVIDENCE_DIR / "{name}"' not in text, "use data_paths.study_untracked_file"


# Plans are frozen once committed, so a plan that named the old place keeps its text.
FROZEN_MENTIONS = {
    "studies/2026-12-07-gaia-dr4-poc/plan.md",
    "studies/2026-12-07-gaia-dr4-poc/report.md",  # says where the notes moved
}


def test_no_tracked_file_points_at_a_tmp_studies_tree():
    """`studies/` is the only tree of study directories; untracked study files are in `tmp/cache/`."""
    out = subprocess.run(["git", "grep", "-l", "tmp/studies"], cwd=ROOT,
                         capture_output=True, text=True).stdout.split()
    assert set(out) - FROZEN_MENTIONS - {"tests/test_data_paths.py"} == set()
