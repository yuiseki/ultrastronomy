# From rediscovery to discovery

ultrastronomy exists to let people contribute to real astronomical discovery with their spare AI capacity (`INITIAL_PROMPT.md`). Re-finding known objects is the quality check that comes first, not the goal. This document says how the project moves on from it: the stages, what a search must show before it is used on unknown objects, how a flagged object is followed up, and where the period search stands today.

Written 2026-12-01. Numbers are copied from `RESULTS.md` and the records; the records are the authority.

## The four stages

| Stage | Question | Who can do it | What it produces |
|---|---|---|---|
| Rediscovery | How many known objects does this search find, and how much else does it flag? | Any participant's agent | A record: recall and flag rate, recomputable |
| Discovery | Which objects does a measured search flag that no catalogue explains? | Any participant's agent | A list of flagged objects with their evidence, each in a stated state |
| Validation | Does each flagged object survive checks with data that played no part in flagging it? | Agents and people | Each object moved to `rejected`, `unresolved` or `independently_supported`, with evidence |
| Confirmation | Does the body that registers such objects accept it? | People, and the registering body | An entry in VSX, a TNS report, an MPC designation |

ultrastronomy supports the first three and helps prepare the fourth. An agent never treats its own judgement as confirmation, never submits anything to a registering body, and never announces a find. Submitting is a person's act, under their name, after they have understood the evidence.

What is forbidden is an unsupported claim, not a search. Rejected candidates and negative results are results and are kept.

## States of a flagged object

`src/ultrastronomy/candidates.py` checks the structure; `uv run ultra candidates <file>` runs it.

| State | Means | Enters from | Needs |
|---|---|---|---|
| `flagged` | The search's output passed its locked threshold | | The record that flagged it |
| `candidate` | Flagged and not removed by the mission's pre-registered automatic checks | `flagged` | The checks that ran, computed |
| `rejected` | Explained, with a reason: `catalogued`, `alias_or_schedule`, `neighbour_or_blend`, `instrumental`, `insufficient_data`, `not_reproduced`, `other_explained` | any open state | The evidence and the reason |
| `unresolved` | Checked, and the checks did not decide | `candidate`, `unresolved` | What was checked |
| `independently_supported` | The same signal is seen in data that played no part in flagging it, by a test fixed before that data was read | `candidate`, `unresolved` | External evidence with a link |
| `externally_confirmed` | A registering body accepted it | `independently_supported` | Recorded by a person, with the public entry's link |

The words correspond to practice: VSX distinguishes suspected from established variables and moderates every submission; the Transient Name Server separates an unclassified report from a spectroscopically classified one; the Minor Planet Center issues designations. "Candidate" here means only what the table says.

Every history entry says whether its study was exploratory (designed after its data was seen) or confirmatory (locked before). An exploratory `independently_supported` is a reason to run a confirmatory check, not a substitute for one.

## Constraints that were removed, and those kept

An audit on 2026-12-01 found that the MVP's scope, "re-find known objects first", had spread into a rule against searching at all: `AGENTS.md` said a run "is not looking for new objects" and that no mission searches for them; `docs/design.md` listed finding new objects as a non-goal; the skills forbade writing an object up as a candidate or doing any further analysis of it. Those sentences were rewritten. They were scope, not science.

Kept, because they are what makes a search trustworthy:

- plans locked before data; deterministic computation; recomputation by the gates and by `ultra verify --refetch`;
- measured text written by the program, the agent's inferences separate, unchecked things listed;
- the announcement lint on rediscovery reports, and no claim of a find anywhere;
- no submission to any catalogue or server by an agent;
- negative results kept;
- the compute lock: existing records stay recomputable.

## Is the period search ready for discovery?

Evidence: four verified records of `ztf-known-periods` (142 stars) and one of `ztf-known-periods-v2`, at 2026-12-01.

