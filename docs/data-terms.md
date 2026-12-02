# Third-party data in `studies/`: terms of use audit

Audit of whether third-party data and images committed under `studies/` may be redistributed in this public repository. It answers the open question in `studies/LEDGER_ISSUES.md` issue 11. Read on 2026-12-02 against the tree at commit `09f7e78`.

The repository code is under Apache-2.0 (`LICENSE`). That licence does not cover the third-party data, images or catalogue rows described here. Nothing in the repository says so today. Each file keeps the terms of its source.

Verdicts:

- (a) clearly allowed with attribution
- (b) allowed, but a condition is currently unmet in this repository
- (c) not allowed, or unclear

"Unclear" means the primary page read does not settle it. It is not a guess that it is forbidden.

## 1. Sources and terms

All pages were read on 2026-12-02 unless marked otherwise. Quotes are verbatim.

### CDS SIMBAD

- Pages: https://simbad.cfa.harvard.edu/simbad/ (CfA mirror home page), https://cds.unistra.fr/legals/ (CDS General Terms and Conditions, "Last updated January 7, 2026").
- Quotes:
  - "Use of SIMBAD service is free without any registration under ODbL licence. We request that users cite the original paper reference."
  - "The Data Sets must be cited in any work or product that uses them by including - if available - the DOI (Digital Object Identifier), as well as the source by mentioning the CDS service that supplied them, for example by one of these citations , and at least: "CDS/SIMBAD", "CDS/VizieR", "CDS/Aladin"."
  - Acknowledgement: "This research has made use of the SIMBAD database, operated at CDS, Strasbourg, France"
- Note: the SIMBAD acknowledgement page on `simbad.cds.unistra.fr` returned HTTP 404. CDS reports a cybersecurity incident that has degraded its Strasbourg site. The text above is from the CfA mirror and the CDS legal page.
- Verdict: (b). Redistribution of small extracts is allowed under ODbL. The required citation "CDS/SIMBAD" and the ODbL notice are absent.

### CDS VizieR (service and catalogue rows)

- Pages: https://vizier.cfa.harvard.edu/viz-bin/VizieR (CfA mirror), https://cds.unistra.fr/legals/, and "Rules of usage of VizieR data" at https://cds.unistra.fr/vizier-org/licences_vizier.html. The live rules page returned HTTP 404 on 2026-12-02 (CDS incident). It was read from the Internet Archive copy of 2025-12-18: https://web.archive.org/web/20251218180444/https://cds.unistra.fr/vizier-org/licences_vizier.html
- Quotes:
  - "The data retrieved with VizieR are free of usage in a scientific context ; however, as it is the usage in scientific publication, the original authors and publication references including the publisher have to be explicitely cited"
  - "The commercial usage of the data is subject to rules depending of the origin"
  - "The Information system including the metadata is private and reserved to the CDS."
  - "Tabular data, spectra or images coming from AAS journals (J/ApJ, J/ApJS, J/AJ) are under CC-BY-NC licence (http://creativecommons.org/licenses/by-nc-nd/)."
  - "Tabular data, spectra or images coming from A&A (J/A+A) are free for a scientific usage."
  - "Data coming from another producer --> Please refer to the ReadMe file associated to the catalogue to verify if a "copyright" exists."
  - CDS legal page: "Reuse of the Datasets and contents made available on the CDS website must comply with the relevant licences" and "Datasets containing only Public Information are distributed under an Open Licence or ODbL (see: https://www.data.gouv.fr/licences) or CC-BY."
  - Acknowledgement (CfA mirror): "This research has made use of the VizieR catalogue access tool, CDS, Strasbourg, France (DOI: 10.26093/cds/vizier)."
