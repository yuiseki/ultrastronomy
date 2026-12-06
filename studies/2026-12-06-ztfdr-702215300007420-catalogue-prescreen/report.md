# Bounded catalogue pre-screen for p663 survivor ZTFDR-702215300007420

The one VSX XML query returned one object within the 60″ search cone: Gaia DR3 `204707452820081408`, type E, catalogue period 4.21752 d, offset 44.874″ from the ZTF position. This is far outside the 5″ positional-association radius used in the project's catalogue checks and is a different Gaia source, so it is recorded as a nearby variable, not as a match to the candidate. The p663 period is 4.430529 d; no period relationship is established.

Gaia DR3 TAP returned one source within 5″, `204707384100581888`, offset 0.050″, G=16.031128, RUWE=1.0164, `phot_variable_flag=NOT_AVAILABLE`, and no Gaia epoch photometry. This is a precise positional association but supplies no variability classification and no independent period recovery.

Both endpoints returned HTTP 200 and their XML/CSV structures were parsed. Only timestamps, response hashes and compact matched metadata were retained. This pre-screen does not include SIMBAD or VizieR: earlier p662 requests failed, and the VizieR mirror currently indicates rate limiting. Therefore novelty remains `insufficiently_checked`, the scientific state remains `unresolved`, and the source is not counted as unknown. No ATLAS request or state transition was made. The nearby VSX star warrants attention if any future low-resolution time series is considered, but its 44.9″ separation does not establish blending in ZTF.

The one-attempt plan and script were committed as `8a80946` before these queries. Raw responses were not saved; compact evidence is in [`evidence/catalogue-prescreen.json`](evidence/catalogue-prescreen.json). The parent search is [p663](../2026-12-06-hats-n5-363-p663/report.md).
