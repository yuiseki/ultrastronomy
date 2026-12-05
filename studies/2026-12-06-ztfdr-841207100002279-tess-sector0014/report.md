# ZTFDR-841207100002279: TESS Sector 14 follow-up

**Result: inconclusive; the frozen independent-period and localization criteria did not both pass.** The candidate remains `unresolved`, and its novelty remains `insufficiently_checked`.

## Retrieval and frozen analysis

The one predeclared MAST TESSCut request succeeded (HTTP 200, 3,127,940 bytes; SHA-256 `eacca8008ac6f1b4854e7cf2279a2f9b347687586dd8ef3ae7ec548769399dfc`). The raw FITS ZIP is stored outside Git. Sector 14, camera 4 / CCD 3 provided 1,237 quality-zero cadences in a 26.813-day baseline at 0.020813-day median cadence. The fixed 3×3 aperture retained 1,237 cadences.

The ZTF periods were 0.365814 d in r and 0.365802 d in g. Under the preregistered TESS 0.1–10 d search, the full-range maximum was 0.997453 d (power 0.36414), outside the required ±2% window. The strongest peak inside the locked window was 0.373015 d (power 0.001270). Baseline and cadence-count requirements passed; period recurrence did not. No periodogram FAP is interpreted as calibrated significance.

The preselected-frequency pixel centroid was (4.987, 6.039), 0.65 pixels from the WCS target at (5.376, 5.525), inside the 1.5-pixel limit. However, the central-to-outer median amplitude ratio was 1.0046, below the required 2.0. The central and outer phase resultants were 0.9856 and 0.9993, respectively. The localization rule failed, so this result does not identify a TESS modulation at the candidate source.

## Interpretation and limits

Both independent criteria failed. The shared approximately 0.99745-day full-range peak is also present in the nearby p553 Sector 14 analysis, but these two cutouts alone do not identify whether that feature is instrumental, field-wide astrophysical signal, or another common mode. The candidate's TESS pixels are coarse and source attribution is unresolved. No injection/recovery experiment established sensitivity at the ZTF amplitude. Therefore the result is inconclusive, not a rejection of the ZTF candidate.

This follow-up does not establish novelty, alter external-registration state, or authorize an ATLAS request. The p555 discovery record remains the source of the ZTF two-band signal; this plan tests only its independent Sector 14 recurrence and localization.

## Reproduction

The fixed request and analysis are in `retrieve.py` and `analyze.py`. Their metadata and computed result are `evidence/retrieval.json` and `evidence/analysis.json`; raw pixels remain outside Git. See the frozen criteria in `plan.md` and the [MAST TESSCut documentation](https://mast.stsci.edu/tesscut/docs/getting_started.html).
