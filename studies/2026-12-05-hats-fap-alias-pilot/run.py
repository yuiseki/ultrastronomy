#!/usr/bin/env python3
"""Reproduce the frozen, small-sample HATS cadence/FAP pilot."""

from __future__ import annotations

import hashlib
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import numpy as np

from ultrastronomy import periods2


ROOT = Path(os.environ["ULTRA_DATA_DIR"]).expanduser()
PARTITIONS = {
    7605: ROOT / "hats/ztf_dr24/lc/dataset/Norder=5/Dir=0/Npix=7605/part0.snappy.parquet",
    7831: ROOT / "hats/ztf_dr24/lc/dataset/Norder=5/Dir=0/Npix=7831/part0.snappy.parquet",
}
TARGET_ID = 488208100012315
TARGET = (285.5, 3.9, 0.2)
CONTROL_REGION = (244.3, 1.1, 0.2)
N_NULL = 200
N_INJECT = 20
INJECT_PERIODS = (0.4, 0.75, 2.0)
AMPLITUDE_FACTORS = (2.0, 4.0)
ALIAS_FREQUENCY = 5.011024
ALIAS_PERIOD = 1.0 / ALIAS_FREQUENCY
SEED = 20261205
OUT = Path(__file__).with_name("evidence") / "results.json"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def inside_cone(ra: float, dec: float, center_ra: float, center_dec: float, radius: float) -> bool:
    r1, d1, r2, d2 = map(math.radians, (center_ra, center_dec, ra, dec))
    a = math.sin(0.5 * (d2 - d1)) ** 2 + math.cos(d1) * math.cos(d2) * math.sin(0.5 * (r2 - r1)) ** 2
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(max(0.0, a))))) <= radius


