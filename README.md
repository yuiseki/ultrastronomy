# ultrastronomy

An open-source harness and skill collection that lets anyone contribute to astronomy with the AI agent they already use, and makes that agent's work checkable by someone else.

SETI@home put idle computers to work on a search. ultrastronomy is for idle AI usage: point your agent at this repository, give it a budget, and it carries out a small, checkable piece of research on public sky data and leaves a record others can verify.

It runs two tracks. Rediscovery re-finds known objects to measure how well a search works; any participant can run it. Exploratory discovery searches unexplored sky for periodic variable stars that no catalogue lists, validates them with independent data, and prepares what a person needs to submit one to a catalogue. How both are done: [docs/research-workflow.md](docs/research-workflow.md).

## What a run does

A run takes objects whose answer is already known and asks how well a fixed, simple method finds them, and how much else it flags.

- `ztf-known-periods`: thousands of stars are catalogued as varying with a regular period. With the Zwicky Transient Facility's public light curves and a plain period search, for how many is the catalogued period found, and how often is a star flagged that no catalogue lists?
- `ztf-nuclear-transients`: astronomers went back through six years of ZTF alerts and reported 23 objects that had been overlooked. With a simple fixed screen, how many of those would be kept, and how much of everything else?

Each run samples different weeks of the archive. Pooled, the runs measure how much of everything else the screen lets through. The known objects are the same in every run, so that side is measured once. A search that has been measured on known objects is the starting point for any later search for unknown ones.

## Start