- Verdicts:
  - Targeted catalogue rows (a few rows per query, from Gaia, TIC, Bailer-Jones distances, A&A tables): (b). Scientific reuse with citation is allowed. The citations "CDS/VizieR", the VizieR DOI and the per-catalogue references are absent.
  - Rows from AAS journal tables (J/ApJS/249/18, J/AJ/156/241, J/AJ/164/251 queried; J/AJ/158/93, J/AJ/159/84, J/AJ/161/234, J/AJ/165/267, J/ApJ/811/30, J/ApJ/984/58 returned rows in the all-catalogue responses): (c) unclear. The page names CC-BY-NC but links the BY-NC-ND licence; a verbatim response subset may or may not be a "derivative". The AAS copyright page itself was not read.
  - Rows from MNRAS tables (J/MNRAS/506/2269 in `literature-check`, J/MNRAS/457/2192 in an inventory response): (c) unclear. The page defers to the OUP instructions, which were not read.
  - All-catalogue inventory responses (`vizinv5:` entries, about 11.5 MB of VOTable, mostly field descriptions and table metadata for 112 to 237 catalogues per query): (c). The rules page reserves the information system "including the metadata" to CDS. Republishing verbatim metadata of this volume is not clearly allowed.

### ESA Gaia (DR3 rows, via VizieR `I/355`, `I/358`, `I/352` and the ESA Gaia TAP)

- Pages: https://www.cosmos.esa.int/web/gaia-users/license, https://www.cosmos.esa.int/web/esdc/terms-and-conditions
- Quotes:
  - "Gaia data are distributed under the CC BY-NC 3.0 IGO license."
  - "are open and free to use by the User subject to proper acknowledgment to be given in accordance with the credit lines provided below."
  - "Prior to any commercial use by the User of any Data or Data Product, including any use or application that directly or indirectly generates a financial gain, a detailed request for authorisation/licence shall be made"
  - Credit line: "Gaia All Credit: ESA, Gaia DPAC"
