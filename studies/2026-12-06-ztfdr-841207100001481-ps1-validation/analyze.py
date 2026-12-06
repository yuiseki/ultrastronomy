#!/usr/bin/env python3
"""Apply the frozen PS1 counterpart and fixed-frequency test in plan.md."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np
from ultrastronomy.data_paths import data_dir

ROOT = Path(__file__).parent
RAW = (data_dir() / "panstarrs/p553-detection.json")
OUT = ROOT / "evidence" / "analysis.json"
RA, DEC = 144.2073364, 69.1180801
OBJID = 190941442073612429
PERIODS = (0.740389, 0.3701945, 1.480778)
PERIODS_WITH_CONTROLS = tuple(p * factor for p in PERIODS for factor in (1.0, 0.99, 1.01))
FILTERS = {1: "g", 2: "r", 3: "i", 4: "z", 5: "y"}
N_PERM = 10_000
SEED = 553


def model_fit(times: np.ndarray, mags: np.ndarray, errors: np.ndarray, period: float) -> dict[str, float]:
    weights = 1.0 / np.maximum(errors, 1e-4) ** 2
    mean = float(np.sum(weights * mags) / np.sum(weights))
    chi_const = float(np.sum(weights * (mags - mean) ** 2))
    angle = 2.0 * math.pi * times / period
    design = np.column_stack((np.ones(len(times)), np.cos(angle), np.sin(angle), np.cos(2 * angle), np.sin(2 * angle)))
    weighted_design = design / errors[:, None]
    beta = np.linalg.lstsq(weighted_design, mags / errors, rcond=None)[0]
    residual = (mags - design @ beta) / errors
    chi_model = float(residual @ residual)
    grid = np.linspace(0.0, period, 500, endpoint=False)
    angle_grid = 2.0 * math.pi * grid / period
    grid_design = np.column_stack((np.ones(len(grid)), np.cos(angle_grid), np.sin(angle_grid), np.cos(2 * angle_grid), np.sin(2 * angle_grid)))
    model_range = grid_design @ beta
    return {
        "delta_chi2": max(0.0, chi_const - chi_model),
        "chi2_constant": chi_const,
        "chi2_model": chi_model,
        "amplitude_range_mag": float(np.ptp(model_range)),
    }


def statistic(by_filter: dict[str, dict[str, np.ndarray]], periods: tuple[float, ...]) -> tuple[float, int]:
    deltas = []
    for data in by_filter.values():
        if len(data["time"]) < 8:
            continue
        deltas.append([model_fit(data["time"], data["mag"], data["err"], p)["delta_chi2"] for p in periods])
    if not deltas:
        return 0.0, -1
    totals = np.sum(np.asarray(deltas), axis=0)
    index = int(np.argmax(totals))
    return float(totals[index]), index


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"Refusing to overwrite analysis: {OUT}")
    raw = RAW.read_bytes()
    raw_sha = hashlib.sha256(raw).hexdigest()
    payload = json.loads(raw)
    names = [column["name"] for column in payload["info"]]
    by_filter_rows: dict[str, list[tuple[float, float, float]]] = {}
    excluded = {"wrong_objid": 0, "position_gt_1arcsec": 0, "invalid_or_low_snr": 0}
    for row in payload.get("data", []):
        record = dict(zip(names, row))
        if int(record.get("objID") or -1) != OBJID:
            excluded["wrong_objid"] += 1
            continue
        try:
            ra, dec = float(record["ra"]), float(record["dec"])
            separation = 3600.0 * math.hypot((ra - RA) * math.cos(math.radians(DEC)), dec - DEC)
        except (KeyError, TypeError, ValueError):
            excluded["invalid_or_low_snr"] += 1
            continue
        if separation > 1.0:
            excluded["position_gt_1arcsec"] += 1
            continue
        try:
            band = FILTERS[int(record["filterID"])]
            time = float(record["obsTime"])
            flux, flux_err = float(record["psfFlux"]), float(record["psfFluxErr"])
        except (KeyError, TypeError, ValueError):
            excluded["invalid_or_low_snr"] += 1
            continue
        if not (math.isfinite(time) and math.isfinite(flux) and math.isfinite(flux_err) and flux > 0 and flux_err > 0 and flux / flux_err >= 5):
            excluded["invalid_or_low_snr"] += 1
            continue
        mag = -2.5 * math.log10(flux / 3631.0)
        mag_err = (2.5 / math.log(10.0)) * flux_err / flux
        by_filter_rows.setdefault(band, []).append((time, mag, mag_err))

    by_filter: dict[str, dict[str, np.ndarray]] = {}
    filter_results: dict[str, dict[str, object]] = {}
    for band, rows in sorted(by_filter_rows.items()):
        arr = np.asarray(rows, dtype=float)
        order = np.argsort(arr[:, 0])
        arr = arr[order]
        times, mags, errors = arr.T
        by_filter[band] = {"time": times, "mag": mags, "err": errors}
        fits = [model_fit(times, mags, errors, p) for p in PERIODS_WITH_CONTROLS] if len(rows) >= 8 else []
        filter_results[band] = {
            "n": int(len(rows)),
            "time_span_days": float(np.ptp(times)) if len(times) > 1 else 0.0,
            "median_error_mag": float(np.median(errors)),
            "median_mag": float(np.median(mags)),
            "period_fits": [
                {"period_days": period, **fit} for period, fit in zip(PERIODS_WITH_CONTROLS, fits)
            ],
        }

    observed, best_index = statistic(by_filter, PERIODS_WITH_CONTROLS)
    target_indices = (0, 3, 6)
    control_indices = (1, 2, 4, 5, 7, 8)
    delta_by_index = []
    for index in range(len(PERIODS_WITH_CONTROLS)):
        total = 0.0
        for data in by_filter.values():
            if len(data["time"]) >= 8:
                total += model_fit(data["time"], data["mag"], data["err"], PERIODS_WITH_CONTROLS[index])["delta_chi2"]
        delta_by_index.append(total)
    max_target = max(delta_by_index[i] for i in target_indices)
    max_control = max(delta_by_index[i] for i in control_indices)

    rng = np.random.default_rng(SEED)
    perm_exceed = 0
    perm_stats: list[dict[str, np.ndarray]] = []
    for data in by_filter.values():
        if len(data["time"]) < 8:
            continue
        err = data["err"]
        weighted_mean = float(np.sum(data["mag"] / err**2) / np.sum(1.0 / err**2))
        standardized = (data["mag"] - weighted_mean) / err
        perm_stats.append({"data": data, "err": err, "mean": weighted_mean, "standardized": standardized})
    for _ in range(N_PERM):
        permuted: dict[str, dict[str, np.ndarray]] = {}
        for band, item in zip([b for b in sorted(by_filter) if len(by_filter[b]["time"]) >= 8], perm_stats):
            data = item["data"]
            fake = dict(data)
            fake["mag"] = item["mean"] + rng.permutation(item["standardized"]) * item["err"]
            permuted[band] = fake
        stat, _ = statistic(permuted, PERIODS_WITH_CONTROLS)
        if stat >= observed:
            perm_exceed += 1
    empirical_tail = (perm_exceed + 1) / (N_PERM + 1)
    n_total = sum(int(item["n"]) for item in filter_results.values())
    max_filter_n = max((int(item["n"]) for item in filter_results.values()), default=0)
    best_period = PERIODS_WITH_CONTROLS[best_index] if best_index >= 0 else None
    best_is_locked = best_index in target_indices
    positive = n_total >= 20 and max_filter_n >= 15 and best_is_locked and max_target > max_control and empirical_tail <= 0.01
    result = {
        "target": "Gaia DR3 1070861103535409280",
        "ztf_object": "ZTFDR-841207100001481",
        "ps1_objid": str(OBJID),
        "raw_sha256": raw_sha,
        "api_rows": len(payload.get("data", [])),
        "retained_rows": n_total,
        "excluded_rows": excluded,
        "filters": filter_results,
        "fixed_periods_days": list(PERIODS),
        "periods_and_controls_days": list(PERIODS_WITH_CONTROLS),
        "combined_delta_chi2_by_period": delta_by_index,
        "max_locked_family_delta_chi2": max_target,
        "max_neighbor_control_delta_chi2": max_control,
        "best_period_days": best_period,
        "permutation_replicates": N_PERM,
        "permutation_seed": SEED,
        "permutation_exceedances": perm_exceed,
        "empirical_tail_probability": empirical_tail,
        "exchangeability_limit": "Within-filter shuffled standardized residuals keep observation times and errors fixed but do not preserve time-correlated calibration errors.",
        "predeclared_period_test_passed": bool(positive),
        "interpretation": "A pass is exploratory recurring PS1 flux at the matched counterpart and still requires a separately frozen confirmatory test; a failure does not reject without sensitivity evidence.",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "filters"}, indent=2, sort_keys=True))
    print(json.dumps({band: {k: v for k, v in value.items() if k != "period_fits"} for band, value in filter_results.items()}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
