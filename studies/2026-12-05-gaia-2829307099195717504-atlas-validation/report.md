# ATLAS validation: Gaia DR3 2829307099195717504

**Scientific state: `unresolved`.** The pre-registered independent-support criterion was not met. The result does not establish that the ZTF period is false, and no rejection was made because sensitivity to the small expected amplitude is not conclusive.

Task [5445523](https://fallingstar-data.com/forcedphot/queue/5445523/) completed at 2026-12-05 06:08:16 UTC. The returned file has 4,677 parsed observations from MJD 57905.575364 to 61378.355831 (ATLAS geocentric UTC MJD), 650,501 bytes, SHA-256 `79a88a5ca1c07c8e7669ef6e844155b067401edce17338ea4605e4cf9c2ac7ac`. The raw result remains outside Git as `job5445523.txt` under the configured ATLAS data directory.

The plan fixed a target period of 48.764953 d and required a blind `periods2` result with at least 50 clean points, nominal `log10(FAP) < -3`, and a match within 1% of P, P/2, or 2P in either band. The clean sets were o: 2,386 points, median `dm=0.018` mag, median `mag5sig=18.92`, reduced chi-square median 6.054; and c: 986 points, median `dm=0.030` mag, median `mag5sig=19.53`, reduced chi-square median 5.194. Both bands have substantial temporal coverage, but the high reduced chi-square indicates excess scatter beyond the listed per-point errors.

Blind results did not recover the target period. The strongest o-band peak was 1.328665 d (`log10(FAP)=-14.016`; after 5-MAD clipping, 1.328834 d, `-17.749`). The c-band peak was 0.244632 d (`-2.929`); after clipping it was 19.469551 d (`-1.305`). None matches 48.764953 d or its allowed harmonics. The targeted two-harmonic fit at P had modeled amplitude 0.0066 mag in o and 0.0143 mag in c; at 2P it was 0.0145 and 0.0214 mag. The HATS reference has 703 clean r epochs, a 5–95% magnitude range of 0.0685 mag, and a weighted two-harmonic amplitude at P of 0.0229 mag. This comparison suggests the expected periodic component is small relative to ATLAS residual scatter; no cadence-preserving injection/recovery was performed, so detection sensitivity has not been demonstrated well enough to reject the ZTF candidate.

The candidate remains scientifically `unresolved`; its catalogue novelty remains `not_found_in_searched_catalogues` only within the recorded completed searches, and external registration remains `not_registered_in_vsx_simbad`. No discovery or catalogue submission is claimed. The possible Gaia neighbour at 23.567 arcsec recorded in the committed plan remains part of source-attribution review.

Reproduce the ATLAS reduction with the task file outside the repository:

```bash
ULTRA_ATLAS_FILE=/path/to/atlas/job5445523.txt systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run python studies/2026-12-05-gaia-2829307099195717504-atlas-validation/reproduce.py
```

The target-specific pre-request plan is `plan.md`; quality, period, manifest, plot, and initial-state evidence are stored beside this report. A process deviation is separately recorded: the committed pre-request plan was not accompanied by the analysis script or candidate history; these were committed before the result was analyzed, but necessarily after the request.
