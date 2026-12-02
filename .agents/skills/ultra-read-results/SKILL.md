---
name: ultra-read-results
description: Read what all ultrastronomy rediscovery runs together show - RESULTS.md, the pooled tables, the intervals, the differences between runs - say where a mission stands without picking favourites, and know where the exploration's state is kept instead. Use when asked what ultrastronomy has found so far, how one run compares with the others, whether a mission's question is settled, what the next run should add, or before quoting any pooled number.
license: Apache-2.0
---

# ultra-read-results

One run is a sample of a few dozen objects. The pooled table is what the project knows about its methods. It is small too, and it is easy to read more into it than is there.

`RESULTS.md` covers the rediscovery records only. The exploration's state is elsewhere: patches, cumulative trials and checkpoints in `studies/exploration-registry.json` and `studies/EXPLORATION_LEDGER.md`, objects and their states in each study's `candidates.json` and report, human actions and VSX submissions in `HUMAN_QUEUE.md`, and milestones in `docs/history.md`. When asked what the project has found, give both, keep them apart, and give each object's states separately (`docs/research-workflow.md`, "Four separate states").

## When to use

A person asks where a mission stands, or you are about to compare a run with earlier ones, or to choose what a next run should do.

## Inputs

- `RESULTS.md`: generated from the records in `contributions/`. A test fails if it is out of date, so it can be quoted.
- `contributions/*/report.md`: what each author inferred and left unchecked.
- `missions/<mission>/README.md`, "Known limits".
- For the exploration: the files named above. Quote them; do not recount from memory.

## Tools and data

| Command | Gives |
|---|---|
| `uv run ultra results` | The text of `RESULTS.md`, computed now from the records |
| `uv run ultra results --write` | Writes it. `ultra export` does this for you |
| `uv run ultra pool` | The pooled background table of the nuclear-transients mission, as JSON |

Never edit `RESULTS.md` by hand, and never type a pooled number from memory: quote the file.

## How pooling works

- Every object is counted once, however many runs sampled it.
- Only records in `contributions/` count. They got there through `ultra verify --refetch`, which recomputes them.
- In `ztf-nuclear-transients` the known objects are the same 19 in every run. They are not pooled: ten runs do not make the recall ten times better known. Only the background side grows.
- In `ztf-known-periods` every run draws new patches of sky, so both sides grow.
- The brackets are 95% intervals of a share. Read the interval, not the share: "0 of 11 (0-26%)" does not say the rate is zero; it says it is probably below a quarter.

## What the intervals leave out

The intervals treat every object as an independent draw. They are not:

- Objects from one week, or stars from one patch of sky, share an observing history. A patch observed a thousand times produces different periodograms from one observed a hundred times, for every star in it.
- Runs differ by more than the intervals suggest for that reason. In the periods mission, the share of uncatalogued stars flagged has differed widely from run to run. Expect that, and do not explain a single run's number by the search alone.
- The background of the nuclear-transients mission holds the same number of objects per class. The real sky does not: most alerts are of the `Unknown` class. A pooled row is a rate per class, never "the false-positive rate".

So the true uncertainty is wider than printed. Say that whenever you quote an interval.

## Confirmatory and exploratory

A run's verdict comes from a rule locked before the data: that is a test. Tables that were thought of after results were seen are marked "Exploratory" in `RESULTS.md`: the sub-screen table is one. An exploratory table can suggest the next plan. It cannot be quoted as a finding, and a pattern in it that a new run then tests is the first time it is tested.

## Saying where a mission stands

Use this order.

1. How much there is: runs, objects.
2. The row at the threshold most runs locked, with intervals, for the positives and for each background group.
3. Whether runs agree. If they do not, say so before any average.
4. What the mission cannot show, from its "Known limits".
5. What would change the picture: usually more runs, sometimes a different stratum.

A question is "settled" in neither mission. With this few objects, say "so far".

## Choosing what the next run adds

- A new seed, always. A used seed adds nothing.
- The same threshold and stratum as the earlier runs if the aim is to tighten an interval. Say in `rationale` that it is a replication, and in `seen_before_lock` that you read the table.
- A different primary stratum if a group has few objects or wide intervals.
- Not: the threshold at which an earlier table looked best, presented as a fresh choice. If you take it, say where it came from.
- Not: a change to the search. That is a new version of the mission, decided on stars no run has used: see the `ultra-new-mission` skill.

## Success

Your summary gives counts and intervals from `RESULTS.md`, says whether runs agree, keeps exploratory tables apart, and ends with what is not known. It contains no number that is not in the file.

## Typical failures

- Quoting the share without the interval, or the best run without the others.
- Adding the known objects of the nuclear-transients mission across runs.
- Adding the `found by ZTF` group to the recall of the periods mission. Those periods came from ZTF data in the first place.
- Calling a background rate a false-alarm or false-positive rate. Some of those objects are real; nobody checked which.
- Reading "supported" in three runs as three confirmations when all three used the same known objects.
- Averaging runs that disagree and reporting the average as the answer.
- Proposing to fix the search because of what the pooled table shows, and then judging the fix on the same table.
- Answering "what has been found" from `RESULTS.md` alone, or merging the exploration's `independently_supported` objects into a pooled rediscovery number.

## Verification

`uv run ultra results` prints exactly `RESULTS.md`. Each number in your summary can be pointed to in it.

## Example

"So far the periods mission has one recorded run of 34 stars. At 10^-5 the search re-found the period of 5 of the 15 variables that were catalogued without ZTF (15-58%) and flagged none of 11 uncatalogued stars (0-26%). The intervals are wide, and they are too narrow at that: the stars come from eight patches of sky, not 34 independent places. Other runs that are not yet records flagged more uncatalogued stars, so the second number in particular should not be relied on. What this needs is more runs with new seeds at the same level."
