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


# LEDGER_ISSUES issue 15: p694 recorded `not_registered_in_vsx_simbad` although its VSX and
# SIMBAD requests had failed (ok=false). The generated script must not turn a failed check
# into an absence.
def _registration_block_of_template() -> str:
    text = (MODULE_PATH.parents[1] / HD.TEMPLATE).read_text(encoding="utf-8")
    return HD._apply_registration_guard(text)


def _run_registration(src: str, vsx_ok: bool, vsx_n: int, sim_ok: bool, sim_n: int) -> str:
    start = src.index('            else:\n                entry["final_state"] = "unresolved"')
    end = src.index("inventory_complete = bool(", start)
    block = "if False:\n    pass\n" + "\n".join(line[12:] for line in src[start:end].splitlines())
    entry: dict = {}
    ext = {"vsx_60": {"ok": vsx_ok, "n": vsx_n}, "simbad_15": {"ok": sim_ok, "n": sim_n}}
    exec(block, {"entry": entry, "ext": ext})
    return entry["external_registration_status"]


def test_failed_vsx_or_simbad_check_is_not_recorded_as_absence():
    src = _registration_block_of_template()
    assert _run_registration(src, False, 0, False, 0) == "unknown_vsx_simbad_check_failed"
    assert _run_registration(src, True, 0, False, 0) == "unknown_vsx_simbad_check_failed"
    assert _run_registration(src, False, 0, True, 0) == "unknown_vsx_simbad_check_failed"
    assert _run_registration(src, True, 0, True, 0) == "not_registered_in_vsx_simbad"
    assert _run_registration(src, True, 0, True, 2) == "registered_in_simbad_not_vsx"


def test_registration_guard_fails_closed_if_the_template_changed():
    try:
        HD._apply_registration_guard("different source")
    except RuntimeError as exc:
        assert "registration" in str(exc)
    else:
        raise AssertionError("expected a fail-closed error")
