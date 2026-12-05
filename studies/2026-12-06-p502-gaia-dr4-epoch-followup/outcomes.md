# Gaia DR4 epoch-photometry follow-up: outcome

Date: 2026-12-06 (Asia/Tokyo; request timestamps below are UTC). This follows the plan committed in `62710f5` before querying Gaia DR4.

## Bounded TAP cross-match and product availability

One anonymous POST to `https://gea.esac.esa.int/tap-server/tap/sync` completed at `2026-12-05T15:12:53.316342Z` with HTTP 200 and `text/csv` (247 bytes; SHA-256 `ee8694ac6d4ee9efd04d8d08aa1f600184d0ffc07d3657ab0682c85d2b02bddf`). The query was restricted to the two DR3 IDs fixed in the plan and joined `gaiadr4.dr3_neighbourhood` to `gaiadr4.all_source_flags`.

- DR3 `1071026378173452672` (candidate counterpart): DR4 `1071026378173452672`, `probable_match=true`, `angular_distance=0.1063139` mas, `magnitude_difference=0.011096954` mag, `has_epoch_photometry=true`.
- DR3 `1071026378172710144` (nearby comparison): DR4 `1071026378172710144`, `probable_match=true`, `angular_distance=0.13732253` mas, `magnitude_difference=0.033254623` mag, `has_epoch_photometry=true`.

The Gaia DR4 documentation defines the cross-match distance in milliarcseconds and cautions that probable matches can still be wrong, including in cases affected by variability. These rows establish product flags and cross-release associations only, not variability or source attribution.

## DataLink failure

One planned GET to `https://gea.esac.esa.int/data-server/data` requested `RETRIEVAL_TYPE=EPOCH_PHOTOMETRY`, `RELEASE=Gaia DR4`, `DATA_STRUCTURE=DATAMODEL_STANDARD`, `FORMAT=csv`, for only the two returned source IDs. At `2026-12-05T15:14:18.108319Z`, the remote end closed the connection without an HTTP response (`RemoteDisconnected`). No response body or bytes were received, so no response hash exists and no raw product was stored. The one-shot route is stopped per plan; there was no retry, alternate host, or broader request.

## Assessment

No Gaia light curve was retrieved and no periodogram was run. Thus this study gives a useful, bounded cross-match/availability result but does not test recovery of the 1.09838-day ZTF period. The p502 candidate remains **scientifically unresolved**; novelty remains **insufficiently checked** because the unrestricted VizieR search is incomplete. This study alone does not support or reject variability and does not authorize an ATLAS request. No existing candidate history was edited.

## Reproducibility and limits

The request endpoint, ADQL, timestamps, status, byte count, hash, returned cross-match fields, DataLink parameters, and failure are recorded here. Gaia response rows and time-series data are not committed. The DataLink failure is an access failure, not a scientific null result.
