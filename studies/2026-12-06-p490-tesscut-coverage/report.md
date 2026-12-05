# p490 TESSCut sector coverage metadata result

## Result

The single planned request to the official MAST TESSCut sector endpoint returned HTTP 200 and four coordinate matches: sectors 0019, 0059, 0073, and 0086 (camera 1; CCD 2 for the first three and CCD 1 for sector 0086). The response was 297 bytes with SHA-256 `0d5bc5b51c5d74593783c7e376a17ad9d59344175e2c4bcc4cac7cd5c5aa85fc`. The raw response body was not retained. See `evidence/sector-query.json` and `query.py`.

This establishes only that TESSCut's metadata service lists those sectors for the recorded coordinate. It does not establish that the TIC source has usable pixels or photometry, resolve blending/source attribution, or provide an independent period recovery. The p490 object remains unresolved; no candidate or novelty state changes. Product access requires a separately committed plan before any such data are requested.

The first bounded command invocation named `python`, which was unavailable in the systemd-run environment and exited before making a network request. The query was then run once with `/usr/bin/python3` under the required 8 GiB/400% limits. The one-shot script now refuses to run again when its evidence file exists.

## Reproduction boundary

The saved evidence preserves the exact target, coordinates, endpoint, query parameters, timestamp, timeout, HTTP status, response length/hash, and returned sector/camera/CCD fields. It intentionally does not preserve the service body. A later live query could differ as archive metadata changes and would be a new observation, not a reproduction of these exact bytes.

## Source

MAST documents the TESSCut sector endpoint as a coordinate-based sector lookup: <https://mast.stsci.edu/tesscut/docs/getting_started.html>.
