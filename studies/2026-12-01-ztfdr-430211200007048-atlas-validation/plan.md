# Pre-Registered Independent ATLAS Validation Plan: Gaia DR3 `4409202744493607168` (`ZTFDR-430211200007048`)

- **Locked Before Data Retrieval**: `2026-12-01` (UTC)
- **Target**: Gaia DR3 `4409202744493607168` / `ZTFDR-430211200007048` (*r*) / `ZTFDR-430111200004557` (*g*)
- **J2000 Coordinates**: `RA = 240.253792 deg`, `Dec = -1.362134 deg` (`pmRA = -8.404 mas/yr`, `pmDE = +3.460 mas/yr`)
- **Blend / Dilution Note**: Steady non-variable Gaia neighbour `4409202744493606528` (`G = 17.23`, ZTF *r* `log10(FAP) = 0.000`) lies at `6.26"`, so mild flux dilution in ATLAS apertures must be evaluated alongside period recovery.
- **Fixed Request**: ATLAS Forced Photometry (`use_reduced = true`, `mjd_min = 57200.0`)
- **Target Periods**: $P = 2.679229\text{ d}$ and $2P = 5.358458\text{ d}$
- **Acceptance Rule**: Same frozen quality filters (`err == 0`, `S/N >= 5`, `dm <= 0.25`, `chi/N <= 10`) and blind `periods2` recovery within `1.0%` of $P$, $2P$, or $P/2$ with $\log_{10}\text{FAP} < -5.0$ in at least one ATLAS band.
