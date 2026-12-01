# Mission: re-find the catalogued periods of known variable stars, version 2 of the period search

This mission is `ztf-known-periods` with one change: the period search leaves out more frequencies. Read `missions/ztf-known-periods/README.md` first; everything it says holds here except where this file says otherwise.

## What differs from version 1

Only the frequency mask of the search, in `src/ultrastronomy/periods2.py`. Frequencies f are in cycles per day.

- Version 1 leaves out f within 0.005 of a whole number from 1 up.
- Version 2 leaves out f within 0.01 of any whole number n, zero included: |f - n| <= 0.01. That is a few cycles per year either side of each whole number of cycles per day.
- Version 2 also leaves out f within 0.005 of a whole number plus or minus the lunar frequency, F_MOON = 1/29.530589 = 0.03386: |f - (n + s * F_MOON)| <= 0.005 for every whole n from 0 up and s = +1 or -1. That covers the lunar month itself (0.0339) and its daily aliases (0.9661, 1.0339, 1.9661, 2.0339 and so on).

Everything else is version 1's, and is version 1's code: the Lomb-Scargle periodogram, the range of periods from 0.1 to 100 days and its oversampling, the white-noise false-alarm probability with version 1's count of independent frequencies, the rounding of stored values, the 1% rule for the period, its half and its double, the three groups, the cutoffs `light_curves_until` and `vsx_max_oid`, the patch radii, the plan defaults, the range of the threshold, the injection test and the decision rule. The requests and the data are the same, so a run of each version on the same seed looks at the same stars.

About 3.9 percent of the searched frequency range is masked, against about 1 percent in version 1.

## How the widths were chosen, and what that means

The widths were chosen after the periods of six flagged uncatalogued stars in three recorded runs of version 1 had been seen. Their frequencies were 1.0055, 1.0054, 3.0084, 0.0338, 0.0339 and 0.9662 cycles per day: all six lie just outside version 1's mask, where a nightly, yearly and monthly observing pattern puts power. The rule was written to cover them (`notebook/2026-12-01.md`, last section, written before this code).

So those six stars cannot test the rule. Of course version 2 does not flag them at those periods; it was built not to. Only stars that no recorded run has used can show whether the wider mask lowers the flag rate of uncatalogued stars without losing catalogued periods. The comparison that matters is version 1 and version 2 on the same new patches, side by side.

No run of version 2 exists yet.

## The question

With ZTF's public light curves and a plain period search that leaves out frequencies near whole cycles per day and near the lunar month and its daily aliases, for what share of variable stars that were catalogued without ZTF is the catalogued period found? And how often does the same search flag a star that no catalogue lists as variable?

## Why it matters

Version 1's recorded runs flagged a few uncatalogued stars at periods close to one day, a third of a day and the lunar month. If those flags come from the observing pattern and not from the stars, a wider mask should remove them at little cost in catalogued periods found. Whether it does is measured here, on stars that played no part in choosing the mask.

## The pieces

As in version 1: random patches of sky from the seed, VSX entries split into `catalogued, found elsewhere` (the positives) and `catalogued, found by ZTF`, uncatalogued ZTF sources as the background `not catalogued`, the same matching rule and the same injection. The search is `src/ultrastronomy/periods2.py`, which reuses version 1's periodogram and changes only the mask; the mission's computation is `src/ultrastronomy/mission_periods2.py`.

## Choosing the level

As in version 1: `decision_rule.threshold` is the exponent e, from 2 to 20, and the measured text reports 3, 5, 10 and 20 whichever you choose. If you run both versions on the same seed to compare them, use the same e for both, chosen before either run.

## What a flagged star is not

As in version 1. A `not catalogued` star that is flagged is a variable no catalogue has, a catalogued variable more than 5 arcseconds away, or a constant star with a systematic in its photometry, and this mission cannot tell which. The wider mask removes some systematics; it does not remove the others, and it does not turn a flag into anything more than an entry in a list someone could look at. A run never submits anything.

## What the first runs suggest

Nothing yet: no run of version 2 exists. [RESULTS.md](../../RESULTS.md) pools its records in their own section, never with version 1's.

## Known limits

- Every limit of version 1 applies.
- A real variable whose frequency lies in a masked band can no longer be found at that period: periods near 1 day, 1/2, 1/3 day and so on, near the lunar month, and near the daily aliases of the lunar month. About 3.9 percent of the searched frequency range is lost this way. Such a variable may still be found at its half or double, if that lies outside the mask.
- The widths were fixed after seeing six flagged stars of version 1's records. They are round numbers with a physical reading, but they are not blind.
- The false-alarm probability uses the same count of independent frequencies as version 1, although fewer frequencies are searched. That keeps the two versions comparable star by star; it makes version 2's probabilities very slightly too pessimistic.
- Only part of the observing pattern is masked. Power at a whole number of cycles per year apart from those bands, or at other fractions of a day, is left in.
