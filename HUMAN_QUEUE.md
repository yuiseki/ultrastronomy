# Human Action Queue (`HUMAN_QUEUE.md`)

This file centralizes all tasks in `ultrastronomy` that **require human judgement, human credentials, or external submission**.

> **Operational Policy**
> - `HUMAN_QUEUE.md` is dedicated exclusively to **human scientific review and external submissions** (such as AAVSO VSX submission review).
> - Pre-approved asynchronous **ATLAS Forced Photometry** requests and polling are managed in the machine queue `studies/atlas-job-queue.json` (`src/ultrastronomy/atlas_queue.py`), **not** in this file.
> - Agents **must never** block autonomous exploration while waiting for items in this queue or pending ATLAS jobs.
> - Agents **must never** create external accounts, submit to AAVSO VSX, or record `externally_confirmed`.
> - **Do not conflate four distinct states.** Their values and meanings are defined once, in `docs/research-workflow.md` ("Four separate states"):
>   1. **Scientific support state** (`candidates.json`)
>   2. **Novelty / prior literature status**
>   3. **External registration status** (`not_submitted`, `submitted_awaiting_review`, `revision_requested`, `accepted`, `declined`)
>   4. **Human queue status** (`pending_human`, `on_hold`, `in_progress`, `waiting_external`, `completed`, `declined`)
> - A VSX submission that is awaiting moderation is **not** `externally_confirmed`. Only a person records `externally_confirmed`, and only after VSX has accepted the entry and assigned it an OID.

---

## Queue Summary

