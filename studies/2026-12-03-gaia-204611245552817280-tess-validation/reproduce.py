#!/usr/bin/env python3
"""TESSCut FFI follow-up for Gaia DR3 204611245552817280, per the locked plan."""
from __future__ import annotations

import hashlib
import io
import json
import math
import os
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from astropy.io import fits
from ultrastronomy import data_paths, periods2

STUDY = Path(__file__).resolve().parent
EVIDENCE = STUDY / "evidence"
EVIDENCE.mkdir(parents=True, exist_ok=True)
RA = 72.1984253
DEC = 43.8194542
TIC = "367542434"
GAIA = "204611245552817280"
EXPECTED_PERIOD = 0.768371
ROOT = data_paths.data_dir() / "tesscut" / f"tic{TIC}"
BASE = "https://mast.stsci.edu/tesscut/api/v0.1"
UA = "ultrastronomy/1.0 (https://github.com/yuiseki/ultrastronomy)"


def get(url: str, timeout: int = 180) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status}: {url}")
        return response.read()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def matching_period(period: float) -> tuple[bool, str | None, float | None]:
    options = [(EXPECTED_PERIOD, "P"), (EXPECTED_PERIOD / 2, "P/2"), (EXPECTED_PERIOD * 2, "2P")]
    reference, label = min(options, key=lambda pair: abs(period / pair[0] - 1))
    delta = abs(period / reference - 1)
    return delta <= 0.01, label if delta <= 0.01 else None, delta


def sector_result(fits_path: Path, sector: str) -> dict:
    with fits.open(fits_path, memmap=False) as hdul:
        pix = hdul["PIXELS"].data
        names = {name.upper(): name for name in pix.names}
        time = np.asarray(pix[names["TIME"]], dtype=float)
        flux = np.asarray(pix[names["FLUX"]], dtype=float)
        quality = np.asarray(pix[names["QUALITY"]], dtype=np.int64)
        if flux.ndim != 3 or flux.shape[1:] != (5, 5):
            raise RuntimeError(f"Unexpected FLUX cube shape {flux.shape} in Sector {sector}")
        aperture = flux[:, 1:4, 1:4].sum(axis=(1, 2))
        border = np.concatenate((flux[:, 0, :], flux[:, 4, :], flux[:, 1:4, 0], flux[:, 1:4, 4]), axis=1)
        background = 9.0 * np.nanmedian(border, axis=1)
        net = aperture - background
        good = (quality == 0) & np.isfinite(time) & np.isfinite(net) & (net > 0)
        time, net = time[good], net[good]
    if len(time) < 100:
        return {"sector": sector, "n_valid": int(len(time)), "searched": False,
                "reason": "fewer_than_100_valid_cadences", "fits_sha256": sha256(fits_path)}
    relative = net / np.median(net) - 1.0
    centered = time - np.mean(time)
    trend = np.polyval(np.polyfit(centered, relative, 2), centered)
    residual = relative - trend
    result = periods2.best_period(time, residual)
    if result is None:
        return {"sector": sector, "n_valid": int(len(time)), "searched": False,
                "reason": "period_search_returned_none", "fits_sha256": sha256(fits_path)}
    is_match, harmonic, relative_delta = matching_period(float(result["period"]))
    return {
        "sector": sector, "n_valid": int(len(time)), "time_span_days": float(np.ptp(time)),
        "period": result["period"], "log10_fap": result["log10_fap"],
        "matches_ztf_period_within_1pct": is_match, "harmonic": harmonic,
        "relative_period_delta": relative_delta, "fits_sha256": sha256(fits_path),
    }


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    sector_url = f"{BASE}/sector?" + urllib.parse.urlencode({"ra": RA, "dec": DEC})
    sectors_body = get(sector_url, timeout=60)
    sectors_json = json.loads(sectors_body)
    entries = sectors_json.get("results", [])
    sectors = sorted({str(int(row["sector"])) for row in entries}, key=int)
    if not sectors:
        output = {"target": {"gaia_dr3": GAIA, "tic": TIC, "ra": RA, "dec": DEC},
                  "sector_query_url": sector_url, "sectors": [], "outcome": "no_tesscut_sectors"}
        (EVIDENCE / "tess-validation.json").write_text(json.dumps(output, indent=2) + "\n")
        print(json.dumps(output, indent=2))
        return
    results = []
    for sector in sectors:
        params = urllib.parse.urlencode({"ra": RA, "dec": DEC, "x": 5, "y": 5,
                                         "units": "px", "sector": int(sector)})
        cutout_url = f"{BASE}/astrocut?{params}"
        archive = get(cutout_url, timeout=300)
        zip_path = ROOT / f"sector-{int(sector):04d}.zip"
        zip_path.write_bytes(archive)
        with zipfile.ZipFile(io.BytesIO(archive)) as zf:
            fits_names = [name for name in zf.namelist() if name.lower().endswith((".fits", ".fits.gz"))]
            if len(fits_names) != 1:
                results.append({"sector": sector, "searched": False,
                                "reason": f"expected_one_fits_file_got_{len(fits_names)}",
                                "zip_sha256": sha256(zip_path)})
                continue
            fits_path = ROOT / f"sector-{int(sector):04d}.fits"
            fits_path.write_bytes(zf.read(fits_names[0]))
        row = sector_result(fits_path, sector)
        row["zip_sha256"] = sha256(zip_path)
        results.append(row)
    searched = [r for r in results if r.get("searched", True) and r.get("n_valid", 0) >= 100]
    m = len(searched)
    cutoff = math.log10(0.01 / m) if m else None
    matching = [r for r in searched if r.get("matches_ztf_period_within_1pct") and r.get("log10_fap", 0) < cutoff]
    outcome = "independently_supported" if len(matching) >= 2 else "unresolved"
    output = {
        "target": {"gaia_dr3": GAIA, "tic": TIC, "ra_j2000_deg": RA, "dec_j2000_deg": DEC,
                   "ztf_r_period_days": EXPECTED_PERIOD},
        "data_product": "TESS SPOC FFIs via MAST TESSCut Astrocut TPF",
        "sector_query_url": sector_url, "available_sectors": sectors,
        "minimum_cadences_per_sector": 100, "sectors_tested_m": m,
        "log10_fap_cutoff_per_sector": cutoff,
        "rule": "blind periods2 period matches P or P/2 or 2P within 1%, FAP<0.01/m in at least two sectors",
        "results": results, "matching_sectors": [r["sector"] for r in matching],
        "outcome": outcome, "completed_at": datetime.now(timezone.utc).isoformat(),
    }
    (EVIDENCE / "tess-validation.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