| Question | What the records show | Reading |
|---|---|---|
| Recall on independently catalogued variables | 28 of 60 at 10^-5 (35-59%), 26 of 60 at 10^-20 | About half. Enough to be useful on bright, regular variables; misses are many |
| Sensitivity | Injected sinusoids, largest record: 12 of 18 found at 0.2 mag, 3 of 18 at 0.02 mag; fewer in others | Faint variability is mostly missed. Sinusoids only |
| Flags among uncatalogued stars | 7 of 59 at 10^-5 (6-23%), 0 of 59 at 10^-20 | Not a false-alarm rate: VSX is incomplete |
| What the flags are | 9 of the 10 flagged at 10^-3 lie within 1 percent of 1 day, 1/3 day, the lunar month, or 1 day minus the lunar frequency | Mostly observing schedule and Moon. Exploratory reading |
| Effect of version 2's mask | One pair (31 stars): 1 of 14 flags removed, no catalogued period lost | One star. A second pair is pending verification |
| Look-elsewhere | The false-alarm probability counts the frequencies searched per star, not the stars searched | A search over many thousands of stars needs a threshold set for that number |
| Leakage | Catalogue labels never reach the search; periods compared afterwards | Holds |
| Independent data | ZTF g band (same telescope, other filter); ASAS-SN, ATLAS, Gaia DR3 variability, TESS | Exists. Access terms and depth not yet checked per survey |

Verdict: version 1 is not ready. Its flags are dominated by the observing schedule. Version 2 is plausible but tested on one pair. The search may be used for discovery once version 2 meets the criteria below on stars that no record used to design it.

## Three distinct modes of research

Discovery readiness criteria are not gates that forbid starting a search; they are criteria for what a **confirmatory** claim requires. ultrastronomy separates three modes:

| Mode | Purpose | Requirements | What it may claim |
|---|---|---|---|
| **Exploratory Discovery** | Search for unknown candidate objects worth follow-up | May start with an imperfect or partially measured method. Must declare `exploratory: true`, record hypotheses, thresholds, trials, and failures | Flagged objects and candidates with evidence; never a confirmed discovery |
| **Confirmatory Research** | Test a fixed hypothesis or measure a method's performance | Pre-registered plan locked before data, unused sky/data, multiple-testing and selection-bias accounting, independent recomputation | Supported / rejected / undecided claims on the pre-registered question |
| **External Confirmation** | Accepted astronomical registration | Performed by people and the registering body (VSX, TNS, MPC) | Public catalogue entry or designation |

Rediscovery and Exploratory Discovery run **in parallel** as an iterative scientific cycle:
1. Measure the search on known objects (Rediscovery)
2. Search uncatalogued stars for candidates (Exploratory Discovery)
3. Follow up candidates with independent data (Validation)
4. Analyse failure modes (aliases, blends, faint limits)
5. Improve the method in a new version
6. Re-evaluate on unused data (Confirmatory Research)

### Scientific distinctions that hold in every mode

- **Low recall is not low candidate reliability**: a search that misses half of known variables can still produce genuine candidates; recall governs completeness, not the truth of an individual object.
- **Alias proximity or missing external data is not proof of constancy**: a star near a daily/lunar alias or too faint for Gaia/ASAS-SN is unconfirmed or deprioritised, not proven non-variable.
- **Operational triage is not scientific refutation**: dropping a candidate from follow-up to save effort (e.g., due to crowding or schedule proximity) is an operational decision and must not be reported as disproving variability.

## Criteria for confirmatory performance claims and large-scale discovery

The criteria below (formerly treated as a hard gate blocking all discovery) are **provisional benchmarks for confirmatory performance claims** and for planning follow-up cost on large-scale automated searches. They do **not** block small-scale Exploratory Discovery.

1. At least 50 independently catalogued variables and 50 uncatalogued stars, from at least 20 patches (so confidence intervals are narrow enough to budget follow-up).
2. Recall on independently catalogued variables with the lower end of its 95% interval above 30 percent at the operating threshold.
3. Among uncatalogued stars flagged at that level, at most one in five with a period inside 2 percent of a schedule or lunar alias.
4. The threshold accounts for the number of stars searched: $10^{-(e + \log_{10} N)}$ for $N$ stars.

Exploratory Discovery with `ztf-uncatalogued-periods` may begin immediately on small patches (marked `exploratory: true`), while version 2 rediscovery runs continue in parallel to meet criteria 1–4 for confirmatory claims.

## The discovery mission, as designed

Name: `ztf-uncatalogued-periods`. Not implemented yet; this is the specification.

