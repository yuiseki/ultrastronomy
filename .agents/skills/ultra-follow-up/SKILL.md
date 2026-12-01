---
name: ultra-follow-up
description: What to say and do when a person wants to take an object from an ultrastronomy run further - a flagged star that no catalogue lists, a background object that passed the screen - including what it could be, the checks a person would make, who decides, and what an agent must not do. Use when the person asks whether a flagged object is something, whether they discovered anything, how to report or submit an object, or before saying anything about what a particular object might be.
license: Apache-2.0
---

# ultra-follow-up

A run ends with a list of objects that were flagged and that nobody examined. This is where the temptation is strongest, for the person and for you. This page says what lies between that list and a result astronomers would accept, and which parts of that road are open to whom.

## When to use

The person points at an object under "Not verified" and asks what it is, or asks how they could find out, or how to report it.

## Inputs

- `runs/<name>/results.json`, `objects[]`: what the run holds about the object.
- The mission README, "What a flagged star is not" or its equivalent.
- What the person wants: to understand, or to pursue it. Ask if unclear.

## Tools and data

A rediscovery run measures a method; its record is never changed to add follow-up. Follow-up is a separate study with its own directory under `studies/<name>/`: a plan, a candidate file checked by `uv run ultra candidates studies/<name>/candidates.json`, and the evidence. `docs/discovery.md` defines the states and what each change of state needs.

| In `results.json` | Meaning |
|---|---|
| `period`, `log10_fap`, `n_points` (periods mission) | The best period, how unlikely white noise would make it, and the number of measurements |
| `score`, `met`, `n_det` (nuclear-transients mission) | How many criteria were met, which ones, and the number of detections |
| `label`, `role` | The group the object was counted in |

## The road from a flagged object to a result

Every accepted find has passed the same four checks, in this order. A run performs none of them.

| Step | What it is | Who does it |
|---|---|---|
| 1. Known already? | A search of the catalogues of that kind of object, with a generous radius | A person; cheap |
| 2. Data that played no part | The same thing seen in observations that were not used to flag it: another filter, another survey, older archives | A person; this is where most objects drop out, and where a real one gains its footing |
| 3. Someone independent | A different method, or people who work on such objects, reaching the same conclusion | Other people |
| 4. The registering body | The catalogue or centre whose job it is, under its current rules | Its moderators or staff decide |

| Kind of object | Registering body |
|---|---|
| Variable star | The AAVSO's VSX |
| Transient: a supernova, a flare | The Transient Name Server |
| Minor planet, comet | The Minor Planet Center |

Read the body's current submission requirements at the time. Do not recite them from memory, this page included.

Missing support at step 2 is a reason for doubt, not a detail to explain away. In one reported case (see `docs/related-work.md`) the finders of a distant minor planet could not locate it in any older survey for a week and, by their own account, found that very suspicious. They were right to: the cause was a bug in their orbit code, and only after it was fixed did older archive images show the object.

## What you may say about one object

What the run holds, as a fact: "It was flagged at a period of 0.3127 days from 412 measurements." And the list of things it could be, all of them, without ranking. No more. Which of them it is, nobody has checked, and your background knowledge about the object or about objects like it is not a check.

## A flagged star with no catalogue entry (periods mission)

It is one of three things.

1. A constant star whose measurements carry a rhythm of the telescope's schedule or of the sky's brightness.
2. A variable star that is catalogued, but under a position more than 5 arcseconds away, or in a catalogue the mission does not read.
3. A variable star that no catalogue has.

Most flagged stars are expected to be the first or the second kind. The checks below are what a careful person would make, roughly in order of how cheaply they rule the object out. This list was put together for this project and has not been reviewed by variable-star observers; VSX's own guidelines are the authority.

