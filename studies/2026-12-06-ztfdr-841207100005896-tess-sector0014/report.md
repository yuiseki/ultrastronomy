# ZTFDR-841207100005896: exploratory TESS Sector 14 check

**Result: inconclusive; no independent support established.** The object's scientific state remains `unresolved`, novelty remains `insufficiently_checked`, and external registration remains `not_submitted`. The source is not a discovery claim.

## Retrieval

The one preregistered MAST TESSCut request succeeded (HTTP 200, 3,127,940 bytes; SHA-256 `bb366ebae904a17bd32fcabbc389d8f5b4cd81841b25c73e3ff27fb40bc25a12`). The raw FITS ZIP remains outside Git. Sector 14 camera 4 / CCD 3 supplied 1,237 quality-zero cadences over 26.813 days at a median cadence of 0.020813 days. The fixed 3×3 aperture retained 1,237 cadences.

## Frozen analysis outcome

The full 0.5–30 day Lomb–Scargle maximum after a full-sector linear detrend was at **14.1585 d**, not within ±2% of the ZTF r-band period **20.036863 d**. At the fixed ZTF frequency, the fitted aperture relative-flux semi-amplitude was 0.174. The amplitude-weighted centroid was 0.344 pixels from the WCS target, but the central-to-outer median pixel-amplitude ratio was only **1.036**, below the predeclared 2.0 localization criterion. Thus both predeclared screens failed: the period screen and the full localization screen. No Lomb–Scargle FAP is interpreted as calibrated significance.

## Interpretation and limits

The centroid alone lies near the target, but the central-pixel amplitude contrast is weak. The TESS pixel series therefore does not localize the measured modulation to the target. The 20-day period spans only about 1.3 cycles in this sector, and the selection followed examination of a nearby candidate's Sector 14 data, so this test is exploratory rather than blind confirmation. No injection/recovery test established sensitivity; the result cannot reject the ZTF candidate. TESS's coarse pixels also cannot uniquely attribute variability to a Gaia source.

The original ZTF record remains unchanged. Novelty is still incomplete because the unrestricted VizieR all-catalogue search did not finish; the ATLAS gate remains closed. No novelty, queue, or registration state was advanced.

## Reproduction and provenance

The frozen plan is in [`plan.md`](plan.md), request metadata and SHA-256 in [`evidence/retrieval.json`](evidence/retrieval.json), and derived measurements in [`evidence/analysis.json`](evidence/analysis.json). Recompute with `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run python studies/2026-12-06-ztfdr-841207100005896-tess-sector0014/analyze.py`. The raw archive is at `/Workspaces/tmp/_datasets/ultrastronomy/tesscut/p599-sector0014-11px.zip` and is not part of the repository.
