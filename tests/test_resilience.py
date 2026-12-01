"""Tests for Priority 5: external service resilience (backoff, retry limits, mirror fallback)."""

from __future__ import annotations

import urllib.error

import pytest

from ultrastronomy import fink, resilience as R


def test_transient_errors_retry_with_backoff_and_succeed():
    sleeps = []
    attempts = {"n": 0}

    def flaky():
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise urllib.error.HTTPError("https://example.org", 504, "Gateway Time-out", {}, None)
        return b"ok"

    out = R.with_retry(flaky, max_attempts=4, base_delay=0.5, sleep=sleeps.append)
    assert out == b"ok"
    assert attempts["n"] == 3
    assert sleeps == [0.5, 1.0]


def test_permanent_errors_do_not_retry():
    sleeps = []
    attempts = {"n": 0}

    def not_found():
        attempts["n"] += 1
        raise urllib.error.HTTPError("https://example.org", 404, "Not Found", {}, None)

    with pytest.raises(urllib.error.HTTPError):
        R.with_retry(not_found, max_attempts=4, base_delay=0.5, sleep=sleeps.append)
    assert attempts["n"] == 1
    assert sleeps == []


def test_budget_exceeded_does_not_retry():
    attempts = {"n": 0}

    def over_budget():
        attempts["n"] += 1
        raise fink.BudgetExceeded("used up")

    with pytest.raises(fink.BudgetExceeded):
        R.with_retry(over_budget, max_attempts=4, base_delay=0.1, sleep=lambda _: None)
    assert attempts["n"] == 1


def test_mirror_fallback_uses_second_mirror_on_transient_failure():
    tried = []

    def fetch(base_url: str):
        tried.append(base_url)
        if "primary" in base_url:
            raise TimeoutError("timed out")
        return f"from:{base_url}"

    res = R.with_mirrors(["https://primary.example", "https://mirror.example"], fetch,
                         max_attempts_per_mirror=2, base_delay=0.0, sleep=lambda _: None)
    assert res == "from:https://mirror.example"
    assert tried == ["https://primary.example", "https://primary.example", "https://mirror.example"]