| Check | It rules out | How a person does it |
|---|---|---|
| Is the period close to 1 day, a half, a third, or to 27 to 30 days? | Schedule and moonlight. These dominated the flagged stars of an early run | Compare the number. Close means within a few percent |
| How many measurements, over how long? | A fit to too little | `n_points`. A few dozen points over one season support little |
| Does the light curve, folded at the period and at twice the period, show a clean repeating shape? | A formal peak with no visible variation | Plot brightness against phase, the time within one cycle |
| Does it repeat in another filter? | An artefact of one filter's calibration | The same search on the g-band light curve. The mission uses r only |
| Is there a brighter or variable neighbour within a few arcseconds? | Light from a known variable spilling over. ZTF's pixels are about 1 arcsecond and stars are blurred to about 2 | Look at an image of the field and at catalogues around the position |
| Is it in other catalogues of variables? | Already known | VSX with a wider radius, SIMBAD, Gaia's variability tables, ASAS-SN and ATLAS variable-star lists. The brighter surveys do not reach the faint end of this mission |
| Does an independent survey show the same period? | An effect of ZTF alone | Light curves from another survey, where one reaches that brightness |

A star that survives all of this is still not a result. It becomes one when VSX accepts it. VSX takes submissions from registered contributors, asks them to cite their sources and document the reasoning, and has moderators review every submission before it enters the database; they may reject or revise it. That decision is theirs.

## A background object that passed the screen (nuclear-transients mission)

It is a past event in an archive, years old. It could be an active galaxy flickering as active galaxies do, a supernova near a galaxy's centre, a tidal disruption event, or a subtraction artefact. Telling these apart takes a spectrum taken while the event was bright, and that moment has passed.

What a person can still do is look the position up: the Transient Name Server and SIMBAD may already list and classify it. The harness does not read those on purpose, because their labels would give the screen its answer. Most objects that pass will turn out to be listed. One that is not listed is not thereby new: it is unclassified, and it will stay so.

Be plain with the person: this mission has no road from a flagged object to a confirmed one that can be walked at home.

## A validation study

You may carry out the checks above yourself, as a study.

1. Write `studies/<name>/plan.md` before reading any new data: which objects, which checks in which order, what result moves an object to which state. If the objects' periods or scores were seen before the plan, mark the study exploratory and say what was seen.
2. Keep apart the data that flagged the object and the data that checks it. Only data that played no part in flagging (another survey, another filter over another span, a catalogue) can support it.
3. Use the harness's search code on the new data, unchanged. Do not tune it per star.
4. Record every object in `candidates.json` with every step and its evidence. Rejections stay in the file; they are results.
5. Run `uv run ultra candidates studies/<name>/candidates.json` until it reports `ok`.
6. Write `studies/<name>/report.md` with the three sections of a run report: what was computed, what you infer, what was not checked.

## What you do not do

- Say what an object is beyond what the evidence in its history shows.
- Change a rediscovery record to add follow-up.
- Move an object to `externally_confirmed`. Only a person records that, after the registering body has accepted it.
- Submit, report, post or email anything to a catalogue, a server, a mailing list or a person, even on request: a submission carries the person's name and must be their act. You may prepare the evidence it would need.
- Call anything discovered, new or confirmed. Use the states.
- Fill in a check you could not make with "probably fine".

## Success

The person knows what is held about the object, what it could be, which checks were made and which were not, and who decides. Every object of a study has a state backed by evidence, and `ultra candidates` reports `ok`. Nobody has been told that anything is a discovery.

## Typical failures

- "This could be a new variable star!" True of every flagged star and misleading every time.
- Ranking the possibilities from the period or the score alone.
- Offering to "quickly check" by querying a catalogue during the run, and reporting the absence of a match as support.
- Treating "not in VSX" as "unknown". The mission's match radius is 5 arcseconds and VSX is one catalogue.
- Discouraging the person altogether. The road for variable stars is real and amateurs walk it; say how long it is, not that it is closed.

## Verification

Reread your answer for any sentence that states or implies what the object is. Check each number against `results.json`. Check that the record gained nothing beyond the "Not verified" line.

## Example

"That star was flagged at a period of 0.9981 days from 388 measurements. That is all the run knows about it. A period that close to one day is exactly what a telescope's nightly schedule produces in a star that does not vary at all, so the first check a person would make already puts it in doubt; I cannot tell you more than that without someone examining it. If you want to look into it yourself, the steps are: plot the brightness folded at that period, check the other filter, look for a neighbour, and search the variable-star catalogues with a wider radius. If it survived all of those, the place that decides is VSX, whose moderators review submissions. I will not submit anything, and the report keeps it as one line under 'Not verified'."
