# Run 2026-12-01-opencode-v2

## Measured

- Search: version 2. Frequencies within 0.01 cycles per day of a whole number, and within 0.005 of a whole number plus or minus the lunar frequency, are left out.
- Data: ZTF public r-band light curves from IRSA; known variables from the AAVSO VSX.
- Locked rule: a period is flagged when its false-alarm probability is below 10^-5; variables catalogued without ZTF against stars not catalogued.
- Catalogued variables whose period was found (exactly, or at half or double): 3 of 12. Stars not catalogued that were flagged: 0 of 14.
- Difference: +0.250, 95% interval -0.019 to +0.532.
- Verdict: undecided.
- At 10^-3: `catalogued, found by ZTF` 4 of 5 found (2 at the exact period); `catalogued, found elsewhere` 3 of 12 found (1 at the exact period); `not catalogued` 0 of 14 flagged.
- At 10^-5: `catalogued, found by ZTF` 4 of 5 found (2 at the exact period); `catalogued, found elsewhere` 3 of 12 found (1 at the exact period); `not catalogued` 0 of 14 flagged.
- At 10^-10: `catalogued, found by ZTF` 4 of 5 found (2 at the exact period); `catalogued, found elsewhere` 3 of 12 found (1 at the exact period); `not catalogued` 0 of 14 flagged.
- At 10^-20: `catalogued, found by ZTF` 4 of 5 found (2 at the exact period); `catalogued, found elsewhere` 3 of 12 found (1 at the exact period); `not catalogued` 0 of 14 flagged.
- Stars with fewer than 50 epochs, which cannot be searched and count as not found: 0.
- Sinusoids added to real r-band light curves of background stars that were not flagged, found at the injected period, by amplitude: 0.02 mag: 1 of 14, 0.05 mag: 2 of 14, 0.1 mag: 4 of 14, 0.2 mag: 7 of 14.

## Inferred

At the level fixed before the data, the version 2 search found the catalogued period for 3 of the 12 stars catalogued without ZTF and flagged 0 of the 14 stars that no catalogue lists as variable. The difference in shares is positive but its 95% interval runs from -0.019 to +0.532, so the locked rule calls the result undecided. This sample is too small, or the difference too slight, to separate the two groups at this level.

The group whose periods came from ZTF itself was found much more often, 4 of 5. That is expected to say little about the search, because those periods were derived from ZTF data in the first place, and it is not part of the recall.

The companion version 1 run used the same seed, patches and stars. At the same level it found the same 3 of 12 catalogued-elsewhere periods and flagged 1 of 14 uncatalogued stars; version 2 flagged none. On this sample the wider mask removed the one uncatalogued flag without changing the catalogued-elsewhere count. That is a single star, not a rate, and the mask was designed partly around flags of that kind.

The injection test suggests that even fairly large sinusoidal signals were often not recovered in these background light curves: 7 of 14 at 0.2 mag and 1 of 14 at 0.02 mag. Some of the nine catalogued periods that were not found may therefore reflect the sensitivity and sampling of these light curves. That is an inference only, because the injection adds sinusoids and real variables have other shapes.

## Not verified

- The uncatalogued star ZTFDR-822206100012290, which version 1 flagged at 10^-5 near 29.47 days, was not flagged by version 2. Nothing in this run examined what it is, or whether its version 1 flag came from the star or from the observing pattern.
- No uncatalogued star was flagged by version 2 at any of the printed levels, so there is no other uncatalogued identifier to list.
- Whether the catalogued periods are correct is not checked. A catalogued period that was not found may be wrong in the catalogue, or the star may have changed.
- Why each of the nine catalogued-elsewhere periods that were not found was missed is not known. The run cannot separate too few epochs, an amplitude below the noise, a period near one day, a period inside the wider mask, a non-sinusoidal shape and a wrong catalogue value.
- The share of uncatalogued stars flagged is not a false-alarm rate. VSX is incomplete, so some of those stars may be real variables.
- The groups came out smaller than the 16 asked for: 12 catalogued elsewhere, 5 catalogued by ZTF and 14 not catalogued. Some patches had too few such stars; the cause is not known.
- Stars from the same patch share a ZTF field and its observing history and are not independent. The interval treats them as more independent than they are.
- The version 2 mask widths were chosen after six flagged uncatalogued stars of version 1 had been seen, so they are not blind. The wider mask also removes about 3.9 percent of the searched frequency range, where a real variable can no longer be found at that period.
- The injection adds sinusoids to real light curves; it does not measure sensitivity to real variable shapes such as eclipses or pulsations.
