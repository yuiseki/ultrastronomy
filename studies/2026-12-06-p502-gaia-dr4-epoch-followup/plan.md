# Gaia DR4 epoch-photometry follow-up: p502 candidate

- Date: 2026-12-06 (Asia/Tokyo; Gaia DR4 documentation release 1.0 is dated 2026-11-30).
- Mode: exploratory independent-survey/source-attribution check. This plan does not change the discovery search, novelty status, or candidate state.
- Fixed ZTF object: `ZTFDR-841207200001955`, Gaia DR3 `1071026378173452672` (0.122 arcsec match), p502 coordinates RA 143.1177521°, Dec +69.0489731°. The already recorded second Gaia DR3 source `1071026378172710144` at 2.644 arcsec is the sole comparison object. p502 found ZTF r/g periods 1.098380/1.098506 d; independent evidence and attribution are unresolved.

## Questions

1. Does Gaia DR4 provide epoch G-band measurements for the probable DR4 counterpart(s) to these two fixed DR3 source IDs?
2. Does the frozen `periods2` search's strongest unmasked Gaia G-band period fall within 2% of the ZTF r-band period for the primary counterpart, and is the same signal more evident in the primary than in the nearby comparison source?

## Frozen request and size budget

1. Make one anonymous query to the official Gaia ESA Archive TAP service for `gaiadr4.dr3_neighbourhood`, restricted to the two DR3 source IDs above. Return only the DR3 ID, DR4 ID, `probable_match`, `angular_distance`, and `magnitude_difference`, joined to `gaiadr4.all_source_flags.has_epoch_photometry`. Do not query a sky cone or any other object. Save request parameters, UTC time, service status, byte count and SHA-256; do not commit catalogue response rows.
2. Only if the bounded TAP query completes, request the Gaia DR4 `epoch_photometry` DataLink product once for returned `probable_match` DR4 IDs with `has_epoch_photometry=true`. Hard cap: six DR4 IDs and 64 MiB total compressed response. No retry, alternate host, or CCD-level product. If the query fails, gives no probable match, or the product exceeds the cap, stop and record the limitation.
3. Keep downloaded data outside Git under the existing dataset tree, in a study-specific subdirectory. Record the release/product name, retrieval time, request parameters, response size and SHA-256. Do not store raw Gaia measurements in Git.

## Frozen analysis

- Use only Gaia DR4 FoV-averaged G-band `g_obs_time`, `g_flux`, and `g_n_obs`. Keep rows with finite time, finite positive flux, and `g_n_obs > 0`; report all input/retained counts and time span. Convert positive flux to relative magnitudes with `-2.5 log10(flux)`; subtract the median only.
- On each returned source with at least 100 retained epochs, run the repository's unchanged `periods2.best_period` and its frozen frequency grid/mask. Record its best period and point count. The pre-specified match window is 1.0764124–1.1203476 d (±2% of the p502 ZTF r period). If fewer than 100 epochs are available, mark that source as not evaluable.
- Compare the primary and comparison source without post-hoc source selection. Note Gaia DR4 cross-match multiplicity, separation, and magnitude difference. The Gaia DR4 documentation identifies a known issue affecting `g_flux_error`; therefore do not weight by that field or interpret `periods2` FAP as calibrated for Gaia DR4.
- A period-window match is descriptive independent-survey evidence only. Because this plan does not calibrate Gaia DR4's correlated/systematic residuals or the periodogram's false-alarm rate for this cadence, no result from this study alone changes `unresolved` to `independently_supported` or `rejected`. Novelty remains `insufficiently_checked`; no ATLAS request or catalogue action is included.

## Stopping and integrity rules

No retries or broader queries after a service failure. Do not retrieve products for other sources, infer no coverage from an empty response, modify `periods2`, or claim a discovery. Preserve failures and null results. The p502 validation study and all-catalogue novelty history remain unchanged.

## Official data documentation consulted before querying

- Gaia DR4 release overview and product inventory: <https://gea.esac.esa.int/archive/documentation/GDR4/>.
- Gaia DR4–DR3 `dr3_neighbourhood` cross-match and probable-match limitations: <https://gea.esac.esa.int/archive/documentation/GDR4/Catalogue_consolidation/chap_cu9dr3xm/sec_cu9dr3xm_quick_inspection/>.
- Gaia DR4 epoch photometry fields and the `g_flux_error` known-issue notice: <https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry.html>.
- Gaia DR4 DataLink access pattern: <https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_archive/sec_cu9arch_intro/ssec_cu9arch_DataLink.html>.

This plan was committed before any Gaia DR4 query or measurement retrieval for the fixed objects.
