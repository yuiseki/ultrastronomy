# Discovery reliability follow-up: interim findings

**Status:** exploratory retrospective audit, 2026-12-05. The plan was committed first (`67e5177`). This report distinguishes completed analyses from checks blocked by missing data or credentials. It does not claim a new variable star.

> **Audit correction (2026-12-05):** The canonical queue is 10 jobs: 5 `independently_supported`, 3 `unresolved`, and 2 `queued`. The first-pass counts below (4/4/2) were incorrect and are retained here as a dated record of the initial audit, not as current totals. The control result based on an added ≤10% flag-rate filter is also superseded for comparison purposes by a separately planned reselection described below; the original 0.68% result remains preserved as the output of that first implementation. For precise implementation deltas, reproduction and corrected counts, see [the correction and sensitivity analysis](../2026-12-05-control-reselection/report.md) and the added audit record below.

## P0 — repository and research state

At the audit commit, `studies/exploration-registry.json` records **386 completed patches and 53,274 eligible r-band light-curve searches** (cumulative; the p386 notification is reflected). This is a count of searches, not an independently enumerated count of unique celestial sources: the registry stores patch-level denominators, and the studies do not preserve every searched source identifier. For the flagged rows in the five anomaly patches plus five selected controls, the reproducible audit found 1,276 flagged rows and 1,276 distinct ZTF r light-curve IDs. This smaller count must not be confused with the full search denominator or with a Gaia-source census.

`studies/exploration-registry.json` has 10 novelty-priority IDs. Three remain explicitly `insufficiently_checked`: ZTFDR-430211200007048, ZTFDR-430212200004571, and HQ-003 / ZTFDR-430213100004619. Six others have completed catalogue checks recorded in their studies. ZTFDR-482203300018724 is a separate statistical exception: the threshold reevaluation says it fails the current sequential rule, so it must not be advanced on its ZTF result alone. The list of novelty-priority IDs is not a list of discoveries.

The ATLAS machine queue has 10 jobs: eight `validated` (four `independently_supported`, four `unresolved`) and two `queued`. The queued jobs are Gaia DR3 2829307099195717504 and 2828937044813337216; their plans say novelty checks completed. The current process environment has no `FORCEDPHOT_API_TOKEN`. The user-designated `/home/yuiseki/Workspaces/.env` was not read. Consequently, no request was submitted and the queue was left unchanged.

The ten novelty-priority light curves remain in separate state axes:

| ZTF DR24 r id | Science state in the latest applicable record | Novelty | External registration | Human action |
|---|---|---|---|---|
| `ZTFDR-430211200007048` | `unresolved` | `insufficiently_checked` | `not_submitted` | no queue item |
| `ZTFDR-430212200004362` | `independently_supported` | completed searches; no prior variability entry in those sources | `not_submitted` | HQ-004, `pending_human` |
| `ZTFDR-430212200004571` | `unresolved` | `insufficiently_checked` | `not_submitted` | no queue item |
| `ZTFDR-430213100003325` | `independently_supported` | completed searches; no prior variability entry in those sources | `not_submitted` | HQ-002, `pending_human` |
| `ZTFDR-430213100004619` | `independently_supported` | `insufficiently_checked` | `submitted_awaiting_review` (HQ-003, revid 853640) | HQ-003, `waiting_external` |
| `ZTFDR-482203300018724` | `unresolved` | prior record says `not_found_in_searched_catalogues` | `not_submitted` | no queue item; threshold reevaluation blocks advancement |
| `ZTFDR-488212100018457` | `unresolved` | completed checks in its novelty study | `not_submitted` | no queue item |
| `ZTFDR-488212400034592` | `independently_supported` | completed checks in p146; no entry in searched sources | `not_submitted` | no queue item |
| `ZTFDR-598204100004979` | `unresolved` | completed checks in p251; no entry in searched sources | `not_submitted` | ATLAS locally `queued`; not a human registration action |
| `ZTFDR-598208400012345` | `unresolved` | completed checks in p238; no entry in searched sources | `not_submitted` | ATLAS locally `queued`; not a human registration action |

“Completed searches” is scoped to the referenced studies and does not mean absence from every publication or catalogue. The first three rows with incomplete VizieR inventories remain incomplete despite their other checks.

