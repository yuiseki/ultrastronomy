# Gaia DR3 neighbour position check through the ESA Gaia Archive

## Question and fixed evidence

Does Gaia DR3 source `4281707018265731072`, reported 4.618 arcsec from the ATLAS-validated target `4281707018268524928`, align with the nearby ZTF point source `488212400046505` at 4.8023 arcsec from the target?

The earlier target-centred ZTF analysis found r/g point-source centroids at the target with periods 0.312283/0.312285 d. The nearby ZTF source at 4.8023 arcsec had a different weak best period (0.101913 d, nominal log10 FAP −0.058). ATLAS task 5440520 independently recovered 0.312284 d at the target coordinates, but its aperture may blend sources separated by 4.6 arcsec. Prior Gaia@MAST and Gaia@AIP attempts did not return usable neighbour coordinates. This plan uses the distinct official ESA Gaia Archive TAP endpoint and does not repeat those requests.

## Fixed request

Issue one synchronous TAP query to `https://gea.esac.esa.int/tap-server/tap/sync` for exactly the two fixed Gaia DR3 source IDs. Select only `source_id`, `ra`, `dec`, `pmra`, `pmdec`, and `phot_g_mean_mag` from `gaiadr3.gaia_source`; serialize as CSV. Timeout is 30 seconds; response cap is 64 KiB. No retry, alternate endpoint, or extra source. Retain the exact ADQL query, request timestamp, HTTP status, response size and SHA-256, parsed row count and compact returned rows. Do not retain the raw response body.

## Fixed comparison and limits

Require HTTP 200, a complete CSV response, and exactly one row for each fixed ID. Compute Gaia target-to-neighbour great-circle separation and position angle. Compare the returned Gaia neighbour coordinate to the already recorded ZTF source coordinate for `488212400046505`; also report its separation from the Gaia target. Use Gaia DR3 catalogue coordinates at their reference epoch without proper-motion propagation, and state that the epoch difference and ZTF centroid precision limit interpretation. Do not impose a retrospective pass/fail threshold, infer the neighbour's variability, or attribute ATLAS flux from positional agreement alone.

On any failed/incomplete response or missing ID, record the bounded failure and stop. Do not repeat this request. This astrometry check cannot complete VizieR novelty screening or establish a new object. Do not request ATLAS, submit to a catalogue, or change the candidate's scientific-support, novelty, registration, or human-queue status.

## Reproducibility and terms

Commit this plan and query/analysis script before the network request. Retain only the compact rows and request metadata; discard the response body. Gaia DR3 source information is attributed to ESA/Gaia DPAC under the published Gaia DR3 terms.
