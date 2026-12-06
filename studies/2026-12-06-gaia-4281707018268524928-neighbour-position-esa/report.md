# Gaia DR3 neighbour position check through the ESA Gaia Archive

## Result

The single preregistered synchronous TAP query returned HTTP 200, 255 response bytes and exactly one row for each fixed Gaia DR3 source ID. The response body was discarded; its SHA-256 and the compact rows are in [`evidence/gaia-neighbour-query.json`](evidence/gaia-neighbour-query.json).

Gaia DR3 places neighbour `4281707018265731072` 4.7027 arcsec from target `4281707018268524928` at position angle 328.805°. The pre-existing ZTF source `488212400046505` is 4.8873 arcsec from the Gaia target at position angle 328.887°. The Gaia neighbour and this ZTF source are separated by **0.1848 arcsec** at the catalogue coordinates, with a position-angle difference of about 0.082°. The returned G magnitudes are 15.7719 for the target and 19.9054 for the neighbour. Gaia proper motions are retained in the compact response, but the fixed comparison does not propagate positions between catalogue epochs.

The earlier local ZTF analysis found the target-centred r and g sources at 0.0002 and 0.0138 arcsec from the Gaia target, both at 0.312283 d. The ZTF source aligned with the Gaia neighbour instead had a weak, nonmatching best period of 0.101913 d (`log10 FAP = −0.058`, 476 clean epochs). This positional alignment plus the separate local ZTF result supports assigning the 0.312283 d signal to the target-centred ZTF source rather than to that neighbouring source. It does not resolve flux contribution within the broader ATLAS aperture or establish pixel-level attribution.

## State and limits

This result does not change scientific support: Gaia DR3 `4281707018268524928` remains `independently_supported` by ZTF and ATLAS under the previously committed validation. The p146 all-catalogue VizieR response is incomplete, so novelty remains `insufficiently_checked`; external registration remains `not_submitted`. No ATLAS request or catalogue submission was made. The 0.1848 arcsec positional agreement is strong catalogue-coordinate evidence, but epoch differences and ZTF centroid precision have not been propagated into an uncertainty or significance estimate.

The failed MAST and Gaia@AIP retrieval records remain unchanged. This is a single alternate-endpoint Gaia DR3 query, not a retry of either failed request. Gaia DR3 data are attributed to ESA/Gaia DPAC. No raw response body or time-series data were retained.
