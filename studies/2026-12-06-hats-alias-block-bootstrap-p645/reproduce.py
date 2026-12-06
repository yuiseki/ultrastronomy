#!/usr/bin/env python3
"""Reproduce the preregistered p645 block-bootstrap pilot."""
from __future__ import annotations

import hashlib
import json
import math
import runpy
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
from ultrastronomy import periods2  # noqa: E402

STUDY = Path(__file__).resolve().parent
PLAN = STUDY / "plan.md"
P645_SCRIPT = REPO / "studies/2026-12-06-hats-n5-1902-p645/reproduce.py"
N_NULL = 100
N_INJECTION = 10
SEED = 20261206
ALIAS_PERIOD = 0.199562
PERIODS = (0.4, 0.75, 2.0)
AMPLITUDE_MULTIPLIERS = (2.0, 4.0)


def wilson(k: int, n: int) -> list[float]:
    if n == 0:
        return [math.nan, math.nan]
    z = 1.959963984540054
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [mid - half, mid + half]


def _night_blocks(times: np.ndarray, standardized_residuals: np.ndarray) -> list[np.ndarray]:
    nights = np.floor(times).astype(np.int64)
    return [standardized_residuals[nights == night] for night in np.unique(nights)]


def _draw_block_null(blocks: list[np.ndarray], times: np.ndarray, errors: np.ndarray,
                     median: float, rng: np.random.Generator) -> np.ndarray:
    nights = np.floor(times).astype(np.int64)
    out = np.empty(len(times), dtype=float)
    for night in np.unique(nights):
        idx = np.flatnonzero(nights == night)
        donor = blocks[int(rng.integers(0, len(blocks)))]
        if len(donor) == 0:
            out[idx] = median
            continue
        z = donor[np.arange(len(idx)) % len(donor)]
        out[idx] = median + errors[idx] * z
    return out


def main() -> None:
    if not PLAN.is_file() or not P645_SCRIPT.is_file():
        raise SystemExit("preregistered plan or p645 extraction script is missing")
    p645 = runpy.run_path(str(P645_SCRIPT))
    r_stars, _ = p645["load_patch_from_parquet"]()
    eligible = [s for s in r_stars if "t" in s and "m" in s and "e" in s]
    eligible.sort(key=lambda s: hashlib.sha256(
        f"ultrastronomy-hats-block-bootstrap-p645:{s['objectid']}".encode("utf-8")
    ).hexdigest())
    selected = eligible[:8]
    if not selected:
        raise SystemExit("p645 cone contains no eligible light curves")

    rng = np.random.default_rng(SEED)
    records = []
    for source in selected:
        times = np.asarray(source["t"], dtype=float)
        mags = np.asarray(source["m"], dtype=float)
        errors = np.asarray(source["e"], dtype=float)
        order = np.argsort(times)
        times, mags, errors = times[order], mags[order], errors[order]
        median = float(np.median(mags))
        safe_errors = np.maximum(errors, np.finfo(float).tiny)
        blocks = _night_blocks(times, (mags - median) / safe_errors)
        simulated_series: list[np.ndarray] = []
        injection_meta: list[tuple[float, float]] = []
        for _ in range(N_NULL):
            simulated = _draw_block_null(blocks, times, safe_errors, median, rng)
            simulated_series.append(simulated)

        amplitude_base = float(np.median(safe_errors))
        for period in PERIODS:
            for multiplier in AMPLITUDE_MULTIPLIERS:
                for _ in range(N_INJECTION):
                    noise = _draw_block_null(blocks, times, safe_errors, median, rng)
                    phase = float(rng.uniform(0, 2 * math.pi))
                    signal = 0.5 * multiplier * amplitude_base * np.sin(2 * math.pi * times / period + phase)
                    simulated_series.append(noise + signal)
                    injection_meta.append((period, multiplier))

        # All simulations share the exact same observation times. Searching them
        # together reuses periods2's frequency/trigonometric work while preserving
        # each series' independent best-period and FAP calculation.
        results = periods2.best_periods(times, simulated_series)
        null_faps = [None if result is None else float(result["log10_fap"])
                     for result in results[:N_NULL]]
        injection_results = results[N_NULL:]

        injection_rows = []
        for period, multiplier in injection_meta:
            recovered = alias_captured = 0
            for result in injection_results[:N_INJECTION]:
                if result is None:
                    continue
                found_period = float(result["period"])
                if min(abs(found_period - target) / target
                       for target in (period, period / 2, period * 2)) <= 0.01:
                    recovered += 1
                if abs(found_period - ALIAS_PERIOD) / ALIAS_PERIOD <= 0.02:
                    alias_captured += 1
            injection_rows.append({
                "injected_period_days": period,
                "peak_to_peak_amplitude_median_error_multiple": multiplier,
                "n": N_INJECTION,
                "recovered_within_1pct_or_harmonic": recovered,
                "alias_0_199562d_captured_within_2pct": alias_captured,
            })
            injection_results = injection_results[N_INJECTION:]

        valid = [x for x in null_faps if x is not None]
        tails = {}
        for threshold in (0.05, 0.01, 0.001):
            log_threshold = math.log10(threshold)
            k = sum(fap <= log_threshold for fap in valid)
            tails[str(threshold)] = {"k": k, "n": len(valid), "fraction": k / len(valid),
                                     "wilson95": wilson(k, len(valid))}
        records.append({
            "objectid": int(source["objectid"]),
            "selection_sha256": hashlib.sha256(
                f"ultrastronomy-hats-block-bootstrap-p645:{source['objectid']}".encode("utf-8")
            ).hexdigest(),
            "n_epochs": len(times),
            "median_magerr": amplitude_base,
            "night_blocks": len(blocks),
            "null_nominal_fap_tails": tails,
            "injections": injection_rows,
        })

    output = {
        "study": STUDY.name,
        "seed": SEED,
        "null_replicates_per_source": N_NULL,
        "injection_replicates_per_cell": N_INJECTION,
        "nominal_fap_simulation_resolution": 1 / N_NULL,
        "block_definition": "floor(HMJD), within-night ordered standardized residuals; nights sampled with replacement",
        "sources": records,
    }
    (STUDY / "evidence").mkdir(exist_ok=True)
    (STUDY / "evidence/results.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(f"sources={len(records)} null={len(records)*N_NULL} injections={sum(len(x['injections']) for x in records)*N_INJECTION}")


if __name__ == "__main__":
    main()
