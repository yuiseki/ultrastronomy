---
name: ultra-periods
description: What a period search on a ZTF light curve does and how its results mislead - Lomb-Scargle power, false-alarm probability, half and double periods, one-day aliases, catalogue errors, and what a flagged star does and does not mean. Use before interpreting a run of the ztf-known-periods or ztf-known-periods-v2 mission or a HATS exploration patch searched with periods2, before choosing a threshold, before explaining why a catalogued period was or was not found, or whenever a variable star, a period, VSX or a periodogram is involved.
license: Apache-2.0
---

# ultra-periods

Read this before you choose the threshold of a `ztf-known-periods` or `ztf-known-periods-v2` run, and before you say what its numbers mean. The mission's own README has the definitions; this is how to read them.

## When to use

- A run of the mission `ztf-known-periods` or of its version 2, `ztf-known-periods-v2`: when writing the plan, and when writing your two sections of the report.
- A patch of the HATS exploration, which uses the same version 2 search (`periods2`): see "The exploration search" below.

## Inputs

- `missions/ztf-known-periods/README.md`: the definitions.
- For version 2, also `missions/ztf-known-periods-v2/README.md`: what its search leaves out, and why its widths are not blind.
- Before the lock: nothing else. After `ultra evaluate`: `runs/<name>/measured.md` and `results.json`.

## Tools and data

| In `results.json` | Meaning |
|---|---|
| `objects[].period` | The best period the search gave, in days |
| `objects[].cat_period` | The catalogued period, for catalogued stars |
| `objects[].log10_fap` | The false-alarm probability as a power of ten: -7 means 10^-7 |
| `objects[].match` | `exact`, `half`, `double` or `none`, against the catalogued period |
| `objects[].n_points` | The number of measurements searched |
| `table` | The counts at 10^-3, 10^-5, 10^-10 and 10^-20 |

`src/ultrastronomy/periods.py` is the search; version 2 uses `periods2.py`, the same search with a wider mask. Do not query IRSA or VSX yourself and do not open `.cache/`.

## What the search does

A light curve is a list of times and brightnesses. The search tries tens of thousands of periods and asks, for each, how well a wave of that period fits. The best one is reported with a false-alarm probability: how likely pure noise would give a fit that good.

| Term | Meaning | Trap |
|---|---|---|
| Period | Time for one cycle, in days | The search covers 0.1 to 100 days. Anything outside cannot be found |
| Magnitude | Brightness; smaller is brighter | An amplitude of 0.1 magnitude is about 10% in brightness |
| False-alarm probability | Chance of this fit from noise with no memory | Real photometry has memory: seeing, moonlight, the same calibration stars night after night. The stated probability is too optimistic, sometimes by many orders of magnitude |
| Flagged | The probability is below 10^-e, with e fixed in the plan | Flagged means "this light curve is not white noise". It does not mean "this star varies" |
| Found | Flagged, and within 1% of the catalogued period or of half or double it | Half and double are counted as found on purpose |
| Epochs | Number of measurements | Below 50 the star is not searched and counts as not found |

## Why half and double count

Two stars that eclipse each other dim twice per orbit. If the two dips look alike, a wave fits best at half the orbital period, and catalogues differ in which they list. The measured text gives both the number found and the number found at the exact period.

## The one-day problem

A telescope on the ground observes at night, so its measurements repeat every day. Anything that changes with the time of night shows up as a period of one day, half a day, a third of a day. The search leaves out a narrow band around those. A true variable with a period there is lost, and a systematic just outside the band can still be flagged.

Version 2 (`ztf-known-periods-v2`) widens the band to 0.01 cycles per day and also leaves out the lunar month and its daily aliases: about 4 percent of the frequencies instead of 1. Its widths were chosen after seeing six flagged stars of version 1's records, so only new stars test it. Never pool or compare the two versions' numbers except run against run on the same seed, and say which version every number comes from.

## Reading the three groups

- `catalogued, found elsewhere`: the independent test. Their periods were measured by other telescopes. This is the recall that matters.
- `catalogued, found by ZTF`: the period came from ZTF data. Finding it again in ZTF data mostly shows the code agrees with someone else's code. Do not add it to the recall.
- `not catalogued`: what the search flags among stars nobody lists as variable. VSX is incomplete, so some of these are real variables. Report the rate as the share of uncatalogued stars flagged, never as a false-alarm rate.

A catalogued period that is not found has several possible reasons, and the run cannot tell them apart: too few epochs, an amplitude below the noise, a period near one day, a non-sinusoidal shape, or a wrong period in the catalogue.

## A run at the edge

The rule gives a verdict from 10 stars a side. A run with exactly 10, or a `supported` whose interval starts just above zero, is a marginal result: say so in your inferences. Finding the `found by ZTF` group mostly at half the catalogued period is expected and is not a problem: many of them are eclipsing pairs.

## Choosing e

There is no correct value. Small e (3) finds more catalogued periods and flags more of everything. Large e (20) flags little and misses faint variables. Whatever you choose, say why, and do not look at any light curve first. The measured text reports 3, 5, 10 and 20 regardless, so the choice decides only which line the verdict is read from.

## What a flagged, uncatalogued star is not

It is not a new variable star or a find. In the states of `docs/discovery.md` it is `flagged`, and in a rediscovery run it stays at that. A study (the `ultra-follow-up` skill) can take it further: inspect the folded light curve, run the novelty checks, rule out a neighbouring star and an instrumental period, test it on independent data. The submission to VSX, where moderators decide, is a person's. A run does none of this and submits nothing.

In a rediscovery report, list such stars under "Not verified" by identifier and say nothing about what they might be.

## The exploration search

The exploration (`ultra-autonomous-discovery`) runs the frozen `periods2.best_periods` on local ZTF DR24 light curves with `catflags == 0` and at least 100 epochs, inside the magnitude range written in each patch's plan. Everything above about false-alarm probabilities, aliases and half and double periods applies. What differs is the number of trials: thousands of stars across many patches. A star survives only under the sequential rule for its patch, `log10 FAP < -5 - log10(k(k+1)) - log10(max(n_k,1))` for the k-th patch with n_k stars, which keeps the total error rate bounded however many patches follow (`docs/research-workflow.md`, "Many stars, one threshold"). Even then the probability is too optimistic for real photometry, which is why survivors still go through the cheap checks and independent data.

## Success

The threshold was chosen and justified without looking at a light curve, and every sentence you write about the results either restates `measured.md` or is marked as an inference with its basis.

## Typical failures

- Calling the flag rate of the background a false-alarm rate.
- Adding the `found by ZTF` group to the recall.
- Treating the false-alarm probability as a real probability ("one in a hundred thousand").
- Explaining a miss with one cause when the run cannot distinguish the causes.
- Reading the injection as the search's sensitivity to real variables. It injects sinusoids; eclipses and pulsations are not sinusoids.

## Verification

Every number you quote is in `measured.md`. For one star, `results.json` has `objects[].period`, `cat_period`, `log10_fap`, `match` and `n_points`. If you say why a star was missed, it is an inference: give the basis, and keep the star's identifier out of the Inferred section.

## Example

"At 10^-5 the search found the period of 9 of the 14 stars catalogued without ZTF, 7 of them at the exact period, and flagged 2 of 15 uncatalogued stars. The injection shows 0.05-magnitude sinusoids are mostly missed in these light curves, so some of the five misses may simply be faint." The first sentence restates measured numbers; the second is an inference and says what it rests on.
