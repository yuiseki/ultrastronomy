# Preregistered identity and partial novelty screen: p676 second lead

## Question
Does the p676 local lead `ZTFDR-702211200002993` at fixed ZTF DR24 position (RA 70.191597°, Dec +42.2458267°) have an immediately identifiable prior variable/catalogue counterpart?

## Frozen inputs and scope
The signal under follow-up is the p676 exploratory r/g matched period (1.584585/1.584512 d). Before requests, the fixed position, search radii, endpoints, caps, and interpretation are recorded here. This is a targeted identity screen, not exhaustive novelty verification.

## One-shot requests
1. AAVSO VSX API, 60 arcsec cone, timeout 20 s, maximum response 2 MB.
2. SIMBAD TAP, 15 arcsec cone, timeout 30 s, maximum response 2 MB.
3. ESA Gaia DR3 TAP, 15 arcsec cone, timeout 45 s, maximum response 2 MB.

Each endpoint will be attempted once. No retry, alternate mirror, broad catalogue download, VizieR request, ATLAS queue request, or photometric time-series acquisition is included. VizieR remains excluded because the recent ASU all-catalogue request returned HTTP 404 and the service condition has not changed. No secrets or authentication tokens are needed.

## Analysis and state rules
Record request timestamp, status, response size/hash, match count, and positional separations. A close VSX/SIMBAD match is prior-classification evidence and changes prioritization only. A null/failed response does not establish novelty. Do not change scientific support, discovery, external-registration, or ATLAS-queue state in this screen; keep novelty `insufficiently_checked` unless a later exhaustive catalogue search is completed. Do not claim independent time-series support.

## Stopping rule
Stop after the three bounded requests or their individual timeouts. Preserve failures as negative/incomplete results. If no decisive identity is found, prepare a separate preregistered feasibility assessment of one independent time-series source rather than issuing data requests from this plan.
