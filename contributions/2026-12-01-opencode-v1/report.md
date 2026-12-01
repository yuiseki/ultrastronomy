# Run 2026-12-01-opencode-v1

## Measured

- Data: ZTF public r-band light curves from IRSA; known variables from the AAVSO VSX.
- Locked rule: a period is flagged when its false-alarm probability is below 10^-5; variables catalogued without ZTF against stars not catalogued.
- Catalogued variables whose period was found (exactly, or at half or double): 3 of 12. Stars not catalogued that were flagged: 1 of 14.
- Difference: +0.179, 95% interval -0.113 to +0.467.
- Verdict: undecided.
- At 10^-3: `catalogued, found by ZTF` 4 of 5 found (2 at the exact period); `catalogued, found elsewhere` 3 of 12 found (1 at the exact period); `not catalogued` 2 of 14 flagged.
- At 10^-5: `catalogued, found by ZTF` 4 of 5 found (2 at the exact period); `catalogued, found elsewhere` 3 of 12 found (1 at the exact period); `not catalogued` 1 of 14 flagged.
- At 10^-10: `catalogued, found by ZTF` 4 of 5 found (2 at the exact period); `catalogued, found elsewhere` 3 of 12 found (1 at the exact period); `not catalogued` 0 of 14 flagged.
- At 10^-20: `catalogued, found by ZTF` 4 of 5 found (2 at the exact period); `catalogued, found elsewhere` 3 of 12 found (1 at the exact period); `not catalogued` 0 of 14 flagged.
- Stars with fewer than 50 epochs, which cannot be searched and count as not found: 0.
- Sinusoids added to real r-band light curves of background stars that were not flagged, found at the injected period, by amplitude: 0.02 mag: 1 of 13, 0.05 mag: 2 of 13, 0.1 mag: 4 of 13, 0.2 mag: 6 of 13.

## Inferred

At the level fixed before the data, the search found the catalogued period for 3 of the 12 stars catalogued without ZTF and flagged 1 of the 14 stars that no catalogue lists as variable. The difference in shares is positive but its 95% interval runs from -0.113 to +0.467, so the locked rule calls the result undecided. This sample is too small, or the difference too slight, to separate the two groups at this level.

The group whose periods came from ZTF itself was found much more often, 4 of 5. That is expected to say little about the search, because those periods were derived from ZTF data in the first place, and it is not part of the recall.

Moving the level from 10^-5 to 10^-3 adds no catalogued-elsewhere stars in this sample, still 3 of 12, and raises the flagged share of uncatalogued stars from 1 to 2 of 14. At 10^-10 and 10^-20 the uncatalogued flags fall to zero and the catalogued-elsewhere count stays at 3 of 12.

The injection test suggests that even fairly large sinusoidal signals were often not recovered in these background light curves: 6 of 13 at 0.2 mag and 1 of 13 at 0.02 mag. Some of the nine catalogued periods that were not found may therefore reflect the sensitivity and sampling of these light curves. That is an inference only, because the injection adds sinusoids and real variables have other shapes.

## Not verified

- The uncatalogued star ZTFDR-822206100012290 was flagged at 10^-5 with a period near 29.47 days. Nothing in this run examined it. It could be an unlisted variable, a catalogued variable outside the search radius, or a constant star with a systematic; the run cannot tell which.
- Whether the catalogued periods are correct is not checked. A catalogued period that was not found may be wrong in the catalogue, or the star may have changed.
- Why each of the nine catalogued-elsewhere periods that were not found was missed is not known. The run cannot separate too few epochs, an amplitude below the noise, a period near one day, a non-sinusoidal shape and a wrong catalogue value.
- The share of uncatalogued stars flagged is not a false-alarm rate. VSX is incomplete, so some of those stars may be real variables.
- The groups came out smaller than the 16 asked for: 12 catalogued elsewhere, 5 catalogued by ZTF and 14 not catalogued. Some patches had too few such stars; the cause is not known.
- Stars from the same patch share a ZTF field and its observing history and are not independent. The interval treats them as more independent than they are.
- The injection adds sinusoids to real light curves; it does not measure sensitivity to real variable shapes such as eclipses or pulsations.
- Three fetch attempts failed with timeouts at one light-curve request before a later attempt completed. The failures are in log.jsonl. The cause on the service side is not known.