`HUMAN_QUEUE.md` has four human items: HQ-003 submitted by the maintainer and awaiting external review; HQ-002 and HQ-004 pending human action after the first-contributor slot frees; HQ-001 on hold. External-registration state remains separate from scientific support and catalogue-search completeness. No VSX action or registration state was changed.

Gaia DR3 4281707018268524928 remains `independently_supported` by ATLAS task 5440520 under its committed plan. That supports a repeatable periodic signal across ZTF and ATLAS; the existing report lists a Gaia neighbour 4.618 arcsec away (G=19.905) and explicitly says no pixel-level source-attribution test was performed. The possible blend is therefore still unresolved. A Gaia-G magnitude difference alone cannot be converted into the contaminating flux fraction in ATLAS `o`; no source-specific variability or image-level separation was established here. The scientific-support state was not promoted or demoted.

## P1 — high flag-rate patches

The original first-pass script read committed summaries and selected controls with an added 0–10% flagged restriction. That restriction was absent from the committed plan, so the initial control result below is preserved as a historical sensitivity result and is superseded for plan-faithful comparison by the separately committed reselection. See [the corrected control report](../2026-12-05-control-reselection/report.md) for the implementation delta and revised estimates.

| Patch | Eligible | Flagged | Rate (95% Wilson interval) | Dominant period among flags | Alias triage | g-band harmonic match |
|---|---:|---:|---:|---:|---:|---:|
| p020 | 206 | 202 | 98.1% (95.1–99.2%) | 0.19956 d (193/202) | 197 | 2/90 found |
| p089 | 681 | 583 | 85.6% (82.8–88.1%) | 0.19956 d (564/583) | 571 | 22/309 found |
| p090 | 182 | 176 | 96.7% (93.0–98.5%) | 0.19956 d (172/176) | 175 | 7/75 found |
| p137 | 309 | 154 | 49.8% (44.3–55.4%) | 0.19956 d (144/154) | 148 | 7/124 found |
| p166 | 153 | 146 | 95.4% (90.9–97.8%) | 0.19956 d (143/146) | 145 | 4/87 found |
| **Targets pooled** | **1,531** | **1,261** | **82.4% (80.4–84.2%)** | **1,216/1,261 (96.4%)** | **1,236/1,261 (98.0%)** | **42/685 found (6.1%)** |
| **Controls pooled** | **2,191** | **15** | **0.68% (0.42–1.13%)** | — | — | — |

The period 0.19956 d corresponds to 5.011024 cycles/day. The frozen `near_alias_2pct` code returns `within 2% of 1/5 day (0.200000 d)`. It lies just outside `periods2`'s ±0.01 cycles/day daily-frequency mask, while the later 2% triage catches it. Thus the principal signature is consistent with residual power just beyond the search mask around the fifth daily harmonic; the existing downstream triage rejected nearly all such flags. It is not evidence that the sources vary at that period.

The target summaries also show 1,219 of 1,261 flags with `g_band_missing_or_period_mismatch`; only 42 of 685 flags with a found g series have an r/g harmonic match. Median flagged-object `log10(FAP)` by target patch ranges from -17.9 to -29.8. These are nominal values from the frozen white-noise calculation, not empirical probabilities. The high values, repeated period, alias labels, and weak two-band agreement jointly support a cadence/alias explanation for the *flag-rate anomaly*. They do not identify whether its origin is the observing schedule, detector, calibration, time-correlated photometric noise, or extraction.

The controls are in a different sky region and HATS partition; therefore the contrast cannot rule out a regional or field-level cause. This environment has no local HATS light-curve store at the documented default path, and the committed summaries do not retain timestamps, per-epoch errors, unflagged per-object rows, detector/field identifiers, or residuals. No time/field/detector stratification, block-resampling null, extraction audit, or common-mode test could be run. These hypotheses remain unresolved, rather than disproved. The p090 worktree files were already modified or untracked at audit time; this study deliberately reads the immutable input blobs at revision `86e5bc06df2fdb0166538a5e9e8864734555c80d` and leaves those worktree changes untouched.

### P2 — statistical calibration and detection sensitivity

