#!/usr/bin/env python3
"""Run the conditional, fixed-amplitude TESS sensitivity injection."""
from __future__ import annotations

import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from astropy.io import fits

from ultrastronomy import data_paths, periods2
from ultrastronomy.hats_store import query_by_id_lc
from ultrastronomy.independent_validation import inject_sinusoid_after_linear_detrend

ROOT = Path(__file__).parent
ANALYSIS = ROOT / "evidence" / "analysis.json"
RETRIEVAL = ROOT / "evidence" / "retrieval.json"
OUT = ROOT / "evidence" / "injection.json"
OBJECT_ID = 415215400005173
PERIOD_DAYS = 0.317774
PHASE_RADIANS = 0.37  # fixed once for this single injection; no phase search


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"Refusing to overwrite injection evidence: {OUT}")
    analysis = json.loads(ANALYSIS.read_text(encoding="utf-8"))
    if all(x["period_screen_pass"] for x in analysis["sectors"]):
        raise SystemExit("Conditional injection not required: all selected sectors passed")
    partition = data_paths.hats_partition("lc", 5, 10000, 10239)
    row = query_by_id_lc(
        partition, [OBJECT_ID], until_hmjd=61041, catflags_mask=(1 << 63) - 1
    ).get(OBJECT_ID)
    if not row or row["filterid"] != 2:
        raise SystemExit("Could not retrieve the pre-registered clean HATS r-band series")
    ztf = np.asarray(row["rows"], dtype=float)
    t_ztf, mag_ztf, _ = ztf.T
    x_ztf = t_ztf - t_ztf.mean()
    omega = 2 * np.pi / PERIOD_DAYS
    ztf_design = np.column_stack((np.ones(len(x_ztf)), x_ztf,
                                  np.sin(omega * x_ztf), np.cos(omega * x_ztf)))
    ztf_coefficients = np.linalg.lstsq(ztf_design, mag_ztf, rcond=None)[0]
    semi_amplitude = float(np.hypot(ztf_coefficients[2], ztf_coefficients[3]))

    retrieval = json.loads(RETRIEVAL.read_text(encoding="utf-8"))
    data_dir = data_paths.data_dir()
    results = []
    for sector_result in analysis["sectors"]:
        sector = int(sector_result["sector"])
        item = next(x for x in retrieval["tess_cutouts"] if int(x["sector"]) == sector)
        path = data_dir / item["local_path_relative_to_ultra_data_dir"]
        with ZipFile(path) as archive:
            with archive.open(archive.namelist()[0]) as raw, fits.open(raw, memmap=False) as hdus:
                table = hdus[1].data
                time = np.asarray(table["TIME"], dtype=float)
                cube = np.asarray(table["FLUX"], dtype=float)
                quality = np.asarray(table["QUALITY"], dtype=np.int64)
                x0, x1, y0, y1 = sector_result["aperture_pixel_bounds_zero_based_inclusive"]
                aperture = np.nansum(cube[:, y0:y1 + 1, x0:x1 + 1], axis=(1, 2))
                good = (quality == 0) & np.isfinite(time) & np.isfinite(aperture) & (aperture > 0)
                t = time[good]
                mags = -2.5 * np.log10(aperture[good])
                injected = inject_sinusoid_after_linear_detrend(
                    t, mags, PERIOD_DAYS, semi_amplitude, PHASE_RADIANS
                )
                best = periods2.best_period(t, injected)
                period = None if best is None else float(best["period"])
                relative_match = None if period is None else min(
                    abs(period / candidate - 1) for candidate in
                    (PERIOD_DAYS, PERIOD_DAYS / 2, PERIOD_DAYS * 2)
                )
                results.append({
                    "sector": sector,
                    "valid_cadences": int(good.sum()),
                    "recovered_period_search": best,
                    "recovered_relative_match": relative_match,
                    "recovered_within_one_percent": bool(relative_match is not None and relative_match <= 0.01),
                    "amplitude_injected_mag_semi_amplitude": semi_amplitude,
                })
    result = {
        "target_ztf_id": "ZTFDR-415215400005173",
        "injection_amplitude_source": "358 HATS r epochs with catflags == 0 before HMJD 61041",
        "ztf_r_clean_epoch_count": int(len(ztf)),
        "ztf_r_fixed_period_semi_amplitude_mag": semi_amplitude,
        "injected_period_days": PERIOD_DAYS,
        "fixed_phase_radians": PHASE_RADIANS,
        "single_phase_only": True,
        "detrending": "remove per-sector linear offset and trend from instrumental aperture magnitudes, then add sinusoid",
        "no_tess_pixel_dilution_applied": True,
        "period_algorithm": "ultrastronomy.periods2.best_period unchanged",
        "sectors": results,
        "interpretation": "A successful injection indicates algorithmic recoverability at the injected undiluted amplitude, not detection in the unmodified TESS data. A failed injection is inconclusive because only one fixed phase was tested.",
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
