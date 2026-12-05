import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reproduce import extract_aperture_flux


def test_extract_aperture_uses_fixed_3x3_and_border_background():
    flux = np.full((4, 11, 11), 100.0)
    error = np.ones_like(flux)
    for i, source_level in enumerate((10.0, 20.0, 30.0, 40.0)):
        flux[i, 4:7, 4:7] += source_level
    quality = np.array([0, 0, 1, 0])
    time = np.array([1.0, 2.0, 3.0, 4.0])

    result = extract_aperture_flux(time, flux, error, quality, col=5, row=5)

    assert result["time"].tolist() == [1.0, 2.0, 4.0]
    assert result["flux"].tolist() == [90.0, 180.0, 360.0]
    assert result["quality_rejected"] == 1
    assert result["nonpositive_rejected"] == 0


def test_extract_aperture_rejects_nonfinite_and_nonpositive_flux():
    flux = np.full((4, 11, 11), 100.0)
    error = np.ones_like(flux)
    flux[0, 4:7, 4:7] = 99.0
    flux[1, 4:7, 4:7] = 101.0
    flux[2, 4:7, 4:7] = np.nan
    flux[3, 4:7, 4:7] += 10.0
    result = extract_aperture_flux(np.arange(4.0), flux, error, np.zeros(4), col=5, row=5)

    assert result["time"].tolist() == [1.0, 3.0]
    assert result["flux"].tolist() == [9.0, 90.0]
    assert result["nonpositive_rejected"] == 1
    assert result["nonfinite_rejected"] == 1
