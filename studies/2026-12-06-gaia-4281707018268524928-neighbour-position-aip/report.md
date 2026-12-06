# Gaia DR3 neighbour astrometry via Gaia@AIP — result

The one preregistered query to Gaia@AIP TAP for Gaia DR3 sources `4281707018268524928` and `4281707018265731072` returned HTTP `502` after sending one request. The response was 11 bytes (SHA-256 `8bc36331ef8b0fc6c198c090bdd4acc3c01185392d2c4d4cd1963fc8b00bde11`); it did not contain usable CSV rows. No source coordinates or astrometry were obtained. The response body was discarded, the request was not retried, and the cause of the HTTP error is unknown.

The positional question remains unanswered: the Gaia neighbour cannot yet be compared directly with ZTF source `488212400046505`. Existing target-centered ZTF evidence continues to support a 0.312283-day signal at the target-centered point-source centroid, but does not resolve neighbour attribution in the ATLAS aperture. No candidate scientific state, catalogue novelty, or registration state changed.

The next valid step is to retry this fixed Gaia@AIP query only after evidence of a service-state change or use a distinct documented Gaia DR3 endpoint under a new bounded plan. The AIP service is documented at <https://gaia.aip.de/tap/>. This result is an incomplete data retrieval, not evidence that either source is absent.

Machine-readable request metadata: [`evidence/gaia-neighbour-query.json`](evidence/gaia-neighbour-query.json). The compact study record stores only the returned Gaia rows if a complete response exists; no raw response body is retained.
