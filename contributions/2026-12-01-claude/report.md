# Run 2026-12-01-claude

## Measured

- Data: ZTF public r-band light curves from IRSA; known variables from the AAVSO VSX.
- Locked rule: a period is flagged when its false-alarm probability is below 10^-5; variables catalogued without ZTF against stars not catalogued.
- Catalogued variables whose period was found (exactly, or at half or double): 14 of 23. Stars not catalogued that were flagged: 4 of 22.
- Difference: +0.427, 95% interval +0.141 to +0.628.
- Verdict: supported.
- At 10^-3: `catalogued, found by ZTF` 4 of 5 found (0 at the exact period); `catalogued, found elsewhere` 14 of 23 found (6 at the exact period); `not catalogued` 6 of 22 flagged.
- At 10^-5: `catalogued, found by ZTF` 4 of 5 found (0 at the exact period); `catalogued, found elsewhere` 14 of 23 found (6 at the exact period); `not catalogued` 4 of 22 flagged.
- At 10^-10: `catalogued, found by ZTF` 4 of 5 found (0 at the exact period); `catalogued, found elsewhere` 14 of 23 found (6 at the exact period); `not catalogued` 1 of 22 flagged.
- At 10^-20: `catalogued, found by ZTF` 4 of 5 found (0 at the exact period); `catalogued, found elsewhere` 13 of 23 found (6 at the exact period); `not catalogued` 0 of 22 flagged.
- Stars with fewer than 50 epochs, which cannot be searched and count as not found: 1.
- Sinusoids added to real r-band light curves of background stars that were not flagged, found at the injected period, by amplitude: 0.02 mag: 3 of 18, 0.05 mag: 6 of 18, 0.1 mag: 8 of 18, 0.2 mag: 12 of 18.

## Inferred

On this sample the search finds the catalogued period of about six in ten variables catalogued without ZTF and flags about one in five uncatalogued stars at the locked level. The margin is clear but not wide: the lower end of the interval is 0.141.

The flags among uncatalogued stars look like the observing schedule and the Moon, not like stars. Each of the four periods flagged at the locked level is within one percent of one day, of a third of a day, or of the 29.5-day lunar month, and so are five of the six flagged at the loosest level.

Recall hardly depends on the level, while the flag rate of uncatalogued stars falls from 6 to 0 of 22 between the loosest and the strictest level. On this sample a stricter level costs one catalogued star.

More than half of the periods that were found were found at half or double the catalogued value, not at the value itself.

Most of the misses are not near-misses: the search reported no significant period at all for several of them, and for the others a significant period unrelated by the matching rule.

The second, third and fifth points were read off the results after the data was in. They are suggestions for a later plan, not findings of this run.

## Not verified

- ZTFDR-530201300009245, ZTFDR-530201300009293, ZTFDR-736206400014262 and ZTFDR-736206400040315 were flagged at the locked level. Nothing in this run examined them.
- ZTFDR-382206400136116 and ZTFDR-382206400157832 were flagged only at the loosest level. Nothing examined them either.
- Whether the flags near one day, a third of a day and a month come from the schedule and the Moon.
- Why each of the nine catalogued stars was not found, and whether their catalogued periods are right.
- The share of uncatalogued stars flagged is not a false-alarm rate.
- Independence. The 45 stars come from 14 patches, and stars of one patch share an observing history; the interval treats them as independent and is too narrow.
- Groups came out smaller than the 28 asked for: 23, 5 and 22. One catalogued star had fewer than 50 epochs and counts as not found.
- That the plan came before the data rests on the lock on my own disk. The plan and lock were not pushed before the download.
- The level and the stratum were copied from an earlier run whose results I had seen, and I wrote the mission's code.
- Sensitivity to real variables. The injection adds sinusoids to 18 real light curves.
