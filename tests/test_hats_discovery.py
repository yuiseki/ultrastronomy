from __future__ import annotations

import importlib.util
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "tools" / "hats_discovery.py"
SPEC = importlib.util.spec_from_file_location("hats_discovery", MODULE_PATH)
assert SPEC and SPEC.loader
HD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HD)


def test_offline_template_skips_uncached_requests_without_raising():
    source = '''    if OFFLINE:
        raise RuntimeError(f"ULTRA_OFFLINE=1 and no cached response for {key}")'''

    generated = HD._apply_offline_mode(source)

    assert "raise RuntimeError" not in generated
    assert '"ok": False' in generated
    assert '"error": "offline mode: no cached response; request skipped"' in generated


def test_offline_template_fails_closed_if_frozen_code_changed():
    try:
        HD._apply_offline_mode("different source")
    except RuntimeError as exc:
        assert "cannot apply offline behavior" in str(exc)
    else:
        raise AssertionError("expected a fail-closed error")


def test_run_files_live_under_tmp_not_in_git_dir():
    repo = MODULE_PATH.parents[1]
    assert HD.RUN_DIR == repo / "tmp" / "hats-discovery"
    assert ".git" not in HD.run_file("hats-n5-7831-p114", "log").parts
    assert HD.run_file("hats-n5-7831-p114", "workflow.json") == HD.RUN_DIR / "hats-n5-7831-p114.workflow.json"


def test_default_data_dir_is_the_package_default(monkeypatch):
    from ultrastronomy import data_paths
    monkeypatch.delenv("ULTRA_DATA_DIR", raising=False)
    assert HD.default_data_dir() == str(data_paths.data_dir())


def test_generated_scripts_keep_caches_out_of_the_study():
    # The tool reads the template from HEAD; the checked-out copy is what the next commit freezes.
    text = (MODULE_PATH.parents[1] / HD.TEMPLATE).read_text(encoding="utf-8")
    assert 'EVIDENCE_DIR / "external-cache.json"' not in text
    assert "data_paths.study_untracked_file(EVIDENCE_DIR" in text
