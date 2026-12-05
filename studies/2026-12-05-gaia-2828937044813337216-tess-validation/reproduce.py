"""Reproduce the frozen two-sector TESS validation for Gaia DR3 2828937044813337216."""

from __future__ import annotations

import json
import argparse
from pathlib import Path

import numpy as np

from ultrastronomy import periods, periods2

TARGET_RA_DEG = 344.4611745505937
TARGET_DEC_DEG = 16.55432276507111
PERIOD_DAYS = 1.623919


def extract_aperture_flux(time, flux_cube, error_cube, quality, *, col: int, row: int):
    """Apply the preregistered 3x3 aperture and border-median subtraction."""
    time = np.asarray(time, dtype=float)
    flux_cube = np.asarray(flux_cube, dtype=float)
    error_cube = np.asarray(error_cube, dtype=float)
    quality = np.asarray(quality)
    if flux_cube.ndim != 3 or flux_cube.shape[1:] != (11, 11):
        raise ValueError("expected an (n, 11, 11) flux cube")
    if error_cube.shape != flux_cube.shape or len(time) != len(flux_cube) or len(quality) != len(time):
        raise ValueError("time, flux, error, and quality dimensions do not agree")
    if not (1 <= col <= 9 and 1 <= row <= 9):
        raise ValueError("central 3x3 aperture must fit inside the 11x11 cutout")

    aperture = (slice(row - 1, row + 2), slice(col - 1, col + 2))
    border_mask = np.ones((11, 11), dtype=bool)
    border_mask[1:10, 1:10] = False
    aperture_flux = np.sum(flux_cube[:, aperture[0], aperture[1]], axis=(1, 2))
    background = 9.0 * np.median(flux_cube[:, border_mask], axis=1)
    flux = aperture_flux - background
    aperture_error = np.sqrt(np.sum(error_cube[:, aperture[0], aperture[1]] ** 2, axis=(1, 2)))
    border_error = np.median(error_cube[:, border_mask], axis=1)
    error = np.sqrt(aperture_error**2 + (9.0 * border_error) ** 2)

    finite = np.isfinite(time) & np.isfinite(flux) & np.isfinite(error)
    quality_ok = quality == 0
    positive = (flux > 0) & (error > 0)
    valid = finite & quality_ok & positive
    return {
        "time": time[valid],
        "flux": flux[valid],
        "error": error[valid],
        "quality_rejected": int(np.count_nonzero(finite & ~quality_ok)),
        "nonfinite_rejected": int(np.count_nonzero(~finite)),
        "nonpositive_rejected": int(np.count_nonzero(finite & quality_ok & ~positive)),
        "input_rows": int(len(time)),
    }


def analyse_sector(path: Path, sector: int):
    from astropy.coordinates import SkyCoord
    from astropy.io import fits
    from astropy.wcs import WCS
    import astropy.units as u

    target = SkyCoord(ra=TARGET_RA_DEG * u.deg, dec=TARGET_DEC_DEG * u.deg)
    with fits.open(path, memmap=True) as hdus:
        pixels = hdus["PIXELS"].data
        wcs = WCS(hdus["APERTURE"].header)
        x, y = wcs.world_to_pixel(target)
        col, row = int(round(float(x))), int(round(float(y)))
        result = extract_aperture_flux(
            pixels["TIME"], pixels["FLUX"], pixels["FLUX_ERR"], pixels["QUALITY"],
            col=col, row=row,
        )
        primary_header = hdus[0].header
        pixel_header = hdus["PIXELS"].header
        metadata = {
            "sector": sector,
            "filename": path.name,
            "pixel_xy_zero_based": [float(x), float(y)],
            "nearest_pixel_xy_zero_based": [col, row],
            "pixel_offset": float(np.hypot(x - col, y - row)),
            "btjd_start": float(primary_header["TSTART"]),
            "btjd_stop": float(primary_header["TSTOP"]),
            "cadence_days": float(pixel_header["TIMEDEL"]),
            "quality_bitmask": int(pixel_header.get("1CRV5P", 0)),
        }

    t = result["time"]
    rel_mag = -2.5 * np.log10(result["flux"] / np.median(result["flux"]))
    period_result = periods2.best_period(t, rel_mag) if len(t) >= 50 else None
    baseline = float(np.ptp(t)) if len(t) else 0.0
    recovered = None
    if period_result:
        recovered = periods.match(period_result["period"], PERIOD_DAYS)
    metadata.update({
        "retained_points": int(len(t)),
        "time_start_btjd": float(np.min(t)) if len(t) else None,
        "time_stop_btjd": float(np.max(t)) if len(t) else None,
        "baseline_days": baseline,
        "cycles_at_ztf_period": baseline / PERIOD_DAYS,
        "relative_magnitude_rms": float(np.std(rel_mag, ddof=1)) if len(t) > 1 else None,
        "median_relative_flux_error": float(np.median(result["error"] / result["flux"])) if len(t) else None,
        "rejections": {k: result[k] for k in ("quality_rejected", "nonfinite_rejected", "nonpositive_rejected")},
        "period_search": period_result,
        "period_match": recovered,
        "meets_minimum_points": len(t) >= 50,
        "meets_baseline": baseline >= 5 * PERIOD_DAYS,
        "meets_fixed_signal": bool(
            period_result and recovered != "none" and period_result["log10_fap"] < -3
        ),
    })
    return metadata, t, rel_mag


def main(data_root: Path):
    results = []
    combined_t, combined_mag = [], []
    for sector in (56, 83):
        path = next(data_root.glob(f"tess-s{sector:04d}-*.fits"))
        metadata, t, mag = analyse_sector(path, sector)
        results.append(metadata)
        combined_t.extend(t.tolist())
        combined_mag.extend(mag.tolist())
        if sector == 56:
            sector_series = {56: (t.copy(), mag.copy())}
        else:
            sector_series[sector] = (t.copy(), mag.copy())
    order = np.argsort(combined_t)
    ct = np.asarray(combined_t)[order]
    cm = np.asarray(combined_mag)[order]
    combined = periods2.best_period(ct, cm) if len(ct) >= 50 else None
    output = {
        "candidate_id": "ZTFDR-598204100004979",
        "gaia_dr3_id": "2828937044813337216",
        "fixed_ztf_period_days": PERIOD_DAYS,
        "sectors": results,
        "combined": combined,
        "independent_support_criterion_met": all(
            r["meets_minimum_points"] and r["meets_baseline"] and r["meets_fixed_signal"]
            for r in results
        ),
        "interpretation": "TESS independent periodicity check only; not a novelty or classification claim.",
    }
    destination = Path(__file__).parent / "evidence" / "tess-period-results.json"
    destination.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(8, 6), constrained_layout=True)
    for ax, sector in zip(axes, (56, 83)):
        t, mag = sector_series[sector]
        phase = ((t - t.min()) / PERIOD_DAYS) % 1
        ax.scatter(phase, mag, s=3, alpha=0.45, rasterized=True)
        ax.set(title=f"TESS sector {sector}: fixed ZTF period {PERIOD_DAYS:.6f} d",
               xlabel="Phase", ylabel="Relative magnitude (mag)")
        ax.invert_yaxis()
    fig.savefig(Path(__file__).parent / "evidence" / "sector-phase-folded.png", dpi=160)
    plt.close(fig)
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, required=True, help="directory holding the two planned FITS cutouts")
    main(parser.parse_args().data_dir)
