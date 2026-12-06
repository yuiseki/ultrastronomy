#!/usr/bin/env python3
"""Analyze the two preselected TESSCut sectors using the frozen plan."""
from __future__ import annotations

import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS

from ultrastronomy import data_paths, periods2
from ultrastronomy.independent_validation import amplitude_localization, fit_frequency_amplitudes

ROOT = Path(__file__).parent
RETRIEVAL = ROOT / "evidence" / "retrieval.json"
OUT = ROOT / "evidence" / "analysis.json"
PERIOD_DAYS = 4.430529
GAIA_SOURCE_ID = "204707384100581888"
VSX_NEIGHBOR_GAIA_SOURCE_ID = "204707452820081408"


def analyze_sector(sector: int, path: Path, ra: float, dec: float) -> dict:
    with ZipFile(path) as archive:
        with archive.open(archive.namelist()[0]) as raw, fits.open(raw, memmap=False) as hdus:
            table = hdus[1].data
            time = np.asarray(table["TIME"], dtype=float)
            cube = np.asarray(table["FLUX"], dtype=float)
            quality = np.asarray(table["QUALITY"], dtype=np.int64)
            pixel_x, pixel_y = WCS(hdus[2].header).all_world2pix([[ra, dec]], 0)[0]
            wcs = WCS(hdus[2].header)
            ix, iy = int(np.rint(pixel_x)), int(np.rint(pixel_y))
            ys = slice(max(0, iy - 1), min(cube.shape[1], iy + 2))
            xs = slice(max(0, ix - 1), min(cube.shape[2], ix + 2))
            aperture = np.nansum(cube[:, ys, xs], axis=(1, 2))
            good = (quality == 0) & np.isfinite(time) & np.isfinite(aperture) & (aperture > 0)
            t = time[good]
            magnitudes = -2.5 * np.log10(aperture[good])
            best = periods2.best_period(t, magnitudes)
            period = None if best is None else float(best["period"])
            relative_match = None if period is None else min(
                abs(period / value - 1.0) for value in (PERIOD_DAYS, PERIOD_DAYS / 2, PERIOD_DAYS * 2)
            )
            image_good = np.isfinite(time) & (quality == 0)
            amplitudes = fit_frequency_amplitudes(
                time[image_good], cube[image_good], 1.0 / PERIOD_DAYS
            )
            localization = amplitude_localization(amplitudes, pixel_x, pixel_y)
            return {
                "sector": sector,
                "time_system": "BTJD (days)",
                "tstart": float(hdus[1].header["TSTART"]),
                "tstop": float(hdus[1].header["TSTOP"]),
                "baseline_days": float(np.ptp(t)) if t.size else None,
                "quality_zero_cadence_count": int(image_good.sum()),
                "valid_positive_aperture_cadence_count": int(good.sum()),
                "target_pixel_x_zero_based": float(pixel_x),
                "target_pixel_y_zero_based": float(pixel_y),
                "aperture_pixel_bounds_zero_based_inclusive": [
                    int(xs.start), int(xs.stop - 1), int(ys.start), int(ys.stop - 1)
                ],
                "period_search": best,
                "period_relative_match_to_ztf_or_harmonic": relative_match,
                "period_screen_pass": bool(
                    best is not None and good.sum() >= 200 and relative_match <= 0.01
                ),
                "spatial_screen": localization | {
                    "centroid_pass": localization["centroid_distance_px"] is not None
                    and localization["centroid_distance_px"] <= 1.5,
                    "central_to_outer_pass": localization["central5x5_to_outer_median_ratio"] is not None
                    and localization["central5x5_to_outer_median_ratio"] >= 2.0,
                    "screen_pass": localization["centroid_distance_px"] is not None
                    and localization["centroid_distance_px"] <= 1.5
                    and localization["central5x5_to_outer_median_ratio"] is not None
                    and localization["central5x5_to_outer_median_ratio"] >= 2.0,
                },
            }


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"Refusing to overwrite analysis evidence: {OUT}")
    retrieval = json.loads(RETRIEVAL.read_text(encoding="utf-8"))
    data_dir = data_paths.data_dir()
    neighbor = next(
        (row for row in retrieval["gaia_query"].get("matches", [])
         if row.get("source_id") == VSX_NEIGHBOR_GAIA_SOURCE_ID), None
    )
    sectors = []
    for item in retrieval["tess_cutouts"]:
        if item.get("result") != "saved_outside_git":
            continue
        sector = analyze_sector(
            int(item["sector"]),
            data_dir / item["local_path_relative_to_ultra_data_dir"],
            float(retrieval["ra_deg"]),
            float(retrieval["dec_deg"]),
        )
        if neighbor and neighbor.get("ra") and neighbor.get("dec"):
            path = data_dir / item["local_path_relative_to_ultra_data_dir"]
            with ZipFile(path) as archive, archive.open(archive.namelist()[0]) as raw, fits.open(raw, memmap=False) as hdus:
                wcs = WCS(hdus[2].header)
                neighbor_x, neighbor_y = wcs.all_world2pix(
                    [[float(neighbor["ra"]), float(neighbor["dec"])]], 0
                )[0]
            loc = sector["spatial_screen"]
            if loc["centroid_x"] is not None:
                target_distance = float(np.hypot(loc["centroid_x"] - sector["target_pixel_x_zero_based"],
                                                 loc["centroid_y"] - sector["target_pixel_y_zero_based"]))
                neighbor_distance = float(np.hypot(loc["centroid_x"] - neighbor_x,
                                                   loc["centroid_y"] - neighbor_y))
            else:
                target_distance = neighbor_distance = None
            loc["vsx_neighbor_pixel_x_zero_based"] = float(neighbor_x)
            loc["vsx_neighbor_pixel_y_zero_based"] = float(neighbor_y)
            loc["centroid_distance_to_target_px"] = target_distance
            loc["centroid_distance_to_vsx_neighbor_px"] = neighbor_distance
            loc["target_closer_by_at_least_0_5px"] = bool(
                target_distance is not None and neighbor_distance is not None
                and neighbor_distance - target_distance >= 0.5
            )
            loc["screen_pass"] = bool(loc["screen_pass"] and loc["target_closer_by_at_least_0_5px"])
        else:
            sector["spatial_screen"]["neighbor_position_available"] = False
            sector["spatial_screen"]["screen_pass"] = False
        sectors.append(sector)
    nearest = retrieval["gaia_query"]["matches"][0] if retrieval["gaia_query"].get("matches") else None
    result = {
        "target_ztf_id": retrieval["target_ztf_id"],
        "gaia_counterpart": nearest,
        "gaia_source_id": GAIA_SOURCE_ID,
        "gaia_variable_flag_is_prior_classification": bool(
            nearest and nearest.get("source_id") == GAIA_SOURCE_ID
            and nearest.get("phot_variable_flag") == "VARIABLE"
        ),
        "raw_data_paths": [
            item["local_path_relative_to_ultra_data_dir"]
            for item in retrieval["tess_cutouts"] if item.get("result") == "saved_outside_git"
        ],
        "sectors": sectors,
        "period_screen_pass_all_selected_sectors": bool(sectors) and all(
            sector["period_screen_pass"] for sector in sectors
        ),
        "spatial_screen_pass_any_selected_sector": any(
            sector["spatial_screen"]["screen_pass"] for sector in sectors
        ),
        "vsx_neighbor_gaia_source_id": VSX_NEIGHBOR_GAIA_SOURCE_ID,
        "vsx_neighbor_gaia_position_available": bool(neighbor and neighbor.get("ra") and neighbor.get("dec")),
        "novelty_assessment": "insufficiently_checked; unrestricted VizieR search incomplete; no unknown-object claim",
        "fap_interpretation": "periods2 FAP is reported descriptively; this analysis does not calibrate it for TESS",
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "gaia_source_id": result["gaia_source_id"],
        "gaia_variable_flag_is_prior_classification": result["gaia_variable_flag_is_prior_classification"],
        "period_screen_pass_all_selected_sectors": result["period_screen_pass_all_selected_sectors"],
        "spatial_screen_pass_any_selected_sector": result["spatial_screen_pass_any_selected_sector"],
        "sectors": result["sectors"],
        "evidence": str(OUT),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