- Note: the per-release acknowledgement page (https://gea.esac.esa.int/archive/documentation/GDR3/Miscellaneous/sec_credit_and_citation_instructions/) was downloaded but its acknowledgement text was not extracted for this audit.
- Verdict: (b). Non-commercial redistribution with attribution is allowed. Unmet: the credit "ESA, Gaia DPAC" is absent, and nothing tells a reader that these rows are non-commercial and not under Apache-2.0.

### Pan-STARRS1 via MAST/STScI (catalogue rows, detections count, image cutouts)

- Pages: https://archive.stsci.edu/publishing/data-use, https://outerspace.stsci.edu/spaces/PANSTARRS/overview (redirect target of https://panstarrs.stsci.edu/), https://archive.stsci.edu/publishing/mission-acknowledgements
- Quotes:
  - "Most data hosted at MAST are in the public domain. Per NASA policy, they are licensed under CC0 and therefore do not have restrictions on use . There are, however, expectations (or in some cases, requirements) that researchers acknowledge the originating mission and (usually) STScI in all scholarly publications."
  - The listed exceptions are exclusive-access data, HLSPs (CC BY 4.0), and DSS and GSC (CC BY-NC-SA 4.0). PS1 is not among them.
  - "Here is the text for acknowledging PS1 in your publications: The Pan-STARRS1 Surveys (PS1) and the PS1 public science archive have been made possible through contributions by the Institute for Astronomy, the University of Hawaii, ..."
- Verdict: (b). Redistribution appears allowed: PS1 is not named in the MAST exceptions. The pages do not state PS1's licence by name, so this rests on its absence from the exception list. Unmet: the PS1 acknowledgement and the Chambers et al. (2016) citation are absent from the reports and figures that use PS1.

### DESI Legacy Surveys (DR10 image cutouts)

- Page: https://www.legacysurvey.org/acknowledgment/
- Quotes:
  - "For the layers produced by the Legacy Surveys and unWISE teams, including "Legacy Surveys", "DECaLS", "MzLS+BASS", "DECaPS" and "unWISE" layers, the copyright and license statement is: Images are licensed under a Creative Commons Attribution 4.0 International License , and hence may on a non-exclusive basis be reproduced without fee provided the credit is clear and visible."
  - "The credit must be presented in a clear and legible manner to all users, with the wording unaltered as "Legacy Surveys / D. Lang (Perimeter Institute)""
- Verdict: (b). Allowed under CC BY 4.0. Unmet: the figures title the panel "DESI Legacy Surveys DR10" but do not carry the required unaltered credit "Legacy Surveys / D. Lang (Perimeter Institute)". No CC BY 4.0 licence notice is given.

### AAVSO VSX (API responses and records)

- Pages: https://vsx.aavso.org/index.php?view=about.copyright, https://vsx.aavso.org/index.php?view=about.acknowledgments
- Quotes:
  - "Except as stated herein, none of the material may be copied, reproduced, distributed, republished, downloaded, displayed, posted or transmitted in any form or by any means ... without the prior written permission of AAVSO or the copyright owner."
  - "Permission is granted to display, copy, distribute and download the materials on this Site for personal, non-commercial use only, provided you do not modify the materials and that you retain all copyright and other proprietary notices contained in the materials. You also may not, without the permission of AAVSO, "mirror" any material contained on this Site on any other server."
  - Acknowledgement: "This research has made use of the International Variable Star Index (VSX) database, operated at AAVSO, Cambridge, Massachusetts, USA."
- Note: https://www.aavso.org/terms-of-use returned HTTP 404, and the AAVSO Data Usage Guidelines PDF (2025-10-01) returned HTTP 403. Neither was read.
- Verdict: (c). Posting verbatim VSX responses in a public repository is not "personal" use, and no written permission is recorded. Whether a few facts (name, type, period) quoted in a scientific record count as "material" under this notice is unclear. The VSX acknowledgement is also absent.

### ZTF via NASA/IPAC IRSA (light curves, object IDs, derived periods and plots)

- Pages: https://irsa.ipac.caltech.edu/data_use_terms.html ("Last updated: 2026-11-23"), https://irsa.ipac.caltech.edu/ack.html, ZTF DR24 release notes https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/ztf_release_notes_dr24.pdf (linked from https://www.ztf.caltech.edu/ztf-public-releases.html)
- Quotes:
  - "Most data served by IRSA are public, with no usage restrictions, and fall under a CC0 license as per NASA policy . However, it is expected that users will appropriately acknowledge both IRSA and the relevant mission when using the data."
  - IRSA acknowledgement: "This research has made use of the NASA/IPAC Infrared Science Archive, which is funded by the National Aeronautics and Space Administration and operated by the California Institute of Technology."
  - ZTF: "Please include the following text in your acknowledgments for publications that use ZTF Science Data Products: Based on observations obtained with the Samuel Oschin Telescope 48-inch and the 60-inch Telescope at the Palomar Observatory as part of the Zwicky Transient Facility project. ..."
- Verdict: (a). CC0; acknowledgement is an expectation, not a licence condition. The ZTF and IRSA acknowledgements are absent from all study reports and should be added.

### 2MASS, AllWISE (rows inside VizieR responses; IRSA holdings)

- Page: https://irsa.ipac.caltech.edu/data_use_terms.html (as above).
- Verdict: (a) under the IRSA CC0 statement, with the IRSA and mission acknowledgements expected. Their rows appear in the repository only inside VizieR all-catalogue responses (`II/246`, `II/328`), so the VizieR verdict (c) for those responses governs the files.

### SDSS (rows inside VizieR responses)

- Pages: https://www.sdss.org/collaboration/ (Image Use Policy section), https://www.sdss.org/collaboration/citing-sdss/
- Quote: "All SDSS data released in our public data releases are considered in the public domain."
- Verdict: (a) for SDSS rows. They appear only inside VizieR all-catalogue responses (for example `V/139`, `V/154`), so the VizieR verdict (c) for those responses governs the files.

### ATLAS forced photometry (derived plots and statistics; no raw ATLAS file is committed)

- Page: https://fallingstar-data.com/forcedphot/
- Quotes:
  - "If you use these data in a publication you must cite Tonry et al. (2018) , If you use data for transient time-domain science you must also cite Smith et al. (2020) , and if you use it for variable object science, you must cite the Heinze et al. (2018) . This web service can be cited as Shingles et al. (2021) ."
  - "Please also add the acknowledgement: This work has made use of data from the Asteroid Terrestrial-impact Last Alert System (ATLAS) project. The Asteroid Terrestrial-impact Last Alert System (ATLAS) project is primarily funded to search for near earth asteroids through NASA grants ..."
  - The page gives no licence and no statement on redistribution.
- Verdict: (b) for the derived plots and statistics committed. Redistribution of raw ATLAS photometry is unclear (no terms stated), and none is committed. Unmet: three of the four ATLAS validation reports (`430212200004362`, `430213100003325`, `430213100004619`) omit the required Heinze et al. (2018) citation and use a shortened acknowledgement instead of the full text. The two VSX dossiers plot ATLAS c/o data with no ATLAS acknowledgement. `430213200005392-atlas-validation/report.md` is complete.

### TESS Input Catalog (rows via VizieR `IV/39`)

- Page: https://archive.stsci.edu/publishing/data-use (as above). The TIC is not among the listed exceptions.
- Verdict: (a). A few rows per query, inside the external caches. MAST and TESS acknowledgement expected.

### Not present

No content from TESS light curves, SDSS images, ASAS-SN light curves, or the literature services (NASA ADS, arXiv, OpenAlex) is committed beyond query URLs, counts and result summaries. ADS returned HTTP 401 and arXiv returned no titles. These need no terms review.

## 2. File inventory mapped to sources

Sizes are from `git ls-files` on commit `09f7e78`.

### Group 1: cached service responses, `evidence/external-cache.json` (12 files, 12,702,078 bytes)

Each file is a dictionary of verbatim HTTP responses (URL, status, timestamp, body).

| File | Bytes | Contents |
| --- | ---: | --- |
| `studies/2026-12-01-hats-n5-7831-p002/evidence/external-cache.json` | 3,657 | VSX API, PS1 DR2 mean |
| `studies/2026-12-01-hats-n5-7831-p003/evidence/external-cache.json` | 3,498 | VSX API, PS1 DR2 mean |
| `studies/2026-12-01-hats-n5-7831-p004/evidence/external-cache.json` | 3,846,754 | VSX, PS1, SIMBAD TAP, VizieR targeted (13 catalogues), VizieR all-catalogue (3) |
| `studies/2026-12-01-hats-n5-7831-p005/evidence/external-cache.json` | 18,082 | VSX API, PS1 DR2 mean |
| `studies/2026-12-01-hats-n5-7831-p006/evidence/external-cache.json` | 2,704,493 | VSX, PS1, SIMBAD, VizieR targeted, VizieR all-catalogue (2) |
| `studies/2026-12-01-hats-n5-7831-p007/evidence/external-cache.json` | 106,114 | VSX, PS1, SIMBAD, VizieR targeted, VizieR all-catalogue (1, empty) |
| `studies/2026-12-01-hats-n5-7831-p008/evidence/external-cache.json` | 7,093 | VSX API, PS1 DR2 mean |
| `studies/2026-12-01-hats-n5-7831-p009/evidence/external-cache.json` | 7,325 | VSX API, PS1 DR2 mean |
| `studies/2026-12-01-hats-n5-7832-p010/evidence/external-cache.json` | 1,572,020 | VSX, PS1, SIMBAD, VizieR targeted, VizieR all-catalogue (2) |
| `studies/2026-12-01-hats-n5-7832-p011/evidence/external-cache.json` | 2,623,601 | VSX, PS1, SIMBAD, VizieR targeted, VizieR all-catalogue (2) |
| `studies/2026-12-01-hats-n5-7832-p012/evidence/external-cache.json` | 7,453 | VSX API, PS1 DR2 mean |
| `studies/2026-12-01-hats-n5-7832-p013/evidence/external-cache.json` | 1,801,988 | VSX, PS1, SIMBAD, VizieR targeted, VizieR all-catalogue (2) |

Totals across the 12 files: 44 VSX responses holding 35 VSX records; 44 PS1 DR2 mean responses (column metadata plus a few magnitudes each); 12 SIMBAD responses (no data rows, column metadata only); 156 targeted VizieR queries (about 93 data lines, mostly Gaia DR3 `I/355`, distances `I/352`, TIC `IV/39`, `J/A+A/705/A247`, plus 2 `B/vsx` lines, 1 `B/gcvs` line, 1 `J/AJ/156/241` line); 12 all-catalogue VizieR VOTables, about 11.5 MB, holding rows from 50 catalogues (at most 3 rows each) and metadata for up to 237 catalogues per query.

Sources: AAVSO VSX (c), CDS VizieR metadata (c), AAS and MNRAS tables via VizieR (c), Gaia (b), SIMBAD (b), PS1/MAST (b), TIC, 2MASS, AllWISE, SDSS (a).

### Group 2: archival image cutouts, `plots/finding-chart-archival.png` (7 files, 12,666,738 bytes)

Each figure embeds a DESI Legacy Surveys DR10 JPEG cutout (`legacysurvey.org/viewer/jpeg-cutout`, `layer=ls-dr10`) and a Pan-STARRS1 gri colour cutout (`ps1images.stsci.edu/cgi-bin/fitscut.cgi`), with overlays drawn by the study script. The source URLs and SHA-256 of the cutouts are recorded in each study's evidence JSON.

| File | Bytes |
| --- | ---: |
| `studies/2026-12-01-ztfdr-430211200007048-novelty-validation/plots/finding-chart-archival.png` | 1,986,397 |
| `studies/2026-12-01-ztfdr-430212200004362-novelty-validation/plots/finding-chart-archival.png` | 1,897,112 |
| `studies/2026-12-01-ztfdr-430212200004571-novelty-validation/plots/finding-chart-archival.png` | 1,920,039 |
| `studies/2026-12-01-ztfdr-430213100003325-novelty-validation/plots/finding-chart-archival.png` | 1,854,198 |
| `studies/2026-12-01-ztfdr-430213100004619-novelty-validation/plots/finding-chart-archival.png` | 1,826,022 |
| `studies/2026-12-01-ztfdr-430213200005392-vsx-dossier/plots/finding-chart-archival.png` | 1,601,249 |
| `studies/2026-12-02-ztfdr-430213100004619-vsx-dossier/plots/finding-chart-archival.png` | 1,581,721 |

Sources: Legacy Surveys (b), PS1/MAST (b).

### Group 3: plots derived from light curves (26 files, 11,116,969 bytes)

These are renderings of photometry, not the photometry files themselves. Large SVGs encode every plotted point, so the measurements can be recovered from them.

| Files | Source |
| --- | --- |
| `*-novelty-validation/plots/phase-folded-ztf-rg.png`, `*-novelty-validation/plots/seasonal-stability.png` (5 studies, 10 files) | ZTF DR24 (a) |
| `*-atlas-validation/plots/atlas-phase-folded-co.png` (3 files), `2026-12-01-ztfdr-430213200005392-atlas-validation/plots/atlas_phase_folded.svg` (1,042,560 bytes) | ATLAS (b) |
| `2026-12-01-ztfdr-430213200005392-vsx-dossier/plots/vsx-phase-folded-*.png` (2), `2026-12-02-ztfdr-430213100004619-vsx-dossier/plots/vsx-*.png` (2) | ZTF (a) and ATLAS (b) |
| `2026-12-01-ztfdr-430213200005392-catflags0/plots/*.svg` (2), `2026-12-01-ztfdr-430213200005392-seasonal-stability/plots/*.svg` (3) | ZTF (a) |
| `2026-12-01-ztfdr-430213200005392-independent-validation/plots/ps1_phase_folded.svg` | PS1 detections via MAST (b) |
| `2026-12-01-ztfdr-430213200005392-gaia-id/plots/gaia_cmd.svg`, `finding_chart.svg` | Gaia DR3 via VizieR (b) |

### Group 4: catalogue rows and excerpts in evidence JSON (small, under 50 KB each)

| Files | Source |
| --- | --- |
| `2026-12-01-ztfdr-430213200005392-gaia-id/evidence/gaia-dr3.json`, `astrophysical-params.json`, `neighbours-and-blend.json` (Gaia rows; also 47 ZTF DR24 object rows) | Gaia via VizieR (b), ZTF (a) |
| `2026-12-01-flagged-v1/evidence/check2_gaia_ps1.json`, `check2_catalogues.json` | Gaia via ESA TAP and VizieR (b), PS1 (b), VSX hits (c), `J/ApJS/249/18` rows (c) |
| `2026-12-01-ztfdr-430213200005392-literature-check/evidence/simbad-and-crossids.json` | SIMBAD (b), VizieR cross-IDs (b) |
| `2026-12-01-ztfdr-430213200005392-literature-check/evidence/vizier-variability-catalogues.json` | VizieR rows including `J/MNRAS/506/2269` (c) and a table list of 40 catalogues (b) |
| `2026-12-01-ztfdr-430213200005392-literature-check/evidence/vsx-unrestricted.json` | VSX queries (zero records returned; URLs only) |
| `*-novelty-validation/evidence/novelty-validation.json` (5 files) | VSX, SIMBAD, VizieR, PS1 objID and detection counts, cutout URLs and hashes |
| `hats-*/evidence/checkpoint.json`, `discovery-summary.json`, `candidates.json`, `seasonal-stability.json`, `period-analysis.json` | Derived values from ZTF (a), with VSX and VizieR hit summaries |

## 3. Bearing on `CONTRIBUTING.md` ("No raw survey data in the repository")

Groups 1 and 2 are verbatim service output: cached responses and survey pixels. Under a plain reading they fall within that rule. Groups 3 and 4 are derived values, small excerpts and plots, which the study format (`evidence/`, `plots/`) expects. Deciding whether Groups 1 and 2 break the rule is for the maintainers; this audit records only that they are its likeliest subjects.

## 4. Recommended actions

Git history is not to be rewritten. Files already committed stay in history whatever is decided. The actions below concern the current tree and future commits.

1. Add a repository-level data notice (for example `DATA_NOTICE.md` (at the repository root), linked from `README.md` and `CONTRIBUTING.md`). It should say that Apache-2.0 covers the code only and that data, images and rows under `studies/` keep their sources' terms. It should list the terms above with the required credits and acknowledgements: "CDS/SIMBAD", "CDS/VizieR" with DOI 10.26093/cds/vizier, "ESA, Gaia DPAC" with CC BY-NC 3.0 IGO, the PS1 acknowledgement, "Legacy Surveys / D. Lang (Perimeter Institute)" with CC BY 4.0, the ZTF and IRSA acknowledgements, the full ATLAS acknowledgement, and the VSX acknowledgement. This meets the attribution conditions of every (b) source at once.

2. Group 1, `external-cache.json`: replace with a re-fetch script and remove from future commits. Each `reproduce.py` already fetches what it needs. Future runs should write the cache outside the repository (for example under `runs/` or a git-ignored path) and record in `evidence/` only URL, timestamp, HTTP status, SHA-256 and the few values the result depends on. This is the pattern the novelty studies already use for cutouts. The VSX responses (c) and the VizieR all-catalogue VOTables (c) are the reason. Until AAVSO grants written permission and CDS confirms metadata reuse, the existing copies should be removed from the tip in a later commit, while the history stays as it is.

3. Group 2, `finding-chart-archival.png`: keep with attribution. Two steps:
   - Now: add the credit "Legacy Surveys / D. Lang (Perimeter Institute)" (CC BY 4.0) and the PS1 acknowledgement to each study's `report.md` or `README.md` next to the figure, plus the data notice in action 1.
   - For future figures: draw the credit into the image itself, so it stays "clear and visible" when the PNG is viewed alone. Re-rendering the existing seven would mean new files; whether to do that is the maintainers' choice.

4. Group 3, plots from light curves: keep with attribution.
   - Add the ZTF and IRSA acknowledgements to the ZTF-based studies.
   - Add the Heinze et al. (2018) citation and the full ATLAS acknowledgement to the three ATLAS validation reports and the two VSX dossiers that lack them.
   - Add the PS1 acknowledgement to `independent-validation` and the Gaia credit to `gaia-id`.
   - Future plots should prefer PNG over point-by-point SVG, so the plot cannot be used as a copy of the photometry.

5. Group 4, catalogue rows and excerpts:
   - Gaia, SIMBAD, PS1, ZTF and A&A rows: keep, with attribution through action 1.
   - Gaia rows: mark them non-commercial in the data notice.
   - VSX records and AAS or MNRAS table rows (c): in future, record the identifier, URL and hash rather than the row. Seek permission from AAVSO, or read the AAS and OUP terms, before relying on the existing copies.

6. Re-read the CDS pages once the CDS incident is resolved. The VizieR rules were read from a 2025-12-18 archived copy, and the SIMBAD acknowledgement page was unavailable. Also read the AAVSO Data Usage Guidelines, which returned HTTP 403 on 2026-12-02.
