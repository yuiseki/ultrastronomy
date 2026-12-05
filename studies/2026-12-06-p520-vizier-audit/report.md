# p520 VizieR completion audit

## Finding

The p520 5-arcsecond unrestricted VizieR response was **not complete**. Its cached HTTP status was 200, but the VOTable contained a `QUERY_STATUS=OVERFLOW` (`maxtup=3`) and a nested `QUERY_STATUS=ERROR` reporting that the ADQL service was unavailable. The response metadata says 156 catalogues were examined; the response contained 303 resources. Those counts do not make the query complete.

Therefore p520's recorded `not_found_in_searched_catalogues` value is unsupported. The original p520 record is preserved as written; this audit does not silently rewrite its history. The object remains unresolved and cannot be treated as novelty-checked or sent for ATLAS validation on this basis.

The p520 coordinates resolve in [SIMBAD's PG 0931+691 record](https://simbad.idia.ac.za/simbad/sim-id?Ident=%40434904&Name=PG+0931%2B691&submit=submit), listed as a white dwarf with an additional `V*` object type attributed there to a 2023 A&A reference. That is evidence that the SIMBAD record has a variable-star classification, but it does not by itself establish whether the specific 1.3439-day period was previously reported. The signal's two ZTF bands are not independent-survey validation.

## Scope and limitations

This was a post-hoc metadata audit of the already cached response, not a prospectively planned catalogue search. No network retry or catalogue-row interpretation was performed. The VizieR response must be rechecked using a planned, bounded alternative (catalogue inventory followed by targeted batches) before novelty can be assessed.

The discovery harness accepted any VOTable that was not marked `ERROR` by its first `QUERY_STATUS` element. It therefore missed both `OVERFLOW` and nested errors. A correction is being applied to future generated patch scripts; it does not alter p520 or other historical study scripts.
