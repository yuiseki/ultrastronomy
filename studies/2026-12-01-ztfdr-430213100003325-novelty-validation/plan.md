# Deep Validation Plan: Top Zero-Prior Candidate `Gaia DR3 4408609661049194368` (`ZTFDR-430213100003325`)

- **Date**: `2026-12-01`
- **Origin Patch**: `studies/2026-12-01-hats-n5-7831-p006/` (`hats-n5-7831-p006`)
- **Target**: `ZTFDR-430213100003325` (*r*) / `ZTFDR-430113100002355` (*g*) / `Gaia DR3 4408609661049194368`
- **Purpose**: Perform full zero-prior verification, ZTF `catflags == 0` multi-band/seasonal/comparison-star analysis, real archival finding-chart inspection, and anonymous independent-archive checks (Pan-STARRS1 DR2) before queueing human-approved ATLAS Forced Photometry (`HUMAN_QUEUE.md`) for potential first-slot VSX candidacy.

## Planned Verification Steps
1. **Astrometry & Cross-IDs**: Propagate Gaia DR3 Epoch 2016.0 (`245.35910016, +0.81250794`, `pmRA=-8.674, pmDE=+3.061 mas/yr`) to J2000.0; collect all aliases (Gaia DR3/DR2, TIC, 2MASS, AllWISE, PS1 DR2, SDSS DR16, Bailer-Jones distances).
2. **Unrestricted Prior-Literature Check**: Live VSX (`60"`, `180"`, `360"` sanity + all aliases), SIMBAD (`15"`, `60"` + all aliases), VizieR targeted variability catalogues + unrestricted `5"` all-catalogue inventory, arXiv/OpenAlex APIs, and web search (`site:ui.adsabs.harvard.edu`). Confirm Arévalo et al. (2026) classified this star strictly as `nonvar-star`.
3. **ZTF DR24 `catflags == 0` Photometry & Stability**:
   - Recompute `periods2` on `r` and `g`; compare `P/2`, `P`, and `2P` morphology and harmonic fits.
   - Analyze seasonal amplitude and phase stability (2018–2025) to distinguish rotational starspot modulation (`ROT`/`BY`) from strictly stationary geometric eclipsing/ellipsoidal variation (`EW`/`ELL`).
   - Test 5 nearby same-field comparison stars (`r = 16.0–16.8`) at `P = 0.663738 d`.
4. **Anonymous Independent Archives**: Fetch Pan-STARRS1 DR2 individual epoch detections from MAST (anonymous) and inspect scatter/period consistency; record sensitivity limits honestly.
5. **Visual Inspection**: Generate and inspect original 2-cycle bright-up phase-folded plots, seasonal stability plots, and a real archival finding chart (DESI Legacy Surveys DR10 `3'×3'` + Pan-STARRS1 `gri` `1'×1'`).
6. **Candidate State & Queue**: Keep state `unresolved` until independent non-ZTF time-series photometry recovers `P`; if all checks pass, append a high-priority ATLAS Forced Photometry request (`HQ-002`) to `HUMAN_QUEUE.md`.
