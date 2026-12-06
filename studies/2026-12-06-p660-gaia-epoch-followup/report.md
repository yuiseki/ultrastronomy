# Gaia DR3 follow-up for the p660 signals

## Results

The one planned, bounded Gaia DR3 cone query returned HTTP 200. Each of the two coordinate groups has exactly one Gaia source within 5 arcsec, at 0.0376 arcsec for A and 0.0552 arcsec for B. Both rows have `phot_variable_flag=VARIABLE` and `has_epoch_photometry=true`:

| p660 target | Gaia DR3 source id | Offset | Gaia G | `phot_variable_flag` | `has_epoch_photometry` |
|---|---:|---:|---:|---|---|
| A (two near-coincident ZTF IDs; one target) | `204632995266104448` | 0.0376″ | 16.796837 | VARIABLE | true |
| B | `204444703900016768` | 0.0552″ | 18.128077 | VARIABLE | true |

This is a prior automated Gaia variability classification, not evidence that Gaia independently recovered either locked ZTF period. It places both positional targets in the `prior_automated_classification` novelty category for Gaia DR3. It is not the required unrestricted VizieR all-catalogue search, and the overall novelty status therefore remains incomplete. The p660 scientific states remain `unresolved`; neither target is counted as an unknown variable or advanced to `independently_supported`.

The follow-on request used the documented Gaia DR3 DataLink `EPOCH_PHOTOMETRY` product route for only these two Gaia source IDs. The remote endpoint closed the connection without an HTTP response (`RemoteDisconnected`). The single planned attempt was not retried. No Gaia epoch rows were received or saved, and the period and phase criteria were not evaluated. Although the metadata says epoch products are available, their contents and utility could not be checked.

## Interpretation and remaining work

The two close ZTF IDs in target A are positionally associated with the same Gaia source and remain one provisional source, not two objects. Target B is spatially separate. Gaia's automatic flags increase confidence that both positions are variable in some sense, but they do not confirm the ZTF periods or the source attribution of the ZTF modulation. The prior MAST/TESS coverage request for the same two targets also did not return usable data. No ATLAS job was placed because required all-catalogue novelty checks are incomplete.

Next steps: wait for a materially different or recovered Gaia DataLink service route before another epoch request; complete VSX, SIMBAD, and unrestricted VizieR checks when those services allow it; then reconsider independent follow-up only for any target that remains eligible. Keep both targets outside the unknown-object shortlist meanwhile.

## Reproducibility and sources

- Metadata query: `query_gaia_metadata.py`; only the two fixed 5-arcsec cones were queried. The returned response hash and sanitized matches are in `evidence/gaia-metadata-status.json`.
- Epoch retrieval: `retrieve_gaia_epochs.py`; the service returned no response, recorded in `evidence/gaia-epoch-summary.json`. No raw photometry is stored.
- Locked targets and periods: [p660 search record](../2026-12-06-hats-n5-363-p660/report.md).
- Gaia DR3 documents epoch photometry as a DataLink product rather than a main TAP table: [Gaia DR3 epoch-photometry data model](https://gea.esac.esa.int/archive/documentation/GDR3/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry.html).
- DataLink retrieval used the public `astroquery` interface documented at [GaiaClass.load_data](https://astroquery.readthedocs.io/en/stable/api/astroquery.gaia.GaiaClass.html). The temporary dependency was not added to project dependencies.

No external registration or human queue state changed.
