# Human Action Queue (`HUMAN_QUEUE.md`)

This file centralizes all tasks in `ultrastronomy` that **require human judgement, human credentials, or external submission**.

> **Operational Policy**
> - Agents **must never** block autonomous exploration while waiting for items in this queue.
> - Agents **must never** create external accounts, submit unapproved authenticated photometry requests (e.g., new ATLAS Forced Photometry jobs), submit to AAVSO VSX, or record `externally_confirmed`.
> - When a candidate reaches a human gate (e.g., ATLAS Forced Photometry request or VSX submission review), the agent appends a structured entry here and immediately proceeds to the next unexplored sky region.
> - **Do not conflate four distinct states**:
>   1. **Scientific support state** (`candidates.json`: `flagged`, `candidate`, `unresolved`, `independently_supported`, `externally_confirmed`, `rejected`)
>   2. **Prior literature status** (unreported in searched catalogues vs prior automated/manual report)
>   3. **External registration status** (e.g., not registered in VSX / SIMBAD)
>   4. **Human action queue status** (`pending_human`, `in_progress`, `completed`, `declined`)

---

## Queue Summary

| Queue ID | Target Identifier | Scientific State | Prior Lit. / External Reg. | Action Required | Priority | Queue Status |
|---|---|---|---|---|---|---|
| `HQ-002` | `Gaia DR3 4408609661049194368` (`ZTFDR-430213100003325`) | `unresolved` | **Zero prior reports** (Not in VSX/SIMBAD/VizieR 36 tables; Arévalo+ 2026=`nonvar-star`) | **Approve & submit ATLAS Forced Photometry** (`c`/`o`) for independent validation (#1 candidate for first VSX slot) | **High (#1 First-Slot)** | `pending_human` |
| `HQ-001` | `Gaia DR3 4408556953212027520` (`ZTFDR-430213200005392`) | `independently_supported` | Not in VSX/SIMBAD; prior ML class in Arévalo+ 2026 (no period) | VSX submission review (first-slot selection **on hold** while prioritizing higher-novelty unreported candidates) | **Medium (On Hold)** | `on_hold` |

---

## Active Items

### `HQ-002`: ATLAS Forced Photometry Request for Zero-Prior Candidate `Gaia DR3 4408609661049194368` (`ZTFDR-430213100003325`)

- **Target Identifier**: `Gaia DR3 4408609661049194368` / `ZTFDR-430213100003325` (*r*) / `ZTFDR-430113100002355` (*g*) / `TIC 270573075` / `2MASS J16212618+0048449` / `AllWISE J162126.18+004845.0`
- **Current Scientific State**: `unresolved` (ZTF DR24 `catflags == 0` *r*-band `n=545`, $P = 0.663738\text{ d}$, $\log_{10}\text{FAP} = -40.324$; *g*-band `n=340`, exact match $P = 0.663738\text{ d}$, $\log_{10}\text{FAP} = -7.935$; 3× 8-year seasonal starspot amplitude cycle `0.037 -> 0.111 mag`; 5 same-field comparison stars constant with forced $A \le 0.0094\text{ mag}$; late-K dwarf `Teff ≈ 4169 K`, `G = 16.43`, `d ≈ 449 pc`, `RUWE = 0.941`, isolated within `17.4"`).
- **Prior Literature / External Registration Status**:
  - **Zero prior variability, period, or classification reports** in unrestricted live AAVSO VSX (`60"`/`180"` + 6 aliases), SIMBAD (`15"`/`60"` + 6 aliases), 11 targeted VizieR variability tables, all 36 VizieR tables within `5"` (Arévalo et al. 2026 explicitly classified it as `nonvar-star`), arXiv, OpenAlex, and public web searches.
  - Anonymous Pan-STARRS1 DR2 has only 3 detections (insufficient for period recovery).
- **Required Human Action & Reason**:
  - Approve and submit an **ATLAS Forced Photometry** request (following `.agents/skills/ultra-atlas-photometry/SKILL.md`) to obtain independent non-ZTF *c*/*o*-band time-series photometry. At `G = 16.43` (`r = 16.42`, isolated within `17.4"`), ATLAS is expected to recover $P = 0.663738\text{ d}$ with very high S/N, promoting this zero-prior candidate to `independently_supported` as the **#1 candidate for the first VSX submission slot**.
- **Target URLs & Concrete Input Values**:
  - ATLAS Forced Photometry Portal: `https://fallingstar-data.com/forcedphot/` (or authenticated REST API with human-approved `FORCEDPHOT_API_TOKEN`)
  - **RA (J2000, deg)**: `245.359139` (`16 21 26.193`)
  - **Dec (J2000, deg)**: `+0.812494` (`+00 48 44.98`)
  - **Image type**: **Reduced image** (`use_reduced=True`, required for persistent stellar variables; do NOT use difference images)
  - **MJD range**: `57200` to current MJD (full ATLAS baseline)
- **Expected Outcome / Artifact**:
  - Task ID URL (`https://fallingstar-data.com/forcedphot/queue/<TASK_ID>/`) and downloaded result file stored outside git at `/home/yuiseki/Workspaces/data/ultrastronomy/atlas/job<TASK_ID>.txt` for pre-registered independent validation.
- **Related Study Records**:
  - Deep Validation & Plots: `studies/2026-12-01-ztfdr-430213100003325-novelty-validation/report.md`, `plots/finding-chart-archival.png`, `plots/phase-folded-ztf-rg.png`, `plots/seasonal-stability.png`
  - Discovery Patch: `studies/2026-12-01-hats-n5-7831-p006/report.md`
- **Priority**: High (#1 First-Slot Candidate)
- **Status**: `pending_human`

---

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
