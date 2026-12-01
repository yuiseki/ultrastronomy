---
name: ultra-atlas-photometry
description: Validate a variable-star candidate independently using ATLAS Forced Photometry (c and o bands) from Gaia DR3 identification through authenticated retrieval, c/o quality checks, blind and targeted period verification, sensitivity and blending assessment, and candidate state updates. Use when a candidate from ZTF or another survey needs independent non-ZTF time-series photometry from ATLAS, or before submitting or retrieving an ATLAS Forced Photometry task.
license: Apache-2.0
compatibility: Requires Python 3.11+, uv, and a human-registered ATLAS Forced Photometry account/token (environment variable `FORCEDPHOT_API_TOKEN`) for new or uncached tasks.
---

# ultra-atlas-photometry

ATLAS Forced Photometry provides independent optical time-series photometry in `c` (cyan, 420–650 nm) and `o` (orange, 560–820 nm) bands (~11–18 mag). Use it to test whether a periodic variable-star candidate found in ZTF (or another survey) reproduces in an independent telescope without blending.

## When to use

- A periodic candidate (`unresolved` or `candidate`) needs non-ZTF independent observational validation (`docs/discovery.md`, Stage 3).
- A human researcher has an existing ATLAS Forced Photometry Task ID or wants to submit one using their own registered account.

## Inputs

- Target identity from Gaia DR3: `source_id`, J2000 coordinates (`RA`, `Dec`), proper motion, and neighbour audit within 7" (ATLAS indicative contamination radius; `docs/aavso-vsx-requirements.md`, Section 4.3).
- Frozen validation plan (`studies/<name>/plan.md`) locked **before** reading ATLAS output: predicted period(s) ($P$, $2P$), match tolerance, quality cuts, and acceptance rule.
- Existing local ATLAS file or Task ID (reused first), or human approval + environment-provided `FORCEDPHOT_API_TOKEN` for a new task.

## Tools and data

