# Exploratory VizieR IDIA mirror response probe

- **Date:** 2026-12-04.
- **Purpose:** Technical feasibility check of the official IDIA VizieR mirror for the already-recorded unresolved object Gaia DR3 `204854826030297472` (ZTF DR24 source `ZTFDR-702215100035173`). This plan was written after its ZTF and prior service results were known; the probe is exploratory and cannot update the object's scientific or novelty state.
- **Position:** `(RA, Dec) = (71.434761°, +44.1631851°)`, the p071 ZTF DR24 position; cone radius 5 arcseconds.
- **Mirror:** `vizier.idia.ac.za`, fixed for this probe. Official VizieR documentation lists IDIA as a mirror and warns that some large catalogues may not be present on every mirror.
- **Queries:** (1) an unrestricted cone VOTable request with `-out.max=1`, `-out=_r`, `-out.add=_r`; (2) a metadata-only unrestricted cone request with `-meta=all` and unlimited metadata count. Save full response bodies only to the local cache outside the repository; record response hashes, HTTP status, byte count, parse status, query status, table/resource counts and any truncation/error indicators in evidence.
- **Interpretation:** This is a transport and catalogue-coverage probe only. A successful HTTP response, parseable VOTable, or Gaia availability does not prove an unrestricted complete all-catalogue novelty check. The row limit of one can omit matches and mirror coverage can be partial. Candidate novelty remains `insufficiently_checked` unless a separate complete search is designed and demonstrated.
- **External actions:** no submissions, account creation, ATLAS request, or changes to candidate state.