The alpha-spending arithmetic is valid as a union-bound allocation **if each object's nominal p-value is calibrated under its null**: patch k assigns each of n_k tests alpha `10^-5/[k(k+1)n_k]`, and the patch total is `10^-5/[k(k+1)]`; summing from k=1 to K gives `10^-5 K/(K+1) < 10^-5`. This is a property of the allocation, not empirical validation of `periods2`'s FAP. The sequential rule began at p014; older p001–p013 used different rules and are not covered by treating the whole historical search as one sequential-rule run.

No observed-cadence null, correlated/common-mode simulation, injection/recovery grid, known-variable completeness estimate, or r/g sensitivity comparison was performed. Those need the raw time/error series, which are absent locally. No finite simulation can directly validate the extremely small tail values reported here; any future calibration must state its resolvable probability floor. No algorithm or historical result was changed.

## P3/P4 — independent validation and novelty

The two requested Gaia candidates have committed ATLAS plans and local `queued` entries but no task IDs. Since the API token is absent from the process environment and the designated `.env` is off-limits, submission is blocked and no credential was exposed. The existing queue has not been modified.

Alternative-survey suitability is preliminary, based on official instrument/archive descriptions and the candidate records, not a coverage query or downloaded light curve. TESS supplies time series at 21 arcsec/pixel; this cannot spatially isolate the 4.618-arcsec neighbour of Gaia 4281707018268524928 in an ordinary aperture. Its target-pixel products could support a pixel-level blend model if sectors cover the source, but coverage and target-pixel availability were not checked. ASAS-SN has 8-arcsec pixels and a typical ~15-arcsec FWHM, so it would also blend that 4.6-arcsec pair; it is a poor attribution test for this source. For the p238 target, the nearest Gaia neighbour is 23.567 arcsec away, about 1.1 TESS pixels or 1.6 ASAS-SN FWHM; whether it contaminates depends on the actual aperture and image, which were not checked. The p251 plan reports no Gaia source within 30 arcsec, making either survey a cleaner potential time-series check, subject to archive coverage, cadence, filter and actual single-epoch sensitivity. The other ATLAS-unresolved novelty candidate, ZTFDR-488212100018457 (Gaia DR3 4281770583784770560), is fainter (`r=17.473`, `g=19.031`) and has a Gaia neighbour 5.700 arcsec away; its ATLAS `o`/`c` series did not meet the blind-period criterion and was too noisy to reject the ZTF period. TESS and ASAS-SN would have even more difficult sensitivity/blend attribution there; no coverage was checked. Pan-STARRS1's resampled 0.25-arcsec pixels can help resolve static neighbours, but the cited MAST product description is for stacked images and does not establish an independent periodic time series. No survey products were fetched. See [MAST TESS](https://archive.stsci.edu/missions-and-data/tess), [ASAS-SN Sky Patrol](https://www.astronomy.ohio-state.edu/asassn/public/), and [MAST Pan-STARRS](https://outerspace.stsci.edu/spaces/PANSTARRS/pages/298812317/PS1%2BSky%2Btessellation%2Bpatterns).

HQ-003's previous unrestricted VizieR query attempts did not complete, leaving its novelty `insufficiently_checked`. A new metadata-first, split-query plan was committed (`86e5bc0`) before trying the new method. The first metadata-only request to the CfA VizieR mirror returned HTTP 500 (586-byte HTML error; the endpoint, response hash and retrieval metadata are recorded in `studies/2026-12-05-vizier-hq003-batched/evidence/metadata-attempt.json`; the response body itself remains in the local cache outside Git). Per the fixed plan, no repeated request was sent. This does not complete the catalogue search; HQ-003 remains insufficiently checked, and the maintainer's VSX submission is untouched. The method-specific outcome is recorded in [its report](../2026-12-05-vizier-hq003-batched/report.md).

## P5 — strategy metrics and next search choice

For the five anomaly patches, recorded elapsed wall time totals 7,131.32 s for 1,531 searches: **12.9 searches/minute** and **10.6 flags/minute**. One object remained unresolved after local triage; none was independently verified by this patch-level analysis. These rates use `elapsed_sec`, not CPU time. The five selected controls took 3,584.66 s for 2,191 searches (36.7 searches/minute) and produced 15 flags. Workload and fields differ, so this is not a controlled efficiency comparison.

