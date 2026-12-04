# p224 unrestricted VizieR novelty recheck

## Result

The unrestricted 5-arcsecond VizieR query did not complete. The CfA endpoint timed out while reading; the Strasbourg endpoint returned HTTP 404. Neither response produced a valid VOTABLE, so this recheck does not satisfy the all-catalogue novelty gate. The candidate's novelty state remains `insufficiently_checked`; no independent-survey request was made.

The earlier targeted p224 query did return a row 0.024 arcseconds from the ZTF position in `J/A+A/705/A247/catalog` (`OID=421_000450_zg_c06_q1`). That row has 131 epochs and lists `predInitClass` and `predClass` as `nonvar-star`, both with probability 0.523. This is evidence that a prior automated catalogue entry exists at the position, but the table's model classification does not establish that the ZTF periodic signal is real or previously reported. It warrants review of the catalogue and its source paper before drawing a stronger novelty conclusion.

## Procedure and evidence

The frozen reproduction script queried the candidate at RA 27.7103577°, Dec +3.9827957°, radius 5 arcseconds, with a maximum of three returned rows. It tried the primary host once and the configured Strasbourg mirror once after the primary failed. The exact URLs, retrieval times, failures, and response metadata are in `evidence/vizier-recheck.json`. No response body was retained.

The original p224 searches also returned no VSX match within 60 arcseconds and no SIMBAD match within 15 arcseconds. Those successful negative checks do not compensate for the failed unrestricted VizieR search.

## Limits and next step

The result reflects service availability during this retrieval only. It neither establishes that no catalogue contains the object nor that the object is new. Retry the unrestricted all-catalogue check when a VizieR endpoint is available, then review `J/A+A/705/A247/catalog` and its paper. Until then, do not queue ATLAS forced photometry or rank this object as a novel candidate.
