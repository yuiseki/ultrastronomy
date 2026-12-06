# Catalogue screen for p661 survivor ZTFDR-702211200046320

## Findings

The one VSX query returned HTTP 200 and found a match 0.053 arcsec from the ZTF position: **Gaia DR3 204370555583824896**, variability type `E` (eclipsing). The one Gaia DR3 5-arcsec metadata query returned this same source at 0.053 arcsec with `phot_variable_flag=VARIABLE`, `has_epoch_photometry=true`, G=16.172514 and RUWE=0.9136. Gaia also returned a second, fainter source (G=17.635654) about 2.6 arcsec away with `NOT_AVAILABLE`; no epoch data were requested. The close VSX registration is enough to classify this target as `prior_automated_classification` and remove it from the unknown-object priority list.

This does **not** independently reproduce the locked ZTF period of 0.888228 d. The period match between ZTF r and g remains same-survey corroboration only, and scientific support therefore stays `unresolved`. No catalogue period was captured in the one-shot VSX response; do not assume the ZTF period matches the VSX ephemeris.

## Incomplete checks

- SIMBAD CfA TAP returned HTTP 400. No rows were available to interpret; the failed request was not retried.
- The single unrestricted 5-arcsec VizieR request to the officially listed CfA Harvard mirror timed out. No catalogue inventory was returned; it was not retried. The CDS notice also warns that some large catalogues are missing from some mirrors, so even a completed empty mirror result would not by itself establish full VizieR absence.
- Literature beyond the VSX/Gaia entries was not searched. No independent light curve was retrieved. No ATLAS job was placed.

The overall priority outcome is clear despite incomplete negative checks: a positive VSX record exists at the source position, so this is not an unknown uncatalogued variable. Scientific support, novelty, external registration and human-action states were not conflated; no state was changed to independent support or external confirmation.

## Evidence and reproduction

The exact fixed-coordinate queries and their bounded results are in [`screen.py`](screen.py) and [`evidence/catalogue-screen.json`](evidence/catalogue-screen.json). Response hashes were saved; raw service responses were not. The parent exploratory result is [p661](../2026-12-06-hats-n5-363-p661/report.md).

The CfA Harvard mirror is listed as a VizieR mirror by the [CDS service notice](https://vizier.u-strasbg.fr/), which also notes that not all large catalogues are present on every mirror.
