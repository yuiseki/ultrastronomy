# Mission checklist

## The design questions, with what the existing missions answered

### 1. What counts as "found"?

Fix it in the mission's README and code before the first download. If the definition has a tolerance or accepted alternatives, say why each is there.

- `ztf-nuclear-transients`: the object meets at least T of six criteria; T is chosen per run, in the locked plan.
- `ztf-known-periods`: flagged below 10^-e, and the period within 1% of the catalogued one or of half or double it. After the first run showed that one-day aliases are counted as misses, the rule was left as it was. Changing it then would have been tuning.

### 2. Where do the known objects come from?

Write down who selected them, from what data, with what method. That selection is the first entry of every plan's `alternative_explanations`.

- If they were selected from the same data the search reads, finding them again is close to circular. Keep such objects in a separate group that the verdict does not use.
- If they were selected by eye for looking a certain way, and the search asks for that look, say so.
- A fixed list (a paper's table) gives every run the same positives: runs then replicate only the background side. A catalogue queried per run gives new positives each time.

### 3. What is the background?

The background is what the search would be run on in practice. Choose groups whose flag rate a reader wants to know, including the group the search is most likely to confuse with the positives.

- State how each group is sampled and what that sampling over- or under-represents.
- If the catalogue of known objects is incomplete, the background contains real ones. Its flag rate is then an upper bound on false flags and must never be called a false-alarm rate.

### 4. What would leak the answer?

List every column or field that was written after someone classified the object: cross-match labels, names from a naming server, a catalogue's type field, a discoverer field. Request only an allow-list of columns, and let a gate check that nothing else is in the data. If a label is needed to sort objects into groups, it may decide the group and never the score.

### 5. What makes it repeatable?

A later download must select the same objects and return the same rows.

- Cut observations at a fixed date in the mission file.
- Cut a growing catalogue at a fixed entry number or date.
- Derive the sample from the plan's seed alone, and let a gate derive it again without reading what the run stored.
- Name what can still break it (an archive reprocessed, a catalogue entry corrected) under "Known limits".

### 6. What does the injection add?

An injection test places artificial signals and counts how many the search recovers. Say what is real and what is not: real observing times and noise with an idealised signal, or all of it synthetic. Its result is a statement about that kind of signal only.

### 7. What does a run cost?

Count the requests of a default run and the seconds each takes; put `plan_defaults` and `seconds_per_request` in the mission file. Measure the compute time of `ultra evaluate` on a modest machine. Agents run with time limits: a default run should finish within about ten minutes, download included. Respect the data service's stated rate limits and terms, and say in the README what they are.

### 8. Where can a flagged object go?

Name the body that would decide whether a flagged object is real (a catalogue with moderators, a naming server, nobody) and what it asks for. If the answer is "nowhere a person can go from home", say so in the README. A mission without a road is still a valid measurement of a method; it must not be presented as a search.

### 9. What is set aside?

If the method is given everything known about an object, recovering the object shows only that the lookup works. Split the known observations before the method runs, give it one part, and score it on the other. When the full published answer is used as input, that is a separate, weaker control, and is labelled as one.

- `ztf-nuclear-transients`: the known objects' labels are kept from the screen by an allow-list of columns; the screen sees only photometry.
- `ztf-known-periods`: the catalogued period is never given to the search; it is compared afterwards.

### 10. How many trials, and what does chance give?

A search that tries many possibilities and keeps the best needs a count of the trials and a measured rate of matches where nothing is there. Negatives are part of the design: empty places and times, made-up objects, a background group. Fix the tolerance from the stated precision of the data.

- `ztf-known-periods`: the periodogram tries tens of thousands of frequencies per star; the false-alarm probability corrects for that under an assumption real data breaks, which is why the `not catalogued` group is measured instead of trusted.

## Build steps

1. `missions/<id>/mission.json`. Fields every mission has: `id`, `kind`, `title`, `question`, `ground_truth`, `ground_truth_source`, `positive_groups`, `strata`, `data_source`, `data_source_id`, `seconds_per_request`, `plan_defaults`, `threshold_range`, and the cutoffs. Read the two existing files.
2. `missions/<id>/README.md` with the sections of the existing ones: the question, why it matters, the pieces, choosing the level, what a flagged object is not, what the first runs suggest, known limits.
3. Tests against a fake network before any real request: write the test that a planted known object is found and a constant one is not.
4. The fetching module. Every request goes through the request budget and the cache. A call without a budget reads the cache only and raises `FileNotFoundError` when the data is missing: the gates rely on that.
5. The compute module. Pure functions of the data and the plan. Round every float that is stored. No clock, no randomness beyond the plan's seed, no network settings.
6. The pipeline class, with the methods of `Screen`: `planned_requests`, `fetch`, `fetch_summary`, `load_objects`, `compute`, `measured_markdown`, `leaky_columns`, `expected_sample`, `refetch_count`, `refetch`, and `cache_name`. Register the kind in `pipeline()` and in `COMPUTE`.
7. `measured_markdown` writes the results as sentences. Agents paste it; they never type numbers. Include the group sizes, the verdict with its interval, the injection, and the table at several thresholds whichever one the plan chose.
8. Gate tests for the new kind: an edited result, a dropped object, an object moved between groups, missing data. Each must be caught.
9. If identifiers of the new mission have a new shape, add it to `OBJECT_ID` in `gates.py`, with a test. Otherwise the gates will not keep those objects out of the inferences.
10. A reading skill: what the numbers mean and how they mislead. Add it and the mission to the tables in `AGENTS.md`, and to the per-mission lists in the `ultra-report` and `ultra-plan` skills.
11. `RESULTS.md`: extend `analysis.py` so that the new mission's records are pooled, each object once.
12. The first real run. Its `seen_before_lock` lists every result you saw while building.
13. A run by an agent that has never seen the mission, from `AGENTS.md` alone. Record what it got wrong in `evals/README.md` and fix the skills, not the agent.
