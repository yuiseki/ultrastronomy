# Human Action Queue (`HUMAN_QUEUE.md`)

This file centralizes all tasks in `ultrastronomy` that **require human judgement, human credentials, or external submission**.

> **Operational Policy**
> - `HUMAN_QUEUE.md` is dedicated exclusively to **human scientific review and external submissions** (such as AAVSO VSX submission review).
> - Pre-approved asynchronous **ATLAS Forced Photometry** requests and polling are managed in the machine queue `studies/atlas-job-queue.json` (`src/ultrastronomy/atlas_queue.py`), **not** in this file.
> - Agents **must never** block autonomous exploration while waiting for items in this queue or pending ATLAS jobs.
> - Agents **must never** create external accounts, submit to AAVSO VSX, or record `externally_confirmed`.
> - **Do not conflate four distinct states**:
>   1. **Scientific support state** (`candidates.json`: `flagged`, `candidate`, `unresolved`, `independently_supported`, `externally_confirmed`, `rejected`)
>   2. **Prior literature status** (unreported in searched catalogues vs prior automated/manual report)
>   3. **External registration status** (e.g., not registered in VSX / SIMBAD)
>   4. **Human action queue status** (`pending_human`, `in_progress`, `completed`, `declined`)

---

## Queue Summary

| Queue ID | Target Identifier | Scientific State | Prior Lit. / External Reg. | Action Required | Priority | Queue Status |
|---|---|---|---|---|---|---|
| `HQ-002` | `Gaia DR3 4408609661049194368` (`ZTFDR-430213100003325`) | **`independently_supported`** | **Zero prior reports** (Not in VSX/SIMBAD/VizieR 36 tables; Arévalo+ 2026=`nonvar-star`) | **VSX First-Slot Submission Review** (ZTF `r`/`g` + ATLAS Task `5424960` `o`/`c` all blindly recovered $P = 0.6637\text{ d}$) | **High (#1 First-Slot)** | `pending_human` |
| `HQ-003` | `Gaia DR3 4408522284236062592` (`ZTFDR-430213100004619`) | **`independently_supported`** | **Zero prior reports** (Not in VSX/SIMBAD/11 VizieR tables; Arévalo+ 2026=`nonvar-star`) | **VSX Submission Review** (M2–M3 dwarf, `27.1"` isolated; ZTF `r`/`g` + ATLAS Task `5425086` `o`/`c` blindly recovered $P = 6.180\text{ d}$, `log10FAP = -56.5`) | **High (#2 Candidate)** | `pending_human` |
| `HQ-004` | `Gaia DR3 4409349323138564352` (`ZTFDR-430212200004362`) | **`independently_supported`** | **Zero prior reports** (Not in VSX/SIMBAD/VizieR 38 tables; Arévalo+ 2026=`nonvar-star`) | **VSX Submission Review** (A/F star `Teff=7628 K`, `23.3"` isolated; ZTF `r`/`g` + ATLAS Task `5425223` `o` blindly recovered $P = 0.421182\text{ d}$, 5-MAD `log10FAP = -35.4`) | **High (#3 Candidate)** | `pending_human` |
| `HQ-001` | `Gaia DR3 4408556953212027520` (`ZTFDR-430213200005392`) | `independently_supported` | Not in VSX/SIMBAD; prior ML class in Arévalo+ 2026 (no period) | VSX submission review (first-slot selection **on hold** while prioritizing higher-novelty unreported candidates) | **Medium (On Hold)** | `on_hold` |

*(Note: `HQ-002` — ATLAS Forced Photometry for zero-prior candidate `Gaia DR3 4408609661049194368` — was moved to the machine-managed queue `studies/atlas-job-queue.json` under blanket ATLAS API pre-approval. Once ATLAS validation completes, a VSX human-review item will be opened here.)*

---

## Active Items

### `HQ-001`: VSX Submission Review for `Gaia DR3 4408556953212027520` (`ZTFDR-430213200005392`)

- **Target Identifier**: `Gaia DR3 4408556953212027520` / `ZTFDR-430213200005392` / `2MASS J16162963+0040278` / `TIC 315624336`
- **Current Scientific State**: `independently_supported` (ZTF DR24 `catflags == 0` *g*/*r* + ATLAS Forced Photometry Task `5424357` *c*/*o*, $P = 0.634617 \pm 0.000003\text{ d}$, $\text{HJD}_{\min} = 2459741.027 \pm 0.003$, early-M/late-K dwarf `BY:` / `ROT` candidate)
- **Prior Literature / External Registration Status**:
  - **Not registered** in AAVSO VSX (unrestricted live check `2026-12-01T10:50Z`) or SIMBAD (`15"`/`60"` + 8 aliases).
  - **Prior automated variability classification found**: Arévalo et al. (2026, *A&A* 705, A247; VizieR `J/A+A/705/A247/catalog`, OID `1424_000430_zg_c13_q2`) reports `Pvar = 1.000`, `Periodic-other`, **with no period or physical subtype published**. Do **not** claim discovery priority; cite Arévalo et al. (2026) explicitly.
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