The studies do not consistently record external API request counts or per-request wait time, so those metrics cannot be reconstructed reliably from elapsed time. Magnitudes, epoch counts, and sky position are available only for flagged rows in the summaries; the unflagged denominator has no per-object table. No all-sky population inference is justified.

**Next exploration:** retain the frozen algorithm and continue patches away from the concentrated 7605 field region (p386 at RA 27.88°, Dec +3.89° completed normally). Keep the five anomalous fields' flags isolated as alias-dominated until timestamp and field-level diagnostics can be run; do not broaden or retune the mask using these same results. If the documented HATS time series becomes available, first compare cadence/window functions and residual autocorrelation in the flagged fields and a same-field low-flag control before any algorithm proposal.

## P6 — data conditions and record management

`docs/data-terms.md` already inventories source terms and the 12 tracked historical `external-cache.json` files (12,702,078 bytes at the documented audit commit), distinguishes redistributable from restricted sources, and recommends future records store URLs, retrieval time/status, hashes, and only result-critical extracted values. `studies/LEDGER_ISSUES.md` issue 11 remains open because the repository tip and Git history contain verbatim service responses and archival cutouts, and removal from the tip requires a maintainer decision. No existing response, study record, or Git history was removed or rewritten. Newly retrieved VizieR error content remains outside Git.

## Reproduction and verification

- Run `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run python studies/2026-12-05-reliability-followup/reproduce.py`.
- The summary reads Git blobs pinned to revision `86e5bc06df2fdb0166538a5e9e8864734555c80d`, avoiding dirty p090 worktree files. Evidence: `evidence/flag-rate-summary.json`.
- Unit tests: `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run pytest -q studies/2026-12-05-reliability-followup/test_reproduce.py`.
- Verification completed after analysis: the repository suite passed (1,179); four `ultra candidates` checks returned `ok`. The focused study tests also passed (3). GitHub Actions for plan commit `86e5bc0` passed; the final documentation and study commit still needs its own CI run.

## Not completed

P2 raw-data calibration, same-field systematics tests, new ATLAS submissions, completion of the HQ-003 catalogue search, and a full request-rate/selection-strata study remain open. The present environment lacks the HATS local store and ATLAS token; the VizieR metadata request failed. These are limitations, not negative scientific findings. No VSX work or discovery announcement was made.

## Dated correction and follow-up — 2026-12-05

### ATLAS queue and high-novelty subset

Recounting the canonical `studies/atlas-job-queue.json` gives **10 jobs total: 8 validated, of which 5 are `independently_supported` and 3 are `unresolved`, plus 2 `queued`**. This supersedes the prior paragraph's four/four split; it was a counting error. These are scientific-support/queue states only. The exact machine tally and source-file SHA-256 are preserved in [`evidence/atlas-queue-count.json`](evidence/atlas-queue-count.json).

The ten `novelty_candidate_ids` are a different cohort. Four map to `independently_supported` queue records, four to unresolved records (three validated jobs plus ZTFDR-482203300018724, which has no ATLAS job and fails the current sequential threshold), and two to queued jobs. Three of the ten still have incomplete catalogue checks: ZTFDR-430211200007048, ZTFDR-430212200004571, and HQ-003 / ZTFDR-430213100004619. The last of these is one of the four high-priority `independently_supported` records, illustrating why signal support does not establish novelty. Among the seven with completed novelty checks, three are independently supported, two unresolved, and two queued; one of the two unresolved records (ZTFDR-482203300018724) is not eligible for advancement under the current sequential threshold. Thus the currently threshold-eligible, novelty-complete subset is 3 independently supported, 1 unresolved, and 2 queued. The fifth independently supported queue record, Gaia DR3 4408556953212027520, is outside the registry's ten novelty-priority IDs. None of these counts is an external-registration count.

### Control-selection implementation discrepancy and sensitivity reanalysis

The committed plan says to select nearest completed `periods2` patches with the same `catflags == 0` selection and eligible counts within a factor of two. The original script added an unplanned `n_flagged / n_searched <= 0.10` eligibility condition. The registry does record the exact `quality_filter` string, but the original selector did not test it; all five controls it happened to select do show the planned `catflags == 0, r=[15.5,18.2]` string. Two original controls, p006 and p009, predate the sequential alpha-spending rule introduced at p014. Those differences make the original 0.68% control rate a result of an outcome-conditioned, mixed-threshold-era control selection, not the plan as written.

