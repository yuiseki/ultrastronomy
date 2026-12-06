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
