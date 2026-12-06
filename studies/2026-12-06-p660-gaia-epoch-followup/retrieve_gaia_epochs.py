"""Retrieve only the two preregistered Gaia DR3 epoch-photometry products."""

from __future__ import annotations

import hashlib
import io
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from astroquery.gaia import Gaia

from ultrastronomy.periods2 import best_period


OUT = Path(__file__).parent / "evidence" / "gaia-epoch-summary.json"
SOURCE_IDS = {
    "A": "204632995266104448",
    "B": "204444703900016768",
}
LOCKED_PERIODS = {"A": 0.154480, "B": 0.161547}
MIN_POINTS = 50  # periods2 implementation requirement, see plan-amendment-01.md
MIN_SPAN_DAYS = 100.0


def vector(table, name: str) -> np.ndarray:
    """Read a Gaia array-valued CSV table column as a flat float vector."""
    column = np.ma.asarray(table[name])
    return np.asarray(column.filled(np.nan), dtype=float).reshape(-1)


def robust_point_scatter(values: np.ndarray) -> float:
    differences = np.diff(values)
    if not len(differences):
        return float("nan")
    center = np.median(differences)
    return float(1.4826 * np.median(np.abs(differences - center)))


def summarize_table(table, target: str) -> dict:
    # Gaia DR3 uses G-band FoV transit averaged BJD (TCB) and Vega magnitude.
    times = vector(table, "g_transit_time")
    magnitudes = vector(table, "g_transit_mag")
    if len(times) != len(magnitudes):
        raise ValueError("Gaia G time and magnitude arrays have different lengths")
    good = np.isfinite(times) & np.isfinite(magnitudes)
    times, magnitudes = times[good], magnitudes[good]
    order = np.argsort(times)
    times, magnitudes = times[order], magnitudes[order]
    source_id = str(np.asarray(table["source_id"]).reshape(-1)[0])
    result = {
        "target": target,
        "gaia_dr3_source_id": source_id,
        "g_epochs_finite": int(len(times)),
        "g_timespan_days": round(float(np.ptp(times)), 6) if len(times) else None,
        "phase_quartiles_occupied": None,
        "peak_to_peak_mag": None,
        "robust_point_to_point_scatter_mag": None,
        "period_search": "not_run",
        "period_days": None,
        "log10_fap_descriptive_only": None,
        "within_1pct_locked_ztf_period": None,
        "independent_support_criterion_met": False,
    }
    if len(times) >= 2:
        phase = ((times - times[0]) / LOCKED_PERIODS[target]) % 1.0
        result["phase_quartiles_occupied"] = int(len(np.unique(np.floor(phase * 4).astype(int))))
        result["peak_to_peak_mag"] = round(float(np.ptp(magnitudes)), 6)
        scatter = robust_point_scatter(magnitudes)
        result["robust_point_to_point_scatter_mag"] = round(scatter, 6)
    if len(times) < MIN_POINTS or np.ptp(times) < MIN_SPAN_DAYS:
        result["period_search"] = "not_run_below_frozen_minimum"
        return result
    measured = best_period(times, magnitudes)
    if measured is None:
        result["period_search"] = "periods2_returned_none"
        return result
    result["period_search"] = "periods2"
    result["period_days"] = measured["period"]
    result["log10_fap_descriptive_only"] = measured["log10_fap"]
    match = abs(measured["period"] / LOCKED_PERIODS[target] - 1) <= 0.01
    result["within_1pct_locked_ztf_period"] = bool(match)
    scatter = result["robust_point_to_point_scatter_mag"]
    result["independent_support_criterion_met"] = bool(
        match
        and result["phase_quartiles_occupied"] == 4
        and scatter is not None
        and scatter > 0
        and result["peak_to_peak_mag"] > 3 * scatter
    )
    return result


def main() -> None:
    retrieved_at = datetime.now(timezone.utc).isoformat()
    result = {
        "retrieved_at_utc": retrieved_at,
        "provider": "ESA Gaia Archive DR3 DataLink",
        "targets": [],
        "retrieval_type": "EPOCH_PHOTOMETRY",
        "raw_photometry_saved": False,
        "result": "request_failed",
        "retry": "not_attempted",
    }
    try:
        products = Gaia.load_data(
            ids=list(SOURCE_IDS.values()),
            data_release="Gaia DR3",
            data_structure="INDIVIDUAL",
            retrieval_type="EPOCH_PHOTOMETRY",
            linking_parameter="SOURCE_ID",
            valid_data=True,
            format="csv",
            dump_to_file=False,
        )
        serialized = io.StringIO()
        table_summaries = []
        for product_name in sorted(products):
            for table in products[product_name]:
                table.write(serialized, format="ascii.csv", overwrite=False)
                ids = set(map(str, np.asarray(table["source_id"]).reshape(-1))) if "source_id" in table.colnames else set()
                target = next((key for key, value in SOURCE_IDS.items() if value in ids), None)
                if target:
                    table_summaries.append(summarize_table(table, target))
        result.update({
            "result": "success",
            "product_names": sorted(products),
            "table_count": sum(len(tables) for tables in products.values()),
            "canonical_returned_tables_sha256": hashlib.sha256(serialized.getvalue().encode()).hexdigest(),
            "targets": table_summaries,
            "note": "Hash is over normalized in-memory tables; raw service responses and epoch rows were not saved.",
        })
    except Exception as exc:
        result.update({
            "failure_class": type(exc).__name__,
            "failure_detail": str(exc)[:300],
        })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
