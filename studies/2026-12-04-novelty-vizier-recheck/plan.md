# Unrestricted VizieR inventory recheck

- **Date:** `2026-12-04`.
- **Purpose:** Re-attempt the missing 5-arcsecond unrestricted VizieR all-catalogue check for three high-novelty variable-star candidates. Their earlier studies recorded the check as timed out; this plan does not treat those failures as a non-detection.
- **Objects (Gaia DR3 source id; ZTF DR24 id; ICRS J2016 coordinates):**
  - `4409202744493607168`; `ZTFDR-430211200007048`; `(240.25375483°, -1.36211883°)`.
  - `4409339564973024000`; `ZTFDR-430212200004571`; `(238.40140650°, -1.24458460°)`.
  - `4408522284236062592`; `ZTFDR-430213100004619`; `(244.89825842°, +0.71305731°)`.
- **Method:** Repeat the VizieR cone inventory at radius 5 arcseconds using the ASU VOTable endpoint and `-out.max=3`, first on `vizier.cfa.harvard.edu`, then the VizieR Strasbourg mirror only if the first response fails or is incomplete. Each request has a 75-second timeout. Save the exact successful VOTable response and URL, parse `QUERY_STATUS`, record all returned table names/descriptions, and report incomplete responses honestly. Do not substitute selected catalogues or keyword searches for this inventory.
- **Scope:** No new light-curve analysis, no ATLAS requests, no catalogue submission, and no claims that a candidate is new. A completed empty inventory only closes this catalogue check; it does not by itself confirm scientific or external status.

The plan is committed before making these catalogue requests.
