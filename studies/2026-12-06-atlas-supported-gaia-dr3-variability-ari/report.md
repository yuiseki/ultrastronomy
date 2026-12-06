# Gaia DR3 variability flags via ARI TAP — result

The single preregistered request to ARI's Gaia DR3 TAP endpoint returned HTTP `400` with 1,035 response bytes. The response was hashed and discarded; no CSV was parsed and no Gaia variability flags were obtained. The study is incomplete, with zero retries. No candidate, novelty, registration, or ATLAS queue state changed.

The six ATLAS-supported Gaia DR3 sources therefore remain unchecked by this study. This response does not show whether the query was rejected because of a service condition, request-format detail, or query issue. No cause can be identified from the retained metadata.

The ARI help page documents `https://gaia.ari.uni-heidelberg.de/tap` as its TAP service, describes synchronous and asynchronous modes, and gives the synchronous `/tap/sync` POST parameter pattern used here. It also notes that a synchronous request may be rejected when the service is temporarily busy; that is one possible explanation, not an established cause. The returned body was not retained, so no further diagnosis from it is possible. The exact request will not be repeated in this study.

Evidence: [`evidence/ari-gaia-crosscheck.json`](evidence/ari-gaia-crosscheck.json). The record contains request metadata, status, response length and hash, and parse outcome only. Gaia data terms and attribution remain CC BY-NC 3.0 IGO, `ESA, Gaia DPAC`.
