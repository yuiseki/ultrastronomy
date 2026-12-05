# ZTFDR-841206200001299: TESS Sector 14 follow-up

**Result: inconclusive.** The candidate remains `unresolved`, and its novelty remains `insufficiently_checked`.

## Retrieval and preregistered analysis

The one preregistered MAST TESSCut request succeeded (HTTP 200, 3,127,940 bytes; SHA-256 `aa57bce55615ba5d942fbd3c5c92e2a006cc789f3ff21445f485556c4a1c4a74`). The raw FITS ZIP is stored outside Git. Sector 14, camera 4 / CCD 3 provided 1,237 quality-zero cadences across 26.813 days at 0.020813-day median cadence. The fixed 3×3 aperture retained 1,237 cadences.

The frozen 0.1–10 d Lomb–Scargle search gave a full-range maximum at 0.997453 d (power 0.38445), outside the ±2% interval around the ZTF r-band period of 1.544043 d. The strongest peak inside that interval was 1.533801 d (power 0.01901). Baseline and cadence-count requirements passed; the period recurrence criterion failed. No TESS FAP is interpreted as calibrated significance.

At the fixed ZTF frequency, the central 5×5 amplitude-weighted centroid was (5.998, 6.005), 0.43 pixels from the WCS target at (5.585, 5.693), within the 1.5-pixel limit. The central-to-outer median amplitude ratio was 1.005, below the required 2.0. Central and outer phase resultants were 0.999970 and 0.999968. The localization rule failed.

## Interpretation and limits

The same approximately 0.997453-day full-range peak appears in the p553 and p555 Sector 14 cutouts. This points to a shared time-series component, but these cutouts do not distinguish an instrumental or field-wide systematic from another cause. The TESS pixel scale also does not identify the variable source uniquely. No injection/recovery test measured sensitivity to this candidate's amplitude. Therefore this result cannot reject the ZTF candidate, but it also provides no independent support for its 1.544-day signal.

The candidate's ZTF g-band period is close to the r-band period, but its recorded log10(FAP) is only −1.466. The all-catalogue VizieR inventory is incomplete, so novelty is unverified and ATLAS remains ineligible under the existing gate. This study does not change novelty or external-registration status.

## Reproduction

The fixed request and analysis are in `retrieve.py` and `analyze.py`. Metadata and computed results are in `evidence/retrieval.json` and `evidence/analysis.json`; raw pixels remain outside Git. See the frozen criteria in `plan.md` and the [MAST TESSCut documentation](https://mast.stsci.edu/tesscut/docs/getting_started.html).
