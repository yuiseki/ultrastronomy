# From a known object to an unknown one, in stages

A mission that only re-finds known objects is the first stage of a longer road. This page describes the whole road in the four stages of `docs/discovery.md` (Rediscovery, Discovery, Validation, Confirmation), so that a proposal can say which stage it is and what it would take to reach the next one. Where the project stands is in `docs/history.md`.

The stages are ordered for one method: a later one is not run as confirmatory until the earlier one has produced numbers. Work done earlier than that is marked exploratory.

## Before any stage: audit

Before any experiment.

- What does this repository already have: code, missions, records, tests?
- What exists elsewhere: tools, libraries, services? For each, the licence, the dependencies, the data it reaches, and how far you read (see the `ultra-prior-work` skill).
- Which steps of the planned pipeline does an existing tool already do? Write the pipeline as a list and mark each step "exists", "exists but unusable here, because", or "to build".
- What are the access terms of each data source: accounts, rate limits, licences, how long data stays available? Unknown terms are written as unknown, and checked before the first request.
- One known object, or one small set, chosen as the first Rediscovery target.

The result of the audit is a short note and a plan for Rediscovery. It may also be "this is already done better elsewhere", which ends the proposal usefully.

## Rediscovery, first part: recover what is known, with part of the answer hidden

The smallest experiment that can fail.

- Split the known observations before you start: a part the method may use, and a part set aside. The method never sees the second part.
- Run the method on the first part and ask whether it recovers the second.
- If you use the full, precise published answer instead (the complete orbit, the catalogued period) the experiment is a different and weaker one: it tests the lookup, not the method. Run it as a separate control and label it.
- Add negatives: places and times where the object is not, and made-up objects that do not exist. A method that "recovers" those has told you its false-match rate.
- Fix the numbers that count as success before the run: the tolerance, the share recovered, the share of negatives matched. Take the tolerance from the stated precision of the data, not from what the first result happened to give.
- Record the cost: compute time, requests, bytes transferred, storage.
- Record what a stranger needs to do it again: sources with retrieval time and checksum, the commit, dependency versions, parameters, seeds.

Success here is not "the known object was found". It is "the observations that were set aside were recovered by a repeatable procedure, within tolerances and false-match rates fixed beforehand".

## Rediscovery, second part: how well, and at what price

Only after the first part succeeded.

- How does the share recovered fall as the input gets poorer: fewer starting observations, a shorter time span, fainter objects?
- Many trials. When a method tries many possibilities and reports the best, the best will look good by chance. Count the trials, and estimate from negatives how often a match of that quality appears with nothing there. A single hit among a huge number of trials is the case that most needs this.
- Confusion with ordinary things: fixed stars and galaxies, image artefacts, known objects of the same kind.
- A simple search compared with an existing tool. Improve the algorithm only if the comparison shows a need.
- A budget for compute, storage, transfer and requests, set before scaling up.

Someone else's scale is not your requirement. A report that a find took tens of billions of trials says what that search did, not what a measurement of the method needs.

## Discovery, Validation and Confirmation: unknown objects

Run as confirmatory only after Rediscovery has produced a recovery rate and a false-match rate, and only with a written standard for what a candidate must show.

- Check every candidate against catalogues of known objects first. Re-detecting a known object is the commonest "find".
- Keep, per candidate: the images or detections, the measurements, the fitted solution with its residuals and uncertainty, the alternative solutions that were rejected, and the negatives.
- Verification by data that did not produce the candidate is required, not optional.
- Then verification by an independent method or by people who work on that kind of object.
- Then the body that registers such objects, under its current submission rules, read at the time and not remembered.
- A submission is made by a person, under their name, after they have understood the evidence. An agent prepares; it does not submit.

`docs/discovery.md` specifies the harness's Discovery mission (`ztf-uncatalogued-periods`) and the criteria its search must meet first. The exploration track and its validation studies, with the states and the `ultra candidates` check they use, are described in `docs/research-workflow.md`.

## One reported case, read against the stages

In November 2026 the author of an article reported that he, collaborators and an AI model found a candidate dwarf planet (see `docs/related-work.md` for the reference and for how far it was read). By his account: a candidate from one survey's 2025 data; a week in which no older survey showed it, which he calls very suspicious; a bug in the orbit code, spotted by a newer AI model; then tens of billions of trial orbits tested against public archive images, and one orbit that fitted 13 archive images from 2013 to 2019; then verification by an astronomer of the survey's team, and a filing with the Minor Planet Center. No designation yet at the time of writing.

What it shows for this project, as a reading and not as established fact:

- The confirmation came from data that had no part in forming the candidate, then from people independent of the finders, then from the registering body. That is the order of Validation and Confirmation.
- The absence of older detections was treated as a reason for doubt. That doubt was right in kind, even though the cause turned out to be a bug.
- A bug in the method hid a real signal. A method tested first on known objects, with part of the answer hidden, is where such a bug shows before it matters. That is the argument for Rediscovery.
- The article does not say how often chance would give one hit among that many trials. The second part of Rediscovery exists to answer that question.

## Positions that move: what is different

The existing missions look at objects that stay in place. A mission on moving objects in the solar system adds problems they do not have.

| Step | What it involves |
|---|---|
| Starting observations | Time, position on the sky, observing site, uncertainty |
| Orbit candidates | Orbits consistent with those observations, usually many |
| Propagation | Where each orbit puts the object at each past exposure time |
| Predicted region | A position and an uncertainty region on the sky, per exposure |
| Narrowing | Which exposures covered that region at that time |
| Matching | Detections or image sources inside the region |
| Refit | The orbit fitted again with the added observations |
| Checking | Independent observations, negatives, people |

Finding a moving object for the first time and recovering earlier observations of an object whose orbit is roughly known ("precovery") are two different problems. Treat them as separate missions.

People who know geographic data will recognise most of this: image archives, a spatial index on a sphere (HEALPix), queries by time and footprint, a track estimated under physical constraints, uncertainty carried along as a covariance. What does not carry over from the ground is the physics and the bookkeeping: the motion of the observer, parallax, time scales, reference frames, light-travel time. Use a tested astronomy library for those and never your own formulas.

Existing tools cover much of the table. The Asteroid Institute's ADAM Precovery, for one, documents propagation with uncertainty, selection of exposures through HEALPix, acceptance of a detection by its distance from the prediction in units of the combined uncertainty, and a recorded reason for every candidate that was rejected; its thresholds were chosen from a study that reports the share recovered and the contamination at each setting. That is the same pair of numbers the missions here measure. `docs/related-work.md` says how far it was read; it has not been run here.
