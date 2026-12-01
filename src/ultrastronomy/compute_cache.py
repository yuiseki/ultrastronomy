"""Content-addressed computation cache for local iteration.

Speeds up repeated `evaluate -> gates -> export` cycles on the same machine
without ever weakening independent verification: `ultra verify` always sets
`use_cache=False` and recomputes from scratch.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np


def default_dir() -> Path:
    return Path(os.environ.get("ULTRA_COMPUTE_CACHE", ".cache/compute"))


def _digest(obj) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def cache_key(*, plan_sha256: str, code_sha256: dict, provenance: list[dict], plan: dict) -> str:
    """Deterministic key covering plan, code, input data hashes, seed, rule, and runtime."""
    prov_sig = [
        [p.get("object_id"), p.get("role"), p.get("label"), p.get("week"), p.get("sha256"), p.get("accessed_at")]
        for p in sorted(provenance, key=lambda x: str(x.get("object_id", "")))
    ]
    material = {
        "plan_sha256": plan_sha256,
        "code_sha256": code_sha256,
        "provenance": prov_sig,
        "seed": plan.get("data", {}).get("seed"),
        "decision_rule": plan.get("decision_rule"),
        "python": list(sys.version_info[:3]),
        "numpy": np.__version__,
    }
    return _digest(material)


def put(directory: Path, key: str, results: dict) -> Path:
    """Atomically store `results` with an integrity digest."""
    directory.mkdir(parents=True, exist_ok=True)
    envelope = {"key": key, "results_sha256": _digest(results), "results": results}
    payload = json.dumps(envelope, sort_keys=True, ensure_ascii=False).encode("utf-8")
    fd, tmp_name = tempfile.mkstemp(dir=directory, prefix=f".{key}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(payload)
        target = directory / f"{key}.json"
        os.replace(tmp_name, target)
        return target
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def get(directory: Path, key: str) -> dict | None:
    """Return cached `results` only if present and its internal digest matches."""
    path = directory / f"{key}.json"
    if not path.exists():
        return None
    try:
        envelope = json.loads(path.read_text(encoding="utf-8"))
        if envelope.get("key") != key:
            return None
        results = envelope["results"]
        if _digest(results) != envelope.get("results_sha256"):
            return None
        return results
    except (OSError, ValueError, KeyError, TypeError):
        return None
