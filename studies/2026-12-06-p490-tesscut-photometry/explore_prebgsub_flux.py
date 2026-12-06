#!/usr/bin/env python3
"""Post-data exploratory rerun using the SPOC background-subtracted FLUX."""

from __future__ import annotations

import hashlib
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from astropy.io import fits
from astropy.timeseries import LombScargle
from astropy.wcs import WCS

from analyze import savgol_trend
from ultrastronomy.data_paths import data_dir


ROOT = Path(__file__).parent
RAW = (data_dir() / "tesscut/p490-sector0019-11px.zip")
OUT = ROOT / "evidence" / "exploratory-prebgsub-analysis.json"
RA_DEG, DEC_DEG = 71.2705841, 43.6400909
REFERENCE_PERIOD_D = 0.740463


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"Refusing to overwrite exploratory result: {OUT}")
    raw_bytes = RAW.read_bytes()
    raw_hash = hashlib.sha256(raw_bytes).hexdigest()
    with ZipFile(BytesIO(raw_bytes)) as archive:
        fits_names = [name for name in archive.namelist() if name.lower().endswith(".fits")]
        if len(fits_names) != 1:
            raise SystemExit(f"Expected one FITS file, got {len(fits_names)}")
        with fits.open(BytesIO(archive.read(fits_names[0])), memmap=False) as hdus:
            table = hdus[1].data
            header = hdus[1].header
            required = {"TIME", "FLUX", "FLUX_ERR", "QUALITY", "FLUX_BKG"}
            if not required.issubset(set(table.names or [])):
                raise SystemExit("Missing one or more frozen input columns")

            wcs = WCS(naxis=2)
            wcs.wcs.ctype = [header["1CTYP5"], header["2CTYP5"]]
            wcs.wcs.crpix = [header["1CRPX5"], header["2CRPX5"]]
            wcs.wcs.crval = [header["1CRVL5"], header["2CRVL5"]]
            wcs.wcs.cdelt = [header["1CDLT5"], header["2CDLT5"]]
            wcs.wcs.pc = [
                [header["11PC5"], header["12PC5"]],
                [header["21PC5"], header["22PC5"]],
            ]
            x_float, y_float = wcs.all_world2pix([[RA_DEG, DEC_DEG]], 0)[0]
            x, y = int(np.rint(x_float)), int(np.rint(y_float))
            if not (1 <= x <= 9 and 1 <= y <= 9):
                raise SystemExit("Target pixel too close to cutout edge")

            flux_cube = np.asarray(table["FLUX"], dtype=float)
            error_cube = np.asarray(table["FLUX_ERR"], dtype=float)
            aperture = flux_cube[:, y - 1 : y + 2, x - 1 : x + 2]
            aperture_flux = np.nansum(aperture, axis=(1, 2))
            aperture_error = np.sqrt(
                np.nansum(error_cube[:, y - 1 : y + 2, x - 1 : x + 2] ** 2, axis=(1, 2))
            )
            times = np.asarray(table["TIME"], dtype=float)
            quality = np.asarray(table["QUALITY"], dtype=np.int64)
            good = (
                (quality == 0)
                & np.isfinite(times)
                & np.isfinite(aperture_flux)
                & np.isfinite(aperture_error)
            )
            t, f = times[good], aperture_flux[good]
            order = np.argsort(t)
            t, f = t[order], f[order]
            cadence = float(np.median(np.diff(t)))
            window = int(np.floor(5.0 / cadence))
            if window % 2 == 0:
                window -= 1
            segment_ids = np.cumsum(np.r_[0, np.diff(t) > 0.5])
            out_t: list[np.ndarray] = []
            out_f: list[np.ndarray] = []
            segment_counts: list[int] = []
            for sid in np.unique(segment_ids):
                idx = np.flatnonzero(segment_ids == sid)
                segment_counts.append(int(len(idx)))
                if len(idx) < window:
                    continue
                trend = savgol_trend(f[idx], window, polyorder=2)
                if np.any(~np.isfinite(trend)) or np.any(trend == 0):
                    continue
                out_t.append(t[idx])
                out_f.append(f[idx] / trend - 1)
            if not out_t:
                raise SystemExit("No segment usable under frozen detrending")
            fit_t, fit_f = np.concatenate(out_t), np.concatenate(out_f)
            freq, power = LombScargle(fit_t, fit_f).autopower(
                minimum_frequency=0.1,
                maximum_frequency=10.0,
                samples_per_peak=5,
                normalization="standard",
            )
            periods = 1 / freq
            full_idx = int(np.argmax(power))
            lo, hi = REFERENCE_PERIOD_D * 0.98, REFERENCE_PERIOD_D * 1.02
            in_band = (periods >= lo) & (periods <= hi)
            band_idxs = np.flatnonzero(in_band)
            band_idx = int(band_idxs[np.argmax(power[in_band])])
            output = {
                "status": "exploratory_post_data_reanalysis",
                "candidate_state_changed": False,
                "target": "Gaia DR3 204779784365334528",
                "raw_zip_sha256": raw_hash,
                "sector": int(header["SECTOR"]),
                "backapp": header.get("BACKAPP"),
                "flux_bkg_zero_fraction": float(
                    np.mean(np.asarray(table["FLUX_BKG"]) == 0)
                ),
                "aperture": {
                    "target_xy_zero_based_float": [float(x_float), float(y_float)],
                    "target_xy_zero_based_nearest": [x, y],
                    "shape": "3x3 square",
                    "background_operation": "none; FLUX is already background-subtracted",
                    "median_aperture_flux": float(np.nanmedian(aperture_flux[good])),
                    "aperture_flux_p05_p95": [
                        float(z) for z in np.nanpercentile(aperture_flux[good], [5, 95])
                    ],
                },
                "quality_zero_finite_cadences": int(np.count_nonzero(good)),
                "analysis_cadences": int(len(fit_t)),
                "baseline_days": float(fit_t.max() - fit_t.min()),
                "segment_good_cadences": segment_counts,
                "median_cadence_days": cadence,
                "savgol_window_samples": window,
                "period_range_days": [0.1, 10.0],
                "target_period_interval_days": [lo, hi],
                "strongest_full_range_peak": {
                    "period_days": float(periods[full_idx]),
                    "power": float(power[full_idx]),
                },
                "strongest_peak_in_target_interval": {
                    "period_days": float(periods[band_idx]),
                    "power": float(power[band_idx]),
                },
                "false_alarm_probability_interpreted": False,
                "interpretation": "Exploratory sector-only result; does not validate source attribution, novelty or registration.",
            }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps(output, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
