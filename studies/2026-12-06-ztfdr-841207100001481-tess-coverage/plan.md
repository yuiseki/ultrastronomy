# TESS coverage check: ZTFDR-841207100001481

**Mode:** staged independent-data follow-up of an unresolved exploratory ZTF candidate. The p553 HATS result and its coordinates were inspected before this plan. This first stage queries only public TESSCut sector metadata; it does not retrieve or inspect fluxes or pixel products. Novelty remains `insufficiently_checked` and no ATLAS request is planned.

## Fixed target and question

- ZTF DR24: `ZTFDR-841207100001481`; Gaia DR3: `1070861103535409280`; TIC: `147574859`.
- Fixed coordinates: RA `144.2073364°`, Dec `+69.1180801°`; TIC Tmag `17.327`.
- p553 discovery values: clean ZTF r, 846 epochs, median 17.9986 mag, P=`0.740389 d`, nominal `log10(FAP)=-25.601`; matched clean g, 794 epochs, P=`0.740456 d`, nominal `log10(FAP)=-10.696`. These are discovery data, not independent confirmation; nominal FAP calibration remains limited.
- **Question:** does the exact target position fall in any TESS SPOC full-frame-image sector, making a one-sector, independently planned follow-up feasible?

## Frozen metadata query

After this plan is committed, make exactly one GET to the official MAST TESSCut `/api/v0.1/sector` endpoint at the fixed coordinates, with its default zero-degree radius. Save the UTC, URL, HTTP status, response byte length, SHA-256, and parsed sector/camera/CCD records. No retry, alternate radius, cutout, or flux data in this stage. If sectors are returned, select the numerically earliest sector by sector number (tie-break by camera then CCD) without examining light curves; write and commit a separate prospective cutout/analysis plan before requesting any pixel data. If none are returned or the request fails, preserve that result and stop this follow-up.

## Limits

Sector coverage is not evidence of variability or sensitivity. A TESS pixel is about 21 arcsec, so even a successful later period recovery cannot alone establish unique Gaia-source attribution. No candidate state, novelty status, external registration, or human queue state changes in this stage. Do not claim discovery.

Source: [MAST TESScut API documentation](https://mast.stsci.edu/tesscut/docs/getting_started.html).
