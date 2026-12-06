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
