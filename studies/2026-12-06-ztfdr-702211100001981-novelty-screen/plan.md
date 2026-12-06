# Novelty screen for p662 survivor ZTFDR-702211100001981

## Question and fixed target

Does the p662 survivor at `(RA, Dec) = (70.7872314°, +42.2868805°)` have a positional match in VSX, SIMBAD, an unrestricted VizieR cone search, or Gaia DR3 metadata? The source position and locked ZTF result (P=23.823994 d; 896 r points; matching g-band P=23.821658 d) come from the already completed p662 study. The period search will not be repeated or changed here.

## One attempt per service

Before reading any external catalogue result, this plan and `screen.py` are committed. Make one request per endpoint, with fixed coordinates and radii:

1. AAVSO VSX API, 60 arcsec, no entry-number restriction.
2. SIMBAD TAP at the IDIA mirror, 15 arcsec, returning only main identifier, position, object type and bibliography fields as CSV. The earlier p661 SIMBAD request got HTTP 400; this request uses the separately documented IDIA mirror and CSV serialization. Do not retry it.
3. VizieR at the officially listed IDIA mirror, 5 arcsec, unrestricted across catalogues (`-source` omitted), with the service's VOTable completion status checked. This is one all-catalogue query attempt, not a catalogue-by-catalogue sweep. The current CDS notice says some large catalogues may be absent from some mirrors: an empty or incomplete mirror response cannot establish full catalogue absence. Do not retry or switch endpoint in this study.
4. Gaia DR3 ESA TAP, 5 arcsec, metadata only: source ID, position, `phot_variable_flag`, `has_epoch_photometry`, G magnitude and RUWE. This query does not retrieve epoch photometry.

Use short fixed timeouts, cap response sizes, save UTC retrieval times and response hashes, and retain only the minimum matched metadata needed to assess positional associations. Do not store full service responses. No ATLAS request is included: it is barred while novelty remains `insufficiently_checked`.

## Interpretation fixed in advance

A positive variable-star or prior-period match is evidence of prior reporting and removes the candidate from the unknown-object priority list, without changing its scientific support state or claiming the p662 period was independently recovered. A clear, complete set of negative VSX, SIMBAD and unrestricted VizieR results may support `not_found_in_searched_catalogues` only if the VizieR response is complete and its catalogue coverage is adequate. A failed service, overflow, empty mirror with known catalogue omissions, or ambiguous positional association leaves novelty `insufficiently_checked`. Gaia metadata are useful for source identity, blending and prior automated classification but do not replace the three required novelty searches.

This screen does not itself validate the periodic signal. Any independent light-curve request requires a separate precommitted validation plan after novelty eligibility is established.

## Sources

- [AAVSO VSX](https://www.aavso.org/vsx)
- [CDS service notice and officially listed mirrors](https://vizier.u-strasbg.fr/)
- [SIMBAD URL/TAP query documentation](https://simbad.u-strasbg.fr/Pages/guide/sim-url.htx)
- [Gaia DR3 archive](https://gea.esac.esa.int/archive/)