| Queue ID | Target Identifier | Scientific State | Prior Lit. / External Reg. | Action Required | Priority | Queue Status |
|---|---|---|---|---|---|---|
| `HQ-003` | `Gaia DR3 4408522284236062592` (`ZTFDR-430213100004619`) | **`independently_supported`** | `prior_period_or_paper` (since 2026-12-07): Gaia DR4 (public 2026-12-02, after the submission) lists it `VARIABLE`/`SOLARLIKE` with a `vari_rotation_modulation` period of 6.17137 d, agreeing with ZTF (`studies/2026-12-07-gaia-dr4-candidate-reevaluation/`). The unrestricted VizieR all-catalogue search has not completed (`studies/2026-12-02-vizier-allcatalogue-recheck/`); no variability entry in VSX, SIMBAD, a 20-keyword sweep or 21 targeted tables; Arévalo+ 2026=`nonvar-star` | **Submitted to VSX by a person, awaiting moderation** (revid `853640`) — M2–M3 dwarf, `27.1"` isolated; 4-band blind recovery $P = 6.18186 \pm 0.00033\text{ d}$ (`0.22σ` ZTF *r* vs ATLAS *o*), synchronized 2018–2025 spot evolution (`ROT` / `BY:`) | **First slot (in use)** | `waiting_external` |
| `HQ-002` | `Gaia DR3 4408609661049194368` (`ZTFDR-430213100003325`) | **`independently_supported`** | `prior_period_or_paper` (since 2026-12-07): Gaia DR4 `VARIABLE`/`SOLARLIKE` with a `vari_rotation_modulation` period of 0.67244 d, agreeing with ZTF within 2% (`studies/2026-12-07-gaia-dr4-candidate-reevaluation/`). Earlier: p006 unrestricted VizieR responses contain `OVERFLOW`/`ERROR`; no match in targeted searches is not an all-catalogue result. Arévalo+ 2026=`nonvar-star` | **Complete novelty screening before any dossier** — Late-K dwarf, `17.4"` isolated; ZTF `r`/`g` + ATLAS Task `5424960` `o`/`c` all blindly recovered $P = 0.6637\text{ d}$ | **High (#2 Runner-Up)** | `pending_human` |
| `HQ-004` | `Gaia DR3 4409349323138564352` (`ZTFDR-430212200004362`) | **`independently_supported`** | `prior_automated_classification`: Gaia DR4 `VARIABLE`/`SOLARLIKE`, `spurious_signal` period 0.4212 d (`studies/2026-12-07-gaia-dr4-poc/`). Earlier: p010 unrestricted VizieR responses contain `OVERFLOW`/`ERROR`; no match in targeted searches is not an all-catalogue result. Arévalo+ 2026=`nonvar-star` | **Complete novelty screening before any dossier** — A/F star `Teff=7628 K`, `23.3"` isolated; ZTF `r`/`g` + ATLAS Task `5425223` `o` blindly recovered $P = 0.421182\text{ d}$, 5-MAD `log10FAP = -35.4` | **High (#3 Candidate)** | `pending_human` |
| `HQ-005` | `Gaia DR3 2828937044813337216` (`ZTFDR-598204100004979`) | **`independently_supported`** | `prior_automated_classification`: Gaia DR4 (DR4 id `2828937044814121728`) `VARIABLE`/`SOLARLIKE`, score 0.62, `spurious_signal` period 0.0613 d, not the ZTF period (`studies/2026-12-07-gaia-dr4-poc/`). Earlier: p251 VizieR inventory contains `OVERFLOW`/`ERROR`; scoped searches preserved, but no all-catalogue conclusion; direct ADS UI searches returned no inspectable results; `not_submitted` | **Scientific review before any VSX dossier** — ZTF $P=1.623919\text{ d}$ and ATLAS task `5445522` o-band blind $P=1.624109\text{ d}$; c-band ATLAS did not independently pass | **After current first-slot queue** | `pending_human` |
| `HQ-001` | `Gaia DR3 4408556953212027520` (`ZTFDR-430213200005392`) | `independently_supported` | `prior_period_or_paper` (since 2026-12-07): not in VSX/SIMBAD; prior ML class in Arévalo+ 2026 (no period); Gaia DR4 `VARIABLE`/`SOLARLIKE` with a `vari_rotation_modulation` period of 0.63194 d, agreeing with ZTF (`studies/2026-12-07-gaia-dr4-candidate-reevaluation/`) | VSX submission review (first-slot selection **on hold** while prioritizing higher-novelty unreported candidates) | **Medium (On Hold)** | `on_hold` |

---

## Active Items

### `HQ-003`: VSX First-Slot Submission Review for `Gaia DR3 4408522284236062592` (`ZTFDR-430213100004619`) — **Priority #1**

- **Submission record (written 2026-12-02 from the person's own statement)**:
  - Submitted to AAVSO VSX by the project maintainer, a person, at `2026-12-01 23:08 UTC`.
  - VSX revision id `revid=853640`, Revision 1, status `New` at the time of the statement.
  - VSX assigns an OID only on acceptance; until then the revid is the only identifier of the submission.
  - Not recorded in this repository: the values actually entered in the VSX form (they may differ from the dossier's suggestions below), and any moderator response.
  - External registration status: `submitted_awaiting_review`. Scientific state unchanged: `independently_supported`. Not `externally_confirmed`.
  - The first-time contributor slot is **in use** until VSX approves this submission. No other VSX submission (HQ-001, HQ-002, HQ-004) can be made before that.
  - Open issue: the unrestricted VizieR all-catalogue search around this star did not complete before submission (see `studies/LEDGER_ISSUES.md`).

- **Target Identifier**: `Gaia DR3 4408522284236062592` / `ZTFDR-430213100004619` (*r*) / `ZTFDR-430113100003177` (*g*) / `2MASS J16193558+0042472` / `TIC 326820886` / `AllWISE J161935.56+004246.9`
- **Current Scientific State**: `independently_supported` (ZTF DR24 `catflags == 0` *r* `n=546`, *g* `n=337` + ATLAS Forced Photometry Task `5425086` *o* `n=3220`, *c* `n=774`; 4-band weighted $P = 6.18186 \pm 0.00033\text{ d}$, ZTF *r* vs ATLAS *o* agree to `0.22σ`; synchronized 2018–2025 spot amplitude/phase/mean-brightness evolution; blue-ward increasing amplitude; 5 same-field comparison stars constant to $\le 0.0026\text{ mag}$)
- **Prior Literature / External Registration Status**:
  - **Not registered** in unrestricted live AAVSO VSX (`60"`/`180"`/`360"` + 6 aliases) or SIMBAD (`15"`/`60"` + aliases).
  - Novelty status: `prior_automated_classification` since 2026-12-07 (was `insufficiently_checked`). Gaia DR4 (public 2026-12-02) lists it as `VARIABLE`, best class `SOLARLIKE`, and gives a dominant G period of `6.17138 d` in `spurious_signal` (`studies/2026-12-07-gaia-dr4-poc/report.md`). DR4 went public on 2026-12-02, after this submission (2026-12-01 23:08 UTC); it was not known when the star was submitted. 
  - Novelty status: `prior_period_or_paper` since 2026-12-07 (later the same day): DR4 `vari_rotation_modulation` gives a rotation period of `6.17137 d` for this star, agreeing with the ZTF and ATLAS period (`studies/2026-12-07-gaia-dr4-candidate-reevaluation/`, read from the local DR4 store). This is a published period, made public after the submission.
  - The unrestricted VizieR 5" all-catalogue search did not complete, before submission or in the recheck of 2026-12-02 (`studies/2026-12-02-vizier-allcatalogue-recheck/report.md`: 54 attempts on six mirrors, all failed or cut off before the `J/` journal tables).
  - Searches that did run found no variability, period or rotation report: a 20-keyword VizieR sweep, 21 targeted variability and rotation catalogues, arXiv, OpenAlex and a web search. Arévalo et al. (2026) list it as `nonvar-star`. These do not replace the all-catalogue search.
- **Required Human Action now (after submission)**:
  1. Watch the submission (revid `853640`) on VSX and record the moderators' outcome here: accepted with its OID and URL, revision requested with what was asked, or declined.
  2. If a revision is requested: say here what is asked; an agent prepares the missing values or figures from the studies; you enter them.
  3. If accepted: record the OID in `studies/external-registrations.json` and then, yourself, the `externally_confirmed` step in the candidate's `candidates.json`.
  4. Decide whether to tell the moderators that Gaia DR4 (2026-12-02) now classifies the star as variable and publishes a rotation period (6.17137 d) that matches, and that the all-catalogue search is incomplete. The recheck of 2026-12-02 did not complete either (`studies/LEDGER_ISSUES.md`, issue 1). Make no statement of novelty to them before a completed search.
- **Pre-submission steps (done 2026-12-01)**: inspect the dossier figures, manual ADS check, choose type and passband, submit personally. Kept below as they were prepared; what was actually entered is not recorded here.
- **Values prepared before submission**:
  - VSX Submission Portal: `https://vsx.aavso.org/index.php?view=submit.top` (login required)
  - Manual ADS check: `https://ui.adsabs.harvard.edu/search/q=%224408522284236062592%22%20OR%20%2216193558%2B0042472%22%20OR%20%22326820886%22`
  - **J2000 Coordinates**: `16 19 35.58 +00 42 47.0` (`244.898258, +0.713057`, `Ser`)
  - **Proper Motion**: `pmRA = -8.58 mas/yr`, `pmDec = -6.33 mas/yr`
  - **Type**: `ROT` *(recommended)* or `BY:`
  - **Period**: `6.1819 d` (`6.18186 ± 0.00033 d`)
  - **Epoch (Min, HJD)**: `2459805.25` (`2459805.245`)
  - **Magnitude Range (choose primary)**: `16.63 – 16.74 ZR` (2022 peak; all-time `16.66 – 16.72 ZR`) or `16.16 – 16.25 o` (all-time `16.20 – 16.24 o`)
  - **Remarks & References**: Copy from `studies/2026-12-02-ztfdr-430213100004619-vsx-dossier/vsx-submission-form.md`
- **Expected Outcome / Artifact**:
  - Accepted VSX OID / URL (allowing human to record `externally_confirmed` in `candidates.json`), moderator feedback, or human decision.
- **Related Study Records**:
  - **VSX Dossier & Readiness**: `studies/2026-12-02-ztfdr-430213100004619-vsx-dossier/` (`vsx-submission-form.md`, `vsx-readiness.md`, `plots/`, `evidence/`)
  - **ATLAS Validation (Task `5425086`)**: `studies/2026-12-01-ztfdr-430213100004619-atlas-validation/report.md`
  - **Novelty & Comparison Stars**: `studies/2026-12-01-ztfdr-430213100004619-novelty-validation/report.md`
  - **Discovery Patch**: `studies/2026-12-01-hats-n5-7831-p007/`
- **Priority**: **First slot (in use)** (next candidate once approved: `HQ-002`)
- **Status**: `waiting_external` (awaiting VSX moderation; record the outcome here: accepted with OID, revision requested, or declined)

---

### `HQ-002`: Novelty completion and scientific review for `Gaia DR3 4408609661049194368` (`ZTFDR-430213100003325`)

- **Scientific state**: `independently_supported`. ZTF r and g, and ATLAS forced photometry task `5424960` (o and c), recover the period `0.663738 d` blind. Validation: `studies/2026-12-01-ztfdr-430213100003325-atlas-validation/report.md`.
- **Novelty**: `prior_automated_classification` since 2026-12-07: Gaia DR4 (public 2026-12-02) lists it as `VARIABLE`, best class `SOLARLIKE`, and gives a dominant G period of `0.663754 d` in `spurious_signal` (`studies/2026-12-07-gaia-dr4-poc/report.md`). `prior_period_or_paper` since 2026-12-07 (later the same day): DR4 `vari_rotation_modulation` gives `0.67244 d`, within 2% of the ZTF period (`studies/2026-12-07-gaia-dr4-candidate-reevaluation/`). Before that: the old study reported a completed all-catalogue VizieR 5" search (36 tables), VSX and SIMBAD without a variability entry, and Arévalo et al. (2026) listing it as `nonvar-star`. The cached inventory has `OVERFLOW`/`ERROR`, so the status was `insufficiently_checked`; preserve the old report but do not rely on its completion claim. See `studies/2026-12-06-vizier-novelty-cache-audit/`.
- **External registration**: `not_submitted`.
- **Required human action**: no dossier or novelty claim until a complete all-catalogue check is obtained. After that, review source identity and independent light curves. The first-contributor slot is also still in use by HQ-003.
- **Position (J2000)**: `245.359139, +0.812494`.
- **Status**: `pending_human` (blocked by the slot).

---

### `HQ-004`: Novelty completion and scientific review for `Gaia DR3 4409349323138564352` (`ZTFDR-430212200004362`)

- **Scientific state**: `independently_supported`. ZTF r and g, and ATLAS task `5425223` in the o band, recover `0.421182 d` blind; the c band does not. Validation: `studies/2026-12-01-ztfdr-430212200004362-atlas-validation/report.md`.
- **Novelty**: `prior_automated_classification` since 2026-12-07: Gaia DR4 (public 2026-12-02) lists it as `VARIABLE`, best class `SOLARLIKE`, and gives a dominant G period of `0.421187 d` in `spurious_signal` (`studies/2026-12-07-gaia-dr4-poc/report.md`); the DR4 class-table periods were not retrieved. Before that: the old study reported a completed all-catalogue VizieR 5" search (38 tables), VSX and SIMBAD without a variability entry, and Arévalo et al. (2026) listing it as `nonvar-star`. The cached inventory has `OVERFLOW`/`ERROR`, so the status was `insufficiently_checked`; preserve the old report but do not rely on its completion claim. See `studies/2026-12-06-vizier-novelty-cache-audit/`.
- **External registration**: `not_submitted`.
- **Required human action**: no dossier or novelty claim until a complete all-catalogue check is obtained. After that, review source identity and independent light curves. The first-contributor slot is also still in use by HQ-003.
- **Position (J2000)**: `238.693186, -1.225279`.
- **Status**: `pending_human` (blocked by the slot).

---

### `HQ-005`: Scientific review for `Gaia DR3 2828937044813337216` (`ZTFDR-598204100004979`)

- **Scientific state**: `independently_supported` under the frozen ATLAS plan. ZTF DR24 r has `P=1.623919 d`; ATLAS task `5445522` blindly recovered `1.624109 d` in o (`log10(FAP)=-4.400`, 2,187 clean points). ATLAS c did not pass the planned blind criterion. Full analysis: `studies/2026-12-05-gaia-2828937044813337216-atlas-validation/report.md`.
- **Novelty**: `prior_automated_classification` since 2026-12-07: Gaia DR4 lists its DR4 counterpart `2828937044814121728` as `VARIABLE` (score 0.62), best class `SOLARLIKE`, with a `spurious_signal` period of `0.061257 d`, not the ZTF period (`studies/2026-12-07-gaia-dr4-poc/report.md`). Before that: p251 recorded no variability entry in its VSX, SIMBAD, targeted VizieR, and inventory checks, but the cached unrestricted response has `QUERY_STATUS=OVERFLOW` and nested `ERROR`. Novelty was then `insufficiently_checked`; the original p251 record is preserved. A direct three-query NASA ADS UI check returned HTTP 202 HTML without result pages, so the literature search is inconclusive. See `studies/2026-12-06-hq005-ads-ui-search/` and `studies/2026-12-06-vizier-novelty-cache-audit/`. External registration is `not_submitted`.
- **Required human action**: review the ZTF and ATLAS light curves, the one-band ATLAS result, and source attribution/crowding. Do not make a novelty claim or prepare a VSX dossier until the all-catalogue search completes. The first-contributor submission slot remains in use by HQ-003; agents must not submit.
- **Position (J2000)**: `344.461175, +16.554323`.
- **Status**: `pending_human` (after the existing first-slot queue).

---

### `HQ-001`: VSX Submission Review for `Gaia DR3 4408556953212027520` (`ZTFDR-430213200005392`)

- **Target Identifier**: `Gaia DR3 4408556953212027520` / `ZTFDR-430213200005392` / `2MASS J16162963+0040278` / `TIC 315624336`
- **Current Scientific State**: `independently_supported` (ZTF DR24 `catflags == 0` *g*/*r* + ATLAS Forced Photometry Task `5424357` *c*/*o*, $P = 0.634617 \pm 0.000003\text{ d}$, $\text{HJD}_{\min} = 2459741.027 \pm 0.003$, early-M/late-K dwarf `BY:` / `ROT` candidate)
- **Prior Literature / External Registration Status**:
  - **Not registered** in AAVSO VSX (unrestricted live check `2026-12-01T10:50Z`) or SIMBAD (`15"`/`60"` + 8 aliases).
  - **Prior automated variability classification found**: Arévalo et al. (2026, *A&A* 705, A247; VizieR `J/A+A/705/A247/catalog`, OID `1424_000430_zg_c13_q2`) reports `Pvar = 1.000`, `Periodic-other`, **with no period or physical subtype published**. Do **not** claim discovery priority; cite Arévalo et al. (2026) explicitly.
  - Gaia DR4 (public 2026-12-02): Gaia DR4 (public 2026-12-02) lists it as `VARIABLE`, best class `SOLARLIKE`, and gives a dominant G period of `0.634752 d` in `spurious_signal` (`studies/2026-12-07-gaia-dr4-poc/report.md`); cite it as well. Its `vari_rotation_modulation` period is `0.63194 d`, agreeing with ZTF (`studies/2026-12-07-gaia-dr4-candidate-reevaluation/`). Novelty status: `prior_period_or_paper` since 2026-12-07 (was `prior_automated_classification`).
- **Required Human Action & Reason**:
  1. Visually inspect the generated 4-band phase-folded light curves and real archival finding chart.
  2. Optionally perform a manual full-text check on NASA ADS (`ui.adsabs.harvard.edu`, since unauthenticated ADS API returned HTTP 401).
  3. Decide primary VSX passband (`ZR` vs `ATLAS o`) and confirm `Discoverer` / `References` formatting with the current VSX FAQ.
  4. If approved by the human contributor, submit personally via their activated AAVSO VSX account (agents must not submit).
- **Target URLs & Concrete Input Values**:
  - VSX Submission Portal: `https://vsx.aavso.org/index.php?view=submit.top` (login required)
  - VSX Guidelines / FAQ: `https://vsx.aavso.org/index.php?view=about.notice` / `https://vsx.aavso.org/vsx/index.php?view=about.faq`
  - Optional manual ADS check: `https://ui.adsabs.harvard.edu/search/q=%224408556953212027520%22%20OR%20%2216162963%2B0040278%22`
  - **J2000 Coordinates**: `16 16 29.65 +00 40 27.9` (`244.123523, +00.674412`, `Ser`)
  - **Proper Motion**: `pmRA = -8.71 mas/yr`, `pmDec = -5.67 mas/yr`
  - **Type**: `BY:` (or `ROT`)
  - **Period**: `0.634617 d` (`± 0.000003 d`)
  - **Epoch (Min, HJD)**: `2459741.027` (`± 0.003 d`)
  - **Magnitude Range (choose primary)**: `16.74 – 16.90 ZR` (2021 high-amplitude; `16.78 – 16.86 ZR` all-time) or `16.39 – 16.51 o` (`16.41 – 16.48 o` all-time)
  - **References & Remarks**: Copy/adapt from `studies/2026-12-01-ztfdr-430213200005392-vsx-dossier/vsx-submission-form.md`
- **Expected Outcome / Artifact**:
  - Either an accepted VSX OID / URL (allowing the human to record `externally_confirmed` in `candidates.json`), moderator feedback to address, or a human decision to decline submission.
- **Related Study Records**:
  - Dossier & Checklist: `studies/2026-12-01-ztfdr-430213200005392-vsx-dossier/vsx-submission-form.md`, `vsx-readiness.md`, `plots/`
  - Literature Check: `studies/2026-12-01-ztfdr-430213200005392-literature-check/report.md`
  - ATLAS Validation: `studies/2026-12-01-ztfdr-430213200005392-atlas-validation/report.md`
  - Seasonal Stability: `studies/2026-12-01-ztfdr-430213200005392-seasonal-stability/report.md`
  - Gaia Identification: `studies/2026-12-01-ztfdr-430213200005392-gaia-id/report.md`
  - ZTF `catflags == 0`: `studies/2026-12-01-ztfdr-430213200005392-catflags0/report.md`
- **Priority**: Medium (On Hold for VSX first-slot selection; dossier and `independently_supported` scientific state are fully preserved while breadth-first search seeks candidates with zero prior variability reports)
- **Status**: `on_hold`

---

## Completed / Declined Items

*(None yet.)*
