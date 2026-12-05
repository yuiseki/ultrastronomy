# ATLAS validation: Gaia DR3 2828937044813337216

**Scientific state: `independently_supported` under the pre-registered criterion.** This is evidence for a repeatable period in an independent survey, not a discovery declaration or external registration.

Task [5445522](https://fallingstar-data.com/forcedphot/queue/5445522/) completed at 2026-12-05 06:08:16 UTC. The returned file has 4,921 parsed observations from MJD 57905.565122 to 61378.355831 (ATLAS geocentric UTC MJD), 684,417 bytes, SHA-256 `9c30391f42701bf71aa2bc81ec36610035bcca8a6e2ae734ab5b9197a3daf784`. The raw result remains outside Git as `job5445522.txt` in the configured ATLAS data directory.

The committed plan fixed P = 1.623919 d and required at least 50 clean epochs in a band, blind `periods2` nominal `log10(FAP) < -3`, and a match within 1% of P, P/2, or 2P. In o, 2,187 points passed the primary quality cut (median `dm=0.014` mag, median `mag5sig=18.86`, median reduced chi-square 7.668). Its blind best period was 1.624109 d (`log10(FAP)=-4.400`), an exact match to P within the period matcher. A 5-MAD sensitivity run gave 1.624107 d (`log10(FAP)=-13.910`). The o-band bootstrap of 80 resamples had median period 1.624053 d and standard deviation 0.0006545 d; this is a sensitivity diagnostic, not a calibrated confidence interval.

The c-band primary clean set had 985 points (median `dm=0.024` mag, median `mag5sig=19.52`, median reduced chi-square 6.346). Its blind peak was 0.146932 d (`log10(FAP)=-3.036`) and did not match P; after 5-MAD clipping the peak was 1.624185 d (`-3.959`) and did match. The pre-registered criterion requires a pass in either band, so the clean o-band result is sufficient for independent support; the c-band disagreement is retained as a limitation. The HATS reference has 713 clean r epochs, a 5–95% magnitude range of 0.1162 mag, and a weighted two-harmonic amplitude at P of 0.0407 mag. ATLAS's targeted two-harmonic o fit gives 0.0251 mag at P. The Gaia-neighbour assessment and the crowding figures are those in the plan; no image-level deblending was performed.

The source's novelty state remains `not_found_in_searched_catalogues` within the searches recorded by p251; external registration remains `not_registered_in_vsx_simbad`. No VSX submission or acceptance is recorded. Human review remains appropriate before any public claim.

Reproduce using the task file outside the repository:

```bash
ULTRA_ATLAS_FILE=/path/to/atlas/job5445522.txt systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run python studies/2026-12-05-gaia-2828937044813337216-atlas-validation/reproduce.py
```

The target-specific pre-request plan is `plan.md`. Quality, period, manifest, plot, and candidate-state evidence are stored beside this report. A process deviation is separately recorded: the committed pre-request plan was not accompanied by the analysis script or candidate history; these were committed before the result was analyzed, but necessarily after the request.
