#!/usr/bin/env python3
"""Compare fixed-period phase summaries across existing TESS S19 cutouts."""
from __future__ import annotations

import hashlib
import json
import math
import os
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
DATA_ROOT = Path(os.environ.get("ULTRA_DATA_DIR", str(Path.home() / "Workspaces" / "tmp" / "_datasets" / "ultrastronomy"))) / "tesscut"
PERIOD_D = 2.6347872213352788
GAP_D = 0.5
TREND_D = 5.0
MIN_CADENCES = 1000
TARGETS = {
    "p489": ("204768441352883968", 70.8016205, 44.0513535),
    "p490": ("204779784365334528", 71.2705841, 43.6400909),
    "p492": ("204904574637476096", 71.6894608, 44.7305565),
}


def quadratic_trend(t: np.ndarray, values: np.ndarray, window: int) -> np.ndarray:
    half = window // 2
    trend = np.empty(len(values), dtype=float)
    for i in range(len(values)):
        start = min(max(i - half, 0), len(values) - window)
        idx = np.arange(start, start + window)
        x = t[idx] - t[i]
        design = np.column_stack((np.ones(window), x, x * x))
        trend[i] = np.linalg.lstsq(design, values[idx], rcond=None)[0][0]
    return trend


def circmean(phases: np.ndarray) -> tuple[float | None, float | None]:
    phases = phases[np.isfinite(phases)]
    if phases.size == 0:
        return None, None
    z = np.mean(np.exp(1j * phases))
    return float(np.angle(z)), float(abs(z))


def analyze(label: str, source_id: str, ra: float, dec: float) -> dict[str, object]:
    raw_path = DATA_ROOT / f"{label}-sector0019-11px.zip"
    if not raw_path.is_file():
        raise FileNotFoundError(f"existing local TESSCut ZIP is absent: {label}")
    manifest_path = ROOT / "studies" / f"2026-12-06-{label}-tesscut-followup" / "evidence" / "retrieval.json"
    if label == "p490":
        manifest_path = ROOT / "studies" / "2026-12-06-p490-tesscut-photometry" / "evidence" / "retrieval.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    digest = hashlib.sha256(raw_path.read_bytes()).hexdigest()
    if digest != manifest["response_sha256"]:
        raise ValueError(f"{label}: ZIP digest does not match its retrieval manifest")

    with ZipFile(raw_path) as archive:
        fits_members = [name for name in archive.namelist() if name.lower().endswith(".fits")]
        if len(fits_members) != 1:
            raise ValueError(f"{label}: expected one FITS member, found {len(fits_members)}")
        with fits.open(BytesIO(archive.read(fits_members[0])), memmap=False) as hdus:
            table = hdus[1].data
            times0 = np.asarray(table["TIME"], dtype=float)
            quality0 = np.asarray(table["QUALITY"], dtype=np.int64)
            cube0 = np.asarray(table["FLUX"], dtype=float)
            good_time = np.isfinite(times0) & (quality0 == 0)
            times, cube = times0[good_time], cube0[good_time]
            order = np.argsort(times)
            times, cube = times[order], cube[order]
            cadence = float(np.median(np.diff(times)))
            window = int(math.floor(TREND_D / cadence))
            if window % 2 == 0:
                window -= 1
            if window < 3 or len(times) < MIN_CADENCES:
                raise ValueError(f"{label}: insufficient valid cadences or invalid trend window")

            wcs = WCS(hdus["APERTURE"].header)
            tx, ty = wcs.world_to_pixel_values(ra, dec)
            ix, iy = int(np.rint(tx)), int(np.rint(ty))
            ny, nx = cube.shape[1:]
            segment_ids = np.cumsum(np.r_[0, np.diff(times) > GAP_D])
            residual = np.full_like(cube, np.nan, dtype=float)
            for sid in np.unique(segment_ids):
                idx = np.flatnonzero(segment_ids == sid)
                if len(idx) < window:
                    continue
                for py in range(ny):
                    for px in range(nx):
                        vals = cube[idx, py, px]
                        good = np.isfinite(vals)
                        if np.count_nonzero(good) < window:
                            continue
                        filled = vals.copy()
                        if not np.all(good):
                            filled[~good] = np.interp(np.flatnonzero(~good), np.flatnonzero(good), filled[good])
                        residual[idx, py, px] = vals - quadratic_trend(times[idx], filled, window)

            theta = (2 * np.pi / PERIOD_D) * times
            phase = np.full((ny, nx), np.nan)
            yy, xx = np.mgrid[:ny, :nx]
            center_mask = (np.abs(xx - ix) <= 2) & (np.abs(yy - iy) <= 2)
            outer_mask = ~center_mask
            for py in range(ny):
                for px in range(nx):
                    y = residual[:, py, px]
                    valid = np.isfinite(y)
                    if np.count_nonzero(valid) < MIN_CADENCES:
                        continue
                    design = np.column_stack((np.ones(valid.sum()), np.sin(theta[valid]), np.cos(theta[valid])))
                    _, sine, cosine = np.linalg.lstsq(design, y[valid], rcond=None)[0]
                    phase[py, px] = np.arctan2(cosine, sine)
            center_phases = phase[center_mask]
            outer_phases = phase[outer_mask]
            center_mean, center_resultant = circmean(center_phases)
            outer_mean, outer_resultant = circmean(outer_phases)
            return {
                "gaia_dr3_source_id": source_id,
                "zip_sha256": digest,
                "fits_member": fits_members[0],
                "sector": int(hdus[0].header.get("SECTOR", -1)),
                "camera": int(hdus[0].header.get("CAMERA", -1)),
                "ccd": int(hdus[0].header.get("CCD", -1)),
                "quality_zero_cadences": int(len(times)),
                "center5x5_phase_mean_rad": center_mean,
                "center5x5_phase_resultant": center_resultant,
                "center5x5_pixels_used": int(np.isfinite(center_phases).sum()),
                "outer_phase_mean_rad": outer_mean,
                "outer_phase_resultant": outer_resultant,
                "outer_pixels_used": int(np.isfinite(outer_phases).sum()),
            }


def main() -> None:
    targets = {label: analyze(label, *target) for label, target in TARGETS.items()}
    pairwise = {}
    labels = list(TARGETS)
    for region in ("center5x5", "outer"):
        for i, left in enumerate(labels):
            for right in labels[i + 1:]:
                a = targets[left][f"{region}_phase_mean_rad"]
                b = targets[right][f"{region}_phase_mean_rad"]
                if a is not None and b is not None:
                    pairwise[f"{region}:{left}-{right}"] = float(np.angle(np.exp(1j * (a - b))))
                else:
                    pairwise[f"{region}:{left}-{right}"] = None
    result = {
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "analysis_mode": "exploratory_post_hoc",
        "fixed_period_days": PERIOD_D,
        "detrending": "five-day local quadratic, split at gaps >0.5 d",
        "fit": "unweighted sine/cosine/intercept at fixed period; no period search or FAP",
        "targets": targets,
        "wrapped_pairwise_phase_difference_rad": pairwise,
        "interpretation_limit": "Descriptive phases only; no null model, no physical cause identified, no candidate state transitions.",
    }
    out = STUDY / "evidence" / "results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
