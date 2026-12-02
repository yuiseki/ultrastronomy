# Exploratory discovery report: `hats-n5-7832-p015`

## Result

No light curve crossed the pre-registered sequential threshold in this patch. There are no flagged objects to follow up; no catalogue checks or independent-survey requests were triggered.

## What was computed

The plan selected a 0.25-degree cone centred at RA 238.500°, Dec -1.900° in local ZTF DR24 HATS partition `[5, 0, 7832]`, with `catflags == 0`, at least 100 r-band epochs, and median r magnitude 15.5–18.2. The published MD5 matched the local 229,664,055-byte partition (`8041fcd18308eaf477d7791b67c556a7`). The search processed 217 eligible stars using `periods2`; the k=15 threshold was `log10(FAP) < -9.71667098`. The exploration total is now 11,243 searched stars.

## Harness and skills

The first execution used a copied script whose threshold call was hard-coded to k=14. The plan specified k=15. That execution found zero objects at the more permissive k=14 threshold (`-9.65867903`). Before treating the patch as complete, the script was corrected to obtain the patch index from the registry and rerun under the resource limits, reusing the saved period-search checkpoint for all 217 stars. The corrected k=15 execution also found zero objects. The committed pre-data script and this correction are both visible in git history; the k=15 result is recorded in the registry and summary.

The script also now enforces the plan's g-band gate by rejecting a survivor if no matched g-band light curve has a same, half, or double period within 1%. No object crossed the threshold here, so that gate was not exercised in this patch.

## Not checked

- Whether any unflagged star is variable; this search only advances light curves passing the fixed period-search threshold.
- VSX, SIMBAD, VizieR, Gaia DR3 and Pan-STARRS1 for this patch; there were no flagged objects to query.
- Existing submitted ATLAS task statuses. The configured ATLAS token was unavailable, so status checks could not authenticate. No new ATLAS task was submitted.