def read_r_cone(path: Path, center: tuple[float, float, float]) -> list[dict[str, object]]:
    if not path.is_file():
        raise FileNotFoundError(f"required local partition is absent: Npix={path.parent.name}")
    ra0, dec0, radius = center
    d_dec = radius
    d_ra = radius / max(math.cos(math.radians(dec0)), 0.1)
    con = duckdb.connect(":memory:")
    con.execute("SET threads=4; SET memory_limit='4GB';")
    sql = f"""
      SELECT objectid, objra, objdec,
             lightcurve.hmjd AS hmjd, lightcurve.mag AS mag,
             lightcurve.magerr AS magerr, lightcurve.catflags AS catflags
      FROM read_parquet('{path}')
      WHERE filterid=2
        AND objra BETWEEN {ra0-d_ra} AND {ra0+d_ra}
        AND objdec BETWEEN {dec0-d_dec} AND {dec0+d_dec}
    """
    result: list[dict[str, object]] = []
    for oid, ra, dec, times, mags, errors, flags in con.execute(sql).fetchall():
        if not inside_cone(float(ra), float(dec), *center):
            continue
        points = [
            (float(t), float(m), float(e))
            for t, m, e, flag in zip(times, mags, errors, flags)
            if t is not None and m is not None and e is not None and flag is not None
            and int(flag) == 0 and float(t) < 61041.0
            and all(math.isfinite(float(v)) for v in (t, m, e)) and float(e) > 0
        ]
        if len(points) < 100:
            continue
        ts, ms, es = map(np.asarray, zip(*points))
        # Match the discovery selection's upper-middle median for an even count.
        med = float(sorted(ms.tolist())[len(ms) // 2])
        if not 15.5 <= med <= 18.2:
            continue
        result.append({"objectid": int(oid), "t": ts, "m": ms, "e": es, "median": med})
    con.close()
    return result


def window_summary(t: np.ndarray) -> dict[str, float]:
    span = float(np.ptp(t))
    freqs = np.arange(periods2.F_MIN, periods2.F_MAX, 1 / (periods2.OVERSAMPLE * span))
    t_rel = t - float(np.min(t))
    power = np.abs(np.exp(2j * np.pi * np.outer(freqs, t_rel)).sum(axis=1)) ** 2 / len(t) ** 2
    index = int(np.argmax(power))
    alias_mask = np.abs(freqs - ALIAS_FREQUENCY) <= 0.02 * ALIAS_FREQUENCY
    if not alias_mask.any():
        raise RuntimeError("the fixed alias frequency is outside the sampled frequency grid")
    alias_peak = float(power[alias_mask].max())
    alias_rank = int(1 + np.count_nonzero(power > alias_peak))
    return {
        "window_peak_frequency_per_day": float(freqs[index]),
        "window_peak_power": float(power[index]),
        "window_power_near_5_011024_per_day": alias_peak,
        "window_alias_rank_descending": alias_rank,
    }


def wilson_interval(successes: int, n: int, z: float = 1.959963984540054) -> list[float]:
    if n == 0:
        return [0.0, 1.0]
    p = successes / n
    den = 1.0 + z * z / n
    mid = (p + z * z / (2.0 * n)) / den
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / den
    return [max(0.0, mid - half), min(1.0, mid + half)]


def summarize_searches(results: list[dict | None]) -> dict[str, object]:
    valid = [x for x in results if x is not None]
    logs = np.asarray([float(x["log10_fap"]) for x in valid])
    counts = {
        "0.05": int(np.count_nonzero(logs <= math.log10(0.05))),
        "0.01": int(np.count_nonzero(logs <= math.log10(0.01))),
        "0.001": int(np.count_nonzero(logs <= math.log10(0.001))),
    }
    return {
        "n": len(valid),
        "nominal_fap_thresholds": {
            threshold: {"exceedances": count, "empirical_rate": count / len(valid),
                        "wilson_95_interval": wilson_interval(count, len(valid))}
            for threshold, count in counts.items()
        },
        "minimum_log10_fap": float(logs.min()) if len(logs) else None,
        "maximum_log10_fap": float(logs.max()) if len(logs) else None,
    }


def injection_summary(results: list[dict | None], period: float) -> dict[str, object]:
    valid = [x for x in results if x is not None]
    recovered = [abs(float(x["period"]) / period - 1) <= 0.01 for x in valid]
    harmonic = [
        abs(float(x["period"]) / period - 1) <= 0.01
        or abs(float(x["period"]) / (period / 2) - 1) <= 0.01
        or abs(float(x["period"]) / (period * 2) - 1) <= 0.01
        for x in valid
    ]
    alias = [abs(float(x["period"]) / ALIAS_PERIOD - 1) <= 0.02 for x in valid]
    return {
        "n": len(valid),
        "injected_period_recovered_within_1pct": sum(recovered),
        "recovery_rate_wilson_95_interval": wilson_interval(sum(recovered), len(valid)),
        "period_or_half_or_double_recovered": sum(harmonic),
        "best_period_within_2pct_of_0_19956d": sum(alias),
    }


def main() -> None:
    for path in PARTITIONS.values():
        if not path.is_file():
            raise FileNotFoundError(f"required pre-existing HATS partition is not available: {path.parent}")
    p020 = read_r_cone(PARTITIONS[7605], TARGET)
    p016 = read_r_cone(PARTITIONS[7831], CONTROL_REGION)
    primary = next((x for x in p020 if x["objectid"] == TARGET_ID), None)
    if primary is None:
        raise RuntimeError("the predeclared p020 primary did not meet the exact selection")
    controls = sorted(
        p016,
        key=lambda x: hashlib.sha256(f"ultrastronomy-p016-control-v1:{x['objectid']}".encode()).hexdigest(),
    )[:4]
    if len(controls) != 4:
        raise RuntimeError(f"expected four deterministic p016 controls, found {len(controls)}")
    sample = [("p020_alias_primary", primary), *(("p016_random_control", x) for x in controls)]
    rng = np.random.default_rng(SEED)
    source_results: list[dict[str, object]] = []

    for role, source in sample:
        t = np.asarray(source["t"], dtype=float)
        m = np.asarray(source["m"], dtype=float)
        e = np.asarray(source["e"], dtype=float)
        median = float(source["median"])
        observed = periods2.best_period(t, m)
        null_y = median + e[:, None] * rng.standard_normal((len(t), N_NULL))
        # best_periods accepts one series per row and transposes internally.
        null_out = periods2.best_periods(t, null_y.T)
        injection_cells = []
        for period in INJECT_PERIODS:
            for amp_factor in AMPLITUDE_FACTORS:
                peak_to_peak = amp_factor * float(np.median(e))
                phases = rng.uniform(0.0, 2.0 * np.pi, N_INJECT)
                noise = rng.standard_normal((len(t), N_INJECT)) * e[:, None]
                signal = (peak_to_peak / 2.0) * np.sin(
                    2.0 * np.pi * t[:, None] / period + phases[None, :]
                )
                injected = median + noise + signal
                found = periods2.best_periods(t, injected.T)
                injection_cells.append({
                    "period_days": period,
                    "peak_to_peak_amplitude_over_median_magerr": amp_factor,
                    **injection_summary(found, period),
                })
        source_results.append({
            "role": role,
            "objectid": int(source["objectid"]),
            "n_points": len(t),
            "median_magnitude": median,
            "median_magerr": float(np.median(e)),
            "time_span_days": float(np.ptp(t)),
            "observed_periods2": observed,
            "window": window_summary(t),
            "white_noise_null": summarize_searches(null_out),
            "injections": injection_cells,
        })

    evidence = {
        "plan": "studies/2026-12-05-hats-fap-alias-pilot/plan.md",
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "periods2": {"F_MIN": periods2.F_MIN, "F_MAX": periods2.F_MAX, "OVERSAMPLE": periods2.OVERSAMPLE,
                     "DAY_HALF_WIDTH": periods2.DAY_HALF_WIDTH, "F_MOON": periods2.F_MOON,
                     "MOON_HALF_WIDTH": periods2.MOON_HALF_WIDTH},
        "seed": SEED,
        "null_realizations_per_source": N_NULL,
        "injection_realizations_per_cell": N_INJECT,
        "injected_periods_days": list(INJECT_PERIODS),
        "amplitude_factors": list(AMPLITUDE_FACTORS),
        "partition_provenance": {
            str(npix): {"relative_partition": f"hats/ztf_dr24/lc/dataset/Norder=5/Dir=0/Npix={npix}/part0.snappy.parquet",
                        "bytes": path.stat().st_size, "sha256": sha256_file(path)}
            for npix, path in PARTITIONS.items()
        },
        "sources": source_results,
        "interpretation_limit": "Exploratory selected-source pilot under independent Gaussian errors; finite replicates cannot validate the historical extreme FAP tail or establish real-source variability.",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUT), "sources": len(source_results),
                      "null_fits": len(source_results) * N_NULL,
                      "injection_fits": len(source_results) * len(INJECT_PERIODS) * len(AMPLITUDE_FACTORS) * N_INJECT,
                      "result_counts": [{"role": x["role"], "objectid": x["objectid"],
                                         "null": x["white_noise_null"], "window": x["window"]}
                                        for x in source_results]}, indent=2))


if __name__ == "__main__":
    main()