A separate retrospective plan was committed as `bed7332` before this sensitivity analysis. Its executable selector enforces the exact quality-filter string and p014-or-later, does not impose a flag-rate cap, excludes all five target patches from the control pool, and chooses five distinct nearest patches. It selects p120 (12.23% flags), p016 (1.65%), p178 (23.53%), p149 (31.16%), and p126 (23.58%). On the committed summaries pinned to `f6983f5c9ecd6cd0f6ef0aa766c00a2df3af69cf`, the original targets remain 1,261/1,531 = **82.36%**; the reselected controls are 165/1,184 = **13.94%** (95% Wilson interval 12.08–16.03%). These controls include four nearby p7605 patches, so the contrast is smaller than the original 82.36% versus 0.68% but still elevated. This is exploratory and post hoc, not a causal or confirmatory test; nearby patches may share observing conditions. The original evidence remains intact. Reproduction: `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run python studies/2026-12-05-control-reselection/reproduce.py`.

### HATS data location: scope of the absence finding

The current process has none of `ULTRA_DATA_DIR`, `ULTRA_HATS_DIR`, or `ULTRA_ZTF_PARQUET` set. Under the documented default, `/home/yuiseki/Workspaces/data/ultrastronomy/hats/ztf_dr24` does not exist in this runtime; neither does the specific p386 Parquet path or its `partition_info.csv`. This establishes only that the documented default and exact partition are unavailable in this runtime. It does **not** establish that HATS data is absent from the host/mother ship or from every separately configured or mounted location. The committed p386 run log says a local partition loaded successfully in 0.5 s, but neither the log nor the committed execution settings retain the effective path or the environment-variable values at that run. No filesystem-wide scan or bulk download was performed. A future rerun should first record the effective non-secret data path and partition hash in its evidence.

### Alias-suppression hypothesis

The recurring 0.19956 d (5.011024 cycles/day) peak could suppress the recovery of a real period if it becomes the strongest periodogram peak. This is plausible given the observing-window relation and the one-best-period pipeline, but current patch summaries cannot show a hidden astrophysical period. No algorithm was changed. A prospective fixed analysis plan was committed at `d0bdb97` in [the alias-suppression study](../2026-12-05-alias-suppression/plan.md). It calls for actual-cadence window spectra and frozen-code injection/recovery, and explicitly limits the conclusion to a cadence mechanism rather than source variability. The listed HATS partitions must be available before that analysis can begin.

### ATLAS credential handoff and resume command

The current shell has no `FORCEDPHOT_API_TOKEN`; the user-designated `/home/yuiseki/Workspaces/.env` was not read. The two queued jobs remain Gaia DR3 2829307099195717504 (`gaia-2829307099195717504-reduced`) and 2828937044813337216 (`gaia-2828937044813337216-reduced`); both have committed validation plans and completed novelty checks. To resume, the maintainer can enter the token interactively into the process environment and submit only these existing queue keys from the repository root. The token is not echoed, placed in shell history, or written to a file:

```bash
IFS= read -r -s -p 'ATLAS token: ' FORCEDPHOT_API_TOKEN
printf '\n'
export FORCEDPHOT_API_TOKEN
uv run python -c 'from pathlib import Path; from ultrastronomy.atlas_queue import AtlasJobQueue; q=AtlasJobQueue(Path("studies/atlas-job-queue.json")); [print(key, q.submit_job(key).get("task_id")) for key in ("gaia-2829307099195717504-reduced", "gaia-2828937044813337216-reduced")]'
rc=$?
unset FORCEDPHOT_API_TOKEN
exit "$rc"
```

If the command fails after a job is recorded as `submitting`, do not resubmit it: first inspect the ATLAS task list and resolve that queue state using the documented `resolve_submitting` procedure. Only task IDs are printed. No external request was sent during this correction.

### Latest operational update — 2026-12-05 06:00 UTC