- Official service and documentation: [ATLAS Forced Photometry](https://fallingstar-data.com/forcedphot/), [Output Description](https://fallingstar-data.com/forcedphot/resultdesc/), [API Guide](https://fallingstar-data.com/forcedphot/apiguide/), [TNS/Shingles et al. (2021)](https://www.wis-tns.org/node/97546).
- Column definitions, API workflow, Task `5424357` example, citations, and mandatory acknowledgement: [references/atlas-reference.md](references/atlas-reference.md).
- Candidate validator: `uv run ultra candidates studies/<name>/candidates.json`.

## Steps

1. **Confirm Gaia DR3 identity and J2000 coordinates**: Resolve the Gaia DR3 `source_id`, propagate Epoch 2016.0 to J2000 for input coordinates, and verify neighbours within 7" (and up to 30").
2. **Reuse & deduplicate before requesting**: Check `studies/atlas-job-queue.json` (`src/ultrastronomy/atlas_queue.py`) and `/home/yuiseki/Workspaces/data/ultrastronomy/atlas/` first. Never submit a duplicate task for the same target/coordinates and MJD range.
3. **Human pre-approval, rate limits & token hygiene**: Accounts belong to the human researcher—never register an account autonomously. Never read, print, log, or commit `FORCEDPHOT_API_TOKEN` or `.env` files; pass the token only via environment variable into the `Authorization: Token ...` header. The human researcher has granted blanket pre-approval for ATLAS API requests **only for high-priority candidates that have already passed novelty/prior-literature screening and ZTF `catflags == 0` quality & period verification**. Respect ATLAS terms of service and rate limits; do not guess unknown quotas or issue bulk requests. Manage pending ATLAS jobs in the machine queue `studies/atlas-job-queue.json` (not `HUMAN_QUEUE.md`) and continue exploring other regions while tasks run.
4. **Configure task parameters**: For persistent variable stars, select **reduced images** (`use_reduced = true`) rather than difference images, and fix an explicit `[mjd_min, mjd_max]` window (e.g., `57800.0` to `61041.0` matching ZTF cutoffs). Submit via Web UI or REST API (`POST /forcedphot/queue/`), then record the Task ID.
5. **Poll status & download**: Query `GET /forcedphot/queue/<task_id>/` until `finishtimestamp` and `result_url` are populated (respect server load; poll every few minutes, never tight-loop). Download the raw text file to local immutable storage outside git and record its SHA-256 checksum, Task ID, parameters, and retrieval timestamp in `evidence/input-manifest.json`.
6. **Band-by-band (`c` / `o`) quality checks**: Separate `F == "c"` and `F == "o"`. Record raw counts and apply documented quality filters: `err == 0`, positive flux/mag (`m > 0`, `dm > 0`, `uJy > 0`, `duJy > 0`, `uJy/duJy >= 5`), reasonable PSF fit (`chi/N <= 10`), and error bound (`dm <= 0.25`). Keep ATLAS `MJD` (geocentric exposure start, 30 s exposures) explicit; never silently mix with ZTF `HMJD`.
7. **Blind and targeted period verification**: Run frozen `periods2.best_periods` (blind, $n \ge 50$) per band, then run targeted harmonic fits at $P$ and $2P$. Generate original 2-cycle bright-up phase plots with error bars.
8. **Sensitivity, blending, and schedule evaluation**: Inspect `mag5sig` and median `dm` against the expected optical amplitude; check 7" Gaia neighbours and daily/lunar aliases (`periods2.masked`, `near_alias_2pct`).
9. **State decision & study record**: Save `plan.md`, `reproduce.py`, `evidence/`, `plots/`, `candidates.json`, and `report.md` in an independent directory under `studies/` without editing earlier records. Promote to `independently_supported` (with the Task URL and SHA-256) **only** if the pre-registered blind criterion passes; otherwise keep `unresolved` (or `rejected:not_reproduced` only when sensitivity is demonstrably sufficient and no signal appears). Cite ATLAS papers and include the official acknowledgement.

## Success

- The frozen validation plan predates reading ATLAS data, raw data stays outside git with a recorded SHA-256, no token appears anywhere in logs or commits, `uv run ultra candidates` prints `ok`, and the candidate state matches the evidence.

## Typical failures

- Printing, echoing, or committing `FORCEDPHOT_API_TOKEN` or `.env` contents.
- Using difference images (`use_reduced = false`) for persistent variable stars without accounting for reference-frame flux.
- Mixing ATLAS geocentric `MJD` with ZTF heliocentric `HMJD` when comparing phases directly (up to $\pm 0.0058\text{ d}$ offset).
- Submitting a new task without checking existing tasks/local files or without human approval.
- Promoting a candidate to `independently_supported` from a targeted fit alone when the blind periodogram did not meet the locked threshold, or omitting ATLAS citations/acknowledgement.

## Verification

- `uv run ultra candidates studies/<name>/candidates.json` exits 0 (`ok`).
- `git status` shows no raw ATLAS data files, no `.env` files, and no edits to earlier records.
- `git diff` contains no token strings and includes required ATLAS citations and acknowledgement.

## Example

For Gaia DR3 `4408556953212027520` (`ZTFDR-430213200005392`, $r = 16.82$, 0 Gaia neighbours within 17"), the human researcher submitted ATLAS Task `5424357` (`ra = 244.123523`, `dec = +0.674412`, `mjd_min = 57800.0`, `mjd_max = 61041.0`, `use_reduced = true`). The agent locked `studies/2026-12-01-ztfdr-430213200005392-atlas-validation/plan.md` before reading results, polled status via environment-provided `FORCEDPHOT_API_TOKEN` without displaying the token, saved `job5424357.txt` outside git with SHA-256, and ran blind `periods2` and targeted $P / 2P$ checks separately on `c` and `o` bands. See [references/atlas-reference.md](references/atlas-reference.md).
