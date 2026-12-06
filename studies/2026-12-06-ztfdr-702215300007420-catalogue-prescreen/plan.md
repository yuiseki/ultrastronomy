# Bounded catalogue pre-screen for p663 survivor ZTFDR-702215300007420

## Fixed target and purpose

The p663 HATS result places this source at `(RA, Dec)=(69.8189545°, +43.1639099°)`. Its r/g periods (4.430529/4.430535 d) agree in the same survey. This pre-screen asks only whether a positive VSX positional match or a Gaia DR3 source match is immediately apparent; it is not the complete novelty check required to claim a candidate is uncatalogued.

## One attempt each

Commit this plan and `screen.py` before querying services. Make one request to each of:

1. The AAVSO VSX list API for a 60 arcsec cone, using XML output to avoid the p662 JSON parser failure. Parse a successful XML response structurally and save only positional matches and compact identifiers/type/period fields.
2. ESA Gaia DR3 TAP for a 5 arcsec cone, returning source ID, coordinates, variability flag, epoch-photometry availability, G magnitude and RUWE only.

Fix short timeouts, cap each response at 2 MB, save timestamps and response hashes, and discard raw bodies. Do not retry either endpoint. SIMBAD and VizieR are intentionally excluded: the p662 study recorded SIMBAD HTTP 400 and an uninterpretable VizieR response; the current VizieR mirror displayed an explicit rate-limit response. Their failure states carry forward and are not treated as negative results.

## Interpretation

A close VSX variable entry removes the source from unknown-object priority but does not validate the p663 period. A Gaia match with `VARIABLE` is a prior automated classification, not an independent recovery. A Gaia non-detection or `NOT_AVAILABLE` flag is not evidence of constancy. Regardless of these two queries' outcomes, novelty remains `insufficiently_checked` until full VSX, SIMBAD and unrestricted VizieR checks are complete. No ATLAS request or scientific-state transition is authorized by this pre-screen.

## References

- [AAVSO API guidance](https://archive.aavso.org/apis-aavso-resources)
- [Gaia DR3 archive](https://gea.esac.esa.int/archive/)
- [CDS service status and mirror rate-limit context](https://vizier.u-strasbg.fr/)