- Question: among ZTF stars of magnitude 13.5 to 19 that no VSX entry lies within 5 arcseconds of, which show a periodic signal by version 2's search at a level set for the number of stars searched?
- Search space: random patches drawn from the plan's seed, like the period missions; all stars in each patch with at least 100 epochs in r. Budget: the plan's `max_requests`; default 15 patches.
- Search: `periods2.best_periods`, unchanged. Threshold fixed in the plan.
- Automatic rejection, pre-registered, recorded as `rejected` with a reason: period within 2 percent of a schedule or lunar alias (`alias_or_schedule`); a VSX entry within 30 arcseconds or a brighter ZTF source within 5 arcseconds (`catalogued` or `neighbour_or_blend`); fewer than 100 epochs (`insufficient_data`).
- Output: a candidate file in the run directory, every flagged star in it, rejected ones included. Measured text by the program. Gates as for the period missions, plus `ultra candidates`.
- Validation, a separate study per candidate list: the same star's g-band light curve, and at least one survey that is not ZTF, each searched with the same code at the candidate's period with a test fixed before that data is read. Support is the period recovered within 1 percent or at half or double.
- Report wording: "flagged", "candidate", "rejected", "independently supported" as defined above. Never "discovered", "new variable", "confirmed".

Before implementing, check that this is not already done better: the ZTF periodic variable catalogue of Chen et al. (2020) lists, from memory and not checked here, several hundred thousand periodic variables from ZTF data. Read it before implementing. Whether a star in it counts as `catalogued` is a decision for the implementer, to be stated.

## Follow-up of objects already flagged (exploratory)

Ten uncatalogued stars were flagged at 10^-3 in the verified records of version 1. They are inputs for a validation study. Any such study is exploratory: their periods have been seen.

| Star | Record | Period (days) | log10 FAP | Epochs | Near |
|---|---|---|---|---|---|
| ZTFDR-736206400040315 | 2026-12-01-claude | 0.994669 | -17.6 | 802 | 1 day |
| ZTFDR-797216300000746 | 2026-11-23-qoder | 29.537164 | -7.9 | 403 | lunar month |
| ZTFDR-796213300010174 | 2026-11-23-qoder | 1.034975 | -7.6 | 679 | 1 day minus lunar |
| ZTFDR-822206100012290 | 2026-12-01-opencode-v1 | 29.467468 | -7.2 | 290 | lunar month |
| ZTFDR-736206400014262 | 2026-12-01-claude | 29.560691 | -7.0 | 810 | lunar month |
| ZTFDR-530201300009245 | 2026-12-01-claude | 0.994551 | -6.5 | 451 | 1 day |
| ZTFDR-530201300009293 | 2026-12-01-claude | 0.332413 | -6.2 | 402 | 1/3 day |
| ZTFDR-382206400136116 | 2026-12-01-claude | 0.994531 | -3.9 | 451 | 1 day |
| ZTFDR-758211200001071 | 2026-12-01-opencode-v1 | 1.035005 | -3.1 | 307 | 1 day minus lunar |
| ZTFDR-382206400157832 | 2026-12-01-claude | 0.368914 | -3.3 | 136 | none (2.711 cycles per day) |

Nine are expected to be rejected as `alias_or_schedule`. Recording that, with the evidence, is a useful result: it measures what the version 1 search's flags are. The tenth is the only one whose period is not near an alias; it was flagged at a loose level from few epochs.

Coordinates are not in the records; they are in each light curve from IRSA, which `ultra verify --refetch` downloads to `.cache/verify/<record>/`.

## Handover: what to do next, in order

1. Verify the pending pair `2026-12-01-sonnet-v1` and `-v2` (seed 91239114, 14 patches), held in a scratch directory outside the repository because the agent that made them was stopped before verifying. If they are not available, start a new pair. Their own measured text reports, at 10^-5: version 1 11 of 22 found and 3 of 27 flagged; version 2 11 of 22 and 0 of 27. Unverified.
2. Collect version 2 runs on new seeds until criterion 1 holds; use OpenCode for runs (its free tier lasts). Pair each with version 1 when cheap.
3. Write the validation study of the ten stars above as `studies/2026-12-xx-flagged-v1/`: a plan (exploratory, stated), the candidate file, the evidence. Use the g band and one non-ZTF survey. Do not change any record.
4. Implement `ztf-uncatalogued-periods` as specified, tests first, in new modules, with the cross-match decision about Chen et al. (2020) made and stated.
5. Only when criteria 1 to 4 hold for version 2: a confirmatory discovery run.

Every step goes into `notebook/` as it happens and is committed.
