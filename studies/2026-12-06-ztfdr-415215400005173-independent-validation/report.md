# Independent validation of `ZTFDR-415215400005173`

## Finding

The nearest Gaia DR3 source is `5764593641700956800`, separated from the ZTF position by about 0.043 arcsec. Its Gaia DR3 `phot_variable_flag` is `VARIABLE`. ESA defines this flag as a source identified and processed as variable and included in a Gaia variability table ([Gaia DR3 source-catalogue data model](https://gea.esac.esa.int/archive/documentation/GDR3/Gaia_archive/chap_datamodel/sec_dm_main_source_catalogue/ssec_dm_gaia_source.html); [variability data products](https://gea.esac.esa.int/archive/documentation/GDR3/Data_analysis/chap_cu7var/sec_cu7var_intro/ssec_cu7var_dataproducts.html)). This is prior automated variability classification and defeats the claim that the object is previously unknown. It does not by itself establish that Gaia measured the same 0.317774-day period.

The preselected TESS sectors 8 and 99 did not independently recover the ZTF period, and neither passed the predeclared spatial contrast criterion. The candidate therefore remains **unresolved as a periodic signal**, while its novelty assessment is **previously classified as variable by Gaia DR3**. No discovery or new-object claim is supported.

## Locked TESS analysis

The Gaia DR3 TAP query returned six sources within 60 arcsec. The nearest source has Gaia G=17.632, BP=18.120, RP=16.979, RUWE=0.956, and `phot_variable_flag=VARIABLE`. The next-nearest source is about 17.1 arcsec away and is fainter (G=20.56), so the nearest match is unambiguous by the predeclared 1.5-arcsec rule.

MAST TESSCut listed sectors 8, 34, 61, 88, and 99. Following the committed selection rule, the earliest and latest sectors (8 and 99) were analyzed. Quality-zero aperture cadences were 916 and 6,763, over 24.58 and 23.48 days respectively. In each sector, the unchanged `periods2.best_period` selected a long-period maximum (15.567155 d in sector 8; 12.347299 d in sector 99), not 0.317774 d or its half/double. The reported `log10(FAP)` values (−44.726 and the algorithm's −300 floor) are descriptive outputs only; the white-noise FAP is not calibrated for these TESS data.

At the fixed ZTF frequency, the amplitude-weighted centroids fell 1.291 and 0.925 pixels from the Gaia WCS position, within the 1.5-pixel distance criterion. However, the central-5×5 to outer-pixel median amplitude ratios were 0.998 and 0.905, below 2.0; both spatial screens fail. These ratios indicate no target-centered contrast under the registered statistic.

## Conditional injection and interpretation

Because the real-data period screens failed, the registered conditional sensitivity check used the 358 HATS r-band points with `catflags == 0` before HMJD 61041. A linear trend plus a sinusoid fixed at 0.317774 d gives a semi-amplitude of 0.11065 mag. One sinusoid at this amplitude and a fixed phase of 0.37 rad was added to the linearly detrended TESS aperture magnitudes at their actual valid times; no TESS pixel dilution was applied.

- Sector 8 did not recover the injected period (15.567155 d maximum).
- Sector 99 recovered 0.317689 d, within 0.03% of the injected period.

This single-phase injection shows that the frozen period search can recover this undiluted amplitude in sector 99, but not sector 8. It does not demonstrate robustness to phase, dilution, aperture choice, or correlated systematics. Sector 99's non-detection is therefore suggestive against a TESS-periodic signal at the undiluted ZTF amplitude, but is not decisive. The data do not establish independent support for the ZTF periodicity.

## State separation

- **Prior variability classification:** Gaia DR3 `VARIABLE` for the close positional counterpart; this is a catalogue-level prior classification.
- **Independent scientific support for 0.317774 d:** not established by the predeclared TESS criteria; candidate remains unresolved.
- **Novelty:** not novel as an unclassified variable object; the all-catalogue literature search remains incomplete for period-specific prior work.
- **External registration:** not submitted.

No VizieR, SIMBAD, VSX, or ATLAS query was made in this follow-up. Raw cutouts remain outside Git. Request metadata, response hashes, and analysis outputs are committed; the analysis can be reproduced using the recorded `ULTRA_DATA_DIR` relative paths and explicitly setting `ULTRA_HATS_DIR`.

## Reproduction

```sh
ULTRA_HATS_DIR=/path/to/hats/ztf_dr24 \
ULTRA_DATA_DIR=/path/to/ultrastronomy \
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
  uv run python studies/2026-12-06-ztfdr-415215400005173-independent-validation/analyze.py
```

The conditional injection was separately recorded in `evidence/injection.json` and is reproducible with the same environment limits using `injection.py`.
