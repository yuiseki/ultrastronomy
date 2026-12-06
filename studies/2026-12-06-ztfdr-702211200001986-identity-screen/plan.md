# One-shot identity and partial novelty screen: p676 lead

## Fixed target and reason for priority

- ZTF DR24 object: `ZTFDR-702211200001986`.
- Fixed HATS centroid: ICRS RA `70.223053°`, Dec `+42.2774467°`.
- p676 reported 895 clean r epochs at `0.417198 d` (`log10 FAP = −46.873`) and a clean-g counterpart at `0.417200 d` (`log10 FAP = −12.290`); existing local alias, neighbour and period-match checks passed. This is the highest-ranked unresolved lead from p676 by the locked signal strength and existing local criteria. FAP remains uncalibrated for real HATS correlations.

## Question and fixed one-shot requests

Check catalogue identity, nearby Gaia sources and available variability classification. This is a targeted screen, not an independent time-series validation or proof of novelty.

1. One AAVSO VSX API cone request at the fixed centroid, radius 60 arcsec, timeout 20 s.
2. One SIMBAD TAP cone request at the fixed centroid, radius 15 arcsec, timeout 30 s.
3. One ESA Gaia DR3 TAP cone request at the fixed centroid, radius 15 arcsec, timeout 45 s, retaining source ID, position, separation, G magnitude, RUWE and `phot_variable_flag` only.

Cap each response at 2 MB. Record parameters, UTC timestamp, HTTP status, response size and SHA-256, plus only relevant positional matches. Do not retain raw response bodies. No retries or endpoint substitution.

## Exclusions and interpretation

- Do not query VizieR in this study. The main ASU all-catalogue endpoint returned HTTP 404 in a separate preregistered p146 check, and the current official VizieR service notice still describes degraded access. That is not a negative catalogue result. Any zero-row VSX/SIMBAD/Gaia result leaves novelty `insufficiently_checked` until a complete unrestricted VizieR cone search and literature review are available.
- No ATLAS request: the novelty gate is unmet. Do not retrieve TESS, Pan-STARRS or other time-series data here; any independent validation has a separate plan committed before its data request.
- A Gaia positional match is an identity hypothesis only. Associate a Gaia source with the ZTF centroid only if it lies within 1.5 arcsec; list neighbours within 15 arcsec for blend review. A Gaia variability flag is prior catalogue evidence, not independent period recovery.
- Keep scientific support, novelty, external registration and human-action state separate. Do not claim this is unknown or change any candidate state based only on this screen.

## Reproducibility

Commit this plan and `screen.py` before the three one-shot requests. Use the required resource-limited scope. Preserve errors as results; never retry the same endpoints in this study.
