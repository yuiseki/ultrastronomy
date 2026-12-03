# Patch p022 result: ZTF DR24 HATS Npix 363

## Scope and method

This search used the local, MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.900°, +44.700°)` with radius `0.10°`. The cone contained 3,018 r-band and 960 g-band source records; 609 r-band objects met the selection.

The sequential patch-22 threshold was `log10(FAP) < -10.488767809472675`. All 609 objects were searched in 1,605.2 seconds.

## Outcome

Nine objects crossed the threshold. Six matched prior variability records, two were rejected by local alias and g-band checks, and one remained unresolved after local checks and the targeted VSX/SIMBAD/catalogue queries. That object is `ZTFDR-743203400026085` (`P = 4.287245 d`, `log10(FAP) = -68.902`); its ZTF g-band light curve recovers `P = 4.287976 d`.

A Gaia DR3 positional crossmatch identifies nearest source `204907014178949248` at `0.216 arcsec`. A second Gaia DR3 source lies `1.699 arcsec` away, so blending still needs assessment. The crossmatch is positional evidence only; it supplies no independent period recovery or variability classification. The corrected MAST Pan-STARRS DR2 mean-catalogue response returns one PS1 object with `nDetections=1` in the original 3.6-arcsec query. This is insufficient for an independent period recovery; no PS1 epoch period was obtained.

## Novelty remains unchecked

Live VSX (60 arcsec) and SIMBAD (15 arcsec) returned no match. The selected VizieR table queries produced no known-variable match, but some timed out. Most importantly, the required unrestricted VizieR all-catalogue search within 5 arcsec did not complete. Retries against the CfA, IDIA, and NAOJ mirrors ended with an incomplete response or timeout; details are in `evidence/vizier-inventory-retries.json`. CDS currently reports degraded service following a cybersecurity incident in its Strasbourg network ([official CDS service notice](https://cds.unistra.fr/)).

The candidate therefore remains `insufficiently_checked`; this is not a new-object claim. Per the research workflow, no independent-survey request is queued while this novelty check is incomplete. The Gaia positional crossmatch and its nearby source are recorded in `evidence/gaia-dr3-crossmatch.json` and `.csv`.

The p022 reproduction had assumed the MAST JSON response was an object-of-rows, while this endpoint returned `info` metadata plus row arrays. The response mapping was corrected and p022 was regenerated offline from its saved cache and period checkpoint; no new external request or period search was made. The corrected MAST summary is in `evidence/discovery-summary.json`.

## Registry correction

The first p022 run put this unresolved object in `prior_reported_ids` because the reproduction script treated every status other than `not_found_in_searched_catalogues` as prior-reported. That conflated `insufficiently_checked` with a prior report. The script and p022 registry entry are corrected so only statuses beginning `prior_` enter `prior_reported_ids`; the candidate remains unresolved and insufficiently checked.