The canonical queue remains **10 jobs: 8 validated (5 `independently_supported`, 3 `unresolved`) and 2 `submitted`**. Gaia DR3 2828937044813337216 is ATLAS task 5445522; Gaia DR3 2829307099195717504 is task 5445523. One status check at 06:00 UTC found both tasks started, with no finish time, result URL, or service error. No photometry has been downloaded and no candidate state has changed. The machine-readable snapshot is [`evidence/atlas-queue-after-submission.json`](evidence/atlas-queue-after-submission.json). The preceding credential handoff is historical; the user's explicit authorization allowed the named key to be supplied to the ATLAS client process. Its value was not printed or persisted.

The earlier statement that the environment had no local HATS store was scoped to the documented default path. The already designated `/home/yuiseki/Workspaces/tmp/_datasets/ultrastronomy/hats/ztf_dr24` contains an existing HATS store and local light-curve partitions. This location was checked directly; no filesystem-wide scan or download was done. The next patch plan will record the effective store location without embedding a machine-specific absolute path in the study record, and will be committed before reading its light curves. **Update:** the plan was committed as `c3d1791` before p387 read its partition. It records the configured store via `ULTRA_HATS_DIR`, a dataset-relative path and partition SHA-256, without a machine-specific absolute path. p387 found zero r/g light curves in the preselected cone; this does not establish that the partition or host contains no data. See [the p387 record](../2026-12-05-hats-n5-10943-p387/report.md).

### Exploratory follow-up — p388

After the empty p387 cone, p388's plan was committed as `8c7e986` before reading the selected target data. Using only registry geometry and counts plus the already inventoried partitions, Npix 4319 was the first partition by the declared ordering with an available non-overlapping cone. The search found 228 r light curves, of which 8 met the eligibility criteria; none crossed threshold and no candidates advanced. The cumulative denominator is now 53,282 across 388 recorded patches. The input partition hash and exact analysis summary are in [the p388 study](../2026-12-05-hats-n5-4319-p388/). This path is selected and exploratory; it does not estimate all-sky yield.

### Operational update — p389 and completed ATLAS jobs, 2026-12-05

P389's plan was committed as `620a0ed` before reading target light curves. It tested 324 r and 46 g series in a non-overlapping Npix 4319 cone; 22 r series met the eligibility cuts and none crossed the sequential threshold. The registry now records 389 patches and 53,304 eligible searches, not unique sources. P387 was empty and p388/p389 had zero flags. Their reports preserve the negative outcomes and the local input hash.

The two submitted ATLAS tasks are now both validated, so the canonical queue has **10 validated tasks: 6 `independently_supported`, 4 `unresolved`, 0 queued/submitted**. Task 5445522 for Gaia DR3 2828937044813337216 passed the frozen criterion in ATLAS o: 2,187 clean epochs, blind period 1.624109 d, nominal `log10(FAP)=-4.400`, matching the planned 1.623919 d. The candidate is `independently_supported`; its p251 novelty result remains scoped to the completed searches, and it is not externally registered. HQ-005 now requests human scientific review; no VSX action was taken.

Task 5445523 for Gaia DR3 2829307099195717504 did not recover the planned 48.764953 d period in either band. Its ATLAS o and c blind best periods were 1.328665 d and 0.244632 d, respectively. The returned series is deep and extensive, but has elevated reduced chi-square, while the ZTF two-harmonic amplitude at the target period is about 0.0229 mag. No cadence-preserving injection/recovery demonstrated sufficient sensitivity, so the candidate remains `unresolved`, not rejected. Full task results, metrics, and separate candidate histories are in the [5445523 study](../2026-12-05-gaia-2829307099195717504-atlas-validation/) and [5445522 study](../2026-12-05-gaia-2828937044813337216-atlas-validation/). Raw ATLAS files remain outside Git; the recorded SHA-256 values are in their input manifests.

For both ATLAS studies, the committed plans predate the service results. However, each plan required its reproducible analysis script and initial candidate history to be committed with the plan; only `plan.md` was present then. The scripts and source-derived candidate state were committed before period/quality analysis, and the deviation is explicitly preserved in each `evidence/protocol-deviation.json`. This does not retroactively satisfy the missing pre-request artifacts.

The comparison of the two candidates' ZTF amplitudes uses only their object IDs and the already local p5025 partition. The exact selection and two-harmonic calculation are reproducible with `studies/2026-12-05-reliability-followup/reproduce_ztf_atlas_amplitudes.py`; outputs are stored in each validation study's `evidence/ztf-reference-amplitude.json`.
