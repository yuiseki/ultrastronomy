#!/usr/bin/env python3
"""Compute only the predeclared fixed-frequency window powers for pilot sources."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import duckdb
import numpy as np
from ultrastronomy import periods2

ROOT = Path("/home/yuiseki/Workspaces/tmp/_datasets/ultrastronomy")
PARTITIONS = {
    7605: ROOT / "hats/ztf_dr24/lc/dataset/Norder=5/Dir=0/Npix=7605/part0.snappy.parquet",
    7831: ROOT / "hats/ztf_dr24/lc/dataset/Norder=5/Dir=0/Npix=7831/part0.snappy.parquet",
}
SOURCES = [
    ("p020_alias_primary", 7605, 488208100012315),
    ("p016_random_control", 7831, 482204300023833),
    ("p016_random_control", 7831, 482204300006289),
    ("p016_random_control", 7831, 430213200012240),
    ("p016_random_control", 7831, 430213200001668),
]
FREQUENCIES = {"daily": 1.0, "lunar": periods2.F_MOON, "alias_0.19956d": 5.011024, "twice_daily": 2.0}
OUT = Path(__file__).with_name("evidence") / "window-diagnostics.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def clean_times(path: Path, objectid: int) -> np.ndarray:
    con = duckdb.connect(":memory:")
    con.execute("SET threads=2; SET memory_limit='2GB';")
    rows = con.execute(
        f"SELECT lightcurve.hmjd, lightcurve.catflags FROM read_parquet('{path}') "
        f"WHERE filterid=2 AND objectid={objectid}"
    ).fetchall()
    con.close()
    times = []
    for time_values, flag_values in rows:
        for t, flag in zip(time_values, flag_values):
            if (t is not None and flag is not None and int(flag) == 0
                    and math.isfinite(float(t)) and float(t) < 61041.0):
                times.append(float(t))
    return np.asarray(times, dtype=float)


def power(times: np.ndarray, frequency: float) -> float:
    phase = np.remainder(times - float(times.min()), 1.0 / frequency)
    angle = 2.0 * np.pi * frequency * phase
    return float(abs(np.exp(1j * angle).sum()) ** 2 / len(times) ** 2)


def main() -> None:
    rows = []
    for role, npix, objectid in SOURCES:
        path = PARTITIONS[npix]
        times = clean_times(path, objectid)
        if len(times) < 100:
            raise RuntimeError(f"fixed source {objectid} has only {len(times)} clean epochs")
        values = {name: power(times, f) for name, f in FREQUENCIES.items()}
        freqs = np.arange(5.011024 * 0.98, 5.011024 * 1.02, 0.00005)
        powers = [power(times, float(f)) for f in freqs]
        imax = int(np.argmax(powers))
        rows.append({
            "role": role, "objectid": objectid, "partition_npix": npix,
            "n_clean_epochs": len(times), "frequencies_per_day": FREQUENCIES,
            "normalized_window_power": values,
            "alias_local_max_frequency_per_day": float(freqs[imax]),
            "alias_local_max_power": float(powers[imax]),
        })
    result = {
        "plan": "studies/2026-12-05-hats-fap-alias-pilot/window-diagnostics-plan.md",
        "sources": rows,
        "partition_hashes": {str(n): sha256(p) for n, p in PARTITIONS.items()},
        "interpretation_limit": "Retrospective fixed-cadence window diagnostics only; no inference about actual source variability or historical false negatives.",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"sources": len(rows), "epoch_counts": [x["n_clean_epochs"] for x in rows]}))


if __name__ == "__main__":
    main()
