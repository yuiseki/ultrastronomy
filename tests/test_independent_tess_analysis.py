import numpy as np

from ultrastronomy.independent_validation import (
    fit_frequency_amplitudes,
    inject_sinusoid_after_linear_detrend,
)


def test_fit_frequency_amplitudes_removes_linear_trend_and_recovers_amplitude():
    time = np.linspace(0, 10, 500)
    signal = 3.0 + 0.2 * time + 0.75 * np.sin(2 * np.pi * time / 0.317774 + 0.4)
    amplitudes = fit_frequency_amplitudes(time, signal[:, None, None], 1 / 0.317774)
    assert amplitudes.shape == (1, 1)
    assert amplitudes[0, 0] == pytest.approx(0.75, rel=1e-10)


def test_injection_removes_linear_trend_and_uses_fixed_semi_amplitude():
    time = np.linspace(0, 20, 300)
    signal = 15.0 + 0.04 * time + 0.02 * np.cos(time)
    injected = inject_sinusoid_after_linear_detrend(time, signal, 0.317774, 0.11, 0.37)
    expected = (signal - np.polyval(np.polyfit(time, signal, 1), time)
                + 0.11 * np.sin(2 * np.pi * (time - time.mean()) / 0.317774 + 0.37))
    np.testing.assert_allclose(injected, expected, atol=1e-12)


import pytest
