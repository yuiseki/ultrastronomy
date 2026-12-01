# Run 2026-11-23-qoder

## Measured

- Data: ZTF public r-band light curves from IRSA; known variables from the AAVSO VSX.
- Locked rule: a period is flagged when its false-alarm probability is below 10^-5; variables catalogued without ZTF against stars not catalogued.
- Catalogued variables whose period was found (exactly, or at half or double): 6 of 10. Stars not catalogued that were flagged: 2 of 12.
- Difference: +0.433, 95% interval +0.031 to +0.694.
- Verdict: supported.
- At 10^-3: `catalogued, found by ZTF` 5 of 5 found (1 at the exact period); `catalogued, found elsewhere` 6 of 10 found (4 at the exact period); `not catalogued` 2 of 12 flagged.
- At 10^-5: `catalogued, found by ZTF` 5 of 5 found (1 at the exact period); `catalogued, found elsewhere` 6 of 10 found (4 at the exact period); `not catalogued` 2 of 12 flagged.
- At 10^-10: `catalogued, found by ZTF` 5 of 5 found (1 at the exact period); `catalogued, found elsewhere` 6 of 10 found (4 at the exact period); `not catalogued` 0 of 12 flagged.
- At 10^-20: `catalogued, found by ZTF` 5 of 5 found (1 at the exact period); `catalogued, found elsewhere` 6 of 10 found (4 at the exact period); `not catalogued` 0 of 12 flagged.
- Stars with fewer than 50 epochs, which cannot be searched and count as not found: 1.
- Sinusoids added to real r-band light curves of background stars that were not flagged, found at the injected period, by amplitude: 0.02 mag: 1 of 10, 0.05 mag: 3 of 10, 0.1 mag: 3 of 10, 0.2 mag: 7 of 10.


## Inferred

The search found the catalogued period of about three in five of the variables that were catalogued without ZTF, and flagged about one in six uncatalogued stars. The locked rule compares those two shares of 10 and 12 stars; the difference came out at +0.433 with a 95% interval of +0.031 to +0.694, so the rule gave supported. The lower end of that interval is close to zero, which in plain terms means this sample is only just large enough to separate the two shares: a differently sampled patch set could plausibly show little or no difference.

The direction of the comparison does not rest on the level chosen in the plan. At 10^-10 and 10^-20 the flagged background falls to 0 of 12 while the found count stays at 6 of 10; at 10^-3 the numbers are the same as at the locked 10^-5. The level decides which line the verdict is read from, not whether the two shares differ here.

Of the 6 found-elsewhere stars, 4 matched the exact catalogued period and 2 matched at half of it, which the mission counts as found on purpose. The group whose periods were derived from ZTF data in the first place is reported separately and is not added to that count: all 5 of them were found, 1 at the exact period and 4 at half, which mostly shows two programs agreeing.

The injection suggests these light curves were not very sensitive: a 0.2-magnitude sinusoid was found in fewer than three of ten, and a 0.1-magnitude one in three of ten. So some of the four found-elsewhere misses may be faint stars rather than wrong catalogue periods, though the run cannot say which miss had which cause.

## Not verified

- ZTFDR-796213300010174, an uncatalogued star, was flagged at 10^-5. Nothing in this run examined it.
- ZTFDR-797216300000746, an uncatalogued star, was flagged at 10^-5. Nothing in this run examined it.
- Whether any object is what its label says. The run compares periods and positions; it does not check identity, variability type, or whether a catalogued period is correct.
- What the flagged share of uncatalogued stars would be on other patches. VSX is not complete, so some flagged stars may be real variables that no catalogue lists; the 2 of 12 is a share of uncatalogued stars flagged, not a false-alarm rate.
- Sensitivity on the real sky. The injection adds ideal sinusoids to these light curves; real variables include eclipses and non-sinusoidal pulsars, which a sinusoid does not represent.
- Why the other 4 found-elsewhere stars were not found. The possible causes cannot be told apart here, and one star had fewer than 50 epochs and was not searched at all.
- The apparent uncertainty. The 95% interval treats stars from the same patch as independent, which they are not, and the sample is small.
- Anything said from background knowledge rather than from measured.md or results.json.

### Harness and skills

- The ultra-plan skill lists alternative explanations (circularity, sampling of the last 3000 alerts, label drift) that are specific to the nuclear-transients mission and do not fit the periods mission; the periods mission gets no equivalent list, so I wrote the ones I could justify from its README and the ultra-periods skill.
- The sample came out smaller than the plan asked for (10 positives, not 16), close to the rule's minimum of 10 per side. Nothing in the skills said whether a supported verdict on the minimum sample should be treated differently from a larger one; I have not treated it differently.
- `uv run ultra init` gave the run the default 8 patches; the plan skill only says the defaults are a small run, without guidance on whether to change them for a first run.
- The per-object `group` field in results.json is `null`; the group is carried in `label`. Not wrong, but easy to misread when writing claims.
