"""Judging whether a Gaia DR4 best frequency is a scanning-law alias.

- Baseline (`alias_baseline`): the uniform precession-comb exclusion of
  `studies/2026-12-07-gaia-dr4-poc/analyze.py`: within 0.002 d^-1 of (m 5.8 + n)/365.25,
  |m| <= 6, |n| <= 10. It covers every frequency from 0.01 to 0.1247 d^-1.
- S (`alias_s`): a comb frequency is accepted when the source's own Gaia scan-angle and
  systematics diagnostics (`SpuriousSignal`) are quiet; off the comb nothing changes.

Evaluated in `studies/2026-12-07-gaia-dr4-alias-judgement/`. Not used by any rule until that
study adopts it.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

COMB_TOL = 0.002
F_PREC = 5.8
YEAR = 365.25
COMB = [(m * F_PREC + n) / YEAR for m in range(-6, 7) for n in range(-10, 11) if (m * F_PREC + n) / YEAR > 0]


def on_comb(f: float) -> bool:
    return any(abs(f - fc) <= COMB_TOL for fc in COMB)


def alias_baseline(f: float) -> bool:
    return on_comb(f)


@dataclass(frozen=True)
class SRule:
    sig24_max: float
    corr_max: float
    astro_sig35_max: float
    missing_astro_ok: bool = False

    def __post_init__(self) -> None:
        if min(self.sig24_max, self.corr_max, self.astro_sig35_max) < 0:
            raise ValueError("thresholds must be non-negative")

    def accepts(self, diag: dict | None) -> bool:
        """True when every diagnostic is present and quiet (a missing astrometric one passes if allowed)."""
        if not diag:
            return False
        v = [diag.get(k) for k in ("phot_g_scanangle_sig24", "phot_g_corr_ipd", "phot_g_corr_exf", "astro_scanangle_sig35")]
        if v[3] is None and self.missing_astro_ok:
            v[3] = 0.0
        if any(x is None for x in v):
            return False
        return v[0] <= self.sig24_max and abs(v[1]) <= self.corr_max and abs(v[2]) <= self.corr_max and v[3] <= self.astro_sig35_max

    def as_dict(self) -> dict:
        return asdict(self)


def alias_s(f: float, diag: dict | None, rule: SRule) -> bool:
    """Alias under S: on the comb and the diagnostics are not quiet."""
    return on_comb(f) and not rule.accepts(diag)