You need Python 3.11 or later, [uv](https://docs.astral.sh/uv/), and git.

```sh
git clone https://github.com/yuiseki/ultrastronomy
cd ultrastronomy
uv run ultra demo
```

The demo runs the whole pipeline on synthetic light curves, offline, in a few seconds. It prints a table, a verdict, a sensitivity curve and the result of every gate.

For a real run, open your agent in this directory and say:

> Read AGENTS.md and take me through an ultrastronomy run. My budget is 30 minutes.

The agent writes a plan, locks it, makes about 50 small requests to public astronomy archives (roughly ten minutes), computes for a few more, and reports back. You can also do every step by hand: `uv run ultra status runs/<name>` always names the next command.

## What your agent can and cannot do

It can run a rediscovery mission, explore sky patches, check flagged stars against catalogues and independent data, explain what the numbers mean, and write down what it infers and what nobody checked. It cannot submit anything to a catalogue or record that a catalogue accepted something: those are a person's acts.

The harness is built so that an agent following the steps cannot get these wrong by accident: the verdict is computed by the program, the plan is hashed before data is read, the measured part of the report is text the program wrote, and the gates recompute every number from the data before a record can be exported.

The harness does not make a record trustworthy on its own. Files on a participant's machine can be edited by hand, a plan can be re-made after a peek at cached data, and a misleading sentence can be written without tripping the wording check. A record counts once someone else has recomputed it from data they downloaded themselves, which is one command: `uv run ultra verify contributions/<name> --refetch --confirm`. See [docs/design.md](docs/design.md) for what is enforced and what is not.

## How results are validated

- The plan (claim, threshold, comparison) is hashed, with the code and the mission files, before any data is read.
- The program computes every number and applies the decision rule. With fewer than 10 objects on a side it gives no verdict.
- The measured section of a report is generated. The agent's sentences are labelled inferred or unverified and kept in their own sections.
- Synthetic flares are injected and counted, on a made-up observing schedule: a check of where the criteria stop working on clean data, not of sensitivity on the real sky.
- A record carries the source, time and hash of every object used. Alerts are cut at a fixed date so that a later download gives the same rows.
- A pull request that adds a record is re-downloaded and recomputed by CI, using the code of the main branch and not the code in the pull request.
- `supported`, `rejected` and `undecided` are all results. A run that finds the screen does not work is kept.

"An AI found something" and "a finding was confirmed" are different statements. Exploratory studies are not recomputed by the gates: they carry their own `reproduce.py`, a plan committed before the independent data, and a candidate file whose states `uv run ultra candidates` checks for structure. Confirmation is a registering body's, not this repository's.

## Where it stands

[RESULTS.md](RESULTS.md) is generated from the contributed records and cannot be edited by hand without a test failing.

What happened, with commits: [docs/history.md](docs/history.md).

Rediscovery. Four records of the first period search and one of the second: the search re-finds about half of the variable stars other telescopes catalogued, and the uncatalogued stars it flags sit mostly at the observing schedule's one day and the Moon's month. That finding produced the second version, which masks those frequencies. Two records of the transients screen: two catalogue flags about the host galaxy do as well as the full screen.

Exploratory discovery. As of 2026-12-06, the canonical registry records **567 completed sky patches and 57,712 eligible ZTF r-band light-curve searches**; unique-source counts are not stored. P489–p538 added 1,449 eligible searches, with 20 raw threshold flags, 14 rejected, and six unresolved survivors; p539–p553 added 161 searches and two raw flags, one rejected as an alias/schedule signal and one unresolved; p554 searched 10 with no flags, p555 searched 15 and left one unresolved candidate, and p556 searched one, p557 five, p558 two, p559 seven, p560 fifteen, p561 twelve, p562 fourteen, p563 seventeen and p564 twelve; neither produced a flag. p565 had zero eligible curves; p566 searched 20 and p567 searched four; neither produced a flag. P521 searched four curves and produced no threshold flags; p522 searched 15 and p523 searched 12, both with no flags. P524 selected a cone containing 120 r and 26 g light curves, but none passed its locked eligibility criteria; p525 searched one, p526 searched seven, p527 searched 25, p528 seven, p529 one, and p530 eleven eligible curves; p531 had 96 r-band and 2 g-band measurements in its cone but zero eligible r-band curves; p532 searched 14, p533 searched 17, and p534 searched 4, p535 searched 26, p536 searched 17, p537 searched 5, p538 searched 16, p539 searched 18, p540 searched 18, and p541 searched one eligible curve. None produced flags. P520 searched 15 curves and left one unresolved signal (`ZTFDR-841207100003497`; r 1.343928 d, g 1.343905 d). It is positionally associated in SIMBAD with PG 0931+691, whose record includes a `V*` object type; this does not establish whether this period was previously reported. A post-hoc audit found the p520 VizieR response was incomplete despite HTTP 200 (`QUERY_STATUS=OVERFLOW` and nested `ERROR`), so its recorded `not_found_in_searched_catalogues` value cannot support novelty. The original result is preserved; novelty remains unchecked and no ATLAS request was made. See the [p520 result](studies/2026-12-05-hats-n5-1902-p520/report.md) and [VizieR response audit](studies/2026-12-06-p520-vizier-audit/report.md). P501, p503, p504, p505, p506, p507, p508, p509, p510, p512, p514, p515, p516, p518, p519, p521, p522, p523, p524, p525, p526, p527, p528, p529, p530, p531, p532, p533, p534, p535, p536, p537, and p538 produced no flags; p516 had 0 eligible curves, while p519 searched 18. P511 and p513 each produced one raw flag rejected for missing or mismatched clean g-band periodicity. P517 searched 21 curves; its sole raw flag (`ZTFDR-841210300006048`, 0.502862 d, `log10(FAP)` −110.453) was rejected as an alias or schedule signal. P513's source was `ZTFDR-841206200007091` (7.268575 d; `log10(FAP)` −16.099). P511 searched 22 curves; its one raw flag, `ZTFDR-841211400001018` (24.970669 d; `log10(FAP)` −19.869), was rejected because a clean g-band counterpart was absent or period-mismatched. P502 searched 23 curves and produced one candidate, `ZTFDR-841207200001955` (r 1.098380 d; g 1.098506 d; 829 r and 787 g epochs; respective `log10(FAP)` −15.946 and −19.761). It has no VSX or SIMBAD match in the queried radii, but the VizieR all-catalogue response reported an ADQL service error after returning a partial table list; novelty remains incomplete. A Gaia DR3 match at 0.122 arcsec and a TIC counterpart are present; neither establishes that the measured variability belongs to that source. The exact-TIC TESS-SPOC and TGLC queries returned no rows; the separately planned Gaia-ID TGLC query timed out, so no independent time-series validation is complete. A bounded Gaia DR4 query found probable counterparts with epoch-photometry availability for the p502 source and its nearby comparison source, but the planned DataLink product request disconnected before returning data; no Gaia period test was possible. Batched exact-TIC TGLC and TESS-SPOC queries for the p489/p490/p492 survivors both returned zero rows; this does not establish absence of TESS coverage. p492’s later planned Sector 19 TESSCut test used 1,124 quality-zero cadences over 25.04 days. Its full-range maximum was 2.634787 d, while the strongest peak near the ZTF 1.727203 d period was 1.703016 d; the fixed pixel-amplitude map was not target-localized (central-to-outer median ratio 0.999). The precommitted recurrence and localization criteria failed, but sensitivity was not established, so the result is inconclusive and p492 remains unresolved. Its novelty remains insufficiently checked. p489’s planned Sector 19 TESSCut check also did not meet its period-recurrence or source-localization criteria: 1,124 quality-zero cadences over 25.04 days gave a full-range maximum at 2.634787 d and a central-to-outer amplitude ratio of 1.028. Sensitivity was not established, so p489 remains unresolved and novelty remains insufficiently checked. The identical full-range peak in the nearby p492 cutout is a possible shared time-series feature, not a proven instrumental cause. None of these candidates has been queued to ATLAS because the novelty gate is incomplete. Earlier survivors p489, p490, p492, and p500 also remain unresolved with incomplete all-catalogue checks. See the [p502 record](studies/2026-12-05-hats-n5-1902-p502/report.md), [p502 follow-up plan and outcomes](studies/2026-12-05-p502-independent-followup/), [p489/p490/p492 TGLC follow-up](studies/2026-12-05-p489-p490-p492-tess-followup/), [p489 Sector 19 TESSCut result](studies/2026-12-06-p489-tesscut-followup/report.md), [candidate follow-up](studies/2026-12-05-operational-followup/report.md), [VizieR metadata-route reports](studies/2026-12-05-vizier-tap-schema/report.md), [FAP/alias pilot](studies/2026-12-05-hats-fap-alias-pilot/report.md), and [deterministic-workflow review](studies/2026-12-05-deterministic-workflow/report.md). These are light-curve searches, not unique sources. As of the latest reconciliation, the canonical ATLAS queue has **10 validated tasks: 6 `independently_supported`, 4 `unresolved`, and 0 queued**. The earlier 5 supported, 3 unresolved, 2 queued tally was correct before two jobs completed; Gaia DR3 2828937044813337216 is now independently supported, while Gaia DR3 2829307099195717504 remains unresolved. The registry lists 11 historical novelty-priority IDs, a separate cohort: five map to independently supported jobs, four to unresolved jobs, and two have no ATLAS task. A post-hoc audit found that all 11 lack a complete unrestricted VizieR response: 10 candidates across 13 cached attempts failed the all-status check, and p520 was separately audited as incomplete. Treat novelty for this cohort as `insufficiently_checked`; the original records are preserved. Independent support does not establish novelty. See the [priority-candidate VizieR audit](studies/2026-12-06-vizier-novelty-cache-audit/report.md). `ZTFDR-482203300018724` fails the current sequential threshold; p520 `ZTFDR-841207100003497` remains novelty-unchecked after an incomplete VizieR response. See the [queue reconciliation](studies/2026-12-06-atlas-queue-reconciliation/report.md). Novelty completeness, signal support, external registration, and human action are separate state axes; no catalogue acceptance is recorded. Human actions are in [HUMAN_QUEUE.md](HUMAN_QUEUE.md); open ledger issues are in [studies/LEDGER_ISSUES.md](studies/LEDGER_ISSUES.md).

The retrospective registry-yield audit through p540 counted 3,651 raw threshold flags, 3,557 recorded rejections, and 94 post-triage candidate records over 43.49 hours of recorded compute (runtime recorded for 539/540 patches). These are not unique-source counts, novelty-complete results, or independently supported discoveries. Npix 7832 had the highest descriptive candidate-record yield per recorded compute hour (4.24/h, five records); Npix 7605 had 3,073 raw flags but only seven post-triage records. Patch selection is nonrandom, so these rates are exploratory and do not estimate sky-wide populations. See the [registry-yield audit](studies/2026-12-06-exploration-yield-audit/report.md). p541 was placed by the local partition selector in Npix 1902; only one curve met its frozen eligibility cuts and it produced no flag. P542–p554 and p556–p565 produced no surviving signals. P555 searched 15 eligible curves and left `ZTFDR-841207100002279` unresolved (r P=0.365814 d, g P=0.365802 d; 845 r and 808 g epochs; respective `log10(FAP)` −63.17 and −14.299). A Gaia DR3 source is matched at 0.107 arcsec and TIC 147605441 is present. Targeted catalogue searches found no VSX or SIMBAD matches, but the 38-table VizieR inventory is explicitly incomplete and one table query returned an error; novelty remains unchecked and the ATLAS gate is not met. A preregistered Sector 14 TESSCut analysis found a 0.997453 d full-range peak and failed period-recurrence and localization criteria; sensitivity was not tested. The PS1 DR2 test retained 77 detections and favored the 0.731628 d double-period alias, but its 10,000-permutation empirical tail was 0.04560, above the 0.01 criterion. Both follow-ups are inconclusive; the signal remains unresolved. See the [p555 result](studies/2026-12-05-hats-n5-1902-p555/report.md), [TESS follow-up](studies/2026-12-06-ztfdr-841207100002279-tess-sector0014/report.md), and [PS1 follow-up](studies/2026-12-06-ztfdr-841207100002279-ps1-validation/report.md). P553 left `ZTFDR-841207100001481` unresolved (r P=0.740389 d, g P=0.740456 d; 846 r and 794 g epochs); its catalog novelty search is incomplete. A prospective Sector 14 TESSCut follow-up did not recover the locked period as the full-range maximum and failed its spatial-localization threshold; the Pan-STARRS1 DR2 single-epoch test also failed its predeclared period-specificity rule (10,000 permutations, empirical tail 0.195). Sensitivity and correlated-error limits remain, so the target is unresolved. The incomplete novelty search leaves it ineligible for an ATLAS request under the current gate. See the [p553 result](studies/2026-12-05-hats-n5-1902-p553/report.md), [TESS report](studies/2026-12-06-ztfdr-841207100001481-tess-sector0014/report.md), and [PS1 report](studies/2026-12-06-ztfdr-841207100001481-ps1-validation/report.md).

p490's independent-data follow-up retrieved one 25-day Sector 0019 TESSCut pixel cube. A period-specific pixel map showed highly coherent phase across the field and only modest central contrast; it does not independently validate or exclude the ZTF signal. The initial background handling was invalid and is preserved with a correction note; the candidate remains unresolved and novelty-unchecked. See the [TESSCut follow-up report](studies/2026-12-06-p490-tesscut-photometry/report.md).

VizieR catalogue-inventory work also tested the distinct CDS static `cats.all` path once; that exact HTTPS path returned 404, and no inventory was obtained. This does not establish VizieR-wide unavailability or catalogue absence. Candidate novelty remains incomplete; see the [index-route report](studies/2026-12-06-vizier-cats-all-index/report.md).

## Contribute

When the gates pass, `uv run ultra export runs/<name>` copies the record (no raw data) into `contributions/`. Sharing it as a pull request is your decision, not the agent's. Reports of a skill that confused an agent, or of a gate that let something through, are as useful as runs. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Relation to Claudestronomy

[Claudestronomy](https://claudestronomy.com/) is a grants programme and community for people using AI agents on public sky data. ultrastronomy shares its aims and adopts the scientific practices it lists; [docs/design.md](docs/design.md) maps them one by one. ultrastronomy is an independent project. It is not affiliated with, endorsed by or sponsored by Claudestronomy, macrogrants, or any AI provider.

## Status

- Review: the gates have been attacked three times by other agents and broken three times: 24 of 31 edited records passed the first version, then 9 of 10, then 8 of 10. Each case that can be closed locally is now a test. The fourth version has not been attacked. Expect it to break. What a determined forger can still do is listed in [docs/design.md](docs/design.md).
- Agents: rediscovery runs have been completed by Claude Code, by OpenCode with a free model, and by Qoder. The exploratory studies of 2026-12-01 and 02 were made by agents working for the maintainer. Codex and Gemini CLI have not been tried. The skills follow the [Agent Skills specification](https://agentskills.io/specification) and the entry point is a plain `AGENTS.md`. `CLAUDE.md` and `.claude/skills` only point Claude Code at `AGENTS.md` and `.agents/skills`; they hold nothing of their own.
- Missions: four, listed in `AGENTS.md`. `ztf-known-periods-v2` is the one to start with.
- Injection: uses a simplified model of when ZTF observes, not the real schedule, and ideal hosts.
- Screen: version 1 has known weaknesses, listed in `src/ultrastronomy/score.py`, and its thresholds have not been checked against the paper they are modelled on.
- Data: nothing from ZTF is redistributed here. Each run fetches its own from Fink.

What was measured about the harness and the skills themselves is in [evals/README.md](evals/README.md).

## Licence

Third-party data in `studies/` is not covered by the code licence: see [DATA_NOTICE.md](DATA_NOTICE.md).


Apache-2.0. The list of known objects is from Quintin et al. (2026), arXiv:2511.19016, CC BY 4.0.


The bounded HQ-002 VizieR route checks did not complete an all-catalogue search: two CDS URLs returned HTTP 404, and the distinct mirror and asynchronous TAP job-creation requests ended before an HTTP response. The official CDS status page currently reports degraded access during incident response. HQ-002 novelty therefore remains `insufficiently_checked`; see the [mirror route study](studies/2026-12-06-hq002-vizier-astro-mirror-check/report.md) and [TAP pilot](studies/2026-12-06-vizier-tap-async-schema-pilot/report.md).
