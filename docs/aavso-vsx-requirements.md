# AAVSO / VSX requirements and candidate validation

- Review date: 2026-12-01 (JST)
- Repository baseline: [`7a2a184aa32a31df26f94cfd553095c80d79a553`](https://github.com/yuiseki/ultrastronomy/commit/7a2a184aa32a31df26f94cfd553095c80d79a553)
- Scope: Galactic periodic variable stars found through public-survey data mining.
- Status: Requirements review, not an AAVSO endorsement, a candidate confirmation, or a submission.

## 1. Primary sources

The following official pages were reviewed on 2026-12-01. The live guidelines and FAQ are the primary operational references; the November 2026 announcement supplies the current AI-related policy. Recheck them before an actual submission.

| ID | Official source | Scope |
|---|---|---|
| S1 | [Submitting Variables to VSX](https://vsx.aavso.org/index.php?view=about.notice), sections I–VII and IX | Scientific evidence, data mining, submission and moderation |
| S2 | [VSX FAQ](https://vsx.aavso.org/vsx/index.php?view=about.faq) | Photometry, references, identifiers, classification, phase plots and formatting |
| S3 | Sebastian Otero, [Artificial Intelligence and the Future of VSX](https://aavso.org/blog/ai-and-vsx/), 2026-11-24 | AI policy, current rate restrictions and announced VSX 2.0 changes |
| S4 | [VSX Data Mining](https://mintaka.aavso.org/vsx-data-mining) | Community research tasks and worked examples |
| S5 | [VSX variability type designations](https://vsx.aavso.org/vsx/index.php?view=about.vartypes) | Classification vocabulary |
| S6 | [VSX registration](https://vsx.aavso.org/index.php?view=registration.top) | Account requirement for submissions, not searches |
| S7 | [VSX Playground](https://vsx2-beta.aavso.org/playground/) | Training preview; not the current production submission service |

## 2. AI use and community policy

AAVSO welcomes scientifically useful discoveries and revisions derived from public survey archives. It does not categorically prohibit AI-assisted research. Its November 24 announcement emphasizes the responsibility of a knowledgeable human submitter, correct references, prior-literature checks, concise form entries, and feedback from moderators. [S1, S3, S4]

Current production restrictions (S1, S3):

- A first-time contributor may have one submission until it is approved.
- After approval, the limit is five stars per week; the announcement also describes this limit for groups. Do not circumvent it with multiple agents or accounts.
- Bulk submissions require prior experience and coordination; systematic studies yielding many objects are encouraged to use a journal route, such as JAAVSO.
- Submission and revision require an activated VSX login; public searches do not. [S6]
- The announced VSX 2.0 launch is in 2027. Mandatory interactive training for new submitters is planned for that release. The current beta Playground permits untracked practice. Do not represent this as an already-enforced production prerequisite. [S3, S7]

Project policy: agents may analyse data and prepare local evidence, but must not submit to VSX, create accounts, contact moderators autonomously, or declare an externally confirmed discovery. The human contributor should understand and inspect the evidence, personally decide whether to submit, and respond to feedback. This is an ultrastronomy safeguard, not a claim that AAVSO bans all automated analysis.

## 3. Separate research and submission gates

| Mode | Purpose | Minimum appropriate controls |
|---|---|---|
| Exploratory discovery | Find signals worth investigating | Traceable data and code, stated search space/selection/thresholds, honest accounting of trials and exclusions, exploratory label, no discovery claim |
| Confirmatory validation | Test a specified scientific hypothesis | Freeze the test before examining its validation data; account for selection, systematic errors, multiple tests and uncertainty; preserve failures; independently recompute where feasible |
| VSX submission readiness | Prepare an object for external review | Meet applicable VSX scientific and formatting requirements below; human review and current policy check |
| External confirmation | Record a real moderation outcome | Human records the actual accepted VSX entry or other appropriate external evidence |

The first two rows are project research policy, not a verbatim AAVSO mandate. AAVSO's submission requirements do not prohibit preliminary research using a more permissive selection function. Conversely, passing a software test, a statistical threshold or an internal readiness check does not prove variability or establish novelty. Do not turn a submission-readiness checklist into a prerequisite for conducting exploratory searches.

## 4. Scientific requirements and gaps

Labels: **VSX** = explicit or conditional external submission requirement; **Recommended** = guidance or scientific good practice; **Project** = stricter/local ultrastronomy policy. A requirement marked conditional applies only when relevant to the object or dataset.

| ID | Requirement / classification | Current implementation or study | Gap / action |
|---|---|---|---|
| R01 | VSX — correct identity and accurate J2000 coordinates; prefer Gaia astrometry, subarcsecond accuracy (S1 III–IV) | ZTF positions and survey IDs recorded | Resolve Gaia source, coordinate epoch and proper motion; retain identification evidence |
| R02 | VSX — check VSX, SIMBAD, VizieR and relevant literature for existing reports (S1 I, III; S2) | VSX, Chen+2020 and Gaia variability summary searched | Check current unrestricted VSX, SIMBAD, relevant newer publications, ATLAS and ASAS-SN catalogs; record successful searches separately from unavailable services |
| R03 | VSX — establish genuine variability, not instrumental or contamination effects (S1 II–III) | Lomb–Scargle, alias filter, two ZTF filters | Inspect actual time series, phase morphology, images, photometric uncertainties and control stars; examine seasonal/systematic effects |
| R04 | VSX — ZTF photometry used for a submission must have zero quality flag (S1 V.d) | `BAD_CATFLAGS_MASK = 32768`; current study uses `catflags & 32768 == 0` | Re-extract from original HATS arrays with `catflags == 0`. Do not change the old run or interpret passing a bit mask as zero flags |
| R05 | VSX — suitable survey depth, reliable photometric range and named passband (S1 IV–V; S2) | r median and eligibility magnitude available | Estimate representative bright/faint extrema from phase curve, avoiding outliers; report amplitude and uncertainty by passband |
| R06 | VSX — period and physically appropriate reference epoch for periodic objects (S1 V; S2) | Best periods recorded | Determine physical period vs harmonics, uncertainty and reference HJD; use epoch consistent with classification and phase zero |
| R07 | VSX — classification, with uncertainty indicated when warranted (S2, S5) | No classification reported | Compare competing variability types using morphology, colours and independent observations; never infer type solely from period |
| R08 | VSX — phase plot for periodic variables; finding chart when identity is ambiguous (S1 IV–V; S2) | Report explicitly says plots and cutouts were not inspected | Produce and review original phase plots and finding chart; do not merely attach a survey website's stock plot |
| R09 | VSX — identify survey source IDs and provide proper references (S1 V–VI; S2) | DOI, ZTF object IDs and some catalogue references recorded | Prepare proper literature references, cross-identifiers and concise form-field mapping |
| R10 | Recommended/conditional — identify companion contamination and correct it when justified (S1 V; S2) | Fixed brighter-neighbour veto within 5 arcsec | Inspect all relevant neighbours at each survey's effective resolution; model dilution/contamination where necessary, state whether corrected |
| R11 | Recommended — useful independent archival measurements (S1 I; S2); Project — non-ZTF observational support for `independently_supported` | Same-telescope g/r consistency only | Test non-ZTF epoch photometry; report unavailability or inadequate sensitivity without treating either as a disproof |
| R12 | Project — provenance, locked confirmatory plan, deterministic recomputation, preserved negative results | Existing run harness and study structure | Ensure HATS study has executable reproduction path, immutable input manifests and independent verification; structural candidate validation alone is insufficient |

### 4.1 Photometric flags and times

The existing mask excludes only measurements with bit 32768 set. It allows other nonzero flags. For submission-oriented ZTF analysis, explicitly select zero flags, record the before/after counts and the exact extraction query. `hats_store.py` currently discards the flags when producing `[time, mag, magerr]` rows, so the stricter selection must operate on original Parquet fields. Setting `catflags_mask=0` in the current helper is not equivalent: it would disable the bit-mask rejection entirely.

The HATS study uses HMJD. Check the dataset documentation for the actual time convention/time scale, including the offset and heliocentric correction. If HMJD is defined as HJD minus 2400000.5, add that offset once to obtain HJD; do not apply the heliocentric correction a second time. Convert non-ZTF survey times using documented conventions and a tested astronomy library where necessary. MJD, HMJD, HJD, BJD and their time scales must not be silently interchanged. The API/HATS photometry comparison found differences; retain separate data-release and preprocessing provenance.

### 4.2 Phase plots, amplitudes and classification

For candidate validation, produce time-series and folded plots with errors, separate survey/filter markers and magnitude axes oriented bright-up. Display more than one cycle. For submission, the reference epoch must correspond to phase zero; use the appropriate maximum for most pulsators and minimum for eclipsing systems, ellipsoidal and dark-spotted variables, with the exceptions in the FAQ. Test P/2 and 2P rather than assume the strongest sinusoidal peak equals the physical period. Determine range from representative extrema, not raw extreme outliers. [S1 IV–V, S2]

### 4.3 Survey choice and blending

Choose external data by actual passband, depth, cadence, sky coverage and spatial resolution. The VSX guidance gives approximate useful ranges of ATLAS c/o 11–18 mag and ASAS-SN V 10–16.5 mag; r magnitude is not V magnitude. Its approximate contamination distances are ZTF 2 arcsec, Gaia 0.7 arcsec, ATLAS 7 arcsec, ASAS-SN 17 arcsec, TESS 120 arcsec (variable). These are indicative, not hard exclusion radii; bright neighbours can matter farther away. [S1 V.e–f]

## 5. Candidate-specific validation checklist

### Baseline (reported in the public repository, not independently recomputed here)

Source: [HATS exploratory discovery report](https://github.com/yuiseki/ultrastronomy/blob/7a2a184aa32a31df26f94cfd553095c80d79a553/studies/2026-12-01-hats-exploratory-discovery/report.md).

| Quantity | Recorded value |
|---|---|
| Candidate | `ZTFDR-430213200005392` |
| Position | RA 244.123474 deg, Dec +0.674405 deg (ZTF position; astrometric identification pending) |
| r-band median | 16.821 mag |
| r-band signal | 560 observations; P = 0.634616 d; log10 FAP = -47.226 |
| g-band signal | `ZTFDR-430113200003532`; 332 observations; P = 0.634615 d; log10 FAP = -14.282 |
| Source | ZTF DR24 HATS, DOI 10.26131/IRSA598; HMJD < 61041.0; mask 32768 |
| Previous search | 346 eligible objects, nine flags, eight alias triage exclusions |
| Previous catalogue checks | VSX 30 arcsec, Chen+2020 5 arcsec, Gaia DR3 varisum 5 arcsec: no reported matches |
| State | `unresolved` |

These close periods justify follow-up. They do not determine type, establish independence of instruments, demonstrate novelty, or provide a measured period uncertainty. The FAP is conditional on the search's noise model, not the probability the object is a new variable. Do not infer significance to six decimal places from rounded periods.

### P0 — freeze the validation design and secure identity

- [ ] Create a separate study referencing the original commit, candidate ID, partition, code versions and original evidence. Do not edit earlier contributions.
- [ ] Mark analysis on the already-seen ZTF data as exploratory/robustness analysis. Before reading non-ZTF validation photometry, fix the target period(s), tolerance justified by baseline/cadence/uncertainty, statistic, quality selection and acceptance rule. Record any prior exposure.
- [ ] Query Gaia DR3 main astrometric data near both ZTF positions. Record source ID, separations, coordinates/epochs, proper motion, photometry/colours and other useful identifiers. Propagate positions to common epoch using an established library when relevant; report J2000 coordinates for the VSX form.
- [ ] Inspect a finding chart/cutouts from suitable archival images (e.g. Pan-STARRS1 or DSS); mark the target, north, east and scale. Determine whether both ZTF object IDs genuinely identify the same physical source.
- [ ] Query current VSX without the rediscovery OID cutoff, SIMBAD and relevant VizieR tables and literature; revisit Chen+2020 and Gaia variability if appropriate. Include ASAS-SN, ATLAS and other relevant recent variable-star catalogues. Record catalogue version, query, radius, retrieval date, result and references. Absence of matches is conditional on coverage and search limits.

### P1 — reanalyse the already-available ZTF data (first computational experiment)

- [ ] Retrieve the original g/r HATS arrays, including `catflags`, and select zero flags. Record partition checksum, exact query, data-release/time metadata and counts before and after filtering. Keep original data unchanged.
- [ ] Recompute periodograms using the existing frozen algorithm; record best peaks, search grid, FAP and window function. Compare with the original mask selection and with P/2, P, 2P (about 0.317308, 0.634616 and 1.269232 d), plus plausible aliases. Do not select a period merely to match the earlier result.
- [ ] Produce time-series and phase-folded g/r plots with uncertainties and candidate alternatives. Examine seasonal stability, phase coverage, common systematic signals and nearby comparison stars.
- [ ] Measure representative bright/faint extrema and peak-to-peak amplitude per filter, with uncertainties and fitting method. Estimate period uncertainty using the actual sampling and noise; check that the reported digits are justified.
- [ ] Check neighbour flux/variability, image resolution, duplicate sources and the possibility that a nearby variable explains both bands. Record whether contamination is corrected, negligible or unresolved.
- [ ] Decide whether there remains a credible signal worth pursuing. If a stricter flag selection leaves insufficient data, record the limitation instead of claiming the star is constant.

### P2 — independent observational validation

- [ ] Prioritize ATLAS c/o given the candidate's approximate brightness and declination; first verify actual survey coverage, access terms, depth and source identity. Assess ASAS-SN, Gaia epoch photometry and other archives as available. Catalogue-only data are not a time-series validation.
- [ ] Retrieve eligible non-ZTF epochs without changing the previously specified validation test. Log request/provenance, quality filters, sensitivity, timescale and neighbour contamination.
- [ ] Test the predicted signal/physical-period alternatives using the frozen test and actual uncertainty. Report time-series and folded plots per passband. Distinguish independent observations from independent computation of ZTF data.
- [ ] Evaluate negative or conflicting results in light of sampling, amplitude differences, noise and dilution. Use `unresolved` if the test lacks power or data; do not promote based on two ZTF bands alone.
- [ ] Independently reproduce the relevant calculations from verified input data (not the participant's compute-result cache). Save the verification outcome separately.

### P3 — determine the classification and prepare a human-review dossier

- [ ] Compare light-curve morphology at candidate periods, colours and astrometric/physical context to appropriate VSX types. Examine eclipsing, pulsating, rotational and instrumental/blend explanations as applicable. Use the official vocabulary; flag uncertain classification rather than guessing.
- [ ] Determine the reference epoch (HJD), specifying maximum or minimum as appropriate. Ensure plot phase zero is consistent and give an uncertainty or explain its absence.
- [ ] Prepare a compact table: proposed identifier(s), J2000 coordinates, type and uncertainty, magnitude range or mean plus amplitude, passband, period, epoch, class-specific parameters where applicable, survey IDs and references.
- [ ] Provide original phase plots and a finding chart if ambiguity exists. Include the reasoning for source identification, quality cuts and remaining limitations. Keep lengthy analysis in the study report, not in VSX remarks.
- [ ] Prepare formal references for datasets actually used; the FAQ lists ZTF as Masci et al. (2019), bibcode `2019PASP..131a8003M`. Include the DR24 dataset DOI and additional survey references as appropriate. Check the exact citation formats and current requirements.
- [ ] Have the human researcher inspect plots, explain the analysis and classification, and review the submission guidelines/FAQ. Practice on the Playground if useful. No external submission in this task.

## 6. Recommended implementation scope

Do the candidate-specific validation first. Generalize only demonstrated repeated steps into reusable code or skills. A proposed study layout is:

```text
studies/<date>-candidate-validation/
  plan.md
  candidates.json
  evidence/
    input-manifest.json
    identification.json
    catalogue-checks.json
    photometry-quality.json
    period-analysis.json
    independent-validation.json
  plots/
  report.md
  vsx-readiness.md
```

Preserve raw survey data in the local store; commit permitted derived artifacts, executable analysis code and references. Report whether plots or derived data may be redistributed under the source terms. Use `uv run ultra candidates` for structural validation, but do not claim it verifies the truth of evidence. Independently rerun the analysis as a separate step.

Completion for the next experimental commit: zero-flag ZTF g/r analysis and its reviewable plots/results, or a documented failure with evidence. The broader dossier can be completed incrementally. Commit and push the completed research record, verify remote HEAD and report CI status. Do not make obtaining a positive detection, VSX approval or all checklist items in one commit a success condition.

## 7. Repository references and review limitations

- [Discovery policy](https://github.com/yuiseki/ultrastronomy/blob/7a2a184aa32a31df26f94cfd553095c80d79a553/docs/discovery.md)
- [HATS store](https://github.com/yuiseki/ultrastronomy/blob/7a2a184aa32a31df26f94cfd553095c80d79a553/src/ultrastronomy/hats_store.py)
- [Discovery mission](https://github.com/yuiseki/ultrastronomy/blob/7a2a184aa32a31df26f94cfd553095c80d79a553/missions/ztf-uncatalogued-periods/README.md)
- [Candidate study plan](https://github.com/yuiseki/ultrastronomy/blob/7a2a184aa32a31df26f94cfd553095c80d79a553/studies/2026-12-01-hats-exploratory-discovery/plan.md)
- [Candidate study evidence](https://github.com/yuiseki/ultrastronomy/blob/7a2a184aa32a31df26f94cfd553095c80d79a553/studies/2026-12-01-hats-exploratory-discovery/evidence/discovery_summary.json)
- [Earlier flagged-star study](https://github.com/yuiseki/ultrastronomy/blob/7a2a184aa32a31df26f94cfd553095c80d79a553/studies/2026-12-01-flagged-v1/report.md)

This review uses public official HTML guidance and the published repository baseline. No new catalogue queries or photometric computation for the candidate were conducted, and no external account or submission was created. The older PDF manual was not separately reviewed; the current online guidelines and FAQ take precedence for this document. The proposed tests, thresholds, filenames and priorities are project recommendations, not requirements imposed by AAVSO. Current moderator decisions and the suitability of any particular source of external data remain unknown.
