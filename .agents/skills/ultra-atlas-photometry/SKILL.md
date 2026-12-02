---
name: ultra-atlas-photometry
description: Validate a flagged variable star with independent ATLAS Forced Photometry (c and o bands) - Gaia DR3 identity, the request conditions, the machine queue, c/o quality checks, blind and targeted period verification, sensitivity and blending, and the state update in a study. Use when an object needs non-ZTF time-series photometry from ATLAS, before sending or checking an ATLAS Forced Photometry task, or when analysing a downloaded ATLAS file.
license: Apache-2.0
compatibility: Requires Python 3.11+ and uv. New tasks need a person's ATLAS Forced Photometry account, whose token the code reads from the environment variable FORCEDPHOT_API_TOKEN.
---

# ultra-atlas-photometry

ATLAS Forced Photometry gives optical time series in `c` (cyan, 420 to 650 nm) and `o` (orange, 560 to 820 nm), useful at about 11 to 18 mag. It is the independent data used so far to test whether a periodic signal flagged in ZTF reproduces in another telescope (`docs/research-workflow.md`, "Independent validation").

## When to use

- An object in a study (`candidate` or `unresolved`) needs data that played no part in flagging it: the Validation stage of `docs/discovery.md`.
- An ATLAS task is pending in `studies/atlas-job-queue.json` and is to be checked, or a downloaded file is to be analysed.

## Inputs

- Target identity: Gaia DR3 `source_id` (it names the object), J2000 coordinates, proper motion, and the neighbours within 7" (`docs/aavso-vsx-requirements.md`, section 4.3).
- The validation plan, `studies/<name>/plan.md`, committed before any ATLAS output is read: predicted period(s) (P, 2P), tolerance, quality cuts, acceptance rule.
- The object's novelty status. `insufficiently_checked` blocks a request.
- For a new request: the approval of the person running you (below).

## Tools and data

- `src/ultrastronomy/atlas_queue.py`: the machine queue (`AtlasJobQueue`, duplicates refused), `submit_atlas_task` to send a request, `check_atlas_task` to check one. Nothing polls on its own.
- Downloaded files live in the ATLAS data directory outside the repository, named in the person's environment. Raw ATLAS data never enters git.
- Column definitions, API notes, the task 5424357 example, citations and the required acknowledgement: [references/atlas-reference.md](references/atlas-reference.md).
- `uv run ultra candidates studies/<name>/candidates.json`.

## When a request may be sent

All conditions of `docs/research-workflow.md`, "ATLAS forced photometry", must hold: the person running you has approved it (for this request, or by a standing approval in their own instructions, as the maintainer has for their own agents); the novelty checks passed with no `insufficiently_checked`; the ZTF `catflags == 0` period checks passed; the validation plan is committed; the queue has no job for the object. Neither this skill, the repository, nor the presence of `FORCEDPHOT_API_TOKEN` approves anything. Accounts are a person's: never create one.

## Steps

1. Confirm the Gaia DR3 identity, propagate the epoch 2016.0 position to J2000, and audit neighbours within 7" and up to 30".
2. Look in `studies/atlas-job-queue.json` and in the ATLAS data directory for an existing task or file for this object. Reuse it; never send a duplicate.
3. Check the conditions above. If any fails, stop and say which.
4. Send with `submit_atlas_task`: reduced images (`use_reduced = true`) for a persistent variable, and an explicit MJD window written in the plan. Record the task in the queue. The token is read by the code from the environment; never read, print, log or commit it or any `.env` file. Respect the service's terms and rate limits.
5. Do not wait. Check pending tasks with `check_atlas_task` between patches or other work, not in a tight loop. When a result is ready, download it to the ATLAS data directory and record task id, parameters, retrieval time and SHA-256 (full, not truncated) in the study's `evidence/`.
6. Band by band: split `F == "c"` and `F == "o"`, record raw counts, apply the cuts of the plan (for example `err == 0`, positive flux and magnitude, `uJy/duJy >= 5`, `chi/N <= 10`, `dm <= 0.25`). ATLAS `MJD` is geocentric exposure start; never mix it silently with ZTF `HMJD`.
7. Run the frozen `periods2.best_periods` blind per band (at least 50 points), then the targeted fits at P and 2P the plan names. Plot two cycles with error bars.
8. Check sensitivity (`mag5sig`, median `dm` against the expected amplitude), Gaia neighbours within 7", and daily and lunar aliases (`periods2.masked`, `mission_discovery.near_alias_2pct`).
9. Record the result in a new study under `studies/` (`plan.md`, `reproduce.py`, `evidence/`, `plots/`, `candidates.json`, `report.md`) without editing earlier records. `independently_supported` only if the blind criterion fixed in the plan passes, with the task URL and hash; otherwise `unresolved`, or `rejected` with `not_reproduced` only when sensitivity was shown sufficient and no signal appears. Cite the ATLAS papers and include the acknowledgement.

## Success

The plan was committed before ATLAS data was read, raw data stays outside git with its SHA-256 recorded, no token appears in any log or commit, `uv run ultra candidates` prints `ok`, and the scientific state matches the evidence. Novelty and registration states are unchanged by this step.

## Typical failures

- Treating the token, the repository or this skill as approval, or sending a request for an object whose novelty is `insufficiently_checked`.
- Printing, echoing or committing `FORCEDPHOT_API_TOKEN` or `.env` contents.
- Waiting on a pending task instead of going on with other work.
- Difference images (`use_reduced = false`) for a persistent variable without accounting for the reference flux.
- Mixing ATLAS `MJD` with ZTF `HMJD` when comparing phases (offsets up to about 0.0058 d).
- `independently_supported` from a targeted fit alone when the blind periodogram did not meet the locked criterion; missing citations or acknowledgement.
- A machine-specific absolute path in a new record. Use paths relative to the ATLAS data directory.

## Verification

- `uv run ultra candidates studies/<name>/candidates.json` exits 0 (`ok`).
- `git log` shows `plan.md` committed before the ATLAS data was read.
- `git status` shows no raw ATLAS file, no `.env` file and no edit to earlier records; `git diff` holds no token and includes the citations and acknowledgement.

## Example

For Gaia DR3 4408556953212027520 (ZTF light curve `ZTFDR-430213200005392`, r = 16.82, no Gaia neighbour within 17"), task 5424357 was requested with `ra = 244.123523`, `dec = +0.674412`, `mjd_min = 57800.0`, `mjd_max = 61041.0`, `use_reduced = true`. The validation plan was committed before the results were read, the file was saved outside git with its SHA-256, and blind `periods2` and targeted P and 2P checks were run separately on `c` and `o`. See [references/atlas-reference.md](references/atlas-reference.md).
