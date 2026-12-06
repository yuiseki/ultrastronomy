# Exploratory TESS Sector 19 cross-cutout phase comparison

## Result

At the fixed, previously selected period of 2.6347872213352788 d, the three 11x11 TESSCut cutouts (all Sector 19, Camera 1 / CCD 2) show closely aligned fitted phases in both the target-centered 5x5 pixels and the outer pixels. Each has 1,124 quality-zero cadences. The result is descriptive; no new period search or FAP calculation was performed.

| Cutout | Center 5x5 mean phase (rad) | Outer mean phase (rad) | Outer phase resultant | Outer pixels |
|---|---:|---:|---:|---:|
| p489 | 2.6044 | 2.6073 | 0.99965 | 96 |
| p490 | 2.5931 | 2.5975 | 0.99943 | 96 |
| p492 | 2.5936 | 2.5683 | 0.99212 | 96 |

The wrapped pairwise outer-region phase differences were 0.0099 rad (p489−p490), 0.0391 rad (p489−p492), and 0.0292 rad (p490−p492). Center-region differences ranged from −0.0005 to 0.0113 rad. The fit procedure, target coordinates, FITS member names, and verified source ZIP hashes are in [`evidence/results.json`](evidence/results.json).

## Interpretation and limits

The matching phases add to the prior finding that the 2.634787 d response is spatially broad in each cutout. Together, these observations are consistent with a shared time-locked component across the three fields, which weakens use of that TESS feature as separate target-specific corroboration. They do not identify whether the cause is detector behavior, background/scattered light, or another common signal. No uncertainty model, independent null sample, or phase-mismatch threshold was specified, and the period was selected after the candidate outcomes were seen; therefore no significance or cause is claimed.

The original ZTF candidates p489, p490, and p492 remain scientifically `unresolved`; catalogue novelty remains `insufficiently_checked`. This post-hoc comparison does not change any candidate, ATLAS queue, external-registration, or human-action state. No raw TESS data were copied into Git and no external request was made.

Reproduce under the repository resource limits with:

```sh
ULTRA_DATA_DIR="$HOME/Workspaces/tmp/_datasets/ultrastronomy" systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run python studies/2026-12-06-tess-s19-cross-cutout-phase/compare_phase.py
```
